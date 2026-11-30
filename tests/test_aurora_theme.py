"""Visual-theme contract: keep source truth, self-contained SVG, and responsive animation."""
import hashlib
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from tests.support import SKILL
from animated_svg.core.v2_scene import parse_v2, layout_v2, SceneV2Error
from animated_svg.adapters.v2_svg import BentoSvgRenderer, BentoHtmlRenderer

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "assets/examples/bento-showcase.json"


class AuroraThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads(SCENE.read_text(encoding="utf-8"))
        cls.scene = parse_v2(cls.raw)

    def test_theme_is_explicit_and_backward_compatible(self):
        self.assertEqual(self.scene.theme, "aurora")
        self.assertEqual(self.scene.duration, 12.0)
        self.assertEqual(len(self.scene.panels), 7)
        clone = dict(self.raw, theme="editorial")
        self.assertEqual(parse_v2(clone).theme, "editorial")
        clone["theme"] = "arbitrary-css"
        with self.assertRaises(SceneV2Error):
            parse_v2(clone)

    def test_gradient_ids_are_scoped_in_both_variants(self):
        for compact, prefix in ((False, "wide2"), (True, "compact2")):
            with self.subTest(compact=compact):
                composition = layout_v2(self.scene, compact=compact)
                svg = BentoSvgRenderer(True, prefix=prefix).render(composition)
                root = ET.fromstring(svg)
                ids = [e.attrib["id"] for e in root.iter() if "id" in e.attrib]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertIn('id="' + prefix + '-hero-accent"', svg)
                self.assertEqual(svg.count('class="v2-particle"'), 214)
                self.assertEqual(svg.count('class="v2-link"'), 300)
                self.assertIn('role="img"', svg)
                self.assertNotIn('<foreignObject', svg)
                self.assertNotIn('<script', svg)

    def test_banner_uses_scene_counts_not_hardcoded_values(self):
        scene = self.scene
        svg = BentoSvgRenderer(False, prefix="sample").render(layout_v2(scene))
        self.assertIn('7 PANELS / 214 NODES / 12 SEC', svg)
        self.assertIn('All values are illustrative', svg)
        self.assertNotIn('SCENE V2 · BENTO', svg)
        altered = dict(self.raw, panels=self.raw['panels'][:1], animations=[a for a in self.raw['animations'] if a['target'] == 'network'])
        small = parse_v2(altered)
        poster = BentoSvgRenderer(False).render(layout_v2(small))
        self.assertIn('1 PANELS / 214 NODES / 12 SEC', poster)
        self.assertNotIn('7 PANELS / 214 NODES', poster)

    def test_html_retains_data_and_full_responsive_graphics(self):
        composition = layout_v2(self.scene)
        html = BentoHtmlRenderer().render(composition)
        self.assertIn('id="bento-player"', html)
        self.assertIn('id="wide2-hero-accent"', html)
        self.assertIn('id="compact2-hero-accent"', html)
        self.assertIn('aria-label="Animation controls"', html)
        self.assertIn('Accessible panel descriptions', html)
        self.assertIn('Demonstration value, not a live metric', html)
        self.assertIn('background:#080e1e', html)

    def test_checked_in_bundle_equals_renderer_output(self):
        folder = ROOT / 'docs/examples/bento-showcase'
        if not (folder / 'manifest.json').exists():
            self.skipTest('No docs bundle in isolated package')
        composition = layout_v2(self.scene)
        expected = {
            'static.svg': BentoSvgRenderer(False).render(composition),
            'animated.svg': BentoSvgRenderer(True).render(composition),
            'index.html': BentoHtmlRenderer().render(composition),
        }
        for path, data in expected.items():
            self.assertEqual((folder / path).read_text(encoding='utf-8'), data, path)
        manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        for artifact in manifest['artifacts']:
            value = (folder / artifact['path']).read_bytes()
            self.assertEqual(hashlib.sha256(value).hexdigest(), artifact['sha256'])
            self.assertEqual(len(value), artifact['bytes'])


if __name__ == '__main__':
    unittest.main()
