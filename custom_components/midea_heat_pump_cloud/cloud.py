"""Read-only SmartHome adapter. Never send control commands."""
import asyncio
import json
import re
from time import monotonic

from midealan.cloud import SmartHomeCloud

if __package__:
    from .fields import GROUPS, R290_OPTIONAL, value as reading
else:  # Standalone offline tests
    from fields import GROUPS, R290_OPTIONAL, value as reading

DOMAIN = "midea_heat_pump_cloud"
NAME = "Midea Heat Pump Cloud"
MIN_MINUTES = 1
DEFAULT_MINUTES = 5
MAX_MINUTES = 60
_OPTIONAL_PAGES = ("20B0", "2F11", "2F12")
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


_INDEX = {key.lower(): (group, key) for group, keys in GROUPS.items()
          for key in keys if key != "measured"}
# Closed vocabulary only. Never echo arbitrary keys, even if they look technical.
_TECHNICAL = {
    key.lower(): key for key in (
        "tempT1", "currentUnitCapacity", "tempT4", "tempT5",
        "tempTsolar", "tempTw2", "tempT1B",
        "water_temp_set", "water_temp", "water_in_temp", "water_out_temp",
        "inlet_water_temp", "outlet_water_temp", "return_water_temp", "supply_water_temp",
        "room_temp", "room_temp_actual", "dhw_temp", "tank_temp", "dhw_tank_temp",
        "compressor_frequency", "compressor_freq", "defrost_state", "heating_state",
        "pump_state", "water_flow", "water_flow_rate", "fan_speed", "power_consumption",
        "dhw_enable", "double_zone_enable", "zone1_room_temp_set", "zone2_room_temp_set",
        "zone1_water_temp", "zone2_water_temp", "zone1_room_temp", "zone2_room_temp",
        "t1", "t2", "t2b", "t3", "t5", "ta", "tw_in", "tw_out", "t1s", "t1s2",
        "zone1_water_temp_set", "zone2_water_temp_set", "pumpSpeed",
    )
}


# Only report predefined snake_case spellings. Do not infer units from spelling.
for _name in GROUPS["20B0"] + GROUPS["2F11"] + GROUPS["2F12"] + GROUPS["2080"]:
    _alias = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", _name).lower()
    _TECHNICAL[_alias] = _alias


def _observe(summary, key, raw):
    kind = {str: "string", float: "float", int: "integer", bool: "boolean",
            list: "array", dict: "object", type(None): "null"}.get(type(raw), "other")
    if key in _INDEX:
        group, name = _INDEX[key]
        target = summary["groups"].setdefault(group, {})
    else:
        summary["unknown_count"] += 1
        if key not in _TECHNICAL:
            return
        target, name = summary["technical_candidates"], _TECHNICAL[key]
    target[name] = kind if target.get(name, kind) == kind else "mixed"


# Extended status for 17100003, decimal query_type 16. Keep unit-0 meters
# separate from whole-system totals. See sususweet/midea_auto_cloud issue 290.
_EXTENDED = ("iduT1s1", "tempTwin", "tempTwout", "tempTa", "compRunFreq", "fanSpeed",
             "fgHeatRun", "fgPumpIOutput", "fgDefrost", "waterFlow",
             "oduVoltage", "oduCompCurrent", *GROUPS["0010"])


def _extended_values(data):
    valid = {}
    for key in _EXTENDED:
        raw = data.get(key.lower())
        if type(raw) not in (str, float, int):
            continue
        n = reading({key: raw}, key)
        if n is None:
            continue
        if key == "iduT1s1" and not 0 < n <= 90:
            continue
        if key == "compRunFreq" and n >= 255:
            continue
        if key in GROUPS["0010"] and n in (4294967295, 42949672.95):
            continue
        valid[key] = raw
    # Require evidence of operating data in one object, never settings alone.
    if "compRunFreq" in valid and ("tempTwin" in valid or "tempTwout" in valid):
        return valid
    return {}


def _performance(sample):
    """Estimate from one accepted 0010 sample only. Never mix polling cycles."""
    derived = {}

    def ratio(key, output, consumed):
        if consumed and output and consumed > 0 and output > 0:
            cop = output / consumed
            if 0.005 <= cop < 99.995:
                derived[key] = round(cop, 2)

    ratio("SysTotalCOPEER", reading(sample, "totalthermal0"),
          reading(sample, "totalelectricity0"))
    if (reading(sample, "fgHeatRun") is not True
            or reading(sample, "fgDefrost") is not False
            or not reading(sample, "compRunFreq")):
        return derived

    flow = reading(sample, "waterFlow")
    supply = reading(sample, "tempTwout")
    back = reading(sample, "tempTwin")
    if (flow is None or not 0 < flow < 100 or supply is None or back is None
            or not 0 < supply - back <= 50):
        return derived
    # Water approximation: kWh/(m³ K) * m³/h * K. No glycol correction.
    output = 1.163 * flow * (supply - back)
    if round(output, 2) > 0:
        derived["heating_output"] = round(output, 2)
        ratio("SysInstantCopEER", output, reading(sample, "instantPower0"))
    return derived


def _validated_extras(data):
    extras = {}
    for key, raw in data.items():
        if key not in _INDEX or type(raw) not in (str, float, int):
            continue
        group, name = _INDEX[key]
        if group in ("2010", "0010"):
            continue
        try:
            if reading({name: raw}, name) is not None:
                extras.setdefault(group, {})[name] = raw
        except OverflowError:
            continue
    return extras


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
            default_query=False, extras=None):
    """Require a table marker or a corroborated, model-specific main response."""
    tables = set()
    values = {}
    unknown = 0
    shape = "object"
    malformed = False
    signatures = 0
    complete_objects = 0
    observed = {"groups": {}, "unknown_count": 0, "technical_candidates": {}}
    candidates = []
    seen_extras = set()
    duplicates = set()
    names = {key.lower(): key for key in fields if key not in R290_OPTIONAL}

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
        if variant and page == "0010":
            local = {k.lower(): v for k, v in data.items() if k.lower() in names}
            if local:
                candidates.append(local)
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
            if _R290_MAIN.intersection(local):
                candidates.append(local)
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
                if variant and page == "0010" and str(value).strip().upper() == "0X10":
                    code = "0010"
                if len(code) == 4:
                    tables.add(code)
                else:
                    malformed = True
            else:
                _observe(observed, k, value)
                if k in _INDEX and (_INDEX[k][0] != "2010" or k in R290_OPTIONAL):
                    if k in seen_extras:
                        duplicates.add(k)
                    seen_extras.add(k)
                if k not in names or type(value) not in (str, float, int):
                    unknown += 1
                    continue
                if names[k] in values and values[names[k]] != value:
                    malformed = True
                values[names[k]] = value

    visit(response, 0)
    signature = variant and page == "2010" and not tables and not malformed and signatures == 1
    inferred = signature and infer
    # Some R290 units return an empty explicit 2010 response (issue #1).
    complete_default = (complete_objects == 1 and signatures <= 1
                        and not tables and not malformed)
    extended = page == "0010" and variant
    if extended:
        values = {}
        if len(candidates) > 1 or duplicates.intersection(names):
            malformed = True
        if len(candidates) == 1 and not malformed and (not tables or tables == {page}):
            values = _extended_values(candidates[0])
    if report is not None:
        # Never copy unrecognized keys, field values or exception text.
        if response is None:
            status = "no_response"
        elif variant and malformed:
            status = "ambiguous_reply"
        elif extended and values:
            status = "extended_status"
        elif extended and not tables and candidates:
            status = "unconfirmed_extended"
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
            **observed,
        )
        if extended and values:
            report["rejected_fields"] = sorted(set(names.values()).intersection(
                key for group in observed["groups"].values() for key in group
            ) - values.keys())
        if variant and status != "ok":
            report["shape"] = shape
            report["main_signature"] = signature
    if variant and malformed:
        return {}
    if page == "0010":
        return values if extended else {}
    accepted = tables == {page} or inferred or complete_default
    if accepted and values and len(candidates) == 1:
        local = {k: v for k, v in candidates[0].items() if k not in duplicates}
        if default_query and extras is not None:
            extras.update(_validated_extras(local))
        checks = {}
        for key in R290_OPTIONAL.keys() & set(fields):
            if key not in observed["groups"].get("2010", {}):
                continue
            if key not in local:
                checks[key] = "ambiguous"
            elif reading(local, key) is None:
                checks[key] = "unsupported"
            else:
                checks[key] = "valid"
                values[key] = local[key]
                unknown -= 1
        if checks and report is not None:
            report.update(optional_checks=checks, fields=sorted(values), unrecognized_count=unknown)
    return values if accepted else {}


def _empty_page(report):
    return (report.get("status") in ("missing_table", "no_known_fields")
            and report.get("shape") in ("object", "list", "json")
            and not report.get("groups") and not report.get("unknown_count"))


class Client:
    def __init__(self, session, username, password):
        self.api = SmartHomeCloud("SmartHome", session, username, password)
        self.devices = {}
        self.model_families = {}
        self.curve = {}
        self.next_curve = 0
        self.poll_minutes = DEFAULT_MINUTES
        self._empty_until = {}
        self.curve_empty = False
        self.report = {"stage": "pending", "pages": {}}

    async def discover(self):
        self._empty_until.clear()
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

    async def query(self, code, page, fields, *, explicit=False, extras=None):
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
            default_query=not query, extras=extras,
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
        started = monotonic()
        self.report.update(stage="pending", pages={})
        if code not in self.devices:
            await self.discover()
        if code not in self.devices:
            raise CloudError
        self.report["stage"] = "main_query"
        extras = {}
        result = await self.query(code, "2010", groups["2010"], extras=extras)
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
        # Skip only previously empty pages on fast polls. Never cache readings.
        deadline = self._empty_until.pop(code, 0)
        fast = (self.poll_minutes < DEFAULT_MINUTES
                and self.model_families.get(code) == "17100003"
                and pages.get("2010", {}).get("status") == "inferred_default")
        skip_empty = fast and started < deadline
        for page in _OPTIONAL_PAGES:
            if skip_empty:
                pages[page] = {"status": "deferred_empty"}
                if extras.get(page):
                    result.update(extras[page])
                    pages[page]["from_default"] = sorted(extras[page])
                continue
            await asyncio.sleep(2)
            try:
                direct = await self.query(code, page, groups[page])
                result.update(direct)
                if not direct and extras.get(page) and _empty_page(pages[page]):
                    result.update(extras[page])
                    pages[page]["from_default"] = sorted(extras[page])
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
                self.curve_empty = _empty_page(pages.get("2080", {}))
                self.next_curve = monotonic() + (3600 if self.curve else 900)
            else:
                self.report["pages"]["2080"] = {
                    "status": "cached" if self.curve else "retry_pending"
                }
            result.update(self.curve)
            if self.curve_empty and not self.curve and set(extras.get("2080", {})) == set(CURVE):
                result.update(extras["2080"])
                pages["2080"]["from_default"] = sorted(CURVE)
        if (self.model_families.get(code) == "17100003"
                and pages.get("2010", {}).get("status") == "inferred_default"
                and (skip_empty or _empty_page(pages.get("20B0", {})))):
            # One bounded read. An optional timeout cannot discard the base poll.
            if monotonic() - started < 95:
                await asyncio.sleep(2)
                try:
                    extended = await self.query(code, "0010", _EXTENDED)
                except Exception:
                    extended = {}
                for key, raw in extended.items():
                    result.setdefault(key, raw)
                if extended:
                    if fast and (skip_empty or all(
                            _empty_page(pages.get(p, {})) for p in _OPTIONAL_PAGES)):
                        # Preserve the original deadline. A failed 0010 resets it.
                        self._empty_until[code] = deadline if skip_empty else started + DEFAULT_MINUTES * 60
                    derived = _performance(extended)
                    used = sorted(derived.keys() - result.keys())
                    result.update({k: derived[k] for k in used})
                    pages["0010"]["derived_fields"] = used
            else:
                pages["0010"] = {"status": "skipped_time_budget"}
        self.report["stage"] = "complete"
        return result
