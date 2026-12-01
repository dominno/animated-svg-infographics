"""Reusable themes preserve geometry and resolve safe palette tokens."""
import json
import unittest
from tests.support import SKILL
from animated_svg.core.style import apply_style_pack
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.application.build import validate_svg


class StylePackTests(unittest.TestCase):
    def test_all_packs_restyle_one_artboard(self):
        source=json.loads((SKILL/"assets/pack-example.json").read_text(encoding="utf-8"))
        packs=sorted((SKILL/"assets/packs").glob("*.json"))
        self.assertEqual(len(packs),5)
        for path in packs:
            with self.subTest(path=path):
                pack=json.loads(path.read_text(encoding="utf-8"))
                styled=apply_style_pack(source,pack)
                self.assertEqual(styled["panels"],source["panels"])
                self.assertNotIn("style",source)
                svg=SvgRenderer(True).render(layout_scene(parse_scene(styled)))
                validate_svg(svg)
                self.assertIn(pack["style"]["palette"]["colors"][0],svg)
                self.assertNotIn("@accent-",svg)

    def test_unknown_pack_fields_rejected(self):
        source=json.loads((SKILL/"assets/pack-example.json").read_text(encoding="utf-8"))
        pack=json.loads((SKILL/"assets/packs/blueprint.json").read_text(encoding="utf-8"))
        pack["script"]="alert(1)"
        with self.assertRaises(SceneError):
            apply_style_pack(source,pack)
