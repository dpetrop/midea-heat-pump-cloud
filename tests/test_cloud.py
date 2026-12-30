"""Offline contract checks, using synthetic data only."""
import asyncio
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import AsyncMock, patch

from aiohttp import ClientConnectionError

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "midea_heat_pump_cloud"
sys.path.insert(0, str(ROOT))
import cloud
import fields


class Tests(unittest.IsolatedAsyncioTestCase):
    def test_diagnostics_table_formats_and_privacy(self):
        for marker in (0x2010, "0x2010", "2010"):
            report = {}
            payload = {"status": json.dumps({
                "cmd_type": marker, "T4": "private-value",
                "accessToken": "private-token", "private-key": "private-serial",
            })}
            result = cloud.extract(payload, "2010", fields.GROUPS["2010"], report)
            self.assertEqual(result, {"t4": "private-value"})
            self.assertEqual(report, {
                "status": "ok", "tables": ["2010"], "fields": ["t4"],
                "unrecognized_count": 2, "unknown_count": 2,
                "groups": {"2010": {"t4": "string"}}, "technical_candidates": {},
            })

    def test_diagnostics_reject_unconfirmed_tables(self):
        for payload, reason in [
            (None, "no_response"),
            ({"status": "{invalid"}, "missing_table"),
            ({"t4": 9}, "missing_table"),
            ({"cmd_type": "20b0", "t4": 9}, "unexpected_table"),
            ({"query_type": "2010", "status": {"cmd_type": "2080"}}, "unexpected_table"),
            ({"cmd_type": "name", "private": "private"}, "unexpected_table"),
            ({"cmd_type": "2010", "private": 5}, "no_known_fields"),
        ]:
            with self.subTest(reason=reason):
                report = {}
                self.assertEqual(cloud.extract(payload, "2010", ["t4"], report), {})
                self.assertEqual(report["status"], reason)
                self.assertNotIn("private", json.dumps(report))
                self.assertNotIn("NAME", report["tables"])

    async def test_diagnostics_isolate_retries_and_devices(self):
        with patch.object(cloud, "SmartHomeCloud") as factory:
            client = cloud.Client(None, "", "")
            other = cloud.Client(None, "", "")
            api = factory.return_value
            api._api_request = AsyncMock(side_effect=[
                {"cmd_type": "20B0", "t4": 9}, TimeoutError("private"),
                ValueError("private"),
            ])
            snapshot = client.report
            for status, error in [("unexpected_table", cloud.CloudError),
                                  ("timeout", TimeoutError), ("request_failed", ValueError)]:
                client.devices["1"] = {}
                with self.assertRaises(error):
                    await client.sample("1", fields.GROUPS, False)
                self.assertIs(client.report, snapshot)
                self.assertEqual(snapshot["stage"], "main_query")
                self.assertEqual(snapshot["pages"]["2010"]["status"], status)
                self.assertNotIn("private", json.dumps(snapshot))
            self.assertEqual(snapshot["pages"], {"2010": {"status": "request_failed"}})
            self.assertEqual(other.report, {"stage": "pending", "pages": {}})

    async def test_diagnostics_optional_failures_and_cache(self):
        with patch.object(cloud, "SmartHomeCloud") as factory, \
                patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            responses = [{"cmd_type": "2010", "t4": 8}, TimeoutError(), None, None]
            factory.return_value._api_request = AsyncMock(
                side_effect=responses + [{"u16_table": "2080", "t4H1": 1}] + responses
            )
            for status in ("ok", "cached"):
                result = await client.sample("1", fields.GROUPS, True)
                self.assertEqual(result, {"t4": 8, "t4H1": 1})
                self.assertEqual(client.report["stage"], "complete")
                self.assertEqual(client.report["pages"]["20B0"]["status"], "timeout")
                self.assertEqual(client.report["pages"]["2080"]["status"], status)

    async def test_explicit_main_query_for_17100003(self):
        with patch.object(cloud, "SmartHomeCloud") as factory, \
                patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            api = factory.return_value
            api.login = AsyncMock(return_value=True)
            api._security.aes_decrypt.return_value = "0"*9 + "17100003" + "0"*15
            api._api_request = AsyncMock(side_effect=[
                {"list": [{"type": "0xc3", "id": 1, "sn": "mock"}]},
                {"cmd_type": "20B0", "t4": 90},
                {"status": {"u16_table": 0x2010, "t4": 4}}, None, None, None,
            ])
            sample = await client.sample("1", fields.GROUPS, False)
            self.assertEqual(sample, {"t4": 4})
            api.login.assert_awaited_once()
            queries = [call.args[1]["command"] for call in api._api_request.await_args_list[1:]]
            self.assertEqual(queries, [{"query": {}}] + [
                {"query": {"query_type": page}} for page in (0x2010, 0x20B0, 0x2F11, 0x2F12)
            ])
            self.assertEqual(client.report["pages"]["default"]["status"], "unexpected_table")
            self.assertEqual(client.report["pages"]["2010"]["status"], "ok")

    async def test_unconfirmed_data_never_published(self):
        for model, count in (("17100003", 2), ("17100007", 1)):
            with self.subTest(model=model), patch.object(cloud, "SmartHomeCloud") as factory, \
                    patch.object(asyncio, "sleep", new_callable=AsyncMock):
                client = cloud.Client(None, "", "")
                client.devices["1"] = {}
                client.model_families["1"] = model
                api = factory.return_value
                api._api_request = AsyncMock(return_value={"status": {"t4": 5}})
                for _ in range(2):
                    with self.assertRaises(cloud.CloudError):
                        await client.sample("1", fields.GROUPS, False)
                    self.assertIn("1", client.devices)
                self.assertEqual(api._api_request.await_count, count * 2)
                api.login.assert_not_called()

    async def test_no_explicit_retry_for_transport_or_api_failure(self):
        for code, status in [(None, "no_response"), (0, "invalid_payload"), (123, "api_error")]:
            with self.subTest(status=status), patch.object(cloud, "SmartHomeCloud") as factory:
                client = cloud.Client(None, "", "")
                client.devices["1"] = {}
                client.model_families["1"] = "17100003"
                api = factory.return_value
                api.last_api_code = code
                api._api_request = AsyncMock(return_value=None)
                with self.assertRaises(cloud.CloudError):
                    await client.sample("1", fields.GROUPS, False)
                api._api_request.assert_awaited_once()
                self.assertEqual(client.report["pages"]["2010"]["status"], status)
                self.assertNotIn("default", client.report["pages"])

    async def r290_sample(self, first, second, model="17100003"):
        with patch.object(cloud, "SmartHomeCloud") as factory, \
                patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.model_families["1"] = model
            api = factory.return_value
            api._api_request = AsyncMock(side_effect=[
                first, second, {"tempTwin": 11},
                {"cmd_type": "2F11", "SysHeatDayElecConsum": 2}, None,
            ])
            try:
                result = await client.sample("1", fields.GROUPS, False)
            except cloud.CloudError:
                result = None
            return result, client.report, api._api_request.await_count

    def main_fields(self):
        return dict(t4=7, room_temp_set=21, run_mode_set="heat",
                    zone1_power_state="on", zone1_heat_curve_state="off",
                    zone1_curve_type=9, zone1_temp_type="room_temperature_type",
                    eco_on_state="off", silence_on_state="off", holiday_on_state="off",
                    error_code=0, error_new_code=0)

    def test_group_discovery_on_every_page(self):
        for page, keys in fields.GROUPS.items():
            report = {}
            payload = dict(cmd_type=page, t4=-3, TEMPTWIN=19.5, SysHeatDayCapacity="8",
                           SysTotalPowerConsum=None, t4H1=True, tempT5="private",
                           waterPressure=1, privateSerial="private", tempT5_private=9,
                           userEmail="private", measured="private", zone2_power_state=False)
            cloud.extract(payload, page, keys, report)
            self.assertEqual(report["groups"], {
                "2010": {"t4": "integer", "zone2_power_state": "boolean"}, "20B0": {"tempTwin": "float"},
                "0010": {"waterPressure": "integer"}, "2F11": {"SysHeatDayCapacity": "string"},
                "2F12": {"SysTotalPowerConsum": "null"}, "2080": {"t4H1": "boolean"}})
            self.assertEqual(report["technical_candidates"], {
                "tempT5": "string"})
            self.assertEqual(report["unknown_count"], 5)
            self.assertNotIn("private", json.dumps(report))
            self.assertNotIn("userEmail", json.dumps(report))

    async def mixed_sample(self, default, optional, model="17100003", curve=False):
        with patch.object(cloud, "SmartHomeCloud"), patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.model_families["1"] = model
            client.api._api_request = AsyncMock(side_effect=[default, *optional, {}])
            result = await client.sample("1", fields.GROUPS, curve)
            calls = client.api._api_request.await_args_list
            self.assertEqual(len(calls), 4 + int(curve) + int("0010" in client.report["pages"]))
            if "0010" in client.report["pages"]:
                self.assertEqual(model, "17100003")
                self.assertEqual(calls[-1].args[1]["command"], {"query": {"query_type": 16}})
            return result, client.report["pages"]

    async def test_r290_mixed_default_and_empty_pages(self):
        extra = dict(tempTwin=21, fgDefrost="off", compRunFreq=0,
                     SysHeatDayCapacity=22, SysTotalPowerConsum=51)
        data = dict(self.main_fields(), **extra, **{f"private{i}": 1 for i in range(50)})
        result, pages = await self.mixed_sample({"status": json.dumps(data)},
                                                [{}, {"cmd_type": "2F11"}, {"data": {}}])
        self.assertEqual(result, dict(self.main_fields(), **extra))
        self.assertEqual(pages["2010"]["unrecognized_count"], 55)
        self.assertEqual(pages["2010"]["unknown_count"], 50)
        self.assertEqual(pages["20B0"]["from_default"], ["compRunFreq", "fgDefrost", "tempTwin"])
        self.assertNotIn("private", json.dumps(pages))

    async def test_direct_page_wins_and_no_r32_fallback(self):
        data = dict(self.main_fields(), cmd_type="2010", tempTwin=25, compRunFreq=3,
                    SysHeatDayCapacity=12)
        for model in ("17100003", "17100007", "other"):
            result, pages = await self.mixed_sample(data, [{"cmd_type": "20B0", "tempTwin": 17},
                                                          {}, {}], model)
            self.assertEqual(result["tempTwin"], 17)
            self.assertNotIn("compRunFreq", result)
            self.assertEqual("SysHeatDayCapacity" in result, model == "17100003")
            self.assertIn("20B0", pages["2010"]["groups"])

    async def test_no_fallback_on_failure_or_ambiguous_page(self):
        for response in (None, TimeoutError(), {"cmd_type": "2F11"}, {"status": "{bad"},
                         {"tempTwin": 9}, {"error": 1}, {"tempTwin": None}, "bad"):
            result, pages = await self.mixed_sample(dict(self.main_fields(), tempTwin=15),
                                                    [response, {}, {}])
            self.assertNotIn("tempTwin", result)
            self.assertNotIn("from_default", pages["20B0"])

    async def test_reject_invalid_duplicate_and_unrelated_values(self):
        data = dict(self.main_fields(), tempTwin=999, tempTwout="nan", waterFlow=-1,
                    fgDefrost="bad", compRunFreq=True, fanSpeed=300, FANSPEED=310,
                    SysInstantCopEER=200, SysHeatDayCapacity="overflow", tempT5=21)
        result, _ = await self.mixed_sample({"status": data, "payload": {"tempTa": 12}},
                                            [{}, {}, {}])
        self.assertEqual(result, self.main_fields())

    async def test_curve_requires_opt_in_and_complete_points(self):
        points = dict(t4H1=-3, t4H2=16, t1SetH1=36, t1SetH2=26)
        for enabled, complete in ((False, True), (True, False), (True, True)):
            data = dict(self.main_fields(), **(points if complete else {"t4H1": -3}))
            result, _ = await self.mixed_sample(data, [{}, {}, {}, {}], curve=enabled)
            self.assertEqual(result, dict(self.main_fields(), **(points if enabled and complete else {})))

    async def test_no_stale_fallback_after_refresh(self):
        with patch.object(cloud, "SmartHomeCloud"), patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.model_families["1"] = "17100003"
            client.api._api_request = AsyncMock(side_effect=[
                dict(self.main_fields(), tempTwin=12), {}, {}, {}, {}, self.main_fields(), {}, {}, {}, {}])
            self.assertIn("tempTwin", await client.sample("1", fields.GROUPS, False))
            self.assertNotIn("tempTwin", await client.sample("1", fields.GROUPS, False))

    async def polling_sequence(self, minutes, times, *, empty=True, fail_second=False):
        with patch.object(cloud, "SmartHomeCloud"), patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.model_families["1"] = "17100003"
            client.poll_minutes = minutes
            calls = []

            async def reply(url, payload):
                query = payload["command"]["query"].get("query_type")
                calls[-1].append(query)
                if query is None:
                    return self.main_fields()
                if query == 16:
                    if fail_second and len(calls) == 2:
                        raise TimeoutError
                    return dict(self.extended(), compRunFreq=str(len(calls)))
                if not empty and query == 0x2F11:
                    return {"cmd_type": "2F11", "SysHeatDayCapacity": 8}
                return {}

            client.api._api_request = AsyncMock(side_effect=reply)
            for now in times:
                calls.append([])
                with patch.object(cloud, "monotonic", return_value=now):
                    result = await client.sample("1", fields.GROUPS, False)
                pages = client.report["pages"]
                if fail_second and len(calls) == 2:
                    self.assertNotIn("compRunFreq", result)
                else:
                    self.assertEqual(result["compRunFreq"], str(len(calls)))
                if len(calls[-1]) == 2:
                    for p in ("20B0", "2F11", "2F12"):
                        self.assertEqual(pages[p], {"status": "deferred_empty"})
            return calls

    async def test_one_minute_rechecks_empty_pages_after_five_minutes(self):
        full = [None, 0x20B0, 0x2F11, 0x2F12, 16]
        calls = await self.polling_sequence(1, [0, 60, 120, 180, 240, 300])
        self.assertEqual(calls, [full] + [[None, 16]] * 4 + [full])

    async def test_two_minute_polling_resets_on_extended_failure(self):
        calls = await self.polling_sequence(2, [0, 120, 240], fail_second=True)
        self.assertEqual(list(map(len, calls)), [5, 2, 5])

    async def test_fast_polling_keeps_nonempty_pages(self):
        calls = await self.polling_sequence(1, [0, 60, 120], empty=False)
        self.assertEqual(list(map(len, calls)), [5, 5, 5])

    async def test_default_poll_does_not_skip_on_early_refresh(self):
        calls = await self.polling_sequence(5, [0, 60, 300])
        self.assertEqual(list(map(len, calls)), [5, 5, 5])

    def extended(self):
        return dict(compRunFreq="31", tempTwout="37.5", tempTwin="33", tempTa="127",
                    fgHeatRun="on", fgPumpIOutput="on", fgDefrost="off", waterFlow="0.8",
                    instantPower0="1.25", totalelectricity0="312.42", totalthermal0="1120",
                    oduSNCode1="private", privateKey="private")

    async def test_extended_performance_and_diagnostics(self):
        sample = dict(self.extended(), tempTbt1="127", tempTbt2="31", tempT2="-4",
                      tempT2B="11", tempT3="-1.5", tempTp="108", tempTh="7",
                      waterPressure="1.7", iduT1s1="38", currentUnitCapacity="private")
        result, pages = await self.mixed_sample(self.main_fields(), [{}, {}, {}, sample])
        self.assertEqual(result["heating_output"], 4.19)
        self.assertEqual(result["SysInstantCopEER"], 3.35)
        self.assertEqual(result["SysTotalCOPEER"], round(1120/312.42, 2))
        for key in ("tempTbt2", "tempT2", "tempT2B", "tempT3", "tempTp", "tempTh",
                    "waterPressure", "iduT1s1"):
            self.assertEqual(fields.value(result, key), float(sample[key]))
        self.assertNotIn("tempTbt1", result)
        self.assertEqual(pages["0010"]["rejected_fields"], ["tempTa", "tempTbt1"])
        self.assertEqual(pages["0010"]["derived_fields"],
                         ["SysInstantCopEER", "SysTotalCOPEER", "heating_output"])
        self.assertNotIn("private", json.dumps(pages))

    async def test_reported_ratios_take_priority(self):
        direct = dict(cmd_type="2F12", SysInstantCopEER="2", SysTotalCOPEER="3")
        result, pages = await self.mixed_sample(self.main_fields(), [{}, {}, direct, self.extended()])
        self.assertEqual(result["SysInstantCopEER"], "2")
        self.assertEqual(result["SysTotalCOPEER"], "3")
        self.assertEqual(pages["0010"]["derived_fields"], ["heating_output"])

    async def test_no_instant_estimates_outside_heating(self):
        for changed in (dict(fgHeatRun="off"), dict(compRunFreq="0"), dict(fgDefrost="on"),
                        dict(fgDefrost=None), dict(waterFlow="0"), dict(waterFlow="nan"),
                        dict(tempTwin="40"), dict(tempTwout="127"), dict(tempTwin="37.5")):
            result, _ = await self.mixed_sample(self.main_fields(),
                [{}, {}, {}, dict(self.extended(), **changed)])
            self.assertIn("SysTotalCOPEER", result)
            self.assertNotIn("SysInstantCopEER", result)
            self.assertNotIn("heating_output", result)

    async def test_invalid_inputs_never_divide_by_zero(self):
        for invalid in ("0", "-1", "inf", "nan", None, "4294967295"):
            sample = dict(self.extended(), instantPower0=invalid, totalelectricity0=invalid)
            result, _ = await self.mixed_sample(self.main_fields(), [{}, {}, {}, sample])
            self.assertNotIn("SysInstantCopEER", result)
            self.assertNotIn("SysTotalCOPEER", result)
            self.assertIn("heating_output", result)

    async def test_zero_flow_invalid_probes_and_pressure(self):
        sample = dict(self.extended(), tempTbt1="-128", tempTbt2="127", tempTp="127",
                      waterPressure="65535", iduT1s1="0", waterFlow="0")
        result, _ = await self.mixed_sample(self.main_fields(), [{}, {}, {}, sample])
        self.assertTrue(set(result).isdisjoint(
            {"tempTbt1", "tempTbt2", "tempTp", "waterPressure", "iduT1s1", "heating_output"}))

    async def test_r290_extended_query(self):
        for marker in ({}, {"query_type": 16}, {"cmd_type": "0x10"}):
            result, pages = await self.mixed_sample(self.main_fields(),
                [{}, {}, {}, {"status": json.dumps(dict(self.extended(), **marker))}])
            self.assertEqual(pages["0010"]["status"], "extended_status")
            self.assertEqual(fields.value(result, "tempTwout"), 37.5)
            self.assertEqual(fields.value(result, "totalelectricity0"), 312.42)
            self.assertTrue(fields.value(result, "fgHeatRun"))
            self.assertNotIn("SysTotalPowerConsum", result)
            self.assertNotIn("tempTa", result)
            self.assertNotIn("private", json.dumps(pages))
            self.assertNotIn("oduSN", json.dumps(pages))

    async def test_extended_outage_or_wrong_reply_keeps_main(self):
        for reply in (TimeoutError(), None, {}, {"instantPower0": "4"},
                      {"status": {"compRunFreq": "22"}, "data": {"tempTwin": "25"}},
                      dict(self.extended(), cmd_type="2010"), dict(self.extended(), compRunFreq="255"),
                      dict(self.extended(), TEMPtwout="88")):
            result, pages = await self.mixed_sample(self.main_fields(), [{}, {}, {}, reply])
            self.assertEqual(result, self.main_fields())
            self.assertNotEqual(pages["0010"]["status"], "extended_status")

    async def test_extended_zero_and_invalid_meter(self):
        reply = dict(self.extended(), compRunFreq="0", instantPower0="0",
                     totalthermal0="-1", totalelectricity0="nan", fgHeatRun="off")
        result, _ = await self.mixed_sample(self.main_fields(), [{}, {}, {}, reply])
        self.assertEqual(fields.value(result, "compRunFreq"), 0)
        self.assertEqual(fields.value(result, "instantPower0"), 0)
        self.assertFalse(fields.value(result, "fgHeatRun"))
        self.assertNotIn("totalthermal0", result)
        self.assertNotIn("totalelectricity0", result)

    async def test_no_extended_request_for_direct_data_or_r32(self):
        for model in ("17100007", "17100003"):
            data = dict(self.main_fields(), cmd_type="2010") if model == "17100007" else self.main_fields()
            direct = {} if model == "17100007" else {"cmd_type": "20B0", "tempTwin": 23}
            _, pages = await self.mixed_sample(data, [direct, {}, {}], model)
            self.assertNotIn("0010", pages)

    async def test_extended_skipped_when_budget_exhausted(self):
        with patch.object(cloud, "SmartHomeCloud"), patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.model_families["1"] = "17100003"
            client.api._api_request = AsyncMock(side_effect=[self.main_fields(), {}, {}, {}])
            with patch.object(cloud, "monotonic", side_effect=[0, 100]):
                self.assertEqual(await client.sample("1", fields.GROUPS, False), self.main_fields())
            self.assertEqual(client.report["pages"]["0010"]["status"], "skipped_time_budget")

    def optional_fields(self):
        return dict(zone1_temp_set="32", zone2_temp_set="29", dhw_power_state="off", dhw_temp_set="47",
                    zone2_power_state="on", zone2_heat_curve_state="off",
                    zone2_curve_type="9", zone2_temp_type="water_temperature_type")

    async def test_issue_one_string_fields_and_empty_queries(self):
        data = {k: str(v) for k, v in self.main_fields().items()}
        data.update(self.optional_fields())
        data.update({f"private{i}": "private-value" for i in range(47)})
        result, pages = await self.mixed_sample(data, [{}, {}, {}, {}], curve=True)
        page = pages["2010"]
        self.assertEqual(page["status"], "inferred_default")
        self.assertEqual(page["unknown_count"], 47)
        self.assertEqual(page["unrecognized_count"], 47)
        self.assertEqual(len(page["fields"]), 20)
        self.assertEqual(page["optional_checks"], dict.fromkeys(fields.R290_OPTIONAL, "valid"))
        self.assertEqual({k: fields.value(result, k) for k in fields.R290_OPTIONAL}, {
            "zone1_temp_set": 32, "zone2_temp_set": 29,
            "dhw_power_state": False, "dhw_temp_set": 47, "zone2_power_state": True,
            "zone2_heat_curve_state": False, "zone2_curve_type": 9, "zone2_temp_type": "water"})
        self.assertNotIn("private", json.dumps(pages))

    async def test_optional_fields_cannot_authenticate_a_page(self):
        for data in (self.optional_fields(), dict(self.optional_fields(), cmd_type="2010")):
            result, _, _ = await self.r290_sample(data, {})
            self.assertIsNone(result)
        data = dict(self.main_fields(), **self.optional_fields(), cmd_type="2010")
        result, _ = await self.mixed_sample(data, [{}, {}, {}], "17100007")
        self.assertEqual(result, self.main_fields())

    async def test_optional_invalid_formats_do_not_break_main(self):
        data = dict(self.main_fields(), zone1_temp_set="0", zone2_temp_set="127",
                    dhw_temp_set="255", zone2_temp_type="private",
                    zone2_power_state="unknown", zone2_curve_type="1.5",
                    dhw_power_state=False, zone2_heat_curve_state=None)
        result, pages = await self.mixed_sample(data, [{}, {}, {}])
        self.assertEqual(result, self.main_fields())
        self.assertEqual(pages["2010"]["optional_checks"],
                         dict.fromkeys(fields.R290_OPTIONAL, "unsupported"))
        self.assertNotIn("private", json.dumps(pages))
        for raw in ("nan", "inf", "0", "-20", "101", "450", 10**400):
            self.assertIsNone(fields.value({"dhw_temp_set": raw}, "dhw_temp_set"))
        self.assertEqual(fields.value({"zone2_temp_type": "room_temperature_type"},
                                      "zone2_temp_type"), "room")

    async def test_optional_same_object_only(self):
        data = dict(self.main_fields(), dhw_temp_set=42, DHW_TEMP_SET=45,
                    status={"zone2_power_state": "on"})
        result, pages = await self.mixed_sample(data, [{}, {}, {}])
        self.assertEqual(result, self.main_fields())
        self.assertEqual(pages["2010"]["optional_checks"],
                         {"dhw_temp_set": "ambiguous", "zone2_power_state": "ambiguous"})

    async def test_technical_spellings_are_diagnostic_only(self):
        data = dict(self.main_fields(), temp_twout="private", compressor_frequency="private",
                    water_temp_private="private", sys_heat_day_capacity="private")
        result, pages = await self.mixed_sample(data, [{}, {}, {}])
        self.assertEqual(result, self.main_fields())
        self.assertEqual(set(pages["2010"]["technical_candidates"]),
                         {"temp_twout", "compressor_frequency", "sys_heat_day_capacity"})
        self.assertNotIn("private", json.dumps(pages))

    async def test_r290_complete_default_without_table(self):
        data = self.main_fields()
        extra = {f"private{i}": "private-value" for i in range(55)}
        result, report, count = await self.r290_sample(dict(data, **extra), {})
        self.assertEqual(result, data)
        self.assertEqual(count, 5)
        page = report["pages"]["2010"]
        self.assertEqual(page["status"], "inferred_default")
        self.assertEqual(len(page["fields"]), 12)
        self.assertEqual(page["unrecognized_count"], 55)
        self.assertNotIn("private", json.dumps(report))

    async def test_r290_default_requires_one_unambiguous_object(self):
        data = self.main_fields()
        split = data.copy()
        for candidate in (dict(data, cmd_type="20B0"), dict(data, query_type="?"),
                          dict(data, status=data), dict(data, status={"t4": 9}),
                          dict(data, run_mode_set="?", t4="nan"),
                          {"data": split, "status": {"t4": split.pop("t4")}}):
            with self.subTest(candidate=candidate):
                result, _, _ = await self.r290_sample(candidate, {})
                self.assertIsNone(result)

    async def test_complete_default_is_model_and_query_specific(self):
        data = self.main_fields()
        result, _, count = await self.r290_sample(data, {}, "17100007")
        self.assertIsNone(result)
        self.assertEqual(count, 1)
        result, _, _ = await self.r290_sample({}, data)
        self.assertIsNone(result)
        result, _, _ = await self.r290_sample(dict(data, run_mode_set="unknown"), {})
        self.assertEqual(fields.value(result, "t4"), 7)
        self.assertIsNone(fields.value(result, "run_mode_set"))

    async def test_r290_two_independent_signatures(self):
        data = {"run_mode_set": "heat", "zone1_power_state": "on",
                "zone1_heat_curve_state": "off"}
        result, report, count = await self.r290_sample(
            {"status": dict(data, t4=6)}, {"payload": json.dumps([dict(data, t4=7)])}
        )
        self.assertEqual(count, 5)
        self.assertEqual(result, dict(data, t4=7, SysHeatDayElecConsum=2))
        self.assertEqual(report["pages"]["2010"]["status"], "inferred_2010")
        self.assertNotIn("tempTwin", result)

    async def test_r290_rejects_ambiguous_markerless_data(self):
        data = {"run_mode_set": "heat", "zone1_power_state": "on",
                "zone1_heat_curve_state": "off"}
        for bad in [
            {}, {"t4": 9}, dict(data, run_mode_set="invalid"),
            dict(data, cmd_type="20B0"), dict(data, queryType=""),
            dict(data, status={"zone1_power_state": "off"}),
            {"status": [data, data]}, {"body": "{bad json"},
            {"status": {"run_mode_set": "heat"}, "data": {
                "zone1_power_state": "on", "zone1_heat_curve_state": "off"}},
        ]:
            for a, b in ((bad, data), (data, bad)):
                with self.subTest(a=a, b=b):
                    result, _, count = await self.r290_sample(a, b)
                    self.assertIsNone(result)
                    self.assertLessEqual(count, 2)
        result, _, count = await self.r290_sample(data, data, "17100007")
        self.assertIsNone(result)
        self.assertEqual(count, 1)

    def test_r290_explicit_table_wrappers(self):
        for key in ("cmdType", "queryType", "u16Table"):
            payload = {"device_status": json.dumps([{key: " 0x2010 ", "t4": 7}])}
            self.assertEqual(cloud.extract(payload, "2010", ["t4"], variant=True), {"t4": 7})
            self.assertEqual(cloud.extract(payload, "2010", ["t4"]), {})

    async def test_r290_card_error_is_safe(self):
        result, report, count = await self.r290_sample(
            {"private-key": "private-device"}, {"status": '{"t4":8,"token":"private"}'}
        )
        self.assertIsNone(result)
        self.assertEqual(count, 2)
        self.assertEqual(cloud.failure_summary(report),
                         "default: missing_table/object/known=0/other=1; "
                         "2010: missing_table/json/known=1/other=1/t4")
        self.assertNotIn("private", json.dumps(report))

    async def test_polling_schedule_and_retry(self):
        points = dict(zip(cloud.CURVE, [-8, 41, 15, 25]))
        attempts = iter([TimeoutError(), points, points])

        async def query(code, page, keys, *, extras=None):
            if page != "2080":
                return {"t4": 7} if page == "2010" else {}
            result = next(attempts)
            if isinstance(result, Exception):
                raise result
            return result

        with patch.object(cloud, "SmartHomeCloud"), patch.object(cloud, "monotonic") as clock, \
                patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.query = AsyncMock(side_effect=query)
            for now, curve, expect_query, expect_points in [
                (0, True, True, False), (300, True, False, False),
                (899, True, False, False), (900, True, True, True),
                (1200, False, False, False), (4499, True, False, True),
                (4500, True, True, True),
            ]:
                clock.return_value = now
                client.query.reset_mock()
                sample = await client.sample("1", fields.GROUPS, curve)
                expected = ["2010", "20B0", "2F11", "2F12"]
                if expect_query:
                    expected.append("2080")
                self.assertEqual([c.args[1] for c in client.query.await_args_list], expected)
                self.assertEqual(sample, {"t4": 7, **(points if expect_points else {})})

    async def test_login_outage_is_not_auth_failure(self):
        # Exercise the pinned library, replacing only the HTTP transport.
        session = AsyncMock()
        client = cloud.Client(session, "test@example.invalid", "synthetic")
        for error in (TimeoutError(), ClientConnectionError("offline")):
            with self.subTest(error=type(error).__name__):
                session.request.side_effect = error
                with self.assertLogs("midealan.cloud", level="WARNING"):
                    with self.assertRaises(cloud.CloudError) as caught:
                        await client.discover()
                # LoginError subclasses CloudError, so assert the exact type.
                self.assertIs(type(caught.exception), cloud.CloudError)
                self.assertIsNone(client.api.last_api_code)
                self.assertFalse(client.devices)

    async def test_unusable_success_response_is_not_auth_failure(self):
        session = AsyncMock()
        session.request.return_value.read.return_value = b'{"code":0,"data":{}}'
        client = cloud.Client(session, "test@example.invalid", "synthetic")
        with self.assertLogs("midealan.cloud", level="WARNING"):
            with self.assertRaises(cloud.CloudError) as caught:
                await client.discover()
        self.assertIs(type(caught.exception), cloud.CloudError)
        self.assertEqual(client.api.last_api_code, 0)

    async def test_login_recovers_after_main_query_and_outage(self):
        with patch.object(cloud, "SmartHomeCloud") as factory, \
                patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            api = factory.return_value
            api.login = AsyncMock(side_effect=[False, True])
            api.last_api_code = None
            api._security.aes_decrypt.return_value = "0" * 32
            api._api_request = AsyncMock(return_value={
                "list": [{"type": "0xc3", "id": 1, "sn": "mock"}]
            })
            client.query = AsyncMock(side_effect=[{}, {"t4": 9}, {}, {}, {}])
            with self.assertRaises(cloud.CloudError):
                await client.sample("1", fields.GROUPS, False)
            self.assertFalse(client.devices)
            with self.assertRaises(cloud.CloudError) as caught:
                await client.sample("1", fields.GROUPS, False)
            self.assertIs(type(caught.exception), cloud.CloudError)
            api._api_request.assert_not_awaited()
            self.assertEqual(await client.sample("1", fields.GROUPS, False), {"t4": 9})
            self.assertEqual(api.login.await_count, 2)

    async def test_failed_auth_stops_before_discovery(self):
        with patch.object(cloud, "SmartHomeCloud") as factory:
            client = cloud.Client(None, "", "")
            api = factory.return_value
            api.login = AsyncMock(return_value=False)
            api.last_api_code = 1234  # Synthetic rejection from SmartHome
            api._api_request = AsyncMock()
            with self.assertRaises(cloud.LoginError):
                await client.sample("1", fields.GROUPS, True)
            api._api_request.assert_not_awaited()

    async def test_missing_main_page_invalidates_device(self):
        with patch.object(cloud, "SmartHomeCloud"):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            client.query = AsyncMock(return_value={})
            with self.assertRaises(cloud.CloudError):
                await client.sample("1", fields.GROUPS, True)
            self.assertFalse(client.devices)
            client.query.assert_awaited_once()

    def test_numeric_and_table_boundaries(self):
        for raw in ("nan", "inf", "-inf", -61, 101):
            self.assertIsNone(fields.value({"tempTwin": raw}, "tempTwin"))
        self.assertEqual(fields.value({"room_temp_set": 21.5,
                                      "zone1_temp_type": "room_temperature_type"}, "room_temp_set"), 21.5)
        for data in ({"t4": 5}, {"cmd_type": "2010", "body": {"query_type": "2080", "t4": 5}}):
            self.assertEqual(cloud.extract(data, "2010", ["t4"]), {})

    def test_metadata(self):
        for path in ROOT.rglob("*.py"):
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        for path in ROOT.rglob("*.json"):
            json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(fields.FIELDS), 68)

    def test_values(self):
        for key, raw, expected in (
            ("tempTwin", 0, 0), ("tempTa", 3276.7, None),
            ("SysHeatDayElecConsum", 0, 0), ("SysInstantCopEER", 0, None),
            ("t4H1", -6, -6), ("fgDefrost", "off", False),
            ("tempTa", "invalid", None), ("room_temp_set", 25, None),
        ):
            self.assertEqual(fields.value({key: raw}, key), expected)

    def test_mismatch(self):
        self.assertFalse(cloud.extract({"cmd_type": "2010", "t4": 4}, "2080", ["t4"]))

    def test_energy_and_curve(self):
        response = {"data": json.dumps({"status": {
            "u16_table": "0x2F11", "SysHeatDayElecConsum": 0,
            "SysHeatMonthElecConsum": 42, "extra": "discard",
        }})}
        self.assertEqual(cloud.extract(response, "2F11", fields.GROUPS["2F11"]),
                         {"SysHeatDayElecConsum": 0, "SysHeatMonthElecConsum": 42})
        points = dict(zip(cloud.CURVE, [-8, 41, 15, 25]))
        self.assertEqual(cloud.extract({"query_type": 0x2080, **points}, "2080", cloud.CURVE), points)

    async def test_optional_failure_and_cache(self):
        with patch.object(cloud, "SmartHomeCloud"), patch.object(asyncio, "sleep", new_callable=AsyncMock):
            client = cloud.Client(None, "", "")
            client.devices["1"] = {}
            async def query(code, page, keys, *, extras=None):
                if page == "20B0":
                    raise TimeoutError
                return {"2010": {"t4": 0}, "2080": {"t4H1": -3}}.get(page, {})
            client.query = AsyncMock(side_effect=query)
            for _ in range(2):
                result = await client.sample("1", fields.GROUPS, True)
                self.assertEqual(result, {"t4": 0, "t4H1": -3})
            self.assertEqual(sum(call.args[1] == "2080" for call in client.query.await_args_list), 1)
            self.assertEqual(await client.sample("1", fields.GROUPS, False), {"t4": 0})

    async def test_no_query_for_unknown_device(self):
        with patch.object(cloud, "SmartHomeCloud"):
            client = cloud.Client(None, "", "")
            client.discover = AsyncMock(return_value={})
            client.query = AsyncMock()
            with self.assertRaises(cloud.CloudError):
                await client.sample("unknown", fields.GROUPS, True)
            client.query.assert_not_called()

    async def test_only_selected_pump(self):
        with patch.object(cloud, "SmartHomeCloud") as factory:
            client = cloud.Client(None, "", "")
            api = factory.return_value
            api.login = AsyncMock(return_value=True)
            api._security.aes_decrypt.return_value = "0"*32
            async def request(url, data):
                if url == "/v1/appliance/user/list/get":
                    return {"list": [{"type": "0xac", "id": 2}, {"type": "0xc3", "id": 1, "sn": "mock"}]}
                self.assertEqual(url, "/v1/device/status/lua/get")
                self.assertEqual(data["applianceCode"], 1)
                self.assertEqual(list(data["command"]), ["query"])
                table = data["command"]["query"].get("query_type", 0x2010)
                return {"status": {"u16_table": table, "t4": 9, "t4H1": -3, "other": 1}}
            api._api_request = AsyncMock(side_effect=request)
            with patch.object(asyncio, "sleep", new_callable=AsyncMock):
                sample = await client.sample("1", fields.GROUPS, True)
                self.assertEqual(sample, {"t4": 9, "t4H1": -3})
                self.assertEqual(api._api_request.await_count, 6)
                self.assertEqual(list(client.devices), ["1"])


if __name__ == "__main__":
    unittest.main()
