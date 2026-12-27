"""Midea Heat Pump Cloud. Sensor-only configuration entries."""
import asyncio
from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .cloud import Client, DOMAIN, LoginError
from .fields import GROUPS

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


class PumpCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.pump = entry.data["pump"]
        self.curve = entry.options.get("curve", entry.data.get("curve", True))
        minutes = entry.options.get("minutes", entry.data.get("minutes", 5))
        super().__init__(
            hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry,
            update_interval=timedelta(minutes=max(5, minutes)),
        )
        self.client = Client(async_get_clientsession(hass), entry.data["username"], entry.data["password"])

    async def _async_update_data(self):
        try:
            async with asyncio.timeout(135):
                data = await self.client.sample(self.pump, GROUPS, self.curve)
        except LoginError:
            raise ConfigEntryAuthFailed("Check SmartHome credentials") from None
        except Exception:
            raise UpdateFailed("SmartHome data unavailable") from None
        data["measured"] = dt_util.utcnow()
        return data


async def async_setup_entry(hass, entry):
    coordinator = PumpCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
