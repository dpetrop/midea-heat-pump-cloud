"""Read the last sanitized query summary without contacting SmartHome."""
from copy import deepcopy

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .cloud import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict:
    """Only share known model families and structural information."""
    model = entry.data.get("model")
    report = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    return {
        "model_family": model if model in ("C3 / 17100003", "C3 / 17100007") else "other",
        "last_poll": deepcopy(report) if report else {"stage": "not_started", "pages": {}},
    }
