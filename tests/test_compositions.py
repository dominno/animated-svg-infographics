"""Data recipes produce deterministic, validated, self-contained SVG scenes."""
import copy
import json
import unittest
from tests.support import SKILL
from animated_svg.core.compositions import compose, TYPES
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.application.build import validate_svg


class CompositionTests(unittest.TestCase):
    def recipe(self, kind):
        return json.loads((SKILL/"assets/compositions"/(kind+".json")).read_text(encoding="utf-8"))

    def test_all_recipes_render(self):
        for kind in TYPES:
            with self.subTest(kind=kind):
                data=self.recipe(kind)
                scene_data=compose(data)
                self.assertEqual(scene_data,compose(data))
                scene=parse_scene(scene_data)
                for compact in (False,True):
                    svg=SvgRenderer(True).render(layout_scene(scene,compact=compact))
                    validate_svg(svg)
                    self.assertIn("infinite",svg)
                    self.assertIn(data["title"],svg)
                    self.assertNotIn("@accent-",svg)

    def test_semantic_validation(self):
        cases=[
            ("sankey",lambda d:d["links"][0].update(value=41)),
            ("hierarchy",lambda d:d["nodes"][0].update(parent="api")),
            ("funnel",lambda d:d["items"][1].update(value=20000)),
            ("heatmap",lambda d:d["values"][0].pop()),
            ("treemap",lambda d:d["items"][0].update(value=0)),
        ]
        for kind,change in cases:
            recipe=self.recipe(kind)
            change(recipe["data"])
            with self.subTest(kind=kind),self.assertRaises(SceneError):
                compose(recipe)
