"""Readable labels and routes for the scenes that failed the layout audit."""
import copy
import json
from pathlib import Path
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / '.claude/skills/animated-svg-infographics'
sys.path.insert(0, str(SKILL / 'scripts'))

from animated_svg.core.layout import layout_scene, text_width
from animated_svg.core.models import SceneError
from animated_svg.core.validation import parse_scene


def overlaps(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def label_bounds(edge):
    # The renderer uses 13 px labels and a 5 px text halo. Leave extra room for
    # that halo instead of testing only the anchor or the centerline of a path.
    half_width = text_width(edge.edge.label, 13) / 2 + 4
    return edge.label_x - half_width, edge.label_y - 18, edge.label_x + half_width, edge.label_y + 6


def parallel_scene(count=2):
    labels = ['Approved', 'Rejected'] if count == 2 else ['Outcome ' + str(i) for i in range(count)]
    return {
        'version': 1, 'title': 'Two outcomes',
        'nodes': [{'id': 'a', 'label': 'Review'}, {'id': 'b', 'label': 'Delivery'}],
        'edges': [{'id': 'e-' + str(i), 'from': 'a', 'to': 'b', 'label': label}
                  for i, label in enumerate(labels)],
    }


def feedback_scene():
    pairs = [(7, 0), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6),
             (6, 0), (6, 1), (5, 0), (5, 1), (4, 0)]
    return {
        'version': 1, 'title': 'Feedback routes',
        'nodes': [{'id': 'n' + str(i), 'label': 'Stage ' + str(i)} for i in range(8)],
        'edges': [{'id': 'e' + str(i), 'from': 'n' + str(a), 'to': 'n' + str(b),
                   'label': 'Feedback ' + str(i)} for i, (a, b) in enumerate(pairs)],
    }


class LayoutRegressionTests(unittest.TestCase):
    def assert_readable_labels(self, composition):
        labels = [(edge.edge.id, label_bounds(edge)) for edge in composition.edges if edge.edge.label]
        for index, (edge_id, box) in enumerate(labels):
            self.assertGreaterEqual(box[0], 0, edge_id)
            self.assertGreaterEqual(box[1], 0, edge_id)
            self.assertLessEqual(box[2], composition.width, edge_id)
            self.assertLessEqual(box[3], composition.height, edge_id)
            for node in composition.nodes:
                card = node.x - 4, node.y - 4, node.x + node.width + 4, node.y + node.height + 4
                self.assertFalse(overlaps(box, card), (edge_id, node.node.id))
            for other_id, other in labels[index + 1:]:
                self.assertFalse(overlaps(box, other), (edge_id, other_id))
            for route in composition.edges:
                for a, b in zip(route.points, route.points[1:]):
                    stroke = (min(a[0], b[0]) - 1, min(a[1], b[1]) - 1,
                              max(a[0], b[0]) + 1, max(a[1], b[1]) + 1)
                    self.assertFalse(overlaps(box, stroke), ('label crossed by route', edge_id, route.edge.id))

    def assert_distinct_routes(self, composition):
        self.assertEqual(len({edge.points for edge in composition.edges}), len(composition.edges))
        for edge in composition.edges:
            for a, b in zip(edge.points, edge.points[1:]):
                self.assertNotEqual(a, b, edge.edge.id)
                self.assertTrue(a[0] == b[0] or a[1] == b[1], edge.edge.id)
            previous, end = edge.points[-2:]
            self.assertGreaterEqual(abs(end[0] - previous[0]) + abs(end[1] - previous[1]), 12)

    def test_all_shipped_examples_keep_labels_outside_cards_and_each_other(self):
        for name in ('process', 'architecture', 'comparison', 'polish'):
            scene = parse_scene(json.loads((SKILL / 'assets/examples' / (name + '.json')).read_text()))
            for compact in (False, True):
                with self.subTest(example=name, compact=compact):
                    composition = layout_scene(scene, compact)
                    self.assert_readable_labels(composition)
                    self.assert_distinct_routes(composition)

    def test_architecture_preserves_read_write_and_task_as_separate_visible_labels(self):
        scene = parse_scene(json.loads((SKILL / 'assets/examples/architecture.json').read_text()))
        for compact in (False, True):
            with self.subTest(compact=compact):
                composition = layout_scene(scene, compact)
                labels = {edge.edge.id: edge for edge in composition.edges}
                self.assertEqual(labels['api-database'].edge.label, 'Read/write')
                self.assertEqual(labels['api-worker'].edge.label, 'Task')
                self.assert_readable_labels(composition)

    def test_two_parallel_outcomes_have_distinct_labels_paths_and_arrowheads(self):
        scene = parse_scene(parallel_scene())
        for compact in (False, True):
            with self.subTest(compact=compact):
                composition = layout_scene(scene, compact)
                self.assertEqual({edge.edge.label for edge in composition.edges}, {'Approved', 'Rejected'})
                self.assert_readable_labels(composition)
                self.assert_distinct_routes(composition)
                self.assertEqual(len({edge.points[-1] for edge in composition.edges}), 2)

    def test_twelve_feedback_labels_fit_in_both_layouts_without_rejecting_the_graph(self):
        for layout in ('process', 'architecture'):
            data = feedback_scene()
            data['layout'] = layout
            scene = parse_scene(data)
            for compact in (False, True):
                with self.subTest(layout=layout, compact=compact):
                    composition = layout_scene(scene, compact)
                    self.assertEqual(len(composition.nodes), 8)
                    self.assertEqual(len(composition.edges), 12)
                    self.assert_readable_labels(composition)
                    self.assert_distinct_routes(composition)
                    self.assertEqual(composition, layout_scene(scene, compact))

    def test_maximum_parallel_relations_remain_distinct_in_compact_output(self):
        scene = parse_scene(parallel_scene(12))
        for compact in (False, True):
            with self.subTest(compact=compact):
                composition = layout_scene(scene, compact)
                self.assert_readable_labels(composition)
                self.assert_distinct_routes(composition)
                self.assertEqual(len({edge.points[-1] for edge in composition.edges}), 12)

    def test_wide_edge_label_can_use_reserved_space_in_a_360_pixel_composition(self):
        data = parallel_scene(1)
        data['edges'][0]['label'] = 'W' * 14
        composition = layout_scene(parse_scene(data), compact=True)
        self.assertEqual(composition.width, 360)
        self.assertEqual(composition.edges[0].edge.label, 'W' * 14)
        self.assert_readable_labels(composition)

    def test_wide_parallel_labels_have_room_without_crossing_outer_tracks(self):
        data = parallel_scene(12)
        for edge in data['edges']:
            edge['label'] = 'W' * 14
        scene = parse_scene(data)
        for compact in (False, True):
            with self.subTest(compact=compact):
                composition = layout_scene(scene, compact)
                self.assert_readable_labels(composition)
                self.assert_distinct_routes(composition)

    def test_vertical_label_stays_clear_of_an_outer_return_track(self):
        data = {
            'version': 1, 'title': 'Feedback',
            'nodes': [{'id': name, 'label': name.upper()} for name in ('a', 'b', 'c')],
            'edges': [
                {'id': 'ab', 'from': 'a', 'to': 'b', 'label': 'Detailed feedback'},
                {'id': 'bc', 'from': 'b', 'to': 'c'},
                {'id': 'ca', 'from': 'c', 'to': 'a', 'label': 'Return'},
            ],
        }
        scene = parse_scene(data)
        for compact in (False, True):
            with self.subTest(compact=compact):
                self.assert_readable_labels(layout_scene(scene, compact))

    def test_audit_font_overflows_fail_explicitly_for_each_visible_text_field(self):
        base = parallel_scene(1)
        cases = []
        for field, value in (('title', 'm' * 15), ('label', 'm' * 15), ('detail', 'm' * 20)):
            data = copy.deepcopy(base)
            target = data if field == 'title' else data['nodes'][0]
            target[field] = value
            cases.append((field, data, 'Unbreakable text cannot fit'))
        data = copy.deepcopy(base)
        data['edges'][0]['label'] = 'm' * 21
        cases.append(('edge label', data, 'Edge label is too wide'))
        for field, data, message in cases:
            with self.subTest(field=field), self.assertRaisesRegex(SceneError, message):
                parse_scene(data)

    def test_long_valid_polish_and_english_text_wraps_without_losing_words(self):
        for label, detail in (
            ('Wymagania i możliwość ponownego przeglądu',
             'Zażółć gęślą jaźń. Sprawdź wszystkie wymagania, połączenia oraz jednostki pomiaru.'),
            ('Minimum measurement and memory review',
             'Measure memory use and review every workflow before approving the completed work.'),
        ):
            data = parallel_scene(1)
            data['nodes'][0].update(label=label, detail=detail)
            scene = parse_scene(data)
            for compact in (False, True):
                with self.subTest(label=label, compact=compact):
                    composition = layout_scene(scene, compact)
                    node = composition.nodes[0]
                    self.assertEqual(' '.join(node.label_lines), label)
                    self.assertEqual(' '.join(node.detail_lines), detail)
                    self.assert_readable_labels(composition)


if __name__ == '__main__':
    unittest.main()
