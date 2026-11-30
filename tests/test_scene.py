"""Scene unit, application and browser smoke checks."""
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

from animated_svg.core.scene import parse_scene, layout_scene, network_geometry, SceneError
from animated_svg.adapters.svg import SvgRenderer, HtmlRenderer
from animated_svg.application.build import build_bundle

SAMPLE = ROOT / "tests" / "fixtures" / "bento.json"


def scene():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


class Store:
    def write_bundle(self, dest, files, overwrite=False):
        dest = Path(dest)
        dest.mkdir(parents=True, exist_ok=True)
        for name, value in files.items():
            (dest / name).write_bytes(value.encode("utf-8"))
        return tuple(dest / name for name in sorted(files))


class BentoCoreTests(unittest.TestCase):
    def test_complete_scene_wide_compact_and_deterministic_points(self):
        parsed = parse_scene(scene())
        self.assertEqual(len(parsed.panels), 7)
        self.assertEqual(len(parsed.animations), 14)
        self.assertEqual(layout_scene(parsed).width, 1440)
        self.assertEqual(layout_scene(parsed, compact=True).width, 390)
        a, b = network_geometry(parsed.panels[0], 900, 380), network_geometry(parsed.panels[0], 900, 380)
        self.assertEqual(a, b)
        self.assertEqual(len(a[0]), 214)
        self.assertEqual(len(a[1]), 300)

    def test_reject_overlapping_panels(self):
        payload = scene()
        payload["panels"][1]["grid"]["col"] = 1
        with self.assertRaisesRegex(SceneError, "overlaps"):
            parse_scene(payload)

    def test_reject_unknown_fields_and_xss_content(self):
        for bad in ("onload", "script", "foreignObject"):
            payload = scene()
            payload[bad] = "do something"
            with self.assertRaises(SceneError):
                parse_scene(payload)
        payload = scene()
        payload["title"] = "\u202e" + payload["title"]
        with self.assertRaisesRegex(SceneError, "invalid"):
            parse_scene(payload)
        payload = scene()
        payload["panels"][6]["data"]["items"][0] = '<script>alert("x")</script>'
        # Valid plain-text content is escaped, never executed.
        comp = layout_scene(parse_scene(payload))
        svg = SvgRenderer().render(comp)
        self.assertIn("&lt;script&gt;", svg)
        self.assertNotIn("<script>", svg)

    def test_reject_effect_type_mismatch_and_out_of_bounds(self):
        payload = scene()
        payload["animations"].append({"target": "milestones", "effect": "count-up", "start": 1, "duration": 2})
        with self.assertRaisesRegex(SceneError, "incompatible"):
            parse_scene(payload)
        payload = scene()
        payload["animations"][0]["duration"] = 10
        with self.assertRaises(SceneError):
            parse_scene(payload)
        payload = scene()
        payload["panels"][0]["data"]["clusters"][0]["count"] = 200
        with self.assertRaises(SceneError):
            parse_scene(payload)

    def test_reject_unreadable_panel_title_in_validation(self):
        payload = scene()
        payload["panels"][6]["title"] = "Unbelievablyincomprehensibletitlewithoutspaces"
        with self.assertRaises(SceneError):
            parse_scene(payload)

    def test_parser_does_not_mutate_input(self):
        payload = scene()
        original = copy.deepcopy(payload)
        parse_scene(payload)
        self.assertEqual(payload, original)


class BentoAdapterTests(unittest.TestCase):
    def test_static_and_animated_svg_are_portable(self):
        comp = layout_scene(parse_scene(scene()))
        static = SvgRenderer().render(comp)
        animated = SvgRenderer(animated=True).render(comp)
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
        self.assertEqual(SvgRenderer(animated=True).render(comp), animated)

    def test_html_uses_same_svg_and_shared_css_timeline(self):
        comp = layout_scene(parse_scene(scene()))
        html = HtmlRenderer().render(comp)
        self.assertIn('window.infographic=Object.freeze', html)
        self.assertIn('id="bento-seek"', html)
        self.assertIn('data-asvg-scene="wide2"', html)
        self.assertIn('data-asvg-scene="compact2"', html)
        self.assertEqual(html.count("<svg "), 2)
        self.assertNotIn('<script src=', html)

    def test_bundle_hashes_and_structural_status(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "bundle"
            renderers = {"static.svg": SvgRenderer(), "animated.svg": SvgRenderer(True),
                         "index.html": HtmlRenderer()}
            output = build_bundle(scene(), dest, renderers, Store())
            self.assertEqual(len(output.paths), 6)
            self.assertEqual(output.validation["browser"]["status"], "not_run")
            self.assertEqual(output.manifest["scene_version"], 1)
            self.assertEqual(output.manifest["format_version"], 1)
            for item in output.manifest["artifacts"]:
                value = (dest / item["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(value).hexdigest(), item["sha256"])
                self.assertEqual(len(value), item["bytes"])


class LabelsTests(unittest.TestCase):
    def labelled(self, **labels):
        data = scene()
        data["labels"] = labels
        return data

    def test_valid_labels_parse(self):
        parsed = parse_scene(self.labelled(lang="pl", eyebrow="KARTA DANYCH", footer="Dane zweryfikowane"))
        self.assertEqual(parsed.labels.lang, "pl")
        self.assertEqual(parsed.labels.eyebrow, "KARTA DANYCH")
        self.assertEqual(parsed.labels.footer, "Dane zweryfikowane")

    def test_partial_labels_keep_defaults(self):
        parsed = parse_scene(self.labelled(lang="pl-PL"))
        self.assertEqual(parsed.labels.eyebrow, "ANIMATED INFOGRAPHIC")
        self.assertEqual(parse_scene(scene()).labels.lang, "en")

    def test_bad_labels_are_refused(self):
        for bad in ({"lang": "polish"}, {"lang": "p"}, {"lang": "pl_PL"}, {"lang": 1},
                    {"eyebrow": "x" * 81}, {"footer": "x" * 81}, {"footer": 5},
                    {"eyebrow": "bad\x00"}, {"colour": "red"}):
            with self.assertRaises(SceneError, msg=str(bad)):
                parse_scene(self.labelled(**bad))
        data = scene()
        data["labels"] = "pl"
        with self.assertRaises(SceneError):
            parse_scene(data)

    def test_boundary_length_80_is_accepted(self):
        parse_scene(self.labelled(eyebrow="x" * 80, footer="y" * 80))

    def test_polish_labels_render_everywhere(self):
        comp = layout_scene(parse_scene(self.labelled(
            lang="pl", eyebrow="KARTA <DANYCH>", footer="Źródło & dane")))
        for source in (SvgRenderer().render(comp), SvgRenderer(True).render(comp)):
            root = ET.fromstring(source)
            self.assertEqual(root.get("lang"), "pl")
            self.assertEqual(root.get("{http://www.w3.org/XML/1998/namespace}lang"), "pl")
            self.assertIn("KARTA &lt;DANYCH&gt;", source)
            self.assertIn("Źródło &amp; dane", source)
            self.assertNotIn("ILLUSTRATIVE", source)
            self.assertNotIn("ANIMATED INFOGRAPHIC", source)
        html = HtmlRenderer().render(comp)
        self.assertIn('<html lang="pl">', html)
        self.assertNotIn('lang="en"', html)

    def test_empty_labels_omit_elements(self):
        comp = layout_scene(parse_scene(self.labelled(eyebrow="", footer="")))
        source = SvgRenderer().render(comp)
        ET.fromstring(source)
        self.assertNotIn("ILLUSTRATIVE", source)
        self.assertNotIn("ANIMATED INFOGRAPHIC", source)

    def test_description_wins_and_default_description_kept(self):
        data = scene()
        data["description"] = ""
        self.assertIn("Illustrative rich infographic", SvgRenderer().render(layout_scene(parse_scene(data))))
        data["description"] = "Opis własny"
        data["labels"] = {"lang": "pl"}
        self.assertIn(">Opis własny</desc>", SvgRenderer().render(layout_scene(parse_scene(data))))

    def test_default_labels_leave_stored_examples_byte_identical(self):
        for name in ("bento-showcase", "trend"):
            folder = ROOT / "docs" / "examples" / name
            comp = layout_scene(parse_scene(json.loads((folder / "scene.json").read_text(encoding="utf-8"))))
            self.assertEqual(SvgRenderer().render(comp), (folder / "static.svg").read_text(encoding="utf-8"), name)
            self.assertEqual(SvgRenderer(True).render(comp), (folder / "animated.svg").read_text(encoding="utf-8"), name)
            self.assertEqual(HtmlRenderer().render(comp), (folder / "index.html").read_text(encoding="utf-8"), name)

    def test_schema_declares_labels(self):
        schema = json.loads((SKILL / "assets" / "scene.schema.json").read_text(encoding="utf-8"))
        labels = schema["properties"]["labels"]
        self.assertFalse(labels["additionalProperties"])
        self.assertEqual(set(labels["properties"]), {"lang", "eyebrow", "footer"})


@unittest.skipUnless(os.environ.get("ASVG_SCENE_BROWSER_TESTS") == "1",
                     "Opt-in Chromium real-browser inspection")
class BentoBrowserTests(unittest.TestCase):
    def test_real_chromium_wide_compact_and_timeline(self):
        from animated_svg.adapters.browser import inspect_document
        from pathlib import Path
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            renderers = {"static.svg": SvgRenderer(), "animated.svg": SvgRenderer(True),
                         "index.html": HtmlRenderer()}
            build_bundle(scene(), base / "bundle", renderers, Store())
            report = inspect_document(base / "bundle/index.html", base / "qa")
            self.assertEqual(report["status"], "passed", report.get("reason", report["checks"]))
            self.assertEqual(len(report["frames"]), 6)
            self.assertEqual(len({entry["sha256"] for entry in report["frames"]}), 6)


if __name__ == "__main__":
    unittest.main()
