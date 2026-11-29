"""Scene v2 unit, application and browser smoke checks."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude" / "skills" / "animated-svg-infographics"
sys.path.insert(0, str(SKILL / "scripts"))

from animated_svg.core.v2_scene import parse_v2, layout_v2, network_geometry, SceneV2Error
from animated_svg.adapters.v2_svg import BentoSvgRenderer, BentoHtmlRenderer
from animated_svg.application.v2_build import build_v2_bundle

SAMPLE = SKILL / "assets" / "examples" / "bento.json"


def scene():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


class Store:
    def write_bundle(self, dest, files, overwrite=False):
        dest = Path(dest)
        dest.mkdir(parents=True, exist_ok=True)
        for name, value in files.items():
            (dest / name).write_text(value, encoding="utf-8")
        return tuple(dest / name for name in sorted(files))


class BentoCoreTests(unittest.TestCase):
    def test_complete_scene_wide_compact_and_deterministic_points(self):
        parsed = parse_v2(scene())
        self.assertEqual(len(parsed.panels), 7)
        self.assertEqual(len(parsed.animations), 14)
        self.assertEqual(layout_v2(parsed).width, 1440)
        self.assertEqual(layout_v2(parsed, compact=True).width, 390)
        a, b = network_geometry(parsed.panels[0], 900, 380), network_geometry(parsed.panels[0], 900, 380)
        self.assertEqual(a, b)
        self.assertEqual(len(a[0]), 214)
        self.assertEqual(len(a[1]), 300)

    def test_reject_overlapping_panels(self):
        payload = scene()
        payload["panels"][1]["grid"]["col"] = 1
        with self.assertRaisesRegex(SceneV2Error, "overlaps"):
            parse_v2(payload)

    def test_reject_unknown_fields_and_xss_content(self):
        for bad in ("onload", "script", "foreignObject"):
            payload = scene()
            payload[bad] = "do something"
            with self.assertRaises(SceneV2Error):
                parse_v2(payload)
        payload = scene()
        payload["title"] = "\u202e" + payload["title"]
        with self.assertRaisesRegex(SceneV2Error, "invalid"):
            parse_v2(payload)
        payload = scene()
        payload["panels"][6]["data"]["items"][0] = '<script>alert("x")</script>'
        # Valid plain-text content is escaped, never executed.
        comp = layout_v2(parse_v2(payload))
        svg = BentoSvgRenderer().render(comp)
        self.assertIn("&lt;script&gt;", svg)
        self.assertNotIn("<script>", svg)

    def test_reject_effect_type_mismatch_and_out_of_bounds(self):
        payload = scene()
        payload["animations"].append({"target": "milestones", "effect": "count-up", "start": 1, "duration": 2})
        with self.assertRaisesRegex(SceneV2Error, "incompatible"):
            parse_v2(payload)
        payload = scene()
        payload["animations"][0]["duration"] = 10
        with self.assertRaises(SceneV2Error):
            parse_v2(payload)
        payload = scene()
        payload["panels"][0]["data"]["clusters"][0]["count"] = 200
        with self.assertRaises(SceneV2Error):
            parse_v2(payload)

    def test_reject_unreadable_panel_title_in_validation(self):
        payload = scene()
        payload["panels"][6]["title"] = "Unbelievablyincomprehensibletitlewithoutspaces"
        with self.assertRaises(SceneV2Error):
            parse_v2(payload)

    def test_parser_does_not_mutate_input(self):
        payload = scene()
        original = copy.deepcopy(payload)
        parse_v2(payload)
        self.assertEqual(payload, original)


class BentoAdapterTests(unittest.TestCase):
    def test_static_and_animated_svg_are_portable(self):
        comp = layout_v2(parse_v2(scene()))
        static = BentoSvgRenderer().render(comp)
        animated = BentoSvgRenderer(animated=True).render(comp)
        for source in (static, animated):
            root = ET.fromstring(source)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertNotIn("<script", source)
            self.assertNotIn("<foreignObject", source)
            self.assertNotIn('href="http', source)
            self.assertNotIn('src="http', source)
            ids = [node.get("id") for node in root.iter() if node.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(len(root.findall(".//*[@data-panel-id]")), 7)
        self.assertIn("@keyframes", animated)
        self.assertNotIn("@keyframes", static)
        self.assertGreater(animated.count("animation:"), 150)
        self.assertEqual(BentoSvgRenderer(animated=True).render(comp), animated)

    def test_html_uses_same_svg_and_shared_css_timeline(self):
        comp = layout_v2(parse_v2(scene()))
        html = BentoHtmlRenderer().render(comp)
        self.assertIn('window.infographic=Object.freeze', html)
        self.assertIn('id="bento-seek"', html)
        self.assertIn('data-asvg-v2="wide2"', html)
        self.assertIn('data-asvg-v2="compact2"', html)
        self.assertEqual(html.count("<svg "), 2)
        self.assertNotIn('<script src=', html)

    def test_v2_bundle_hashes_and_structural_status(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "bundle"
            renderers = {"static.svg": BentoSvgRenderer(), "animated.svg": BentoSvgRenderer(True),
                         "index.html": BentoHtmlRenderer()}
            output = build_v2_bundle(scene(), dest, renderers, Store())
            self.assertEqual(len(output.paths), 6)
            self.assertEqual(output.validation["browser"]["status"], "not_run")
            self.assertEqual(output.manifest["scene_version"], 2)
            self.assertEqual(output.manifest["format_version"], 1)
            for item in output.manifest["artifacts"]:
                value = (dest / item["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(value).hexdigest(), item["sha256"])
                self.assertEqual(len(value), item["bytes"])


@unittest.skipUnless(os.environ.get("ASVG_V2_BROWSER_TESTS") == "1",
                     "Opt-in Chromium real-browser inspection")
class BentoBrowserTests(unittest.TestCase):
    def test_real_chromium_wide_compact_and_timeline(self):
        from animated_svg.adapters.browser_v2 import inspect_v2
        from pathlib import Path
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            renderers = {"static.svg": BentoSvgRenderer(), "animated.svg": BentoSvgRenderer(True),
                         "index.html": BentoHtmlRenderer()}
            build_v2_bundle(scene(), base / "bundle", renderers, Store())
            report = inspect_v2(base / "bundle/index.html", base / "qa")
            self.assertEqual(report["status"], "passed", report.get("reason", report["checks"]))
            self.assertEqual(len(report["frames"]), 6)
            self.assertEqual(len({entry["sha256"] for entry in report["frames"]}), 6)


if __name__ == "__main__":
    unittest.main()
