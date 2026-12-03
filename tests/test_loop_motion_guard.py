"""Loop scenes opt in to motion: nothing animates unless no-preference matches."""
import hashlib
import importlib.util
import json
import os
import re
import unittest
import xml.etree.ElementTree as ET
from tests.support import ROOT, SKILL
from animated_svg.core.scene import parse_scene, layout_scene
from animated_svg.adapters.svg import SvgRenderer

GUARD = "@media(prefers-reduced-motion:no-preference){"
CHECKER = os.environ.get("ASVG_MOTION_CHECKER")


def build(data, animated=True, compact=False):
    scene = parse_scene(data)
    return SvgRenderer(animated, "t").render(layout_scene(scene, compact=compact))


def outside_guard(svg):
    """CSS text with the balanced no-preference block removed."""
    css = "".join(re.findall(r"<style>(.*?)</style>", svg, re.S))
    start = css.find(GUARD)
    if start < 0:
        return css
    depth, i = 0, start + len(GUARD) - 1
    while True:
        depth += (css[i] == "{") - (css[i] == "}")
        i += 1
        if depth == 0:
            return css[:start] + css[i:]


class LoopMotionGuardTests(unittest.TestCase):
    def sources(self):
        yield json.loads((ROOT / "tests/fixtures/flow-return-loop.json").read_text(encoding="utf-8"))
        for path in sorted((SKILL / "assets/examples").glob("living-*.json")):
            yield json.loads(path.read_text(encoding="utf-8"))

    def test_no_motion_outside_no_preference_guard(self):
        for data in self.sources():
            for compact in (False, True):
                svg = build(data, compact=compact)
                rest = outside_guard(svg)
                self.assertIn(GUARD, svg)
                self.assertNotRegex(rest, r"animation|transition|offset-|@keyframes")

    def test_packets_hidden_unconditionally(self):
        found = False
        for data in self.sources():
            svg = build(data)
            if 'class="pkt"' not in svg:
                continue
            found = True
            self.assertIn(".pkt{display:none}", outside_guard(svg))
            self.assertNotRegex(outside_guard(svg), r"pkt\{display:(?!none)")
            self.assertIn("pkt{display:inline}", svg.split(GUARD, 1)[1])
        self.assertTrue(found, "no fixture produced a packet edge")

    def test_build_is_deterministic(self):
        for data in self.sources():
            digests = {hashlib.sha256(build(data).encode()).hexdigest() for _ in range(2)}
            self.assertEqual(len(digests), 1)

    def test_static_svg_has_no_guard_or_packet_rule(self):
        for data in self.sources():
            svg = build(data, animated=False)
            self.assertNotIn("no-preference", svg)
            self.assertNotIn("pkt", svg)

    @unittest.skipUnless(CHECKER and os.path.exists(CHECKER), "set ASVG_MOTION_CHECKER to the consumer checker path")
    def test_consumer_checker_accepts_loop_svg(self):
        spec = importlib.util.spec_from_file_location("consumer_check", CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for data in self.sources():
            tree = ET.fromstring(build(data))
            self.assertEqual(module.motion_errors(tree), [])


if __name__ == "__main__":
    unittest.main()
