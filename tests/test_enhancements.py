"""Focused scene regressions for text preservation, CSS economy and sparkline timing."""
import copy
import json
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / '.claude/skills/animated-svg-infographics'
sys.path.insert(0, str(SKILL / 'scripts'))

from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.adapters.svg import SvgRenderer, HtmlRenderer


def example():
    return json.loads((ROOT / 'tests/fixtures/bento.json').read_text(encoding='utf-8'))


class RichSceneRegression(unittest.TestCase):
    def test_mobile_preserves_long_description_without_silent_replacement(self):
        data = example()
        original = 'All measurements in this example are fictional; no real client account or live service is represented. Each number is illustrative and requires independent verification before publication.'
        data['description'] = original
        scene = parse_scene(data)
        wide = layout_scene(scene)
        compact = layout_scene(scene, compact=True)
        self.assertGreater(compact.panels[0].y, 146)
        self.assertEqual(wide.panels[0].y, 130)
        result = SvgRenderer().render(compact)
        root = ET.fromstring(result)
        flat = ' '.join(x.text or '' for x in root.iter() if x.tag.endswith('tspan'))
        self.assertIn('illustrative', flat)
        self.assertIn('independent verification', flat)
        self.assertNotIn('Illustrative panels; all numbers are examples', flat)
        self.assertEqual(SvgRenderer().render(compact), result)

    def test_network_draw_uses_one_css_rule_for_300_links(self):
        scene = parse_scene(example())
        content = SvgRenderer(animated=True).render(layout_scene(scene))
        self.assertEqual(content.count('class="scene-link"'), 300)
        self.assertIn('#bento-network .scene-link{stroke-dasharray:1;animation:', content)
        self.assertNotIn('#bento-network-link-299{stroke-dasharray:1;animation:', content)

    def test_bars_complete_inside_declared_grow_window(self):
        data = example()
        data['duration'] = 5
        grow = next(a for a in data['animations'] if a['target'] == 'activity' and a['effect'] == 'grow')
        grow['start'] = 4
        grow['duration'] = 1
        # All other effects fit their original duration, except some later ones.
        data['animations'] = [grow]
        svg = SvgRenderer(animated=True).render(layout_scene(parse_scene(data)))
        rules = re.findall(r'#bento-activity-bar-\d+\{animation:bento-grow ([0-9.]+)s ([0-9.]+)s 1 both',svg)
        self.assertEqual(len(rules), len(data['panels'][2]['data']['items']))
        self.assertLessEqual(max(float(start) + float(length) for length,start in rules), 5.001)

    def test_sparkline_is_data_only_portable_and_animatable(self):
        sample = {
            'version': 1, 'title': 'Development trend — illustrative',
            'description': 'Example values only, not a financial or operational claim.',
            'duration': 4, 'width': 960,
            'layout': {'type': 'bento', 'columns': 6},
            'panels': [
                {'id':'trend','type':'sparkline','title':'Example growth','grid':{'col':1,'row':1,'col_span':3},
                 'data':{'points':[10,24,17,29,33,27,42], 'caption':'Illustrative series'}},
                {'id':'total','type':'counter','title':'Example total','grid':{'col':4,'row':1,'col_span':3},
                 'data':{'value':42, 'caption':'Sample count'}}
            ],
            'animations':[{'target':'trend','effect':'draw','start':.5,'duration':2}]
        }
        parsed = parse_scene(sample)
        self.assertEqual(len(parsed.panels),2)
        for compact in (False,True):
            composition = layout_scene(parsed,compact=compact)
            svg = SvgRenderer(animated=True).render(composition)
            self.assertIn('id="bento-trend-trend"',svg)
            self.assertIn('animation:bento-draw 2s 0.5s',svg)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag,'{http://www.w3.org/2000/svg}svg')
            self.assertNotIn('<script',svg)
        bad = copy.deepcopy(sample)
        bad['panels'][0]['data']['points'] = [1,2]
        with self.assertRaises(SceneError):
            parse_scene(bad)
        bad = copy.deepcopy(sample)
        bad['panels'][0]['data']['points'] = [1, 2, '3']
        with self.assertRaises(SceneError):
            parse_scene(bad)
        bad = copy.deepcopy(sample)
        bad['panels'][0]['data']['unexpected'] = 'JS'
        with self.assertRaises(SceneError):
            parse_scene(bad)


if __name__ == '__main__':
    unittest.main()

class AccessibilityAndMotionValidation(unittest.TestCase):
    def test_conflicting_parent_opacity_tracks_are_rejected(self):
        data = example()
        data['animations'].append({'target':'network', 'effect':'rise', 'start':5,
                                   'duration':.4})
        with self.assertRaisesRegex(SceneError, 'conflicting panel-level opacity'):
            parse_scene(data)

    def test_html_transcript_preserves_data_and_escapes_text(self):
        data = example()
        data['panels'][6]['data']['items'][0] = '<Research&analysis>'
        scene = parse_scene(data)
        output = HtmlRenderer().render(layout_scene(scene))
        self.assertIn('214', output)  # includes the graph inventory
        self.assertIn('Core: 31', output)
        self.assertIn('Mon: 34', output)
        self.assertIn('Value: 347000', output)
        self.assertIn('&lt;Research&amp;analysis&gt;', output)
        self.assertNotIn('<Research&analysis>', output)
