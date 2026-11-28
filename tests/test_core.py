"""Domain contracts: strict inputs, complete layouts, and seekable finite timing."""
import copy
import math
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / '.claude/skills/animated-svg-infographics/scripts'
sys.path.insert(0, str(SCRIPTS))

from animated_svg.core.layout import layout_scene
from animated_svg.core.models import SceneError
from animated_svg.core.timeline import build_timeline
from animated_svg.core.validation import parse_scene


def brief():
    return {
        'version': 1, 'title': 'Przegląd implementacji',
        'nodes': [
            {'id': 'task', 'label': 'Zadanie'},
            {'id': 'build', 'label': 'Implementacja', 'detail': 'Zażółć gęślą jaźń.'},
            {'id': 'review', 'label': 'Sprawdzenie'}],
        'edges': [
            {'id': 'task-build', 'from': 'task', 'to': 'build'},
            {'id': 'build-review', 'from': 'build', 'to': 'review'},
            {'id': 'review-build', 'from': 'review', 'to': 'build', 'label': 'Poprawki'}]
    }


class ValidationTests(unittest.TestCase):
    def test_defaults_and_unicode_are_preserved(self):
        scene = parse_scene(brief())
        self.assertEqual((scene.width, scene.height, scene.duration), (1120, 640, 4))
        self.assertEqual(scene.nodes[1].detail, 'Zażółć gęślą jaźń.')
        self.assertEqual(scene.layout, 'process')

    def test_parser_does_not_mutate_input(self):
        data = brief()
        before = copy.deepcopy(data)
        parse_scene(data)
        self.assertEqual(data, before)

    def test_unknown_fields_are_rejected_at_every_level(self):
        for location in ('root', 'node', 'edge', 'source'):
            with self.subTest(location=location):
                data = brief()
                target = data
                if location == 'node':
                    target = data['nodes'][0]
                elif location == 'edge':
                    target = data['edges'][0]
                elif location == 'source':
                    data['sources'] = [{'id': 'paper', 'title': 'Paper', 'url': 'https://example.com'}]
                    target = data['sources'][0]
                target['surprise'] = 1
                with self.assertRaises(SceneError):
                    parse_scene(data)

    def test_numeric_limits_and_boolean_values(self):
        for field, value in [('width', True), ('height', math.inf), ('duration', math.nan),
                             ('duration', 1.9), ('duration', 5.1), ('width', 359),
                             ('width', 720.5), ('width', 10 ** 1000),
                             ('version', True), ('duration', '4')]:
            with self.subTest(field=field, value=value):
                data = brief()
                data[field] = value
                with self.assertRaises(SceneError):
                    parse_scene(data)

    def test_graph_integrity(self):
        cases = []
        data = brief(); data['nodes'][1]['id'] = 'task'; cases.append(data)
        data = brief(); data['edges'][0]['to'] = 'missing'; cases.append(data)
        data = brief(); data['edges'][0]['to'] = 'task'; cases.append(data)
        data = brief(); data['edges'][1]['id'] = 'task-build'; cases.append(data)
        data = brief(); data['nodes'][0]['id'] = 'Task'; cases.append(data)
        data = brief(); data['nodes'] = []; cases.append(data)
        data = brief(); data['nodes'] = [{'id': 'n-' + str(i), 'label': 'Node'} for i in range(9)]; cases.append(data)
        for data in cases:
            with self.subTest(data=data), self.assertRaises(SceneError):
                parse_scene(data)

    def test_sourced_evidence_requires_resolved_references(self):
        data = brief()
        data['nodes'][0]['evidence'] = 'sourced'
        with self.assertRaises(SceneError):
            parse_scene(data)
        data['nodes'][0]['source_ids'] = ['paper']
        with self.assertRaises(SceneError):
            parse_scene(data)
        data['sources'] = [{'id': 'paper', 'title': 'Evidence', 'url': 'https://example.com/paper'}]
        self.assertEqual(parse_scene(data).nodes[0].source_ids, ('paper',))
        data['sources'][0]['url'] = 'javascript:alert(1)'
        with self.assertRaises(SceneError):
            parse_scene(data)

    def test_invalid_text_is_rejected_but_markup_remains_plain_data(self):
        for text in ('', 'hello\x00world', 'spoof\u202etext', 'x' * 100):
            data = brief()
            data['nodes'][0]['label'] = text
            with self.subTest(text=text), self.assertRaises(SceneError):
                parse_scene(data)
        data = brief()
        data['nodes'][0]['label'] = 'A < B & C'
        self.assertEqual(parse_scene(data).nodes[0].label, 'A < B & C')

    def test_comparison_keeps_parallel_items_without_edges(self):
        data = brief()
        data['layout'] = 'comparison'
        with self.assertRaises(SceneError):
            parse_scene(data)
        data['edges'] = []
        composition = layout_scene(parse_scene(data))
        self.assertEqual(composition.edges, ())


def intersects_interior(a, b, node):
    x1, y1 = a
    x2, y2 = b
    left, right = node.x, node.x + node.width
    top, bottom = node.y, node.y + node.height
    if x1 == x2:
        return left < x1 < right and max(min(y1, y2), top) < min(max(y1, y2), bottom)
    if y1 == y2:
        return top < y1 < bottom and max(min(x1, x2), left) < min(max(x1, x2), right)
    raise AssertionError('Routes must be orthogonal')


class LayoutTests(unittest.TestCase):
    def test_adjacent_process_nodes_use_direct_readable_connectors(self):
        data = brief()
        data['edges'] = data['edges'][:2]
        data['edges'][1]['label'] = 'Accepted'
        comp = layout_scene(parse_scene(data))
        self.assertEqual(len({node.height for node in comp.nodes}), 1)
        for edge in comp.edges:
            self.assertEqual(len(edge.points), 2)
        accepted = comp.edges[1]
        left, right = comp.nodes[1:]
        self.assertTrue(left.x + left.width < accepted.label_x < right.x)

    def test_long_polish_text_wraps_completely(self):
        data = brief()
        data['nodes'][1]['label'] = 'Dokładna kontrola jakości każdego wyniku'
        data['nodes'][1]['detail'] = 'Zażółć gęślą jaźń. Sprawdź wszystkie połączenia oraz jednostki.'
        scene = parse_scene(data)
        for compact in (False, True):
            composition = layout_scene(scene, compact)
            node = composition.nodes[1]
            self.assertEqual(' '.join(node.label_lines), data['nodes'][1]['label'])
            self.assertEqual(' '.join(node.detail_lines), data['nodes'][1]['detail'])

    def test_compact_is_vertical_and_grows_without_clipping(self):
        data = brief()
        data['nodes'] = [{'id': 'n-' + str(i), 'label': 'Etap ' + str(i),
                          'detail': 'Dłuższy opis poprawnie przeniesiony do następnej linii.'}
                         for i in range(8)]
        data['edges'] = []
        composition = layout_scene(parse_scene(data), compact=True)
        self.assertEqual(composition.width, 360)
        self.assertEqual(len({n.x for n in composition.nodes}), 1)
        self.assertGreater(composition.height, 640)
        for node in composition.nodes:
            self.assertLessEqual(node.x + node.width, composition.width)
            self.assertLessEqual(node.y + node.height, composition.height)

    def test_routes_avoid_unrelated_nodes_even_with_back_edges(self):
        data = brief()
        data['nodes'] = [{'id': 'n-' + str(i), 'label': 'Stage ' + str(i),
                          'detail': 'Longer detail wraps safely across several lines. ' * (i % 3)}
                         for i in range(8)]
        pairs = [(i, i + 1) for i in range(7)] + [(7, 0), (6, 2), (0, 7), (4, 1), (2, 6)]
        data['edges'] = [{'id': 'e-' + str(i), 'from': 'n-' + str(a), 'to': 'n-' + str(b),
                          'label': 'Return' if b < a else ''} for i, (a, b) in enumerate(pairs)]
        for layout in ('process', 'architecture'):
            data['layout'] = layout
            scene = parse_scene(data)
            for compact in (False, True):
                comp = layout_scene(scene, compact)
                self.assertEqual(len(comp.edges), len(pairs))
                for edge in comp.edges:
                    for point in edge.points:
                        self.assertTrue(0 <= point[0] <= comp.width)
                        self.assertTrue(0 <= point[1] <= comp.height)
                    for node in comp.nodes:
                        if node.node.id in (edge.edge.from_id, edge.edge.to_id):
                            continue
                        for a, b in zip(edge.points, edge.points[1:]):
                            self.assertFalse(intersects_interior(a, b, node),
                                             (layout, compact, edge.edge.id, node.node.id, a, b))

    def test_architecture_ranks_dependencies_before_their_consumers(self):
        data = brief()
        data['layout'] = 'architecture'
        data['edges'] = data['edges'][:2]
        comp = layout_scene(parse_scene(data))
        self.assertLess(comp.nodes[0].y, comp.nodes[1].y)
        self.assertLess(comp.nodes[1].y, comp.nodes[2].y)

    def test_layout_and_timing_are_deterministic_and_complete(self):
        scene = parse_scene(brief())
        comp = layout_scene(scene)
        self.assertEqual(comp, layout_scene(scene))
        beats = build_timeline(comp)
        self.assertEqual(beats, build_timeline(comp))
        targets = {b.target for b in beats}
        self.assertTrue({'node-' + n.id for n in scene.nodes} <= targets)
        self.assertTrue({'edge-' + e.id for e in scene.edges} <= targets)
        self.assertTrue({'pulse-' + e.id for e in scene.edges} <= targets)
        for beat in beats:
            self.assertGreaterEqual(beat.start, 0)
            self.assertGreater(beat.duration, 0)
            self.assertLessEqual(beat.start + beat.duration, scene.duration)
        draws = {b.target: b for b in beats if b.effect == 'draw'}
        for flow in (b for b in beats if b.effect == 'flow'):
            draw = draws['edge-' + flow.target.removeprefix('pulse-')]
            self.assertGreaterEqual(flow.start, draw.start + draw.duration - 1e-9)


if __name__ == '__main__':
    unittest.main()
