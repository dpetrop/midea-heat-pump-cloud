"""Heat pump status flags."""
from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import PumpEntity
from .fields import FIELDS, supported


class PumpFlag(PumpEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.reading


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        PumpFlag(entry, k) for k, f in FIELDS.items()
        if f[2] == "binary" and supported(entry, k)
    )
