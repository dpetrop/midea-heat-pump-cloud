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
            self.assertEqual(len(IDS), 68)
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

    def test_readme_version_matches_manifest(self):
        manifest = json.loads((COMP / "manifest.json").read_bytes())
        heading = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(heading, f"# {manifest['name']} · {manifest['version']}")

    def test_translations(self):
        def keys(obj, path=()):
            if isinstance(obj, dict):
                for key, child in obj.items():
                    yield from keys(child, (*path, key))
            else:
                self.assertTrue(isinstance(obj, str) and obj.strip())
                yield path

        source = json.loads((COMP / "strings.json").read_bytes())
        for language in ("en", "el"):
            translated = json.loads((COMP / "translations" / f"{language}.json").read_bytes())
            self.assertEqual(set(keys(source)), set(keys(translated)))

    def test_polling_advice_on_both_forms(self):
        for path in ("strings.json", "translations/en.json", "translations/el.json"):
            catalog = json.loads((COMP / path).read_bytes())
            for section, step in (("config", "pump"), ("options", "init")):
                hint = catalog[section]["step"][step]["data_description"]["minutes"]
                self.assertIn("SmartHome", hint)
                self.assertIn("5", hint)

    def test_document_links(self):
        for doc in [ROOT / "README.md", ROOT / "MARKETPLACE.md", *(ROOT / "docs").glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith(("#", "https://")):
                    continue
                target = (doc.parent / link.split("#")[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)
