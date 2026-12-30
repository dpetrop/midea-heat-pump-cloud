"""Synthetic local thermal histories with a known response and energy balance."""
from datetime import date, timedelta
from pathlib import Path
import runpy
import unittest

Learning = runpy.run_path(str(Path(__file__).resolve().parents[1] /
    "custom_components/midea_heat_pump_cloud/learning.py"))["ThermalLearning"]


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.engine = Learning(5)
        self.start = date(2026, 1, 1)

    def poll(self, minute, active=False, room=21, stable=True, reset=False):
        data = dict(tempTa=room, t4=8, compRunFreq=30 if active else 0, room_temp_set=22,
                    fgDefrost=False, run_mode_set="heat", zone1_power_state=True,
                    SysHeatElecConsum=minute/60 if not reset else 0,
                    SysHeatCapacity=minute/15 if not reset else 0)
        self.engine.observe(minute*60, self.start+timedelta(days=minute//1440), data,
                            dict(assessment="stable_conditions" if stable else "window_open",
                                 comparable=active))

    def test_known_response(self):
        for day in range(3):
            for m in range(0, 420, 5):
                room = 21 + min(120,max(0,m-30))/150
                if m >= 150:
                    room = 21.8 + min(0.3,(m-150)/100) - max(0,m-270)/300
                self.poll(day*1440+m,30<=m<150,room)
        self.assertNotIn("cycle_min", self.engine.report())
        self.poll(4320)
        result = self.engine.report()
        for key, expected in dict(warming_c_h=0.4,cooling_c_h=-0.2,response_min=30,
                                  cycle_min=120,overshoot_c=0.3).items():
            self.assertAlmostEqual(result[key],expected)
        self.assertNotIn("apparent_w_k",result)

    def test_energy_and_retention(self):
        for m in range(0,4321,5):
            self.poll(m,True)
        result = self.engine.report()
        self.assertEqual(result["electric_kwh_hdd"],2.4)
        self.assertAlmostEqual(result["apparent_w_k"],307.69)
        restored=Learning(5)
        restored.restore(self.engine.days)
        self.engine=restored
        self.poll(4500)
        self.assertEqual(self.engine.report(), result)
        self.poll(35*1440)
        self.assertNotIn("apparent_w_k",self.engine.report())

    def test_incomplete_cycles(self):
        for m in range(0,240,5):
            self.poll(m,10<=m<120,stable=m!=70)
        self.poll(1440)
        self.assertEqual(self.engine.report()["days_used"]["cycle_min"],0)
        self.assertEqual(self.engine.report()["days_used"]["overshoot_c"],0)

    def test_missing_reference_or_contacts(self):
        self.engine=Learning(5,True,True)
        for m in range(0,240,5):
            self.poll(m,True)
        self.assertFalse(self.engine.days)

    def test_no_interpolation(self):
        for m in range(0,4321,30):
            self.poll(m,True)
        self.assertFalse(self.engine.days)
        with self.assertRaises(ValueError):
            self.engine.restore({"2026-01-01":{"bad":[1,1]}})
