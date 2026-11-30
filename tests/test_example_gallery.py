"""Exercise every documentation example through the actual builder."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.support import ROOT, SKILL
from animated_svg.core.scene import parse_scene, layout_scene


class ExampleGalleryTests(unittest.TestCase):
    NEW_EXAMPLES = {
        "ai-agent-orchestration",
        "rag-knowledge-pipeline",
        "delivery-pipeline",
        "saas-growth",
        "cybersecurity-operations",
        "ecommerce-funnel",
        "renewable-energy",
        "supply-chain",
        "product-roadmap",
        "blockchain-network",
    }

    def test_examples_are_distinct_and_slow(self):
        titles = set()
        for slug in sorted(self.NEW_EXAMPLES):
            with self.subTest(slug=slug):
                path = ROOT / "docs" / "examples" / slug / "scene.json"
                scene = parse_scene(json.loads(path.read_text(encoding="utf-8")))
                self.assertNotIn(scene.title, titles)
                titles.add(scene.title)
                self.assertEqual(scene.duration, 12)
                self.assertGreaterEqual(len(scene.panels), 5)
                self.assertTrue(all(m.duration >= 1.3 for m in scene.animations))
                self.assertTrue(any(m.start + m.duration >= 10.5 for m in scene.animations))
                self.assertEqual(len(layout_scene(scene, compact=True).panels), len(scene.panels))

    def test_build_gallery_and_verify_bundles(self):
        sources = sorted((ROOT / "docs" / "examples").glob("*/scene.json"))
        self.assertTrue(self.NEW_EXAMPLES <= {p.parent.name for p in sources})
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "gallery"
            subprocess.run([sys.executable, str(ROOT / "tools" / "build_examples.py"),
                            "--out", str(output)], check=True, capture_output=True)
            index = (output / "index.html").read_text(encoding="utf-8")
            for source in sources:
                slug = source.parent.name
                with self.subTest(slug=slug):
                    bundle = output / slug
                    self.assertIn(f'href="{slug}/index.html"', index)
                    self.assertEqual(json.loads(source.read_text(encoding="utf-8")),
                                     json.loads((bundle / "scene.json").read_text(encoding="utf-8")))
                    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
                    for artifact in manifest["artifacts"]:
                        raw = (bundle / artifact["path"]).read_bytes()
                        self.assertEqual(hashlib.sha256(raw).hexdigest(), artifact["sha256"])
                        self.assertEqual(len(raw), artifact["bytes"])
                    validation = json.loads((bundle / "validation.json").read_text(encoding="utf-8"))
                    self.assertEqual(validation["structural"]["status"], "passed")
                    self.assertEqual(validation["browser"]["status"], "not_run")


if __name__ == "__main__":
    unittest.main()
