"""A failed renderer or invalid output must never reach persistence."""
import json
from pathlib import Path
import unittest

from tests.support import SKILL
from animated_svg.application.build import build_bundle
from animated_svg.core.models import SceneError


class MemoryStore:
    def __init__(self):
        self.calls = []

    def write_bundle(self, destination, artifacts, overwrite=False):
        self.calls.append(dict(artifacts))
        return tuple(destination / name for name in artifacts)


class TextRenderer:
    def __init__(self, text):
        self.text = text

    def render(self, composition, beats):
        return self.text


class BrokenRenderer:
    def render(self, composition, beats):
        raise SceneError('Deliberate renderer failure')


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((SKILL / 'assets/examples/process.json').read_text(encoding='utf-8'))
        self.store = MemoryStore()
        self.renderers = {
            'static.svg': TextRenderer('<svg xmlns="http://www.w3.org/2000/svg"/>'),
            'animated.svg': TextRenderer('<svg xmlns="http://www.w3.org/2000/svg"/>'),
            'index.html': TextRenderer('<!doctype html><p>Complete diagram</p>'),
        }

    def test_renderer_failure_does_not_persist_partial_output(self):
        self.renderers['static.svg'] = BrokenRenderer()
        with self.assertRaisesRegex(SceneError, 'renderer failure'):
            build_bundle(self.scene, Path('not-written'), self.renderers, self.store)
        self.assertEqual(self.store.calls, [])

    def test_malformed_or_active_svg_does_not_reach_store(self):
        for content in ('not XML', '<html/>',
                        '<svg xmlns="http://www.w3.org/2000/svg"><script>run()</script></svg>',
                        '<svg xmlns="http://www.w3.org/2000/svg"><g id="same"/><g id="same"/></svg>'):
            with self.subTest(content=content):
                self.renderers['static.svg'] = TextRenderer(content)
                with self.assertRaises(SceneError):
                    build_bundle(self.scene, Path('not-written'), self.renderers, self.store)
                self.assertEqual(self.store.calls, [])

    def test_ports_accept_independent_renderers_and_store(self):
        result = build_bundle(self.scene, Path('memory'), self.renderers, self.store)
        self.assertEqual(len(self.store.calls), 1)
        self.assertEqual(len(result.paths), 6)
        self.assertEqual(result.validation['browser']['status'], 'not_run')


if __name__ == '__main__':
    unittest.main()
