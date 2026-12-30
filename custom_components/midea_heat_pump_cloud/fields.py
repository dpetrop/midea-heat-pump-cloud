"""Cloud fields with explicit page ownership and native units."""
import math

FIELDS = {
    "t4": ("2010", "Outdoor temperature", "°C"),
    "room_temp_set": ("2010", "Room target", "°C"),
    "run_mode_set": ("2010", "Selected mode", "mode"),
    "zone1_power_state": ("2010", "Zone 1 enabled", "binary"),
    "zone1_heat_curve_state": ("2010", "Heating curve enabled", "binary"),
    "zone1_curve_type": ("2010", "Heating curve number", "code"),
    "eco_on_state": ("2010", "Eco", "binary"),
    "silence_on_state": ("2010", "Silent mode", "binary"),
    "holiday_on_state": ("2010", "Holiday", "binary"),
    "error_code": ("2010", "Error code", "code"),
    "error_new_code": ("2010", "Extended error code", "code"),
    "measured": ("2010", "Last reading", "timestamp"),
    "tempTa": ("20B0", "Room temperature Ta", "°C"),
    "tempTwout": ("20B0", "Leaving water", "°C"),
    "tempTwin": ("20B0", "Returning water", "°C"),
    "iduT1s1": ("20B0", "Zone 1 water target", "°C"),
    "compRunFreq": ("20B0", "Compressor frequency", "Hz"),
    "fanSpeed": ("20B0", "Fan speed", "rpm"),
    "fgDefrost": ("20B0", "Defrost", "binary"),
    "fgPumpIOutput": ("20B0", "Internal pump", "binary"),
    "fgHeatRun": ("20B0", "Heating active", "binary"),
    "waterFlow": ("20B0", "Water flow", "m³/h"),
    "oduVoltage": ("20B0", "Outdoor voltage", "V"),
    "oduCompCurrent": ("20B0", "Compressor current", "A"),
    "SysTotalPowerConsum": ("2F12", "Total electricity", "kWh"),
    "SysTotalHPCapacity": ("2F12", "Total thermal output", "kWh"),
    "SysTotalCOPEER": ("2F12", "Overall COP", "ratio"),
    "SysInstantCopEER": ("2F12", "Instant COP", "ratio"),
    "SysCoolElecConsum": ("2F11", "Cooling electricity", "kWh"),
    "SysHeatDayElecConsum": ("2F11", "Heating Day electricity", "kWh"),
    "SysHeatDayCapacity": ("2F11", "Heating Day thermal output", "kWh"),
    "SysHeatDayCOPEER": ("2F11", "Heating Day COP", "ratio"),
    "SysHeatWeekElecConsum": ("2F11", "Heating Week electricity", "kWh"),
    "SysHeatWeekCapacity": ("2F11", "Heating Week thermal output", "kWh"),
    "SysHeatWeekCOPEER": ("2F11", "Heating Week COP", "ratio"),
    "SysHeatMonthElecConsum": ("2F11", "Heating Month electricity", "kWh"),
    "SysHeatMonthCapacity": ("2F11", "Heating Month thermal output", "kWh"),
    "SysHeatMonthCOPEER": ("2F11", "Heating Month COP", "ratio"),
    "SysHeatYearElecConsum": ("2F11", "Heating Year electricity", "kWh"),
    "SysHeatYearCapacity": ("2F11", "Heating Year thermal output", "kWh"),
    "SysHeatYearCOPEER": ("2F11", "Heating Year COP", "ratio"),
    "SysHeatElecConsum": ("2F11", "Heating total electricity", "kWh"),
    "SysHeatCapacity": ("2F11", "Heating total thermal output", "kWh"),
    "SysHeatCOPEER": ("2F11", "Heating total COP", "ratio"),
    "t4H1": ("2080", "Heating curve outdoor point 1", "°C"),
    "t1SetH1": ("2080", "Heating curve water point 1", "°C"),
    "t4H2": ("2080", "Heating curve outdoor point 2", "°C"),
    "t1SetH2": ("2080", "Heating curve water point 2", "°C"),
}
# Reported by C3 / 17100003. Never use these to establish the main signature.
R290_OPTIONAL = {
    "zone1_temp_set": ("2010", "Zone 1 setpoint", "°C"),
    "zone2_temp_set": ("2010", "Zone 2 setpoint", "°C"),
    "dhw_power_state": ("2010", "DHW enabled", "binary"),
    "dhw_temp_set": ("2010", "DHW target", "°C"),
    "zone2_power_state": ("2010", "Zone 2 enabled", "binary"),
    "zone2_heat_curve_state": ("2010", "Zone 2 heating curve enabled", "binary"),
    "zone2_curve_type": ("2010", "Zone 2 heating curve number", "code"),
    "zone2_temp_type": ("2010", "Zone 2 temperature type", "enum"),
}
R290_METERS = {
    "tempTbt1": ("0010", "Buffer tank Tbt1", "°C"),
    "tempTbt2": ("0010", "Buffer tank Tbt2", "°C"),
    "tempT2": ("0010", "Refrigerant T2", "°C"),
    "tempT2B": ("0010", "Refrigerant T2B", "°C"),
    "tempT3": ("0010", "Coil T3", "°C"),
    "tempTp": ("0010", "Discharge Tp", "°C"),
    "tempTh": ("0010", "Suction Th", "°C"),
    "waterPressure": ("0010", "Water pressure raw", "raw"),
    "instantPower0": ("0010", "Unit 0 input power", "kW"),
    "totalelectricity0": ("0010", "Unit 0 electricity", "kWh"),
    "totalthermal0": ("0010", "Unit 0 thermal output", "kWh"),
}
FIELDS.update(R290_OPTIONAL)
FIELDS.update(R290_METERS)
FIELDS["heating_output"] = ("derived", "Estimated heating output", "kW")


def supported(entry, key):
    if key == "heating_output":
        return entry.data.get("model") == "C3 / 17100003"
    if key not in R290_OPTIONAL and key not in R290_METERS:
        return True
    return entry.data.get("model") == "C3 / 17100003" and key in entry.runtime_data.data


GROUPS = {p: [k for k, f in FIELDS.items() if f[0] == p]
          for p in ("2010", "20B0", "2F11", "2F12", "2080")}


def value(data, key):
    raw = data.get(key)
    kind = FIELDS[key][2]
    if raw is None:
        return None
    if key in R290_OPTIONAL:
        if type(raw) not in (str, float, int):
            return None
        if isinstance(raw, str):
            raw = raw.strip().lower()
        if kind == "enum":
            return {"room_temperature_type": "room", "water_temperature_type": "water",
                    "water_flow_temperature_type": "water"}.get(raw)
    if kind == "timestamp":
        return raw
    if kind == "binary":
        return {"on": True, "off": False}.get(str(raw).lower())
    if kind == "mode":
        return raw if raw in ("heat", "cool", "auto", "off") else None
    if key == "room_temp_set" and data.get("zone1_temp_type") != "room_temperature_type":
        return None
    try:
        n = float(raw)
    except (ValueError, TypeError, OverflowError):
        return None
    if not math.isfinite(n):
        return None
    if key in ("zone1_temp_set", "zone2_temp_set"):
        return n if 0 < n <= 90 else None
    if key == "waterPressure":
        return n if 0 <= n < 65535 and n not in (255, 6553.5) else None
    if key == "tempTp":
        return n if -60 <= n < 127 else None
    if key == "dhw_temp_set":
        return n if 0 < n <= 100 else None
    if key == "zone2_curve_type":
        return int(n) if n.is_integer() and 1 <= n <= 9 else None
    if kind == "°C":
        return n if -60 <= n <= 100 else None
    if kind == "ratio" and not 0 < n < 100:
        return None
    if n < 0:
        return None
    return int(n) if n.is_integer() else n


GROUPS["2010"].append("zone1_temp_type")
GROUPS["0010"] = list(R290_METERS)
