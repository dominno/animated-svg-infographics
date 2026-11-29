"""Fourth council regression checks: input errors, GIF timing, chapters and mobile docs."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

from tests.support import ROOT, SKILL
from animated_svg.adapters.gif_export import _gif_frame_delays, _trusted_html
from animated_svg import __version__
from animated_svg.adapters.html import HtmlRenderer
from animated_svg.core.layout import layout_scene
from animated_svg.core.models import Beat, SceneError
from animated_svg.core.timeline import build_chapters, build_timeline
from animated_svg.core.validation import parse_scene


class GifTimingTests(unittest.TestCase):
    def test_fractional_frame_rates_do_not_accumulate_timing_drift(self):
        for fps in (7, 12, 24, 27, 30):
            with self.subTest(fps=fps):
                count = 5 * fps + 1
                delays = _gif_frame_delays(count, fps, .8)
                self.assertEqual(len(delays), count)
                self.assertTrue(all(delay >= 20 and delay % 10 == 0 for delay in delays))
                self.assertAlmostEqual(sum(delays), 5000 + 1000 / fps + 800, delta=6)
                self.assertGreaterEqual(len(set(delays[:-1])), 2 if fps in (7, 12, 24, 27, 30) else 1)

    def test_one_frame_interval_and_hold_are_explicit(self):
        delays = _gif_frame_delays(5, 10, 0)
        self.assertEqual(delays, [100] * 5)
        self.assertEqual(_gif_frame_delays(5, 10, .8)[-1], 900)


class GifDeepJsonTests(unittest.TestCase):
    def test_deep_scene_is_a_controlled_error_before_browser_import(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            html = b"<!doctype html><html></html>"
            scene = b"[" * 4000 + b"]" * 4000
            (folder / "index.html").write_bytes(html)
            (folder / "scene.json").write_bytes(scene)
            def record(name, data):
                return {"path": name, "sha256": hashlib.sha256(data).hexdigest(),
                        "bytes": len(data)}
            manifest = {
                "format_version": 1, "generator": "animated-svg-infographics",
                "artifacts": [record("index.html", html), record("scene.json", scene)],
                "scene_sha256": hashlib.sha256(scene).hexdigest()
            }
            (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(SceneError, "intact generated scene"):
                _trusted_html(folder / "index.html")


class NarrativeChapterTests(unittest.TestCase):
    def test_dense_graph_has_four_chapters_not_per_edge_microsteps(self):
        beats = ([Beat(f"node-{i}", "reveal", i * .07, .08) for i in range(8)]
                 + [Beat(f"edge-{i}", "draw", .72 + i * .025, .09) for i in range(12)]
                 + [Beat(f"pulse-{i}", "flow", 1.2 + i * .045, .045) for i in range(12)])
        chapters = build_chapters(tuple(sorted(beats, key=lambda beat: beat.start)), 2.0)
        self.assertEqual([chapter.key for chapter in chapters],
                         ["elements", "connections", "flow", "overview"])
        self.assertEqual(len(chapters), 4)
        self.assertEqual(chapters[-1].time, 2.0)
        self.assertEqual([chapter.time for chapter in chapters],
                         sorted(chapter.time for chapter in chapters))
        self.assertTrue(1.2 < chapters[2].time < 1.8)

    def test_comparison_has_no_fake_connections_or_flow(self):
        beats = (Beat("node-a", "reveal", 0.0, .3),
                 Beat("node-b", "reveal", .2, .3))
        self.assertEqual([c.key for c in build_chapters(beats, 4)],
                         ["elements", "overview"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is needed for the player contract harness")
    def test_player_chapter_navigation_and_reduced_motion(self):
        fixture = ROOT / "tests/fixtures/player_chapters.js"
        js = SKILL / "assets/player.js"
        result = subprocess.run(["node", str(fixture), str(js)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


class CheckedInExamplesTests(unittest.TestCase):
    def test_examples_are_generated_by_current_renderer(self):
        for name in ("process", "architecture", "comparison", "polish"):
            with self.subTest(template=name):
                root = ROOT / "docs/examples" / name
                scene = parse_scene(json.loads((root / "scene.json").read_text(encoding="utf-8")))
                composition = layout_scene(scene)
                expected = HtmlRenderer().render(composition, build_timeline(composition))
                observed = (root / "index.html").read_text(encoding="utf-8")
                self.assertEqual(expected, observed,
                                 "Regenerate this example from the current HTML renderer")
                manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["version"], __version__)
                for artifact in manifest["artifacts"]:
                    material = (root / artifact["path"]).read_bytes()
                    self.assertEqual(artifact["sha256"], hashlib.sha256(material).hexdigest())
                    self.assertEqual(artifact["bytes"], len(material))


class MobileDocumentationTests(unittest.TestCase):
    def test_all_documentation_svg_files_use_a_390px_portrait_canvas(self):
        models = json.loads((ROOT / "docs/diagrams/models.json").read_text(encoding="utf-8"))
        self.assertEqual(len(models), 6)
        for slug, model in models.items():
            with self.subTest(slug=slug):
                root = ET.parse(ROOT / "docs/diagrams" / (slug + ".svg")).getroot()
                self.assertEqual(root.attrib["width"], "390")
                self.assertEqual(root.attrib["role"], "img")
                self.assertIn(model["title"], " ".join(root.itertext()))
                self.assertGreater(int(root.attrib["height"]), 700)

if __name__ == "__main__":
    unittest.main()
