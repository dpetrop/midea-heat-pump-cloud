"""Read-only SmartHome adapter. Never send control commands."""
import asyncio
import json
from time import monotonic

from midealan.cloud import SmartHomeCloud

DOMAIN = "midea_heat_pump_cloud"
NAME = "Midea Heat Pump Cloud"
CURVE = ("t4H1", "t1SetH1", "t4H2", "t1SetH2")


class CloudError(Exception):
    """No usable response."""


class LoginError(CloudError):
    """SmartHome did not accept the login."""


def extract(response, page, fields):
    """Only keep expected scalar fields from a confirmed response table."""
    tables = set()
    values = {}
    names = {key.lower(): key for key in fields}

    def visit(data, depth):
        if depth > 5:
            return
        if isinstance(data, str) and data.strip().startswith("{"):
            try:
                data = json.loads(data)
            except ValueError:
                return
        if not isinstance(data, dict):
            return
        for key, value in data.items():
            k = key.lower()
            if k in ("status", "data", "result", "body", "response", "devicestatus"):
                visit(value, depth + 1)
            elif k in ("u16_table", "cmd_type", "query_type"):
                code = str(value).upper().removeprefix("0X")
                if code == str(int(page, 16)):
                    code = page
                if len(code) == 4:
                    tables.add(code)
            elif k in names and type(value) in (str, float, int):
                values[names[k]] = value

    visit(response, 0)
    return values if tables == {page} else {}


class Client:
    def __init__(self, session, username, password):
        self.api = SmartHomeCloud("SmartHome", session, username, password)
        self.devices = {}
        self.curve = {}
        self.next_curve = 0

    async def discover(self):
        api = self.api
        if not await api.login():
            # No reply, or a success code with an unusable payload: retry.
            if api.last_api_code in (None, 0):
                raise CloudError
            raise LoginError
        data = await api._api_request(
            "/v1/appliance/user/list/get", api._make_general_data()
        )
        if not data or not isinstance(data.get("list"), list):
            raise CloudError
        self.devices.clear()
        labels = {}
        for row in data["list"]:
            if str(row.get("type")).lower() not in ("195", "c3", "0xc3"):
                continue
            code = str(row.get("id", ""))
            if not code.isdigit() or not row.get("sn"):
                continue
            sn = api._security.aes_decrypt(row["sn"])
            if not sn or len(sn) < 17:
                continue
            labels[code] = f"C3 / {sn[9:17]} · …{code[-4:]}"
            self.devices[code] = {
                "clientType": "1", "appId": api._app_id, "format": "2",
                "deviceId": api._device_id, "iotAppId": api._app_id,
                "applianceMFCode": row.get("enterpriseCode", "0000"),
                "applianceType": "0xC3", "modelNumber": row.get("modelNumber", "0"),
                "applianceSn": api._security.aes_encrypt_with_fixed_key(sn.encode("ascii")).hex(),
                "version": "0", "encryptedType ": "2", "applianceCode": int(code),
            }
        return labels

    async def query(self, code, page, fields):
        query = {} if page == "2010" else {"query_type": int(page, 16)}
        data = dict(self.devices[code], command={"query": query})
        async with asyncio.timeout(22):
            response = await self.api._api_request("/v1/device/status/lua/get", data)
        return extract(response, page, fields)

    async def sample(self, code, groups, include_curve):
        if code not in self.devices:
            await self.discover()
        if code not in self.devices:
            raise CloudError
        result = await self.query(code, "2010", groups["2010"])
        if not result:
            self.devices.clear()
            raise CloudError
        for page in ("20B0", "2F11", "2F12"):
            await asyncio.sleep(2)
            try:
                result.update(await self.query(code, page, groups[page]))
            except Exception:
                # A missing optional table must not invalidate the other sensors.
                continue
        if include_curve:
            if monotonic() >= self.next_curve:
                await asyncio.sleep(2)
                try:
                    self.curve = await self.query(code, "2080", CURVE)
                except Exception:
                    self.curve = {}
                self.next_curve = monotonic() + (3600 if self.curve else 900)
            result.update(self.curve)
        return result
