"""asvg layout: geometry export computed by the renderer's own functions."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from tests.support import SKILL
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.core.scene import parse_scene, layout_scene

SCRIPT = SKILL / "scripts/asvg.py"
EXAMPLE = SKILL / "assets/examples/living-workflow.json"


def run_layout(path, expected=0):
    completed = subprocess.run([sys.executable, "-I", "-S", str(SCRIPT), "layout", str(path), "--json"],
                               encoding="utf-8", capture_output=True, timeout=30)
    assert completed.returncode == expected, completed.stdout + completed.stderr
    return completed


class LayoutExportTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text())
        self.out = json.loads(run_layout(EXAMPLE).stdout)

    def test_node_boxes_equal_rects_in_rendered_static_svg(self):
        scene = parse_scene(self.data)
        for variant, compact in (("wide", False), ("compact", True)):
            svg = SvgRenderer(False).render(layout_scene(scene, compact=compact))
            layout = self.out["layouts"][variant]
            flows = [p for p in layout["panels"] if p["kind"] == "flow"]
            self.assertTrue(flows)
            matched = 0
            for panel in flows:
                for node in panel["nodes"]:
                    pattern = (r'data-flow-node="%s">\s*<rect x="([\d.\-]+)" y="([\d.\-]+)" '
                               r'width="([\d.]+)" height="([\d.]+)"' % re.escape(node["id"]))
                    found = re.search(pattern, svg)
                    if found is None:  # non-card shapes have no node rect in the SVG
                        continue
                    matched += 1
                    got = [float(v) for v in found.groups()]
                    want = [node["x"], node["y"], node["width"], node["height"]]
                    for a, b in zip(got, want):
                        self.assertAlmostEqual(a, b, places=2)
                self.assertGreater(matched, 0)

    def test_edges_have_points_and_arrow_end(self):
        flow = [p for p in self.out["layouts"]["wide"]["panels"] if p["kind"] == "flow"][0]
        source = [p for p in self.data["panels"] if p["type"] == "flow"][0]
        self.assertEqual(len(flow["edges"]), len(source["data"]["edges"]))
        for edge in flow["edges"]:
            self.assertGreaterEqual(len(edge["points"]), 2)
            self.assertEqual(edge["arrow_end"], edge["points"][-1])
            self.assertIn("from", edge)
            self.assertIn("to", edge)
        node = flow["nodes"][0]
        for key in ("id", "label", "x", "y", "width", "height", "accent", "icon"):
            self.assertIn(key, node)

    def test_canvas_and_non_flow_panels_listed(self):
        wide = self.out["layouts"]["wide"]
        self.assertGreater(wide["canvas"]["width"], 0)
        for panel in wide["panels"]:
            for key in ("id", "kind", "x", "y", "width", "height"):
                self.assertIn(key, panel)
            if panel["kind"] != "flow":
                self.assertNotIn("nodes", panel)

    def test_deterministic_bytes(self):
        self.assertEqual(run_layout(EXAMPLE).stdout, run_layout(EXAMPLE).stdout)

    def test_compact_differs_from_wide(self):
        wide, compact = self.out["layouts"]["wide"], self.out["layouts"]["compact"]
        self.assertNotEqual(wide["canvas"], compact["canvas"])
        self.assertNotEqual(wide["panels"], compact["panels"])

    def test_bento_scene_without_flow_lists_panels(self):
        out = json.loads(run_layout(SKILL / "assets/examples/bento-showcase.json").stdout)
        self.assertTrue(out["layouts"]["wide"]["panels"])
        self.assertTrue(all("nodes" not in p for p in out["layouts"]["wide"]["panels"]))

    def test_invalid_scene_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            self.data["panels"] = "nope"
            bad.write_text(json.dumps(self.data))
            completed = run_layout(bad, expected=2)
            self.assertIn("asvg:", completed.stderr)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertEqual(completed.stdout, "")


if __name__ == "__main__":
    unittest.main()
