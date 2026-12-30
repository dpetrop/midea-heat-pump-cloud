"""Per-entry HA storage for anonymous daily aggregates."""
from hashlib import sha256
import json
import logging

from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .cloud import DOMAIN
from .curve_history import CurveHistory
from .fields import value
from .evidence import compare, qualify
from .learning import ThermalLearning

_LOGGER = logging.getLogger(__name__)
KEYS = (
    "t4H1", "t1SetH1", "t4H2", "t1SetH2", "zone1_curve_type", "zone1_heat_curve_state",
    "room_temp_set", "compRunFreq", "t4", "iduT1s1", "tempTwout", "tempTa", "error_code",
    "error_new_code", "eco_on_state", "holiday_on_state", "zone2_power_state", "run_mode_set",
    "fgDefrost", "zone1_power_state", "SysHeatElecConsum", "SysHeatCapacity",
)


def history_store(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.advisor.{entry.entry_id}")


class Trend:
    def __init__(self, hass, entry, minutes):
        reference = entry.options.get("reference")
        contacts = sorted(entry.options.get("windows", []))
        settling = entry.options.get("settling", 60)
        tolerance = entry.options.get("tolerance", 0.5)
        self.settings = {"emitter": entry.options.get("emitter", "unknown"),
                         "heated_area_m2": entry.options.get("area", 0),
                         "settling_minutes": settling, "tolerance_c": round(tolerance, 1)}
        inputs = [reference, contacts]
        if settling != 60:
            inputs.append(settling)
        if entry.options.get("solar"):
            inputs.append(entry.options["solar"])
        self.source = sha256(json.dumps(inputs).encode()).hexdigest()
        self.learner = ThermalLearning(minutes, bool(reference), bool(contacts))
        self.options = entry.options
        self.thermal = {}
        self.store = history_store(hass, entry)
        self.history = CurveHistory(
            minutes, bool(reference), bool(contacts), settling, tolerance,
            self.settings["emitter"], self.settings["heated_area_m2"],
        )
        self.pending = False

    async def load(self):
        try:
            record = await self.store.async_load()
            if record and record.get("source") == self.source:
                self.history.restore(record)
                self.learner.restore(record.get('thermal', {}))
        except Exception:
            _LOGGER.warning("Advisor history unavailable, starting a new observation period")

    def record(self):
        self.pending = False
        return {"source": self.source, "thermal": self.learner.days, **self.history.export()}

    def update(self, data, status, last):
        now = data["measured"]
        current = {key: value(data, key) for key in KEYS}
        context = dict(status, started=bool(last and last[2] == now.timestamp()))
        status.update(self.history.observe(now.timestamp(), dt_util.as_local(now).date(),
                                           current, context))
        self.learner.observe(now.timestamp(), dt_util.as_local(now).date(), current, context)
        self.thermal = self.learner.report()
        self.thermal.update(compare(self.options, self.thermal, self.learner))
        qualify(self.options, status, self.history.attributes, self.thermal)
        if self.history.dirty or self.learner.dirty:
            self.learner.dirty = False
            if not self.pending:
                self.store.async_delay_save(self.record, 1800)
                self.pending = True
            self.history.dirty = False

    async def flush(self):
        if self.pending:
            try:
                await self.store.async_save(self.record())
            except Exception:
                _LOGGER.warning("Unable to save Advisor daily summaries")
