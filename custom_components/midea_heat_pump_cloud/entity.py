"""Stable identities for a single heat pump."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .cloud import DOMAIN
from .fields import FIELDS, value


class PumpEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry, key):
        super().__init__(entry.runtime_data)
        self.key = key
        self._attr_unique_id = f"{entry.unique_id}_{key.lower()}"
        if key in FIELDS:
            self._attr_name = FIELDS[key][1]
        else:
            self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)}, name=entry.title,
            manufacturer="Midea", model=entry.data["model"],
        )

    @property
    def available(self):
        return super().available and self.reading is not None

    @property
    def reading(self):
        return value(self.coordinator.data, self.key)


class AdvisorEntity(PumpEntity):
    """Separate local readings from SmartHome fields and diagnostics."""

    def __init__(self, entry, key):
        super().__init__(entry, "advisor_" + key)
        self.metric = key

    @property
    def reading(self):
        return self.coordinator.observer.snapshot.get(self.metric)

    @property
    def available(self):
        return self.coordinator.last_update_success and bool(self.coordinator.observer.snapshot)

    @property
    def extra_state_attributes(self):
        return self.coordinator.observer.attributes(self.metric)
