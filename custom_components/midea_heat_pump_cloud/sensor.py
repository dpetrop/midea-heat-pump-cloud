"""Read-only measurements."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass

from .curve_history import BANDS, RESULTS
from .entity import AdvisorEntity, PumpEntity
from .fields import FIELDS, supported

CLASSES = {
    "°C": SensorDeviceClass.TEMPERATURE,
    "Hz": SensorDeviceClass.FREQUENCY,
    "V": SensorDeviceClass.VOLTAGE,
    "A": SensorDeviceClass.CURRENT,
    "kWh": SensorDeviceClass.ENERGY,
    "kW": SensorDeviceClass.POWER,
    "timestamp": SensorDeviceClass.TIMESTAMP,
}


class PumpSensor(PumpEntity, SensorEntity):
    def __init__(self, entry, key):
        super().__init__(entry, key)
        kind = FIELDS[key][2]
        self._attr_device_class = CLASSES.get(kind)
        if kind not in ("timestamp", "mode", "code", "ratio", "enum", "raw"):
            self._attr_native_unit_of_measurement = kind
        if kind == "kWh":
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        elif kind not in ("timestamp", "mode", "code", "enum", "raw"):
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        return self.reading


class AdvisorSensor(AdvisorEntity, SensorEntity):
    def __init__(self, entry, key):
        super().__init__(entry, key)
        if key in BANDS:
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(RESULTS)
        elif key == "reference":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = "°C"
        elif key == "confidence":
            self._attr_native_unit_of_measurement = "%"
        else:
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = [
                "insufficient_data", "window_open", "possible_draft", "possible_ventilation",
                "target_changed", "defrost", "unclassified_run", "stable_conditions",
            ]

    @property
    def native_value(self):
        return self.reading


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        PumpSensor(entry, key) for key, (page, _, kind) in FIELDS.items()
        if kind != "binary" and supported(entry, key) and (page != "2080" or entry.runtime_data.curve)
    )
    if entry.runtime_data.observer:
        keys = ("assessment", "confidence", "last_start", "reference", *BANDS)
        async_add_entities(AdvisorSensor(entry, key) for key in keys)
