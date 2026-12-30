"""Synthetic weather and comfort scenarios. Never contact HA or a pump."""
from datetime import date, timedelta
import json
from pathlib import Path
import runpy
import unittest

CurveHistory = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                                  "custom_components/midea_heat_pump_cloud/curve_history.py"))["CurveHistory"]


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.h = CurveHistory(5)
        self.v = dict(t4H1=0, t1SetH1=33, t4H2=18, t1SetH2=25, zone1_curve_type=9,
                      zone1_heat_curve_state=True, room_temp_set=22, compRunFreq=30,
                      t4=15, tempTa=23, tempTwout=26, iduT1s1=26,
                      zone1_power_state=True, run_mode_set="heat")
        self.s = dict(comparable=True, assessment="stable_conditions")

    def read(self, day, minute=0):
        return self.h.observe(day * 86400 + minute * 60, date(2026, 1, 1) + timedelta(days=day),
                              self.v, self.s)

    def simulate(self, days=5, length=180):
        for day in range(days):
            for minute in range(0, length+1, 5):
                self.read(day, minute)
        return self.read(days)

    def test_hot_mild_no_extrapolation(self):
        result = self.simulate()
        self.assertEqual(result["curve_mild"], "review_lower")
        self.assertEqual(result["curve_cold"], "collecting")
        a = self.h.attributes["curve_mild"]
        self.assertEqual((a["days"], a["hours"], a["median_room_error_c"]), (5, 10, 1))

    def test_cold_deficit(self):
        self.v.update(t4=2, tempTa=21, tempTwout=32, iduT1s1=32)
        self.assertEqual(self.simulate()["curve_cold"], "review_higher")

    def test_middle_and_preset(self):
        self.v.update(t4=9, tempTwout=29, iduT1s1=29)
        self.assertEqual(self.simulate()["curve_middle"], "compare_ends")
        self.v.update(t4=15, zone1_curve_type=3, tempTwout=26, iduT1s1=26)
        self.assertEqual(self.simulate()["curve_mild"], "compare_ends")

    def test_water_and_reference_disagreement(self):
        self.h = CurveHistory(5, True)
        self.s["reference"] = 21.8
        self.assertEqual(self.simulate()["curve_mild"], "check_rooms")
        self.s["reference"] = None
        self.assertEqual(self.read(6)["curve_mild"], "check_inputs")
        self.h = CurveHistory(5)
        self.v["tempTwout"] = 30
        self.assertEqual(self.simulate()["curve_mild"], "check_water")

    def test_insufficient_hours_and_days(self):
        self.assertEqual(self.simulate(4, 300)["curve_mild"], "collecting")
        self.h = CurveHistory(5)
        self.assertEqual(self.simulate(6, 120)["curve_mild"], "collecting")

    def test_comfort_stale_retention_and_reload(self):
        self.v["tempTa"] = 22.2
        self.assertEqual(self.simulate()["curve_mild"], "keep")
        restored = CurveHistory(5)
        restored.restore(json.loads(json.dumps(self.h.export())))
        self.h = restored
        self.assertEqual(self.read(6)["curve_mild"], "keep")
        self.assertEqual(self.read(15)["curve_mild"], "collecting")
        self.read(35)
        self.assertFalse(self.h.days)

    def test_profile_and_target_isolation(self):
        self.simulate()
        self.v["room_temp_set"] = 23
        self.assertEqual(self.read(6)["curve_mild"], "collecting")
        self.v.update(room_temp_set=22, t1SetH2=24)
        self.assertEqual(self.read(7)["curve_mild"], "collecting")
        self.assertFalse(self.h.days)
        self.v["t4H2"] = None
        self.assertEqual(self.read(8)["curve_mild"], "check_inputs")

    def test_disturbed_start_and_long_gap(self):
        self.s.update(started=True, assessment="window_open", comparable=False)
        self.read(0)
        self.s.update(started=False, assessment="stable_conditions", comparable=True)
        for minute in range(5, 66, 5):
            self.read(0, minute)
        self.assertFalse(self.h.days)
        self.read(0, 70)
        self.assertEqual(self.h.coverage()["used_h"], 0.08)
        self.assertEqual(self.h.coverage()["excluded_h"], 1.08)
        restored = CurveHistory(5)
        restored.restore(json.loads(json.dumps(self.h.export())))
        self.assertEqual(restored.coverage(), self.h.coverage())
        self.h = CurveHistory(5)
        self.v["compRunFreq"] = 0
        self.s["comparable"] = False
        self.read(6)
        self.v["compRunFreq"] = 20
        self.s["comparable"] = True
        for minute in range(5, 185, 15):
            self.read(6, minute)
        self.assertFalse(self.h.days)

    def test_conflicting_days(self):
        for d in range(6):
            self.v["tempTa"] = 23 if d % 2 else 21
            for m in range(0, 181, 5):
                self.read(d, m)
        self.assertEqual(self.read(6)["curve_mild"], "mixed")

    def test_missing_contact_and_invalid_storage(self):
        self.h = CurveHistory(5, contacts=True)
        self.assertEqual(self.simulate()["curve_mild"], "check_inputs")
        self.assertFalse(self.h.days)
        with self.assertRaises(ValueError):
            self.h.restore({"profile": [], "days": {"bad": {}}})

    def test_exact_agreement_threshold_and_point(self):
        for d in range(5):
            self.v["tempTa"] = 22.5 if d < 4 else 22
            for m in range(0, 181, 5):
                self.read(d, m)
        self.assertEqual(self.read(5)["curve_mild"], "review_lower")
        self.assertEqual(self.h.attributes["curve_mild"]["review_point"], 2)
        self.assertEqual(self.h.attributes["curve_mild"]["agreeing_days"], 4)
        self.v["error_code"] = 1
        self.assertEqual(self.read(5, 5)["curve_mild"], "check_inputs")
        self.assertNotIn("review_point", self.h.attributes["curve_mild"])

    def test_operating_exclusions(self):
        for key in ("eco_on_state", "holiday_on_state", "zone2_power_state", "error_new_code"):
            self.v[key] = True
            self.simulate()
            self.assertFalse(self.h.days, key)
            self.v[key] = False
        self.v["run_mode_set"] = "cool"
        self.simulate()
        self.assertFalse(self.h.days)

    def test_disturbance_breaks_continuity(self):
        for m in range(0, 200, 5):
            self.s["comparable"] = m % 50 != 0
            self.read(0, m)
        self.assertFalse(self.h.days)

    def test_never_extrapolate_or_use_partial_day(self):
        self.v.update(t4=20)
        self.simulate()
        self.assertFalse(self.h.days)
        self.v.update(t4=15)
        for m in range(0, 181, 5):
            self.read(7, m)
        self.assertEqual(self.h.attributes["curve_mild"]["days"], 0)
        self.read(8)
        self.assertEqual(self.h.attributes["curve_mild"]["days"], 1)

    def test_profile_changes_comfort_and_stabilization(self):
        self.h = CurveHistory(5, tolerance=0.9, settling=90)
        self.v["tempTa"] = 22.7
        self.assertEqual(self.simulate(5, 210)["curve_mild"], "keep")
        self.assertEqual(self.h.attributes["curve_mild"]["hours"], 10)
        self.h.tolerance = 0.5
        self.assertEqual(self.read(6)["curve_mild"], "review_lower")

    def test_same_energy_scales_with_heated_area(self):
        for area in (100, 200, 0):
            self.h = CurveHistory(5, area=area)
            for d in range(5):
                for m in range(0, 181, 5):
                    self.v.update(SysHeatElecConsum=d*5+m/60, SysHeatCapacity=d*20+m/15)
                    self.read(d,m)
            self.assertEqual(self.read(5)["curve_mild"], "review_lower")
            info = self.h.attributes["curve_mild"]
            if area:
                self.assertEqual(info["electric_kwh_per_m2"], 10/area)
                self.assertEqual(info["heat_kwh_per_m2"], 40/area)
                self.assertEqual(info["mean_heat_w_per_m2"], 4000/area)
            else:
                self.assertNotIn("mean_heat_w_per_m2",info)

    def test_partial_or_reset_counters(self):
        self.h = CurveHistory(5, area=100)
        for d in range(5):
            for m in range(0,181,5):
                self.v.update(SysHeatElecConsum=180-m, SysHeatCapacity=m)
                self.read(d,m)
        self.read(5)
        self.assertNotIn("heat_kwh_per_m2",self.h.attributes["curve_mild"])

    def test_inertia_and_mixed_circuits(self):
        for emitter, decision in (("underfloor","settling"),("mixed","check_zones"),
                                  ("radiators","review_higher"),("fan_coils","review_higher")):
            self.h = CurveHistory(5, emitter=emitter)
            for d in range(5):
                for m in range(0,181,5):
                    self.v.update(tempTa=20.5+m/300)
                    self.read(d,m)
            self.assertEqual(self.read(5)["curve_mild"],decision)
            self.assertEqual(self.h.attributes["curve_mild"]["room_trend_c_per_h"],0.2)

    def test_previous_history_is_not_used_for_missing_energy(self):
        self.h = CurveHistory(5, emitter="underfloor", area=100)
        self.simulate()
        for groups in self.h.days.values():
            for row in groups.values():
                del row[5:]
        self.assertEqual(self.read(6)["curve_mild"],"collecting")
        self.assertNotIn("mean_heat_w_per_m2",self.h.attributes["curve_mild"])

    def test_coverage_exclusions_and_gaps(self):
        self.read(0)
        self.s.update(comparable=False, prolonged_open=True, window=True)
        self.read(0, 5)
        self.read(0, 35)
        self.assertEqual(self.h.coverage()["reasons_h"], {"long_open": 0.08})
        self.read(28)
        self.assertEqual(self.h.coverage()["excluded_h"], 0)

    def test_legacy_record_without_coverage(self):
        self.simulate()
        record = self.h.export()
        record.pop("intervals")
        old = CurveHistory(5)
        old.restore(record)
        self.assertEqual(old.coverage()["used_h"], 0)
        self.assertEqual(old.days, self.h.days)
