import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
m = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                        "custom_components/midea_heat_pump_cloud/evidence.py"))


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.learn = SimpleNamespace(days={}, day="2026-12-30")
        self.attr = {"curve_mild":{"hours":22, "days":10, "median_room_error_c":1}}
        self.state = {"curve_mild":"review_lower"}

    def test_partial(self):
        self.assertEqual(m["compare"]({"facade":"yes"}, {}, self.learn),{})
        info=m["compare"]({"wall_area":80,"wall_u":0.5}, {}, self.learn)
        self.assertEqual(info["transmission_w_k"],40)
        self.assertNotIn("model_w_k",info)

    def test_model(self):
        opts=dict(design_delta=20,loss=4,height=3,area=100,ach=0.5)
        for k in ("wall","roof","floor","window"):
            opts[k+"_area"]=50
            opts[k+"_u"]=0.5
        info=m["compare"](opts,{"apparent_w_k":160},self.learn)
        self.assertEqual(info["model_w_k"],149.5)
        self.assertEqual(info["design_w_k"],200)
        self.assertEqual(info["difference_pct"],-20)

    def test_modulation(self):
        for d in range(3):
            self.learn.days[str(d)]={"energy":[23,200,120,10,40,22,22],"cycle_min":[60,4]}
        self.assertTrue(m["compare"]({"minimum":2},{},self.learn)["check_modulation"])
        self.assertFalse(m["compare"]({"minimum":1},{},self.learn)["check_modulation"])

    def test_draft_guard(self):
        m["qualify"]({"drafts":"yes"},self.state,self.attr,{})
        self.assertEqual(self.state["curve_mild"],"check_rooms")
        self.assertEqual(self.attr["curve_mild"]["recommendation_confidence"],"pending")

    def test_reference(self):
        self.attr["curve_mild"]["median_reference_error_c"]=0.9
        m["qualify"]({"drafts":"yes"},self.state,self.attr,{})
        self.assertEqual(self.attr["curve_mild"]["recommendation_confidence"],"strong")

    def test_underfloor(self):
        self.state["curve_mild"]="review_higher"
        m["qualify"]({"emitter":"underfloor"},self.state,self.attr,{"overshoot_c":0.7})
        self.assertEqual(self.state["curve_mild"],"settling")
