"""Freeform graph, property tracks, mobile placements and security regressions."""
import copy
import json
import unittest
import xml.etree.ElementTree as ET
from tests.support import SKILL, ROOT
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.core.artboard import flatten, motion_samples, track_count, visible_objects
from animated_svg.adapters.svg import SvgRenderer, HtmlRenderer
from animated_svg.application.build import validate_svg


class ArtboardTests(unittest.TestCase):
    def source(self):
        return json.loads((SKILL / "assets/examples/freeform.json").read_text(encoding="utf-8"))

    def test_graph_uses_same_scene_player_and_safe_svg(self):
        scene = parse_scene(self.source())
        self.assertEqual(scene.layout_kind, "canvas")
        self.assertEqual(scene.playback, "loop")
        self.assertGreater(track_count(scene.panels[0].data), 6)
        for compact, size in ((False, (1280,720)), (True, (640,1020))):
            comp = layout_scene(scene, compact=compact)
            self.assertEqual((comp.width,comp.height), size)
            static = SvgRenderer().render(comp)
            animated = SvgRenderer(True).render(comp)
            validate_svg(static)
            validate_svg(animated)
            root = ET.fromstring(animated)
            self.assertEqual(len(root.findall(".//*[@data-art-object]")), len(list(visible_objects(scene.panels[0].data["objects"], compact))))
            self.assertNotIn("@keyframes", static)
            self.assertIn("infinite", animated)
            self.assertIn("prefers-reduced-motion", animated)
            self.assertIn("ENERGY IN MOTION", static)
        html = HtmlRenderer().render(layout_scene(scene))
        self.assertIn("asvg-overview", html)
        self.assertIn("renderAt", html)

    def test_explicit_variant_visibility_and_generated_ids(self):
        data = self.source()
        data["panels"][0]["data"]["objects"].extend([
            {"id":"a", "kind":"circle", "r":5, "fill":"#ffffff"},
            {"id":"a-shape", "kind":"circle", "r":5, "fill":"#ffffff"}
        ])
        scene = parse_scene(data)
        for compact in (False, True):
            svg = SvgRenderer(True).render(layout_scene(scene, compact=compact))
            validate_svg(svg)
            self.assertEqual('data-art-object="mobile-circuit"' in svg, compact)
            self.assertEqual('data-art-object="wide-circuit"' in svg, not compact)

    def test_gradients_clips_and_compatible_morph(self):
        data = json.loads((ROOT / "docs/examples/freeform-reservoir/scene.json").read_text(encoding="utf-8"))
        scene = parse_scene(data)
        for compact in (False, True):
            comp = layout_scene(scene, compact=compact)
            animated = SvgRenderer(True).render(comp)
            validate_svg(animated)
            self.assertIn("<linearGradient", animated)
            self.assertIn("<clipPath", animated)
            self.assertIn('d:path("', animated)
            self.assertNotIn('d:path("', SvgRenderer(False).render(comp))
        for case in ("unknown-gradient", "clip-script", "incompatible-morph"):
            bad = copy.deepcopy(data)
            objects = list(flatten(bad["panels"][0]["data"]["objects"]))
            water = next(o for o in objects if o["id"] == "water")
            if case == "unknown-gradient":
                water["fill_gradient"] = "missing"
            elif case == "clip-script":
                water["clip"] = {"kind": "rect", "width": 20, "height": 20, "onload": "alert(1)"}
            else:
                water["tracks"][0]["keyframes"][1]["value"] = [["M",0,0],["L",1,1]]
            with self.subTest(case=case), self.assertRaises(SceneError):
                parse_scene(bad)

    def test_motion_path_samples_endpoints_and_distance(self):
        points = motion_samples([["M",0,0],["L",10,0],["L",10,10]], count=4)
        self.assertEqual([p[1:3] for p in points], [(0,0),(5,0),(10,0),(10,5),(10,10)])

    def test_invalid_contracts(self):
        for case in ("duplicate", "markup", "paint", "seam", "raw-path", "phase", "grid", "zero-path"):
            data = self.source()
            objects = data["panels"][0]["data"]["objects"]
            if case == "duplicate":
                objects[1]["id"] = objects[0]["id"]
            elif case == "markup":
                objects[0]["onload"] = "alert(1)"
            elif case == "paint":
                objects[0]["fill"] = "url(https://example.com)"
            elif case == "seam":
                objects[0]["tracks"] = [{"property":"opacity","keyframes":[{"at":0,"value":0},{"at":1,"value":1}]}]
            elif case == "raw-path":
                objects[0]["tracks"] = [{"property":"motion-path","path":"M0 0L10 10"}]
            elif case == "phase":
                objects[0]["tracks"] = [{"property":"rotate","phase":2,"keyframes":[{"at":0,"value":0},{"at":1,"value":360}]}]
            elif case == "grid":
                data["panels"][0]["grid"] = {"col":1,"row":1}
            else:
                objects[0]["tracks"] = [{"property":"motion-path","path":[["M",0,0],["L",0,0]]}]
            with self.subTest(case=case), self.assertRaises(SceneError):
                parse_scene(data)
