"""Opt-in real Chromium regressions: corrupted output must fail inspection."""
import os
import json
from pathlib import Path
import re
import tempfile
import unittest

from tests.support import SKILL
from animated_svg.adapters.browser import inspect_document
from animated_svg.adapters.filesystem import FileArtifactStore
from animated_svg.adapters.html import HtmlRenderer
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.application.build import build_bundle


@unittest.skipUnless(os.environ.get("ASVG_BROWSER_TESTS") == "1",
                     "Set ASVG_BROWSER_TESTS=1 with Playwright and Chromium installed")
class BrowserIntegrationTests(unittest.TestCase):
    def inspect_mutation(self, mutate):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            bundle = root / "bundle"
            scene = json.loads((SKILL / "assets/examples/process.json").read_text(encoding="utf-8"))
            build_bundle(scene, bundle,
                         {"static.svg": SvgRenderer(), "animated.svg": SvgRenderer(animated=True),
                          "index.html": HtmlRenderer()}, FileArtifactStore())
            html = bundle / "index.html"
            original = html.read_text(encoding="utf-8")
            changed = mutate(original)
            self.assertNotEqual(changed, original, "Regression mutation must alter actual output")
            html.write_text(changed, encoding="utf-8")
            report = inspect_document(html, root / "inspection")
            self.assertEqual(report["status"], "failed", report.get("reason"))
            return {check["name"]: check for check in report["checks"]}

    def test_missing_node_fails_real_dom_inventory(self):
        def remove_node(html):
            changed, count = re.subn(r'<g\b[^>]*data-node-id="request"[^>]*>.*?</g>',
                                     "", html, flags=re.S)
            self.assertEqual(count, 2, "Remove request from both wide and compact SVGs")
            return changed
        checks = self.inspect_mutation(remove_node)
        for width in (1280, 360):
            check = checks[f"inventory-{width}"]
            self.assertEqual(check["status"], "failed")
            self.assertTrue(any("Missing nodes: request" in issue for issue in check["issues"]))

    def test_visible_frozen_pulse_fails_real_position_measurement(self):
        def freeze(html):
            expression = "getPointAtLength(geometry.length * p)"
            self.assertEqual(html.count(expression), 1)
            return html.replace(expression, "getPointAtLength(geometry.length * 0.25)")
        checks = self.inspect_mutation(freeze)
        for width in (1280, 360):
            check = checks[f"html-{width}-moving-token"]
            self.assertEqual(check["status"], "failed")
            self.assertTrue(any("did not move" in issue for issue in check["issues"]))


if __name__ == "__main__":
    unittest.main()
