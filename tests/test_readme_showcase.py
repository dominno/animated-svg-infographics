"""Slow Scene v2 demo regression: no choppy ten-frame preview or rushed motion."""
import hashlib
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from tests.support import SKILL
from animated_svg.adapters.v2_svg import BentoHtmlRenderer, BentoSvgRenderer
from animated_svg.core.v2_scene import parse_v2, layout_v2

ROOT = Path(__file__).resolve().parents[1]
SCENE = SKILL / 'assets/examples/bento-showcase.json'
BUNDLE = ROOT / 'docs/examples/bento-showcase'
PREVIEW = ROOT / 'docs/images/advanced-bento-smooth.gif'
REPORT = ROOT / 'docs/images/advanced-bento-smooth.preview.json'


class ReadmeShowcaseTests(unittest.TestCase):
    def test_long_form_slow_animation_keeps_all_panels(self):
        data=json.loads(SCENE.read_text(encoding='utf-8'))
        scene=parse_v2(data)
        self.assertEqual(scene.duration,12.0)
        self.assertEqual(len(scene.panels),7)
        self.assertEqual(len(scene.animations),14)
        self.assertTrue(all(animation.duration>=1.3 for animation in scene.animations))
        clusters=next(panel.data['clusters'] for panel in scene.panels if panel.id=='network')
        self.assertEqual(sum(row['count'] for row in clusters),214)
        self.assertEqual(next(p.data['links'] for p in scene.panels if p.id=='network'),300)
        self.assertEqual(scene.animations[-2].effect,'count-up')
        self.assertEqual(scene.animations[-2].duration,5.8)
        self.assertTrue(any(animation.start+animation.duration>=11.0 for animation in scene.animations))
        for compact in (False,True):
            composition=layout_v2(scene,compact=compact)
            self.assertEqual(len(composition.panels),7)
            self.assertGreater(composition.height,500)
            xml=ET.fromstring(BentoSvgRenderer(animated=True).render(composition))
            self.assertEqual(xml.tag,'{http://www.w3.org/2000/svg}svg')

    def test_smooth_node_reveals_and_counter_updates(self):
        scene=parse_v2(json.loads(SCENE.read_text(encoding='utf-8')))
        svg=BentoSvgRenderer(animated=True).render(layout_v2(scene))
        self.assertIn('counter-frame-35',svg)
        self.assertNotIn('counter-frame-36',svg)
        self.assertIn('#bento-network .v2-link{stroke-dasharray:1;animation:',svg)
        self.assertEqual(svg.count('class="v2-link"'),300)
        self.assertIn('animation:bento-rise 0.5s',svg) # each dot animates across multiple 18-fps samples

    def test_checked_in_bundle_reproduces_current_renderer_and_hashes(self):
        if not (BUNDLE/'manifest.json').exists():
            self.skipTest('Checked-in demo not present in isolated package')
        data=json.loads(SCENE.read_text(encoding='utf-8'))
        scene=parse_v2(data)
        composition=layout_v2(scene)
        expected={'static.svg':BentoSvgRenderer(animated=False).render(composition),
                  'animated.svg':BentoSvgRenderer(animated=True).render(composition),
                  'index.html':BentoHtmlRenderer().render(composition)}
        for name,content in expected.items():
            self.assertEqual((BUNDLE/name).read_text(encoding='utf-8'),content,name)
        stored=json.loads((BUNDLE/'scene.json').read_text(encoding='utf-8'))
        self.assertEqual(stored,data)
        manifest=json.loads((BUNDLE/'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['scene_version'],2)
        self.assertEqual(manifest['duration_seconds'],12.0)
        for item in manifest['artifacts']:
            raw=(BUNDLE/item['path']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),item['sha256'])
            self.assertEqual(len(raw),item['bytes'])

    def test_readme_gif_is_full_quality_not_ten_frame_preview(self):
        if not PREVIEW.exists():
            self.skipTest('README GIF is generated separately with optional developer tools')
        data=json.loads(REPORT.read_text(encoding='utf-8'))
        self.assertEqual(data['width'],720)
        self.assertEqual(data['fps_target'],18)
        self.assertGreaterEqual(data['encoded_frames'],150)
        self.assertGreaterEqual(data['decoded_duration_ms'],14000)
        self.assertLess(data['bytes'],3_000_000)
        self.assertEqual(hashlib.sha256(PREVIEW.read_bytes()).hexdigest(),data['gif_sha256'])
        self.assertEqual(hashlib.sha256((BUNDLE/'index.html').read_bytes()).hexdigest(),data['source_html_sha256'])
        try:
            from PIL import Image
        except ImportError:
            return
        with Image.open(PREVIEW) as gif:
            self.assertEqual(gif.size,(720,446))
            self.assertEqual(gif.n_frames,data['encoded_frames'])
            sample_hashes=[]
            durations=[]
            for i in range(gif.n_frames):
                gif.seek(i)
                durations.append(gif.info.get('duration',0))
                if i in (0,15,40,80,120,160,190):
                    sample_hashes.append(hashlib.sha256(gif.convert('RGB').tobytes()).hexdigest())
            self.assertGreaterEqual(len(set(sample_hashes)),6)
            self.assertEqual(sum(durations),data['decoded_duration_ms'])


if __name__=='__main__':
    unittest.main()
