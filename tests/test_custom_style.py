"""Custom SVG geometry remains declarative, bounded and reproducible."""
import copy
import json
import unittest
from tests.support import SKILL
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.adapters.svg import SvgRenderer, HtmlRenderer
from animated_svg.application.build import validate_svg


class CustomStyleTests(unittest.TestCase):
    def source(self):
        return json.loads((SKILL / "assets/styles/blueprint.json").read_text(encoding="utf-8"))

    def test_styles_render_with_custom_palette_motifs_and_motion(self):
        paths = sorted((SKILL / "assets/styles").glob("*.json"))
        self.assertEqual(len(paths), 3)
        for path in paths:
            with self.subTest(path=path):
                data = json.loads(path.read_text(encoding="utf-8"))
                scene = parse_scene(data)
                for compact in (False, True):
                    composition = layout_scene(scene, compact=compact)
                    static = SvgRenderer().render(composition)
                    animated = SvgRenderer(True).render(composition)
                    validate_svg(static)
                    validate_svg(animated)
                    self.assertIn(data["style"]["palette"]["background"], static)
                    self.assertIn("custom-pattern", static)
                    self.assertIn("stroke-dashoffset:-100", animated)
                    self.assertNotIn("infinite", static)
                    self.assertIn("infinite", animated)
                html = HtmlRenderer().render(layout_scene(scene))
                self.assertIn("background:" + data["style"]["palette"]["background"], html)

    def test_unsafe_or_out_of_bounds_style_is_rejected(self):
        for mutation in ("color", "raw-svg", "coordinate", "command", "shape", "aurora", "ambiguous"):
            data = self.source()
            node = data["panels"][0]["data"]["nodes"][0]
            if mutation == "color":
                data["style"]["palette"]["ink"] = "url(https://example.com)"
            elif mutation == "raw-svg":
                node["motif"] = ["<script>alert(1)</script>"]
            elif mutation == "coordinate":
                node["motif"][0]["width"] = 100
            elif mutation == "command":
                node["motif"] = [{"kind": "path", "commands": [["M", 0, 0], ["H", 5]]}]
            elif mutation == "shape":
                node["motif"][0]["onload"] = "alert(1)"
            elif mutation == "aurora":
                data["theme"] = "aurora"
            else:
                node["icon"] = "gear"
            with self.subTest(mutation=mutation), self.assertRaises(SceneError):
                parse_scene(data)
