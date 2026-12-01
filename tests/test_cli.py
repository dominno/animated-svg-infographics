"""One public scene contract and CLI, without legacy compatibility machinery."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.support import SKILL
from animated_svg.core.scene import parse_scene, SceneError

SCRIPT = SKILL / "scripts/asvg.py"
SCHEMA = SKILL / "assets/scene.schema.json"


class CliTests(unittest.TestCase):
    def run_cli(self, *args, expected=0, root=None):
        completed = subprocess.run([sys.executable, "-I", "-S", str(SCRIPT), *map(str, args)],
                                   cwd=root, encoding="utf-8", capture_output=True, timeout=30)
        self.assertEqual(completed.returncode, expected, completed.stdout + completed.stderr)
        self.assertNotIn("Traceback", completed.stderr)
        return completed

    def test_only_one_scene_version_is_accepted(self):
        src = json.loads((SKILL / "assets/examples/bento-showcase.json").read_text())
        self.assertEqual(src["version"], 1)
        parse_scene(src)
        for variant in (0, 2, "1", True):
            with self.subTest(variant=variant):
                with self.assertRaises(SceneError):
                    parse_scene(dict(src, version=variant))

    def test_one_schema_and_four_documented_examples(self):
        schema = json.loads(SCHEMA.read_text())
        self.assertEqual(schema["properties"]["version"], {"const": 1})
        examples = {file.stem for file in (SKILL / "assets/examples").glob("*.json")}
        self.assertEqual(examples, {"living-workflow", "bento-showcase", "trend", "freeform"})
        for name in sorted(examples):
            with self.subTest(example=name):
                parsed = parse_scene(json.loads((SKILL / "assets/examples" / (name + ".json")).read_text()))
                self.assertGreaterEqual(len(parsed.panels), 1)

    def test_generate_and_validate_with_standard_library(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            scene = root / "scene.json"
            self.run_cli("init", "--output", scene, root=root)
            report = json.loads(self.run_cli("validate", scene, "--json", root=root).stdout)
            self.assertEqual(report["status"], "passed")
            target = root / "bundle"
            self.run_cli("build", scene, "--out", target, root=root)
            manifest = json.loads((target / "manifest.json").read_text())
            self.assertEqual(manifest["scene_version"], 1)
            self.assertEqual(manifest["format_version"], 1)
            self.assertEqual(len(manifest["artifacts"]), 5)
            for record in manifest["artifacts"]:
                raw = (target / record["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), record["sha256"])
                self.assertEqual(len(raw), record["bytes"])
            self.run_cli("build", scene, "--out", target, root=root, expected=2)
            (target / "notes.txt").write_text("user content")
            self.run_cli("build", scene, "--out", target, "--force", root=root)
            self.assertEqual((target / "notes.txt").read_text(), "user content")

    def test_bad_json_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            scene = root / "invalid.json"
            scene.write_text('{"version":1,"version":1}')
            self.run_cli("validate", scene, root=root, expected=2)
            output = root / "output"
            self.run_cli("build", scene, "--out", output, root=root, expected=2)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
