"""Read-only SmartHome adapter. Never send control commands."""
import asyncio
import json
import re
from time import monotonic

from midealan.cloud import SmartHomeCloud

DOMAIN = "midea_heat_pump_cloud"
NAME = "Midea Heat Pump Cloud"
PENDING_CLIENTS = f"{DOMAIN}_pending_clients"
CURVE = ("t4H1", "t1SetH1", "t4H2", "t1SetH2")


class CloudError(Exception):
    """No usable response."""


class LoginError(CloudError):
    """SmartHome did not accept the login."""


def failure_summary(report):
    """Short, value-free reason for the setup card when diagnostics are hidden."""
    if report["stage"] != "main_query":
        return report["stage"]
    parts = []
    for label in ("default", "2010"):
        page = report["pages"].get(label)
        if not page:
            continue
        detail = page["status"]
        if "shape" in page:
            detail += "/" + page["shape"]
        if "fields" in page:
            detail += f"/known={len(page['fields'])}/other={page['unrecognized_count']}"
        if "main_signature" in page and page.get("fields"):
            hints = {"run_mode_set": "mode", "zone1_power_state": "zone",
                     "zone1_heat_curve_state": "curve", "t4": "t4"}
            keys = [name for key, name in hints.items() if key in page["fields"]]
            if keys:
                detail += "/" + "+".join(keys)
        parts.append(f"{label}: {detail}")
    return "; ".join(parts) or "main_query"


# Only actual main-page fields count. "measured" is generated locally.
_R290_MAIN = frozenset({
    "t4", "room_temp_set", "run_mode_set", "zone1_power_state",
    "zone1_heat_curve_state", "zone1_curve_type", "zone1_temp_type",
    "eco_on_state", "silence_on_state", "holiday_on_state", "error_code", "error_new_code",
})


def _valid_outdoor(raw):
    try:
        return -60 <= float(raw) <= 100
    except (ValueError, TypeError, OverflowError):
        return False


def extract(response, page, fields, report=None, *, variant=False, infer=False,
            default_query=False):
    """Require a table marker or a corroborated, model-specific main response."""
    tables = set()
    values = {}
    unknown = 0
    shape = "object"
    malformed = False
    signatures = 0
    complete_objects = 0
    names = {key.lower(): key for key in fields}

    def visit(data, depth):
        nonlocal unknown, shape, malformed, signatures, complete_objects
        if depth > 5:
            malformed = True
            return
        if isinstance(data, str) and data.strip().startswith(("{", "[")):
            try:
                data = json.loads(data)
                shape = "json"
            except ValueError:
                shape = "invalid_json"
                malformed = True
                return
        if variant and isinstance(data, list):
            shape = "list"
            if len(data) == 1:
                visit(data[0], depth + 1)
            else:
                malformed = True
            return
        if not isinstance(data, dict):
            if variant:
                shape = "scalar"
            return
        if variant and page == "2010":
            # Never combine weak signals from separate nested objects.
            local = {k.lower(): v for k, v in data.items()}
            recognized = (local.get("run_mode_set") in ("heat", "cool", "auto", "off")
                    and local.get("zone1_power_state") in ("on", "off")
                    and local.get("zone1_heat_curve_state") in ("on", "off"))
            if recognized:
                signatures += 1
            if (default_query and _R290_MAIN <= local.keys()
                    and all(type(local[k]) in (str, float, int) for k in _R290_MAIN)
                    and (recognized or _valid_outdoor(local["t4"]))):
                complete_objects += 1
        for key, value in data.items():
            k = key.lower()
            if k in ("status", "data", "result", "body", "response", "devicestatus") or (
                variant and k in ("device_status", "payload")
            ):
                visit(value, depth + 1)
            elif k in ("u16_table", "cmd_type", "query_type") or (
                variant and k in ("u16table", "cmdtype", "querytype")
            ):
                code = str(value).strip().upper().removeprefix("0X")
                if code == str(int(page, 16)):
                    code = page
                if len(code) == 4:
                    tables.add(code)
                else:
                    malformed = True
            elif k in names and type(value) in (str, float, int):
                if names[k] in values and values[names[k]] != value:
                    malformed = True
                values[names[k]] = value
            else:
                unknown += 1

    visit(response, 0)
    signature = variant and page == "2010" and not tables and not malformed and signatures == 1
    inferred = signature and infer
    # Some R290 units return an empty explicit 2010 response (issue #1).
    complete_default = (complete_objects == 1 and signatures <= 1
                        and not tables and not malformed)
    if report is not None:
        # Never copy unrecognized keys, field values or exception text.
        if response is None:
            status = "no_response"
        elif variant and malformed:
            status = "ambiguous_reply"
        elif complete_default:
            status = "inferred_default"
        elif inferred:
            status = "inferred_2010"
        elif not tables:
            status = "missing_table"
        elif tables != {page}:
            status = "unexpected_table"
        elif not values:
            status = "no_known_fields"
        else:
            status = "ok"
        report.update(
            status=status,
            tables=sorted(t for t in tables if re.fullmatch(r"[0-9A-F]{4}", t))[:8],
            fields=sorted(values),
            unrecognized_count=unknown,
        )
        if variant and status != "ok":
            report["shape"] = shape
            report["main_signature"] = signature
    if variant and malformed:
        return {}
    return values if tables == {page} or inferred or complete_default else {}


class Client:
    def __init__(self, session, username, password):
        self.api = SmartHomeCloud("SmartHome", session, username, password)
        self.devices = {}
        self.model_families = {}
        self.curve = {}
        self.next_curve = 0
        self.report = {"stage": "pending", "pages": {}}

    async def discover(self):
        self.report["stage"] = "login"
        api = self.api
        if not await api.login():
            # No reply, or a success code with an unusable payload: retry.
            if api.last_api_code in (None, 0):
                raise CloudError
            raise LoginError
        self.report["stage"] = "discovery"
        data = await api._api_request(
            "/v1/appliance/user/list/get", api._make_general_data()
        )
        if not data or not isinstance(data.get("list"), list):
            raise CloudError
        self.devices.clear()
        self.model_families.clear()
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
            self.model_families[code] = sn[9:17]
            self.devices[code] = {
                "clientType": "1", "appId": api._app_id, "format": "2",
                "deviceId": api._device_id, "iotAppId": api._app_id,
                "applianceMFCode": row.get("enterpriseCode", "0000"),
                "applianceType": "0xC3", "modelNumber": row.get("modelNumber", "0"),
                "applianceSn": api._security.aes_encrypt_with_fixed_key(sn.encode("ascii")).hex(),
                "version": "0", "encryptedType ": "2", "applianceCode": int(code),
            }
        return labels

    async def query(self, code, page, fields, *, explicit=False):
        query = {"query_type": int(page, 16)} if explicit or page != "2010" else {}
        data = dict(self.devices[code], command={"query": query})
        page_report = {"status": "request_failed"}
        self.report["pages"][page] = page_report
        try:
            async with asyncio.timeout(22):
                response = await self.api._api_request("/v1/device/status/lua/get", data)
        except TimeoutError:
            page_report["status"] = "timeout"
            raise
        variant = self.model_families.get(code) == "17100003"
        first = self.report["pages"].get("default", {})
        result = extract(
            response, page, fields, page_report, variant=variant,
            default_query=not query,
            infer=explicit and first.get("main_signature", False),
        )
        if response is None:
            # midea-lan also returns None for API failures and invalid payloads.
            api_code = self.api.last_api_code
            if type(api_code) is int:
                page_report["status"] = "api_error" if api_code else "invalid_payload"
        return result

    async def sample(self, code, groups, include_curve):
        # Keep the same per-entry dictionary across retries, never the payload.
        self.report.update(stage="pending", pages={})
        if code not in self.devices:
            await self.discover()
        if code not in self.devices:
            raise CloudError
        self.report["stage"] = "main_query"
        result = await self.query(code, "2010", groups["2010"])
        pages = self.report["pages"]
        if (
            not result
            and self.model_families.get(code) == "17100003"
            and pages.get("2010", {}).get("status") in ("missing_table", "unexpected_table")
        ):
            # A different default page is not evidence that its fields belong
            # to 2010. Request that table explicitly once, keeping both summaries.
            pages["default"] = pages["2010"]
            await asyncio.sleep(2)
            result = await self.query(code, "2010", groups["2010"], explicit=True)
        if not result:
            # A valid but incompatible response does not invalidate a session.
            if pages.get("2010", {}).get("status") not in (
                "missing_table", "unexpected_table", "no_known_fields", "ambiguous_reply"
            ):
                self.devices.clear()
            raise CloudError
        self.report["stage"] = "optional_queries"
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
            else:
                self.report["pages"]["2080"] = {
                    "status": "cached" if self.curve else "retry_pending"
                }
            result.update(self.curve)
        self.report["stage"] = "complete"
        return result
