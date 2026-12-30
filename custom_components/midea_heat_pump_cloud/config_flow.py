"""User-selected C3 pump. No network identifiers required."""
import asyncio
from hashlib import sha256
from weakref import WeakValueDictionary

try:
    import probatio as vol
except ImportError:
    import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import section
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    EntitySelector, EntitySelectorConfig, SelectSelector, SelectSelectorConfig,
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


PROFILE_CHOICES = {'backup': ['unknown', 'yes', 'no'],
 'controller': ['unknown', 'hall', 'living', 'bedroom', 'other'],
 'dhw': ['unknown', 'yes', 'no'],
 'drafts': ['unknown', 'yes', 'no'],
 'dwelling': ['unknown', 'flat', 'house', 'maisonette'],
 'floor_finish': ['unknown', 'tile', 'wood', 'carpet', 'mixed'],
 'glazing': ['unknown', 'single', 'double', 'triple'],
 'insulation': ['unknown', 'none', 'partial', 'full'],
 'other_heat': ['unknown', 'yes', 'no'],
 'schedule': ['unknown', 'continuous', 'scheduled'],
 'secondary_pump': ['unknown', 'yes', 'no'],
 'valves': ['unknown', 'yes', 'no']}
PROFILE_NUMBERS = {'buffer': (5000, 1, 'L'),
 'built': (2100, 1, ''),
 'day_temp': (35, 0.5, '°C'),
 'height': (6, 0.1, 'm'),
 'loss': (200, 0.1, 'kW'),
 'minimum': (200, 0.1, 'kW'),
 'night_temp': (35, 0.5, '°C'),
 'rated': (200, 0.1, 'kW'),
 'screed': (300, 1, 'mm'),
 'spacing': (500, 1, 'mm'),
 'walls': (8, 1, ''),
 'zones': (50, 1, '')}


PROFILE_CHOICES.update({'above': ['unknown', 'heated', 'unheated', 'outside'],
 'argon': ['unknown', 'yes', 'no'],
 'below': ['unknown', 'heated', 'unheated', 'outside'],
 'facade': ['unknown', 'yes', 'partial', 'no'],
 'floor_insulated': ['unknown', 'yes', 'no'],
 'frame': ['unknown', 'aluminium', 'pvc', 'wood', 'mixed'],
 'low_e': ['unknown', 'yes', 'no'],
 'material': ['unknown', 'eps', 'graphite', 'xps', 'wool', 'other'],
 'orientation': ['unknown', 'north', 'south', 'east', 'west', 'mixed'],
 'roof_insulated': ['unknown', 'yes', 'no'],
 'shading': ['unknown', 'none', 'fixed', 'movable', 'mixed'],
 'thermal_break': ['unknown', 'yes', 'no']})
PROFILE_NUMBERS.update({'ach': (10, 0.01, '1/h'),
 'design_delta': (80, 0.5, 'K'),
 'floor_area': (5000, 0.1, 'm²'),
 'floor_u': (12, 0.01, 'W/m²K'),
 'roof_area': (5000, 0.1, 'm²'),
 'roof_u': (12, 0.01, 'W/m²K'),
 'thickness': (60, 0.5, 'cm'),
 'wall_area': (5000, 0.1, 'm²'),
 'wall_u': (12, 0.01, 'W/m²K'),
 'window_area': (5000, 0.1, 'm²'),
 'window_u': (12, 0.01, 'W/m²K')})
BASIC = ['dwelling', 'area', 'emitter', 'schedule', 'controller', 'drafts', 'advisor', 'minutes', 'curve']


def grouped_options(data):
    fields = advisor_options(data)
    advanced = {k: v for k, v in fields.items() if str(k) not in BASIC}
    return {**{k: v for k, v in fields.items() if str(k) in BASIC},
            vol.Required("advanced", default=dict): section(vol.Schema(advanced), {"collapsed": True})}


def advisor_options(data):
    return {
        **options(data),
        **{vol.Required(key, default=data.get(key, "unknown")): SelectSelector(
            SelectSelectorConfig(options=choices, translation_key=key)
        ) for key, choices in PROFILE_CHOICES.items()},
        **{vol.Required(key, default=data.get(key, 0)): NumberSelector(
            NumberSelectorConfig(min=0, max=limit, step=step, mode=NumberSelectorMode.BOX,
                                 **({"unit_of_measurement": unit} if unit else {}))
        ) for key, (limit, step, unit) in PROFILE_NUMBERS.items()},
        vol.Required("advisor", default=data.get("advisor", False)): bool,
        vol.Required("emitter", default=data.get("emitter", "unknown")): SelectSelector(
            SelectSelectorConfig(options=["unknown", "underfloor", "radiators", "fan_coils", "mixed"],
                                 translation_key="emitter")
        ),
        vol.Required("area", default=data.get("area", 0)): NumberSelector(
            NumberSelectorConfig(min=0, max=5000, step=1, mode=NumberSelectorMode.BOX,
                                 unit_of_measurement="m²")
        ),
        vol.Required("settling", default=data.get("settling", 60)): NumberSelector(
            NumberSelectorConfig(min=30, max=240, step=15, mode=NumberSelectorMode.BOX,
                                 unit_of_measurement="min")
        ),
        vol.Required("tolerance", default=data.get("tolerance", 0.5)): NumberSelector(
            NumberSelectorConfig(min=0.2, max=1.5, step=0.1, mode=NumberSelectorMode.BOX,
                                 unit_of_measurement="°C")
        ),
        vol.Optional("solar", description={
            "suggested_value": data["solar"]
        } if data.get("solar") else {}): EntitySelector(EntitySelectorConfig(domain="sensor")),
        vol.Optional("reference", description={
            "suggested_value": data["reference"]
        } if data.get("reference") else {}): EntitySelector(
            EntitySelectorConfig(domain="sensor", device_class="temperature")
        ),
        vol.Optional("windows", default=data.get("windows", [])): EntitySelector(
            EntitySelectorConfig(domain="binary_sensor", multiple=True)
        ),
    }


class PumpOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            advanced = user_input.pop("advanced", {})
            return self.async_create_entry(title="", data={**user_input, **advanced})
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(grouped_options({**self.config_entry.data, **self.config_entry.options})),
        )
