"""Read-only, time-weighted comparison of steady heating in three weather bands."""
from datetime import date
from statistics import median

BANDS = ("curve_cold", "curve_middle", "curve_mild")
RESULTS = ("check_inputs", "collecting", "mixed", "keep", "compare_ends",
           "review_lower", "review_higher", "check_rooms", "check_water", "settling", "check_zones")


class CurveHistory:
    """Bounded daily summaries. No raw samples, identifiers or commands."""

    def __init__(self, minutes, reference=False, contacts=False, settling=60, tolerance=0.5,
                 emitter="unknown", area=0):
        self.minutes = minutes
        self.emitter = emitter
        self.area = area
        self.settle_seconds = settling * 60
        self.tolerance = round(tolerance, 1)
        self.reference = reference
        self.contacts = contacts
        self.profile = None
        self.days = {}
        self.previous = None
        self.since = None
        self.intervals = {}
        self.last_poll = None
        self.attributes = {}
        self.dirty = False

    def export(self):
        return {"profile": self.profile, "days": self.days, "intervals": self.intervals}

    def restore(self, record):
        if not record:
            return
        profile, days = record["profile"], record["days"]
        if not isinstance(days, dict) or len(days) > 28:
            raise ValueError("Invalid history")
        for day, groups in days.items():
            date.fromisoformat(day)
            if not isinstance(groups, dict) or len(groups) > 96:
                raise ValueError("Invalid groups")
            for row in groups.values():
                if len(row) not in (5, 10) or not all(type(v) in (float, int) and abs(v) < 1e8 for v in row):
                    raise ValueError("Invalid summary")
        intervals = record.get("intervals", {})
        if not isinstance(intervals, dict) or len(intervals) > 28:
            raise ValueError("Invalid coverage")
        for day, totals in intervals.items():
            date.fromisoformat(day)
            if not isinstance(totals, dict) or not all(
                type(v) in (float, int) and 0 <= v <= 90000 for v in totals.values()
            ):
                raise ValueError("Invalid interval duration")
        self.intervals = intervals
        self.profile, self.days = profile, days

    def coverage(self):
        totals = {}
        for row in self.intervals.values():
            for reason, seconds in row.items():
                totals[reason] = totals.get(reason, 0) + seconds
        used = totals.pop("used", 0)
        return {"used_h": round(used / 3600, 2),
                "excluded_h": round(sum(totals.values()) / 3600, 2),
                "reasons_h": {k: round(v / 3600, 2) for k, v in totals.items()}}

    def _account(self, day, reason, used=0):
        if not self.elapsed:
            return
        row = self.intervals.setdefault(day.isoformat(), {})
        if used > 0:
            row["used"] = row.get("used", 0) + used
        if self.elapsed > used:
            row[reason] = row.get(reason, 0) + self.elapsed - used
        self.dirty = True

    def _reason(self, v, status):
        if status.get("prolonged_open"):
            return "long_open"
        if status.get("window") or (self.contacts and status.get("window") is None):
            return "contacts"
        if status.get("solar_excluded"):
            return "solar"
        if self.reference and status.get("reference") is None:
            return "reference"
        if status.get("assessment") in ("possible_ventilation", "possible_draft", "window_open",
                                        "defrost", "target_changed"):
            return status["assessment"]
        if any(v.get(k) for k in ("error_code", "error_new_code", "eco_on_state",
                                  "holiday_on_state", "zone2_power_state")):
            return "operating"
        return "inputs"

    def observe(self, now, day, v, status):
        """Use only the elapsed time between adjacent eligible readings."""
        for key in list(self.days):
            if not 0 <= (day - date.fromisoformat(key)).days < 28:
                del self.days[key]
                self.dirty = True
        old, self.previous = self.previous, None
        for key in list(self.intervals):
            if not 0 <= (day - date.fromisoformat(key)).days < 28:
                del self.intervals[key]
                self.dirty = True
        # Same end-sample convention as the replay. Never fill gaps.
        delta = now - self.last_poll if self.last_poll is not None else 0
        self.last_poll = now
        self.elapsed = (delta if 0 < delta <= min(660, self.minutes * 90 + 30)
                        and (v.get("compRunFreq") or 0) > 0 else 0)
        used = 0

        keys = ("t4H1", "t1SetH1", "t4H2", "t1SetH2", "zone1_curve_type")
        profile = [v.get(key) for key in keys]
        x1, y1, x2, y2, number = profile
        target = v.get("room_temp_set")
        if (None in profile or not -40 <= x1 < x2 <= 40 or not 5 <= y2 < y1 <= 80
                or number not in range(1, 10) or not v.get("zone1_heat_curve_state")
                or target is None or not 5 <= target <= 35 or self.minutes > 10):
            self._account(day, "inputs")
            self.attributes = {}
            return dict.fromkeys(BANDS, "check_inputs")
        if profile != self.profile:
            self.profile, self.days, old = profile, {}, None
            self.intervals = {}
            self.dirty = True

        outdoor, water, supply = (v.get(k) for k in ("t4", "iduT1s1", "tempTwout"))
        room, ref = v.get("tempTa"), status.get("reference")
        valid = (
            status.get("comparable") and (v.get("compRunFreq") or 0) > 0
            and not any(v.get(k) for k in ("error_code", "error_new_code", "eco_on_state",
                                           "holiday_on_state", "zone2_power_state"))
            and v.get("run_mode_set") in ("heat", "auto") and v.get("zone1_power_state")
            and (not self.contacts or status.get("window") is False)
            and (not self.reference or ref is not None)
            and room is not None and 5 <= room <= 40
            and outdoor is not None and x1 <= outdoor <= x2
            and water is not None and 5 <= water <= 80
            and supply is not None and 5 <= supply <= 85
        )
        if valid:
            fraction = (outdoor - x1) / (x2 - x1)
            band = BANDS[min(2, int(3 * fraction))]
            group = f"{band}/{target:.2f}"
            error = room - target
            meters = (v.get("SysHeatElecConsum"), v.get("SysHeatCapacity"))
            # The live water target can differ from the interpolated line.
            deviation = max(abs(supply - water), abs(water - (y1 + fraction * (y2 - y1))))
            if old and old[1] == target and 0 < now - old[0] <= min(660, self.minutes * 90 + 30):
                if now - self.since > self.settle_seconds and old[2] == group and old[3] == day:
                    seconds = min(now - old[0], now - self.since - self.settle_seconds)
                    today = self.days.setdefault(day.isoformat(), {})
                    if seconds > 0 and (group in today or len(today) < 96):
                        used = seconds
                        row = today.setdefault(group, [0.0] * 10)
                        if len(row) == 5:  # Existing comfort summaries remain valid.
                            row.extend([0.0] * 5)
                        # Never bridge a gap, reset, midnight, band or warm-up boundary.
                        if old[0] - self.since >= self.settle_seconds:
                            row[5] += seconds
                            row[6] += room - old[4]
                            if all(a is not None and b is not None and 0 <= a <= b
                                   for a, b in zip(old[5], meters)):
                                row[7] += seconds
                                row[8] += meters[0] - old[5][0]
                                row[9] += meters[1] - old[5][1]
                        for i, val in enumerate((1, error, (ref - target) if self.reference else error,
                                                 deviation, outdoor)):
                            row[i] += val * seconds
                        self.dirty = True
            else:
                self.since = now
            self.previous = (now, target, group, day, room, meters)

        # Invalid samples clear previous. The next valid run must settle from scratch.
        reason = "settling" if valid else self._reason(v, status)
        if valid and old and (old[2] != group or old[3] != day):
            reason = "boundary"
        self._account(day, reason, used)
        result = {}
        for band in BANDS:
            state, attrs = self._evaluate(day, band, target)
            if (v.get("error_code") or v.get("error_new_code")
                    or None in (outdoor, water, supply, room, v.get("compRunFreq"))
                    or (self.reference and ref is None)
                    or (self.contacts and status.get("window") is None)):
                state = "check_inputs"
            if state in ("review_lower", "review_higher"):
                attrs["review_point"] = 1 if band == BANDS[0] else 2
            result[band] = state
            self.attributes[band] = attrs
        return result

    def _evaluate(self, day, band, target):
        group = f"{band}/{target:.2f}"
        rows = [(d, groups[group]) for d, groups in self.days.items()
                if group in groups and d < day.isoformat() and groups[group][0] >= 3600]
        hours = sum(row[0] for _, row in rows) / 3600
        x1, y1, x2, y2, number = self.profile
        attrs = {"curve": number, "room_target_c": target, "days": len(rows),
                 "hours": round(hours, 1), "last_day": max((d for d, _ in rows), default=None)}
        if band != BANDS[1]:
            attrs.update(outdoor_point_c=x1 if band == BANDS[0] else x2,
                         water_point_c=y1 if band == BANDS[0] else y2)
        if not rows:
            return "collecting", attrs
        errors, refs, deviations, weather = [
            [round(row[i] / row[0], 3) for _, row in rows] for i in range(1, 5)
        ]
        attrs.update(median_room_error_c=round(median(errors), 2),
                     median_outdoor_c=round(median(weather), 1),
                     median_water_deviation_c=round(median(deviations), 2))
        # Use the same accepted time intervals for both heating counters.
        measured = [r for _, r in rows if len(r) == 10]
        meter_hours = sum(r[7] for r in measured) / 3600
        electric = sum(r[8] for r in measured)
        thermal = sum(r[9] for r in measured)
        if self.area > 0:
            attrs["meter_hours"] = round(meter_hours, 1)
            if meter_hours >= max(10, hours * 0.8) and electric > 0 and thermal > 0:
                attrs.update(electric_kwh_per_m2=round(electric / self.area, 4),
                             heat_kwh_per_m2=round(thermal / self.area, 4),
                             mean_heat_w_per_m2=round(1000 * thermal / meter_hours / self.area, 1))
        slopes = [r[6] * 3600 / r[5] for r in measured if r[5] >= 0.8 * r[0]]
        if slopes:
            attrs["room_trend_c_per_h"] = round(median(slopes), 2)
        if self.reference:
            attrs["median_reference_error_c"] = round(median(refs), 2)
        if (len(rows) < 5 or hours < 10
                or (day - date.fromisoformat(attrs["last_day"])).days > 7):
            return "collecting", attrs
        if median(deviations) > 2:
            return "check_water", attrs
        if self.reference and median(abs(a-b) for a, b in zip(errors, refs)) > 0.5:
            return "check_rooms", attrs
        if sum(abs(e) < self.tolerance for e in errors) >= 0.8 * len(rows):
            return "keep", attrs
        for direction, action in ((1, "review_lower"), (-1, "review_higher")):
            votes = sum(direction * e >= self.tolerance and direction * r >= self.tolerance
                        for e, r in zip(errors, refs))
            if votes >= 0.8 * len(rows):
                attrs["agreeing_days"] = votes
                if self.emitter == "mixed":
                    return "check_zones", attrs
                if self.emitter == "underfloor":
                    if len(slopes) < max(5, 0.8 * len(rows)):
                        return "collecting", attrs
                    # A moving room may reach comfort without a new water target.
                    if direction * median(slopes) <= -0.1 + 1e-9:
                        return "settling", attrs
                if band == BANDS[1] or number != 9 or y1 - y2 <= 1:
                    return "compare_ends", attrs
                return action, attrs
        return "mixed", attrs
