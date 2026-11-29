"""Documentation illustrations, optional GIF boundaries, and manual player stepping."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

from tests.support import SKILL
from animated_svg.adapters.gif_export import export_gif
from animated_svg.adapters.html import HtmlRenderer
from animated_svg.core.layout import layout_scene
from animated_svg.core.models import SceneError
from animated_svg.core.timeline import build_timeline
from animated_svg.core.validation import parse_scene

ROOT = Path(__file__).resolve().parents[1]


class DocumentationSvgTests(unittest.TestCase):
    def test_six_diagrams_have_accessible_titles_and_matching_source_models(self):
        models = json.loads((ROOT / "docs/diagrams/models.json").read_text(encoding="utf-8"))
        self.assertEqual(len(models), 6)
        for slug, model in models.items():
            with self.subTest(diagram=slug):
                root = ET.parse(ROOT / "docs/diagrams" / (slug + ".svg")).getroot()
                ns = {"s": "http://www.w3.org/2000/svg"}
                self.assertEqual(root.attrib["role"], "img")
                self.assertEqual(root.find("s:title", ns).text, model["title"])
                desc = root.find("s:desc", ns).text
                for title, detail in model["cards"]:
                    self.assertIn(title, desc)
                    self.assertIn(detail, desc)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for developer SVG regeneration")
    def test_diagram_generation_is_reproducible(self):
        result = subprocess.run(["node", str(ROOT / "tools/render_doc_diagrams.cjs"), "--check"],
                                cwd=ROOT, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


class GifExportBoundaryTests(unittest.TestCase):
    def test_invalid_args_and_untrusted_html_fail_before_optional_imports(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            html = folder / "test.html"
            html.write_text("<html><body>No generated player</body></html>", encoding="utf-8")
            output = folder / "out.gif"
            for kwargs in ({"fps": 0}, {"fps": 31}, {"hold_seconds": -1},
                           {"hold_seconds": float("inf")}, {}):
                with self.subTest(kwargs=kwargs), self.assertRaises(SceneError):
                    export_gif(html, output, **kwargs)
            with self.assertRaises(SceneError):
                export_gif(folder / "missing.html", output)


class StepPlayerTests(unittest.TestCase):
    def test_rendered_html_contains_step_button_in_both_languages(self):
        for language, marker in (("en", "Next step"), ("pl", "Następny krok")):
            with self.subTest(language=language):
                scene = {"version": 1, "title": "Sample", "language": language,
                         "nodes": [{"id": "a", "label": "First"}, {"id": "b", "label": "Second"}],
                         "edges": [{"id": "ab", "from": "a", "to": "b"}]}
                composition = layout_scene(parse_scene(scene))
                output = HtmlRenderer().render(composition, build_timeline(composition))
                self.assertIn('id="asvg-step"', output)
                self.assertIn(marker, output)
                self.assertIn("function nextStep()", output)


@unittest.skipUnless(os.environ.get("ASVG_GIF_TESTS") == "1",
                     "Opt-in real Chromium/Pillow GIF integration")
class GifExportBrowserTests(unittest.TestCase):
    def test_actual_generated_example_exports_decodable_frames(self):
        from PIL import Image
        from animated_svg.adapters.filesystem import FileArtifactStore
        from animated_svg.adapters.svg import SvgRenderer
        from animated_svg.application.build import build_bundle
        scene = json.loads((SKILL / "assets/examples/process.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)
            bundle = dest / "bundle"
            build_bundle(scene, bundle,
                         {"static.svg": SvgRenderer(),
                          "animated.svg": SvgRenderer(animated=True),
                          "index.html": HtmlRenderer()}, FileArtifactStore())
            report = export_gif(bundle / "index.html", dest / "preview.gif", fps=8)
            self.assertEqual(report["status"], "exported")
            self.assertGreater(report["sampled_frames"], 10)
            with Image.open(dest / "preview.gif") as image:
                self.assertEqual(image.format, "GIF")
                self.assertGreater(image.n_frames, 3)


if __name__ == "__main__":
    unittest.main()
