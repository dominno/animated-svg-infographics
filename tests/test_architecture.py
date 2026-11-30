"""The canonical domain has no filesystem or browser imports."""
from pathlib import Path
import ast
import unittest

from tests.support import SKILL

PACKAGE = SKILL / "scripts/animated_svg"


class ArchitectureTests(unittest.TestCase):
    def test_one_domain_and_one_renderer(self):
        self.assertTrue((PACKAGE / "core/scene.py").is_file())
        self.assertTrue((PACKAGE / "adapters/svg.py").is_file())
        self.assertTrue((PACKAGE / "application/build.py").is_file())
        self.assertFalse((PACKAGE / "core/v2_scene.py").exists())
        self.assertFalse((PACKAGE / "adapters/v2_svg.py").exists())
        self.assertFalse((PACKAGE / "application/v2_build.py").exists())
        self.assertFalse((PACKAGE / "core/models.py").exists())

    def test_core_does_not_depend_on_adapters_or_io(self):
        source = (PACKAGE / "core/scene.py").read_text()
        imports = []
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            if isinstance(node, ast.ImportFrom):
                imports.append(node.module or "")
        forbidden = {"os", "pathlib", "subprocess", "playwright", "PIL", "requests", "socket"}
        self.assertFalse(forbidden.intersection(imports))
        self.assertNotIn("adapters", source)

    def test_one_docs_directory(self):
        root = SKILL.parents[2]
        # Check actual directory entry names, not case-insensitive path lookup.
        names = {path.name for path in root.iterdir() if path.is_dir()}
        self.assertNotIn("DOCS", names)
        self.assertIn("docs", names)


if __name__ == "__main__":
    unittest.main()
