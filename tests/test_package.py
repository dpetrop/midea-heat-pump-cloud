"""Offline packaging and reference checks."""
import json
from pathlib import Path
import re
import runpy
import struct
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
COMP = ROOT / "custom_components/midea_heat_pump_cloud"
FIELDS = runpy.run_path(str(COMP / "fields.py"))["FIELDS"]
IDS = {("binary_sensor" if unit == "binary" else "sensor") +
       ".midea_heat_pump_" + name.lower().replace(" ", "_")
       for _, name, unit in FIELDS.values()}


class Package(unittest.TestCase):
    def test_reference(self):
        for file in ("entities.md", "entities.el.md"):
            doc = (ROOT / "docs" / file).read_text(encoding="utf-8")
            self.assertEqual(len(IDS), 48)
            for entity in IDS:
                self.assertEqual(doc.count(f"`{entity}`"), 1, entity)

    def test_examples(self):
        native = (ROOT / "examples/overview.yaml").read_text(encoding="utf-8")
        self.assertNotIn("custom:", native)
        self.assertEqual(yaml.safe_load(native)["type"], "vertical-stack")
        names = re.findall(r"entity: (\S+)", native)
        self.assertTrue(names)
        self.assertLessEqual(set(names), IDS)
        cards = yaml.safe_load((ROOT / "examples/panels.yaml").read_bytes())["cards"]
        self.assertEqual({c["panel"] for c in cards}, {"plant", "water", "energy", "modes", "curve"})

    def test_brand(self):
        for filename, size in [("icon.png", 256), ("icon@2x.png", 512)]:
            data = (COMP / "brand" / filename).read_bytes()
            self.assertEqual(struct.unpack(">II", data[16:24]), (size, size))
            pos = 8
            while pos < len(data):
                self.assertNotIn(data[pos+4:pos+8], (b"tEXt", b"eXIf", b"iTXt", b"zTXt"))
                pos += 12 + int.from_bytes(data[pos:pos+4], "big")
            self.assertEqual(pos, len(data))

    def test_manifest(self):
        manifest = json.loads((COMP / "manifest.json").read_bytes())
        self.assertEqual(manifest["domain"], COMP.name)
        for key in ("version", "name", "codeowners", "documentation", "issue_tracker"):
            self.assertTrue(manifest[key])
        self.assertEqual(json.loads((ROOT / "hacs.json").read_bytes())["name"], manifest["name"])
        self.assertEqual(set(yaml.safe_load((ROOT / ".github/workflows/validate.yml").read_bytes())["jobs"]),
                         {"tests", "hassfest", "marketplace"})
