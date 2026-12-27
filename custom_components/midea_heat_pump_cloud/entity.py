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
        self._attr_name = FIELDS[key][1]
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
