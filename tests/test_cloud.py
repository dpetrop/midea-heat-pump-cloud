"""Offline contract checks, using synthetic data only."""
import asyncio
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "midea_heat_pump_cloud"
sys.path.insert(0, str(ROOT))
import cloud
import fields


class Tests(unittest.IsolatedAsyncioTestCase):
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
