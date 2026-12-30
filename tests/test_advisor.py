"""Synthetic, offline Advisor regressions. No HA or private history required."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/midea_heat_pump_cloud"))
from advisor import Advisor, Sample, temperature


class AdvisorTests(unittest.TestCase):
    def setUp(self):
        self.engine = Advisor(5)

    def poll(self, minute, room=22, target=22, hz=0, heat=True, frost=False, ref=None, window=None):
        return self.engine.observe(Sample(minute * 60, room, target, hz, heat, frost, ref, window))

    def test_partial_recovery_at_start(self):
        self.poll(0)
        self.poll(5, 20.7)
        s = self.poll(10, 21.7, hz=20)
        self.assertEqual(s["last_start"], "possible_ventilation")
        self.assertFalse(s["comparable"])
        self.assertTrue(s["ventilation"])
        s = self.poll(15, hz=25)
        self.poll(20, hz=25)
        s = self.poll(25, hz=25)
        self.assertFalse(s["ventilation"])
        self.assertTrue(s["comparable"])
        self.assertEqual(s["last_start"], "possible_ventilation")

    def test_local_drop_needs_reference(self):
        self.poll(0, ref=23)
        self.assertTrue(self.poll(5, 21.2, ref=23.1)["draft"])
        self.assertFalse(self.poll(10, window=True)["draft"])
        self.assertEqual(self.poll(15, hz=30)["last_start"], "window_open")

    def test_same_drop_in_both_rooms(self):
        self.poll(0, ref=23)
        self.poll(5, ref=23)
        s = self.poll(10, 20.8, ref=21.8)
        self.assertFalse(s["draft"])
        self.assertTrue(s["ventilation"])

    def test_setpoint_and_defrost(self):
        self.poll(0)
        self.poll(5, target=24)
        self.assertEqual(self.poll(10, hz=30)["last_start"], "target_changed")
        self.poll(15)
        s = self.poll(20, hz=25, frost=True)
        self.assertEqual(s["last_start"], "defrost")
        self.assertFalse(s["comparable"])

    def test_gaps_and_unknowns(self):
        self.poll(0, window=True)
        s = self.poll(25, 20, hz=25)
        self.assertIsNone(s["last_start"])
        self.assertIsNone(s["ventilation"])
        self.assertEqual(s["confidence"], 0)
        self.poll(30, hz=None)
        self.assertIsNone(self.poll(35, hz=20)["last_start"])
        self.assertFalse(self.poll(40, room=None)["comparable"])
        self.assertFalse(self.poll(45, target=None)["comparable"])
        for x in ("unknown", float("nan"), 255, None):
            self.assertIsNone(temperature(x))

    def test_confidence_and_non_heating(self):
        self.poll(0)
        self.poll(5)
        basic = self.poll(10)
        enriched = self.poll(15, window=False, ref=22)
        self.assertGreater(enriched["confidence"], basic["confidence"])
        self.assertFalse(enriched["comparable"])
        s = self.poll(20, hz=22, heat=False)
        self.assertEqual(s["last_start"], "unclassified_run")
        self.assertFalse(s["comparable"])

    def test_slow_poll_and_multiple_entries(self):
        self.engine = Advisor(15)
        self.poll(0)
        self.assertIsNone(self.poll(15, hz=25)["last_start"])
        self.assertEqual(self.poll(30, window=True)["assessment"], "window_open")
        self.assertIsNone(Advisor(5).event)

    def test_repeated_reference_is_not_a_second_measurement(self):
        for minute, room in [(0, 22), (5, 22), (10, 21.3)]:
            s = self.engine.observe(Sample(minute * 60, room, 22, 0, False, False, 23, False, 0))
        self.assertIsNone(s["draft"])
        self.assertFalse(s["ventilation"])

    def test_strong_fall_is_not_just_a_draft(self):
        self.poll(0, ref=22)
        self.assertTrue(self.poll(5, 21.3, ref=22)["draft"])
        s = self.poll(10, 20.8, ref=22)
        self.assertEqual(s["evidence"], "ambiguous")
        self.assertTrue(s["ventilation"])
        self.assertFalse(s["draft"])
        self.assertEqual(self.poll(15, window=True)["evidence"], "contact")

    def test_delayed_second_room(self):
        self.poll(0, ref=22)
        self.poll(5, 21.3, ref=22)
        s = self.poll(10, 21.3, ref=21.3)
        self.assertEqual(s["evidence"], "both_rooms")
        self.assertTrue(s["ventilation"])

    def test_shared_moderate_fall(self):
        self.poll(0, ref=22)
        s = self.poll(5, 21.3, ref=21.4)
        self.assertEqual(s["evidence"], "both_rooms")
        self.assertEqual(s["assessment"], "possible_ventilation")
