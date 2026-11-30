"""Continuous directed diagrams: geometry, safe CSS, responsive playback."""
import json
import unittest
import xml.etree.ElementTree as ET
from tests.support import ROOT, SKILL
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.core.flow import flow_geometry
from animated_svg.adapters.svg import SvgRenderer, HtmlRenderer, LOOP_PLAYER_SCRIPT
from animated_svg.application.build import validate_svg


class LivingFlowTests(unittest.TestCase):
    def source(self):
        return json.loads((SKILL / "assets/examples/living-workflow.json").read_text(encoding="utf-8"))

    def edge_paths(self, data, compact):
        box = layout_scene(parse_scene(data), compact=compact).panels[0]
        return flow_geometry(box.panel.data, box.width, box.height, compact)[1]

    def shared_stretch(self, first, second):
        for a, b in zip(first, first[1:]):
            for c, d in zip(second, second[1:]):
                for axis in (0, 1):
                    other = 1 - axis
                    if not (abs(a[axis] - b[axis]) < 1e-6 and abs(c[axis] - d[axis]) < 1e-6
                            and abs(a[axis] - c[axis]) < 1e-6):
                        continue
                    low = max(min(a[other], b[other]), min(c[other], d[other]))
                    high = min(max(a[other], b[other]), max(c[other], d[other]))
                    if high - low > 1e-6:
                        return True
        return False

    def test_different_edges_never_share_a_collinear_stretch(self):
        data = json.loads((ROOT / "tests/fixtures/flow-return-loop.json").read_text(encoding="utf-8"))
        edges = data["panels"][0]["data"]["edges"]
        for compact in (False, True):
            with self.subTest(compact=compact):
                paths = self.edge_paths(data, compact)
                for i in range(len(paths)):
                    for j in range(i + 1, len(paths)):
                        self.assertFalse(self.shared_stretch(paths[i], paths[j]),
                                         f"{edges[i]['from']}->{edges[i]['to']} overlaps {edges[j]['from']}->{edges[j]['to']}")

    def test_unavoidable_edge_overlap_is_a_readable_error(self):
        data = {"columns": 2, "rows": 1, "mobile_rows": 2,
                "nodes": [{"id": "a", "label": "A", "col": 1, "row": 1, "mobile_col": 1, "mobile_row": 1},
                          {"id": "b", "label": "B", "col": 2, "row": 1, "mobile_col": 1, "mobile_row": 2}],
                "edges": [{"from": "a", "to": "b"}, {"from": "b", "to": "a"},
                          {"from": "a", "to": "b"}, {"from": "b", "to": "a"}]}
        with self.assertRaisesRegex(SceneError, r"Edge b to a overlaps edge a to b"):
            flow_geometry(data, 1392, 300, False)

    def test_examples_are_visible_directed_and_continuous(self):
        paths = sorted((ROOT / "docs/examples").glob("living-*/scene.json"))
        self.assertEqual(len(paths), 10)
        for path in paths:
            with self.subTest(path=path):
                data = json.loads(path.read_text(encoding="utf-8"))
                scene = parse_scene(data)
                self.assertEqual(scene.playback, "loop")
                self.assertEqual(scene.animations, ())
                for compact in (False, True):
                    composition = layout_scene(scene, compact=compact)
                    static = SvgRenderer().render(composition)
                    animated = SvgRenderer(True).render(composition)
                    validate_svg(static)
                    validate_svg(animated)
                    root = ET.fromstring(animated)
                    p = data["panels"][0]["data"]
                    self.assertEqual(len(root.findall(".//*[@data-flow-node]")), len(p["nodes"]))
                    self.assertEqual(len(root.findall(".//*[@data-flow-edge]")), len(p["edges"]))
                    self.assertIn("infinite", animated)
                    self.assertNotIn("infinite", static)
                    self.assertIn("stroke-dashoffset:-96", animated)
                    self.assertIn("prefers-reduced-motion", animated)
                    self.assertIn("stroke-dashoffset:-100", animated)
                    self.assertIn("data-living-motion=", animated)
                    self.assertIn(p["nodes"][0]["label"], static)
                    self.assertNotIn("animation:bento-rise", animated)
                player = HtmlRenderer().render(layout_scene(scene))
                self.assertIn("% duration", player)

    def test_invalid_edges_positions_motion_and_reveal(self):
        for mutation in ("edge", "cell", "motion", "period", "playback", "reveal"):
            data = self.source()
            p = data["panels"][0]["data"]
            if mutation == "edge":
                p["edges"][0]["to"] = "missing"
            elif mutation == "cell":
                p["nodes"][1]["mobile_row"] = p["nodes"][0]["mobile_row"]
                p["nodes"][1]["mobile_col"] = p["nodes"][0]["mobile_col"]
            elif mutation == "motion":
                p["nodes"][0]["motion"] = "url(evil)"
            elif mutation == "period":
                data["duration"] = 2
            elif mutation == "reveal":
                data["animations"] = [{"target":"system","effect":"fade","start":0,"duration":2}]
            else:
                data["playback"] = "once"
            with self.subTest(mutation=mutation), self.assertRaises(SceneError):
                parse_scene(data)

    def test_player_loops_instead_of_stopping(self):
        self.assertIn("((now-epoch)/1000) % duration", LOOP_PLAYER_SCRIPT)
        self.assertNotIn("if (time >= duration) pause(); else", LOOP_PLAYER_SCRIPT)
