"""Read HA state locally and publish the advisor snapshot on the existing device."""
from datetime import datetime, timezone
import logging

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util.unit_conversion import TemperatureConverter

from .advisor import Advisor, Sample, temperature
from .fields import value
from .trend import Trend

_LOGGER = logging.getLogger(__name__)


class Observer:
    def __init__(self, hass, entry, minutes):
        self.hass = hass
        self.reference = entry.options.get("reference")
        self.windows = entry.options.get("windows", [])
        self.solar = entry.options.get("solar")
        self.sunny_until = 0
        self.reference_quality = "disabled"
        self.previous_reference = None
        self.engine = Advisor(minutes)
        self.trend = Trend(hass, entry, minutes)
        self.snapshot = {}
        self.opened = None
        if self.windows:
            entry.async_on_unload(async_track_state_change_event(
                hass, self.windows, self._window_event
            ))

    @callback
    def _window_event(self, event):
        state = event.data.get("new_state")
        if state and state.state == "on":
            self.opened = event.time_fired

    def _reference(self, now):
        state = self.hass.states.get(self.reference) if self.reference else None
        self.reference_quality = "missing" if self.reference else "disabled"
        if not state or state.state in ("unknown", "unavailable"):
            return None
        if not 0 <= (now - state.last_reported).total_seconds() <= 900:
            self.reference_quality = "stale"
            return None
        self.reference_quality = "invalid"
        unit = state.attributes.get("unit_of_measurement")
        if unit not in ("°C", "°F", "K"):
            return None
        try:
            number = temperature(TemperatureConverter.convert(float(state.state), unit, "°C"))
            if number is None or not 5 <= number <= 40:
                return None
            stamp = state.last_reported.timestamp()
            previous = self.previous_reference
            if previous and 0 <= stamp - previous[1] <= 600 and abs(number - previous[0]) > 3:
                self.reference_quality = "jump"
                return None
            self.reference_quality = "repeated" if previous and stamp == previous[1] else "fresh"
            self.previous_reference = (number, stamp)
            return self.previous_reference
        except (ValueError, TypeError, OverflowError):
            return None

    def update(self, data):
        try:
            states = [self.hass.states.get(key) for key in self.windows]
            window = None
            now = data["measured"]
            recent = self.opened and 0 <= (now - self.opened).total_seconds() <= 1200
            if recent or any(s and s.state == "on" for s in states):
                window = True
            elif states and all(s and s.state == "off" for s in states):
                window = False
            reference, stamp = self._reference(now) or (None, None)
            self.snapshot = self.engine.observe(Sample(
                now.timestamp(), value(data, "tempTa"), value(data, "room_temp_set"),
                value(data, "compRunFreq"), value(data, "fgHeatRun"),
                value(data, "fgDefrost"), reference, window, stamp,
            ))
            durations = [(now - s.last_changed).total_seconds() for s in states
                         if s and s.state == "on" and getattr(s, "last_changed", None)]
            longest = max(durations, default=0)
            self.snapshot.update(reference_quality=self.reference_quality,
                                 prolonged_open=longest >= 3600,
                                 open_minutes=max(0, int(longest / 60)))
            if self.reference and reference is None:
                self.snapshot.update(comparable=False, confidence=min(45, self.snapshot["confidence"]))
            if self.solar:
                solar = self.hass.states.get(self.solar)
                try:
                    valid = (solar and solar.attributes.get("unit_of_measurement") in ("W/m²", "W/m2")
                             and 0 <= (now - solar.last_reported).total_seconds() <= 900
                             and 0 <= float(solar.state) <= 2000)
                except (TypeError, ValueError):
                    valid = False
                if valid and float(solar.state) >= 300:
                    self.sunny_until = now.timestamp() + 3600
                if not valid or now.timestamp() < self.sunny_until:
                    self.snapshot.update(comparable=False, solar_excluded=True)
            self.opened = None
        except Exception:
            # An optional local input must never take down the cloud sensors.
            self.snapshot = {}
            _LOGGER.exception("Could not evaluate Heat Pump Advisor")
            return
        try:
            self.trend.update(data, self.snapshot, self.engine.last)
        except Exception:
            _LOGGER.exception("Could not evaluate heating curve history")

    def attributes(self, key):
        if key in self.trend.history.attributes:
            return self.trend.history.attributes[key]
        if key == "assessment":
            info = {k: self.snapshot.get(k) for k in ("drop", "window", "comparable", "solar_excluded",
                                                           "reference_quality", "prolonged_open",
                                                           "open_minutes", "evidence")}
            return {**info, **self.trend.settings, "coverage": self.trend.history.coverage(), "thermal": self.trend.thermal}
        if key == "last_start" and self.engine.last:
            _, score, stamp = self.engine.last
            return {"confidence": score, "observed_at": datetime.fromtimestamp(
                stamp, timezone.utc).isoformat()}
        return None
