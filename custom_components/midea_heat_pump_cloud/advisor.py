"""Local observations only. Thresholds are heuristics, never control limits."""
from collections import deque
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Sample:
    time: float  # UTC seconds
    room: float | None
    target: float | None
    hz: float | None
    heating: bool | None
    defrost: bool | None
    reference: float | None = None
    window: bool | None = None  # open now or since the previous poll
    reference_time: float | None = None


def temperature(number):
    try:
        n = float(number)
    except (ValueError, TypeError, OverflowError):
        return None
    return n if isfinite(n) and -20 <= n <= 60 else None


class Advisor:
    """One bounded history per config entry. Never infer starts across gaps."""

    def __init__(self, minutes):
        self.minutes = minutes
        self.history = deque(maxlen=32)
        self.until = 0
        self.event = None
        self.last = None
        self.evidence = None

    def observe(self, sample):
        s = sample
        prev = self.history[-1] if self.history else None
        if prev and not 0 < s.time - prev.time <= min(660, self.minutes * 90 + 30):
            self.history.clear()
            self.event = None
            prev = None
        while self.history and s.time - self.history[0].time > 1200:
            self.history.popleft()
        if s.time >= self.until:
            self.event = None

        # Compare changes over matching intervals, not absolute room offsets.
        room = temperature(s.room)
        if room is None:
            self.history.clear()
        points = [p for p in self.history if temperature(p.room) is not None]
        peak = max(points, key=lambda p: p.room, default=None)
        drop = round(peak.room - room, 2) if peak and room is not None else None
        has_pair = (peak is not None and peak.reference is not None and s.reference is not None
                    and (s.reference_time is None or (peak.reference_time is not None
                         and s.reference_time > peak.reference_time)))
        if not self.event:
            self.evidence = None
        if s.window:
            self.evidence = "contact"
            self.event = "window_open"
            self.until = s.time + 1200
        elif self.event != "window_open" and drop is not None and drop >= 0.6:
            # Only extend on a fresh fall, not on every recovery sample.
            if prev and prev.room is not None and room < prev.room:
                local = has_pair and round(abs(s.reference - peak.reference), 2) <= 0.3
                shared = has_pair and round(peak.reference - s.reference, 2) >= 0.6
                if local or shared or drop >= 1:
                    # A second room can lag behind a real air change.
                    if shared or drop >= 1:
                        self.event = "possible_ventilation"
                        self.evidence = ("ambiguous" if local else "both_rooms"
                                         if shared
                                         else "controller_only")
                    elif self.event != "possible_ventilation":
                        self.event = "possible_draft"
                        self.evidence = "local_drop"
                    self.until = s.time + 1200

        # A later independent reading may confirm a previously local fall.
        if (self.event == "possible_draft" and has_pair and drop is not None
                and drop >= 0.6 and round(peak.reference - s.reference, 2) >= 0.6):
            self.event = "possible_ventilation"
            self.evidence = "both_rooms"

        changed = s.target is not None and any(
            p.target is not None and round(abs(p.target - s.target), 2) >= 0.1
            for p in self.history
        )
        ready = bool(points and s.time - points[0].time >= 600 and room is not None)
        if s.defrost:
            reason, score = "defrost", 95
        elif self.event == "window_open":
            reason, score = self.event, 95
        elif changed:
            reason, score = "target_changed", 90
        elif self.event:
            reason, score = self.event, 65 if self.event == "possible_draft" else 45
        elif not ready or s.target is None or s.hz is None or self.minutes > 10:
            reason, score = "insufficient_data", 0
        elif s.hz > 0 and s.heating is not True:
            reason, score = "unclassified_run", 0
        else:
            reason = "stable_conditions"
            score = 50 + 15 * (s.window is False) + 15 * (s.reference is not None)
        if self.minutes > 5 or s.window is None or s.defrost is None:
            score = min(score, 70)
        if prev and prev.hz == 0 and s.hz is not None and s.hz > 0:
            self.last = (reason, score, s.time)
        self.history.append(s)
        known = ready or self.event is not None
        return {
            "assessment": reason,
            "evidence": self.evidence,
            "confidence": score,
            "reference": temperature(s.reference),
            "ventilation": self.event in ("window_open", "possible_ventilation") if known else None,
            "draft": (self.event == "possible_draft"
                      if self.event or (ready and has_pair) else None),
            "last_start": self.last[0] if self.last else None,
            "drop": max(0, drop) if drop is not None else None,
            "window": s.window,
            "comparable": reason == "stable_conditions" and s.heating is True
                          and s.hz > 0 and s.defrost is False,
        }
