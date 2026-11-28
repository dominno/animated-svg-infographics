"""Exercise the delivered CLI and an isolated installed copy, without site packages."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from tests.support import ROOT, SKILL

SCRIPT = SKILL / 'scripts/asvg.py'
ARTIFACTS = {'static.svg', 'animated.svg', 'index.html', 'scene.json', 'manifest.json', 'validation.json'}


class CliIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='asvg-contract-')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)

    def run_cli(self, *arguments, script=SCRIPT, expected=0):
        result = subprocess.run(
            [sys.executable, '-I', '-S', str(script), *map(str, arguments)],
            cwd=self.work, capture_output=True, text=True, encoding='utf-8', timeout=20)
        self.assertEqual(result.returncode, expected, result.stdout + '\n' + result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result

    def make_scene(self, template='process', script=SCRIPT):
        scene = self.work / (template + '.json')
        self.run_cli('init', '--template', template, '--output', scene, script=script)
        return scene

    def check_bundle(self, destination):
        self.assertEqual({p.name for p in destination.iterdir()}, ARTIFACTS)
        manifest = json.loads((destination / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual({a['path'] for a in manifest['artifacts']}, ARTIFACTS - {'manifest.json'})
        for artifact in manifest['artifacts']:
            content = (destination / artifact['path']).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(), artifact['sha256'])
            self.assertEqual(len(content), artifact['bytes'])
        source_bytes = (destination / 'scene.json').read_bytes()
        self.assertEqual(hashlib.sha256(source_bytes).hexdigest(), manifest['scene_sha256'])
        for name in ('static.svg', 'animated.svg'):
            root = ET.fromstring((destination / name).read_bytes())
            self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
        report = json.loads((destination / 'validation.json').read_text(encoding='utf-8'))
        self.assertEqual(report['structural']['status'], 'passed')
        self.assertEqual(report['browser']['status'], 'not_run')
        self.assertEqual(report['visual_review']['status'], 'not_run')
        self.assertEqual(report['factual_support']['status'], 'not_verified')
        return manifest

    def test_all_shipped_templates_build_with_standard_library_only(self):
        for template in ('process', 'architecture', 'comparison', 'polish'):
            with self.subTest(template=template):
                scene = self.make_scene(template)
                data = json.loads(scene.read_text(encoding='utf-8'))
                validation = json.loads(self.run_cli('validate', scene, '--json').stdout)
                self.assertEqual(validation['nodes'], len(data['nodes']))
                self.assertEqual(validation['edges'], len(data.get('edges', [])))
                output = self.work / (template + '-out')
                result = json.loads(self.run_cli('build', scene, '--out', output).stdout)
                self.assertEqual(result['status'], 'built')
                manifest = self.check_bundle(output)
                self.assertEqual(manifest['title'], data['title'])
                self.assertEqual(json.loads((output / 'scene.json').read_text(encoding='utf-8')), data)

    def test_same_scene_produces_identical_artifact_bytes_and_hashes(self):
        scene = self.make_scene('polish')
        outputs = [self.work / 'first', self.work / 'second']
        for output in outputs:
            self.run_cli('build', scene, '--out', output)
            self.check_bundle(output)
        for name in ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual((outputs[0] / name).read_bytes(), (outputs[1] / name).read_bytes())

    def test_invalid_inputs_fail_cleanly_before_creating_output(self):
        invalid = {
            'syntax': b'{"version": 1,',
            'duplicate-root': b'{"version":1,"version":1,"title":"A","nodes":[]}',
            'duplicate-node': b'{"version":1,"title":"A","nodes":[{"id":"a","id":"b","label":"A"}]}',
            'nonfinite': b'{"version":1,"title":"A","duration":NaN,"nodes":[]}',
            'root-array': b'[]',
            'encoding': b'\xff\xfe\xfa',
            'oversized': b' ' * 1_000_001,
            'bad-reference': b'{"version":1,"title":"A","nodes":[{"id":"a","label":"A"}],"edges":[{"id":"a-b","from":"a","to":"b"}]}',
        }
        for name, content in invalid.items():
            with self.subTest(input=name):
                source = self.work / (name + '.json')
                source.write_bytes(content)
                output = self.work / (name + '-out')
                result = self.run_cli('build', source, '--out', output, expected=2)
                self.assertTrue(result.stderr.startswith('asvg: '))
                diagnostics = {'duplicate-root': 'Duplicate JSON field',
                               'duplicate-node': 'Duplicate JSON field',
                               'oversized': '1 MB input limit'}
                if name in diagnostics:
                    self.assertIn(diagnostics[name], result.stderr)
                self.assertFalse(output.exists())
                self.assertFalse((self.work / ('.' + output.name + '.asvg.lock')).exists())

    def test_init_will_not_replace_an_existing_brief(self):
        scene = self.work / 'scene.json'
        scene.write_text('user-authored input', encoding='utf-8')
        self.run_cli('init', '--output', scene, expected=2)
        self.assertEqual(scene.read_text(encoding='utf-8'), 'user-authored input')

    def test_force_rebuild_preserves_user_notes_and_default_refuses_replacement(self):
        scene = self.make_scene()
        output = self.work / 'out'
        self.run_cli('build', scene, '--out', output)
        before = {name: (output / name).read_bytes() for name in ARTIFACTS}
        data = json.loads(scene.read_text(encoding='utf-8'))
        data['title'] = 'Revised workflow'
        scene.write_text(json.dumps(data), encoding='utf-8')
        self.run_cli('build', scene, '--out', output, expected=2)
        self.assertEqual(before, {name: (output / name).read_bytes() for name in ARTIFACTS})
        notes = output / 'review-notes.txt'
        notes.write_text('Retain independent review evidence.', encoding='utf-8')
        self.run_cli('build', scene, '--out', output, '--force')
        self.assertEqual(notes.read_text(encoding='utf-8'), 'Retain independent review evidence.')
        manifest = json.loads((output / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['title'], 'Revised workflow')

    def test_force_refuses_an_unmanaged_directory(self):
        scene = self.make_scene()
        output = self.work / 'other-project'
        output.mkdir()
        valuable = output / 'static.svg'
        valuable.write_text('user-created drawing', encoding='utf-8')
        self.run_cli('build', scene, '--out', output, '--force', expected=2)
        self.assertEqual(valuable.read_text(encoding='utf-8'), 'user-created drawing')
        self.assertEqual({p.name for p in output.iterdir()}, {'static.svg'})

    def test_installed_copy_runs_outside_repository_and_creates_no_bytecode(self):
        installed = self.work / 'profile/skills/animated-svg-infographics'
        shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        script = installed / 'scripts/asvg.py'
        scene = self.make_scene('architecture', script=script)
        self.run_cli('validate', scene, script=script)
        output = self.work / 'copied-output'
        self.run_cli('build', scene, '--out', output, script=script)
        self.check_bundle(output)
        self.assertFalse(list(installed.rglob('__pycache__')))

    def test_repository_agent_alias_and_launcher_symlink_work(self):
        alias = ROOT / '.agents/skills/animated-svg-infographics'
        if os.name == 'nt' and not alias.is_symlink():
            self.skipTest('Git checkout does not support symlinks')
        self.assertTrue(alias.is_symlink())
        self.assertEqual(alias.resolve(), SKILL.resolve())
        via_alias = self.run_cli('--version', script=alias / 'scripts/asvg.py').stdout
        launcher = self.work / 'asvg-link.py'
        try:
            launcher.symlink_to(SCRIPT)
        except (OSError, NotImplementedError):
            self.skipTest('Filesystem does not support symlinks')
        self.assertEqual(self.run_cli('--version', script=launcher).stdout, via_alias)
        scene = self.make_scene('comparison', script=launcher)
        self.run_cli('build', scene, '--out', self.work / 'linked-output', script=launcher)


if __name__ == '__main__':
    unittest.main()
