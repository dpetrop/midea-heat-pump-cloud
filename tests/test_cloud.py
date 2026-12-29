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
    async def test_polling_schedule_and_retry(self):
        points = dict(zip(cloud.CURVE, [-8, 41, 15, 25]))
        attempts = iter([TimeoutError(), points, points])

        async def query(code, page, keys):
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
        self.assertEqual(len(fields.FIELDS), 48)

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
            async def query(code, page, keys):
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
