"""Midea Heat Pump Cloud. Sensor-only configuration entries."""
import asyncio
from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .cloud import (
    DEFAULT_MINUTES, DOMAIN, MAX_MINUTES, MIN_MINUTES, PENDING_CLIENTS,
    Client, LoginError, failure_summary,
)
from .fields import GROUPS
from .observer import Observer
from .trend import history_store

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


class PumpCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.pump = entry.data["pump"]
        self.curve = entry.options.get("curve", entry.data.get("curve", True))
        minutes = entry.options.get("minutes", entry.data.get("minutes", DEFAULT_MINUTES))
        minutes = max(MIN_MINUTES, min(MAX_MINUTES, int(minutes)))
        super().__init__(
            hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry,
            update_interval=timedelta(minutes=minutes),
        )
        self.client = hass.data.get(PENDING_CLIENTS, {}).pop(entry.unique_id, None)
        if self.client is None:
            self.client = Client(
                async_get_clientsession(hass), entry.data["username"], entry.data["password"]
            )
        self.client.poll_minutes = minutes
        self.observer = Observer(hass, entry, minutes) if entry.options.get("advisor") else None

    async def _async_update_data(self):
        try:
            async with asyncio.timeout(135):
                data = await self.client.sample(self.pump, GROUPS, self.curve)
        except LoginError:
            raise ConfigEntryAuthFailed("Check SmartHome credentials") from None
        except Exception:
            stage = failure_summary(self.client.report)
            raise UpdateFailed(f"SmartHome data unavailable ({stage})") from None
        data["measured"] = dt_util.utcnow()
        if self.observer:
            self.observer.update(data)
        return data


async def async_setup_entry(hass, entry):
    coordinator = PumpCoordinator(hass, entry)
    # runtime_data is not available during a failed initial refresh.
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator.client.report
    if coordinator.observer:
        await coordinator.observer.trend.load()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    if entry.runtime_data.observer:
        await entry.runtime_data.observer.trend.flush()
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return True


async def async_remove_entry(hass, entry):
    """Discard a pending snapshot even if setup never completed."""
    await history_store(hass, entry).async_remove()
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
