"""User-selected C3 pump. No network identifiers required."""
import asyncio
from hashlib import sha256
from weakref import WeakValueDictionary

try:
    import probatio as vol
except ImportError:
    import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector, NumberSelectorConfig, NumberSelectorMode,
    TextSelector, TextSelectorConfig, TextSelectorType,
)

from .cloud import (
    DEFAULT_MINUTES, DOMAIN, MAX_MINUTES, MIN_MINUTES, PENDING_CLIENTS, Client, LoginError,
)


def options(data):
    return {
        vol.Required("minutes", default=data.get("minutes", DEFAULT_MINUTES)): NumberSelector(
            NumberSelectorConfig(min=MIN_MINUTES, max=MAX_MINUTES, step=1,
                                 mode=NumberSelectorMode.SLIDER)
        ),
        vol.Required("curve", default=data.get("curve", True)): bool,
    }


class PumpFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PumpOptions()

    async def async_step_user(self, user_input=None):
        return await self._login(user_input, "user")

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._login(user_input, "reauth_confirm")

    async def _login(self, user_input, step):
        errors = {}
        if user_input is not None:
            try:
                async with asyncio.timeout(55):
                    client = Client(async_get_clientsession(self.hass), **user_input)
                    self._pumps = await client.discover()
            except LoginError:
                errors["base"] = "invalid_auth"
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                if not self._pumps:
                    errors["base"] = "no_pumps"
                elif step == "reauth_confirm":
                    entry = self._get_reauth_entry()
                    if entry.data["pump"] in self._pumps:
                        return self.async_update_reload_and_abort(entry, data_updates=user_input)
                    errors["base"] = "no_pumps"
                else:
                    self._credentials = user_input
                    self._client = client
                    return await self.async_step_pump()
        password = vol.Secret("password") if hasattr(vol, "Secret") else "password"
        return self.async_show_form(
            step_id=step, errors=errors,
            data_schema=vol.Schema({
                vol.Required("username"): str,
                vol.Required(password): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            }),
        )

    async def async_step_pump(self, user_input=None):
        if user_input is not None:
            code = user_input["pump"]
            await self.async_set_unique_id(sha256(code.encode()).hexdigest())
            self._abort_if_unique_id_configured()
            # The flow owns the only strong reference until setup consumes it.
            # No session token is written to the config entry or diagnostics.
            self._client.devices = {code: self._client.devices[code]}
            self._client.model_families = {code: self._client.model_families[code]}
            pending = self.hass.data.setdefault(PENDING_CLIENTS, WeakValueDictionary())
            pending[self.unique_id] = self._client
            return self.async_create_entry(
                title=user_input["name"].strip() or "Midea Heat Pump",
                data={**self._credentials, **user_input, "model": self._pumps[code].split(" ·")[0]},
            )
        return self.async_show_form(
            step_id="pump",
            data_schema=vol.Schema({
                vol.Required("pump", default=next(iter(self._pumps))): vol.In(self._pumps),
                vol.Required("name", default="Midea Heat Pump"): str,
                **options({}),
            }),
        )


class PumpOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(options({**self.config_entry.data, **self.config_entry.options})),
        )
