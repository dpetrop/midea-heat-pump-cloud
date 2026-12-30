"""Local 28-day thermal observations. Store aggregates, never raw history."""
from datetime import date
from math import isfinite
from statistics import median

METRICS = ("warming_c_h", "cooling_c_h", "response_min", "overshoot_c",
           "cycle_min", "apparent_w_k", "electric_kwh_hdd")


class ThermalLearning:
    def __init__(self, minutes, reference=False, contacts=False):
        self.max_gap = min(660, minutes * 90 + 30)
        self.reference = reference
        self.contacts = contacts
        self.days = {}
        self.dirty = False
        self.previous = self.anchor = self.start = self.stop = None
        self.delay = None

    def restore(self, days):
        if not isinstance(days, dict) or len(days) > 28:
            raise ValueError("Invalid thermal history")
        for day, record in days.items():
            date.fromisoformat(day)
            if not isinstance(record, dict):
                raise ValueError("Invalid day")
            for key, row in record.items():
                if key not in (*METRICS, "energy") or not isinstance(row, list):
                    raise ValueError("Invalid channel")
                if len(row) != (7 if key == "energy" else 2) or not all(
                    type(v) in (float, int) and isfinite(v) and abs(v) < 1e9 for v in row
                ) or (key != "energy" and row[1] <= 0):
                    raise ValueError("Invalid accumulator")
        self.days = days

    def _add(self, key, value):
        pair = self.days.setdefault(self.day, {}).setdefault(key, [0, 0])
        pair[0] += value
        pair[1] += 1
        self.dirty = True

    def observe(self, now, day, v, status):
        self.day = day.isoformat()
        for key in list(self.days):
            if not 0 <= (day - date.fromisoformat(key)).days < 28:
                del self.days[key]
                self.dirty = True
        room = status.get("reference") if self.reference else v.get("tempTa")
        outdoor, hz, target = v.get("t4"), v.get("compRunFreq"), v.get("room_temp_set")
        old, self.previous = self.previous, None
        if (status.get("solar_excluded") or status.get("assessment") != "stable_conditions" or v.get("fgDefrost") is not False
                or v.get("run_mode_set") not in ("heat", "auto") or not v.get("zone1_power_state")
                or (self.contacts and status.get("window") is not False)
                or any(v.get(k) for k in ("error_code", "error_new_code", "zone2_power_state",
                                          "eco_on_state", "holiday_on_state"))
                or None in (room, outdoor, hz, target) or not 5 <= room <= 40
                or not -40 <= outdoor <= 40 or (hz > 0 and not status.get("comparable"))):
            self.anchor = self.start = self.stop = None
            return
        on = hz > 0
        meters = (v.get("SysHeatElecConsum"), v.get("SysHeatCapacity"))
        self.previous = (now, room, on, target, self.day, meters, outdoor)
        if not old or not 0 < now - old[0] <= self.max_gap or old[3] != target:
            self.anchor = self.start = self.stop = None
            return
        if self.day == old[4] and all(a is not None and b is not None and 0 <= a <= b
                                      for a, b in zip(old[5], meters)):
            dt = (now - old[0]) / 3600
            mean_out = (outdoor + old[6]) / 2
            row = self.days.setdefault(self.day, {}).setdefault("energy", [0]*5 + [old[1], room])
            for i, inc in enumerate((dt, dt * max(0, (room + old[1])/2 - mean_out),
                                     dt * max(0, 18 - mean_out), meters[0] - old[5][0],
                                     meters[1] - old[5][1])):
                row[i] += inc
            row[6] = room
            self.dirty = True

        if on != old[2]:
            self.anchor = None
            if on:
                self.start, self.delay, self.stop = (now, room), None, None
            elif self.start:
                self._add("cycle_min", (now - self.start[0])/60)
                if self.delay is not None:
                    self._add("response_min", self.delay)
                self.stop, self.start = [now, room, room], None
        if on and self.start and self.delay is None and room >= self.start[1] + 0.2 - 1e-8:
            self.delay = (now - self.start[0]) / 60
        if self.stop:
            self.stop[2] = max(room, self.stop[2])
            if now - self.stop[0] < 7200:
                return
            self._add("overshoot_c", self.stop[2] - self.stop[1])
            self.stop = None
        if not self.anchor:
            self.anchor = (now, room, outdoor)
        elif now - self.anchor[0] >= 3600:
            when, initial, outside = self.anchor
            if abs(outdoor - outside) <= 2 and (on or room - outdoor >= 3):
                rate = (room - initial) * 3600 / (now - when)
                self._add("warming_c_h" if on else "cooling_c_h", rate)
            self.anchor = (now, room, outdoor)

    def report(self):
        values = {k: [] for k in METRICS}
        for day, record in self.days.items():
            if day >= self.day:
                continue
            for key, row in record.items():
                if key != "energy":
                    values[key].append(row[0]/row[1])
                    continue
                hours, degree_hours, hdd_hours, electricity, heat, first, last = row
                if hours >= 22 and abs(first-last) <= 0.5 and electricity > 0 and heat > 0:
                    if degree_hours >= 120:
                        values["apparent_w_k"].append(1000 * heat / degree_hours)
                    if hdd_hours >= 24:
                        values["electric_kwh_hdd"].append(electricity * 24 / hdd_hours)
        return {"days_used": {k: len(v) for k, v in values.items()},
                **{k: round(median(v), 2) for k, v in values.items() if len(v) >= 3}}
