import json
import tempfile
import unittest
from pathlib import Path
from tests.support import SCRIPTS
from animated_svg.adapters.filesystem import FileArtifactStore
from animated_svg.core.models import SceneError


class FilesystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = FileArtifactStore()
        self.files = {"static.svg": "original", "manifest.json": json.dumps({
            "generator": "animated-svg-infographics", "format_version": 1,
            "artifacts": [{"path": "static.svg"}]})}

    def test_existing_work_is_not_silently_replaced(self):
        out = self.root / "out"
        self.store.write_bundle(out, self.files)
        with self.assertRaises(SceneError):
            self.store.write_bundle(out, {**self.files, "static.svg": "replacement"})
        self.assertEqual((out / "static.svg").read_text(), "original")

    def test_force_replaces_only_managed_files(self):
        out = self.root / "out"
        self.store.write_bundle(out, self.files)
        (out / "notes.txt").write_text("retain me")
        self.store.write_bundle(out, {**self.files, "static.svg": "updated"}, overwrite=True)
        self.assertEqual((out / "static.svg").read_text(), "updated")
        self.assertEqual((out / "notes.txt").read_text(), "retain me")

    def test_force_refuses_an_unmanaged_directory(self):
        out = self.root / "out"
        out.mkdir()
        (out / "static.svg").write_text("user file")
        with self.assertRaises(SceneError):
            self.store.write_bundle(out, self.files, overwrite=True)
        self.assertEqual((out / "static.svg").read_text(), "user file")

    def test_artifact_path_cannot_escape(self):
        with self.assertRaises(SceneError):
            self.store.write_bundle(self.root / "out", {"../outside.txt": "bad"})
        self.assertFalse((self.root / "outside.txt").exists())

    def test_symlink_artifact_does_not_overwrite_target(self):
        out = self.root / "out"
        self.store.write_bundle(out, self.files)
        target = self.root / "valuable.txt"
        target.write_text("keep")
        (out / "static.svg").unlink()
        (out / "static.svg").symlink_to(target)
        with self.assertRaises(SceneError):
            self.store.write_bundle(out, self.files, overwrite=True)
        self.assertEqual(target.read_text(), "keep")

    def test_existing_lock_is_respected(self):
        (self.root / ".out.asvg.lock").write_text("other writer")
        with self.assertRaises(SceneError):
            self.store.write_bundle(self.root / "out", self.files)
        self.assertFalse((self.root / "out").exists())


if __name__ == "__main__":
    unittest.main()
