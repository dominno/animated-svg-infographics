"""Guard the hexagonal dependency direction and the pure domain boundary."""
import ast
import importlib.util
import unittest

from tests.support import SCRIPTS

PACKAGE = 'animated_svg'
PACKAGE_DIR = SCRIPTS / PACKAGE
ALLOWED = {
    'core': {'core'},
    'port': {'core', 'port'},
    'application': {'core', 'port', 'application'},
    'adapters': {'core', 'port', 'adapters'},
    'cli': {'core', 'port', 'application', 'adapters', 'cli'},
}


def modules():
    result = {}
    for path in sorted(PACKAGE_DIR.rglob('*.py')):
        parts = path.relative_to(SCRIPTS).with_suffix('').parts
        if parts[-1] == '__init__':
            parts = parts[:-1]
        result['.'.join(parts)] = path
    return result


def imports(name, path, known):
    package = name if path.name == '__init__.py' else name.rpartition('.')[0]
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            target = node.module or ''
            if node.level:
                target = importlib.util.resolve_name('.' * node.level + target, package)
            for alias in node.names:
                child = target + '.' + alias.name
                yield node.lineno, child if child in known else target


def layer(module):
    pieces = module.split('.')
    return pieces[1] if len(pieces) > 1 else 'root'


class ArchitectureTests(unittest.TestCase):
    def test_modules_belong_to_declared_layers(self):
        for name in modules():
            self.assertTrue(name == PACKAGE or layer(name) in ALLOWED, name)

    def test_internal_imports_point_inward(self):
        known = modules()
        violations = []
        for name, path in known.items():
            for line, target in imports(name, path, known):
                if target not in known or layer(target) == 'root':
                    continue
                if layer(name) == 'root' or layer(target) not in ALLOWED[layer(name)]:
                    violations.append('{}:{} -> {}'.format(name, line, target))
        self.assertEqual(violations, [])

    def test_internal_import_graph_has_no_cycles(self):
        known = modules()
        graph = {name: {target for _, target in imports(name, path, known)
                        if target in known} for name, path in known.items()}
        visited, active = set(), []

        def visit(name):
            self.assertNotIn(name, active, ' -> '.join(active + [name]))
            if name in visited:
                return
            active.append(name)
            for target in sorted(graph[name]):
                visit(target)
            active.pop()
            visited.add(name)

        for name in sorted(graph):
            visit(name)

    def test_core_cannot_start_io_or_depend_on_runtime_environment(self):
        forbidden_modules = {'os', 'sys', 'pathlib', 'subprocess', 'socket', 'requests',
                             'http', 'asyncio', 'multiprocessing', 'tempfile', 'shutil',
                             'random', 'time', 'playwright'}
        forbidden_calls = {'open', 'input', 'print', 'exec', 'eval', '__import__'}
        violations = []
        known = modules()
        for name, path in known.items():
            if layer(name) != 'core':
                continue
            for line, target in imports(name, path, known):
                if target.split('.')[0] in forbidden_modules or target.startswith('urllib.request'):
                    violations.append('{}:{} imports {}'.format(name, line, target))
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id in forbidden_calls:
                        violations.append('{}:{} calls {}'.format(name, node.lineno, node.func.id))
        self.assertEqual(violations, [])

    def test_entry_point_is_thin_and_resolves_real_location(self):
        source = (SCRIPTS / 'asvg.py').read_text(encoding='utf-8')
        tree = ast.parse(source)
        self.assertFalse([node for node in tree.body if isinstance(node, (ast.ClassDef, ast.FunctionDef))])
        imported = {node.module for node in tree.body if isinstance(node, ast.ImportFrom)}
        self.assertEqual(imported, {'animated_svg.cli.main'})
        self.assertIn('realpath(__file__)', source)
        self.assertIn('dont_write_bytecode', source)


if __name__ == '__main__':
    unittest.main()
