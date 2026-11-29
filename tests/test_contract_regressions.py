"""Regressions for accepted scene IDs, provenance, diagnostics, and bundle safety."""
import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from tests.support import SKILL
from animated_svg.adapters.html import HtmlRenderer
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.core.layout import layout_scene
from animated_svg.core.models import SceneError
from animated_svg.core.timeline import build_timeline
from animated_svg.core.validation import parse_scene

SCRIPT = SKILL / "scripts/asvg.py"
NS = {"s": "http://www.w3.org/2000/svg"}


def brief():
    return {
        "version": 1,
        "title": "A small process",
        "nodes": [{"id": "a", "label": "First"},
                  {"id": "b", "label": "Second"},
                  {"id": "c", "label": "Third"}],
        "edges": [{"id": "x", "from": "a", "to": "b", "label": "One"},
                  {"id": "label-x", "from": "b", "to": "c", "label": "Two"}],
        "sources": [{"id": "first", "title": "First source", "url": "https://example.com/first"},
                    {"id": "second", "title": "Second <source> & detail",
                     "url": "https://example.com/second?x=1&y=2"}],
    }


class HtmlContent(HTMLParser):
    """Read observable IDs, comments, and the links under each provenance item."""

    def __init__(self, document):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.comments = []
        self.nodes = {}
        self._li_depth = 0
        self._node_depth = None
        self._node = None
        self._link = None
        self.feed(document)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "li":
            self._li_depth += 1
            if "data-provenance-node" in attrs:
                self._node = {"text": "", "links": []}
                self.nodes[attrs["data-provenance-node"]] = self._node
                self._node_depth = self._li_depth
        if tag == "a" and self._node is not None:
            self._link = {"href": attrs.get("href"), "text": ""}
            self._node["links"].append(self._link)

    def handle_endtag(self, tag):
        if tag == "a":
            self._link = None
        if tag == "li":
            if self._node_depth == self._li_depth:
                self._node = None
                self._node_depth = None
            self._li_depth -= 1

    def handle_data(self, data):
        if self._node is not None:
            self._node["text"] += data
        if self._link is not None:
            self._link["text"] += data

    def handle_comment(self, data):
        self.comments.append(data)


class ContractRegressionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="asvg-regression-")
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def write_scene(self, data, name="scene.json"):
        path = self.work / name
        path.write_text(json.dumps(data, ensure_ascii=True), encoding="utf-8")
        return path

    def run_cli(self, *arguments, expected=0):
        result = subprocess.run(
            [sys.executable, "-I", "-S", str(SCRIPT), *map(str, arguments)],
            cwd=self.work, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        return result

    def test_x_and_label_x_build_with_unique_ids_and_correct_animation_targets(self):
        scene_path = self.write_scene(brief())
        self.run_cli("validate", scene_path, "--json")
        output = self.work / "bundle"
        self.run_cli("build", scene_path, "--out", output)
        for name in ("static.svg", "animated.svg"):
            with self.subTest(artifact=name):
                root = ET.fromstring((output / name).read_bytes())
                ids = [element.attrib["id"] for element in root.iter() if "id" in element.attrib]
                self.assertEqual(len(ids), len(set(ids)))
                style = root.find("s:style", NS).text
                for edge_id in ("x", "label-x"):
                    paths = root.findall(f'.//s:path[@data-motion-target="edge-{edge_id}"]', NS)
                    labels = root.findall(f'.//s:text[@data-edge-label-for="edge-{edge_id}"]', NS)
                    self.assertEqual(len(paths), 1)
                    self.assertEqual(len(labels), 1)
                    path_id, label_id = paths[0].attrib["id"], labels[0].attrib["id"]
                    self.assertNotEqual(path_id, label_id)
                    if name == "animated.svg":
                        self.assertIn(f"#{path_id}{{animation:asvg-draw ", style)
                        self.assertNotIn(f"#{label_id}{{animation:asvg-draw ", style)
                    pulses = root.findall(f'.//s:circle[@data-path-target="edge-{edge_id}"]', NS)
                    self.assertEqual(len(pulses), 1)
        html = HtmlContent((output / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(len(html.ids), len(set(html.ids)))

    def test_provenance_displays_each_nodes_actual_source_mapping_in_order(self):
        data = brief()
        for node, references in zip(data["nodes"], (["second"], ["first"], ["second", "first"])):
            node["evidence"] = "sourced"
            node["source_ids"] = references
        scene = parse_scene(data)
        composition = layout_scene(scene)
        output = HtmlRenderer().render(composition, build_timeline(composition))
        html = HtmlContent(output)
        sources = {source["id"]: source for source in data["sources"]}
        self.assertEqual(set(html.nodes), {"a", "b", "c"})
        for node in data["nodes"]:
            with self.subTest(node=node["id"]):
                entry = html.nodes[node["id"]]
                self.assertIn(node["label"], entry["text"])
                self.assertIn("Source references supplied", entry["text"])
                self.assertEqual(entry["links"], [
                    {"href": sources[key]["url"], "text": sources[key]["title"]}
                    for key in node["source_ids"]])
        self.assertIn("Source support and factual accuracy require a separate review.", output)

    def test_portable_html_includes_complete_player_license_from_installed_resource(self):
        composition = layout_scene(parse_scene(brief()))
        output = HtmlRenderer().render(composition, build_timeline(composition))
        comments = HtmlContent(output).comments
        notice = (SKILL / "LICENSE").read_text(encoding="utf-8").strip()
        license_comments = [comment for comment in comments if notice in comment]
        self.assertEqual(len(license_comments), 1)
        self.assertIn("player JavaScript and CSS", license_comments[0])
        self.assertIn("does not license user-supplied scene content", license_comments[0])
        self.assertIn(b'<meta charset="utf-8">', output.encode("utf-8")[:1024])

    def test_standalone_and_embedded_svg_declare_the_scene_language(self):
        for language in ("en", "pl"):
            data = brief()
            data["language"] = language
            composition = layout_scene(parse_scene(data))
            beats = build_timeline(composition)
            for animated in (False, True):
                with self.subTest(language=language, animated=animated):
                    root = ET.fromstring(SvgRenderer(animated=animated).render(composition, beats))
                    self.assertEqual(root.attrib["lang"], language)
                    self.assertEqual(root.attrib["{http://www.w3.org/XML/1998/namespace}lang"], language)
            html = HtmlRenderer().render(composition, beats)
            self.assertEqual(html.count(f'xml:lang="{language}"'), 2)

    def test_control_characters_in_unknown_or_duplicate_keys_are_escaped_on_stderr(self):
        hostile_key = "field\x1b[31m\rforged\nline\u202e"
        cases = {}
        for location in ("root", "node", "edge", "source"):
            data = brief()
            target = data if location == "root" else data[location + "s"][0]
            target[hostile_key] = 1
            cases["unknown-" + location] = json.dumps(data)
        encoded_key = json.dumps(hostile_key)
        cases["duplicate-root"] = "{" + f"{encoded_key}:1,{encoded_key}:2" + "}"
        cases["duplicate-node"] = ('{"version":1,"title":"A","nodes":[{' +
                                   f'{encoded_key}:1,{encoded_key}:2' + '}]}')
        for name, content in cases.items():
            scene = self.work / (name + ".json")
            scene.write_text(content, encoding="utf-8")
            for command in ("validate", "build"):
                with self.subTest(case=name, command=command):
                    output = self.work / (name + "-" + command)
                    args = ("--json",) if command == "validate" else ("--out", output)
                    result = self.run_cli(command, scene, *args, expected=2)
                    self.assertEqual(result.stdout, b"")
                    self.assertNotIn(b"\x1b", result.stderr)
                    self.assertNotIn(b"\r", result.stderr)
                    self.assertEqual(result.stderr.count(b"\n"), 1)
                    self.assertIn(b"\\x1b", result.stderr)
                    self.assertIn(b"\\r", result.stderr)
                    self.assertIn(b"\\n", result.stderr)
                    self.assertIn(b"\\u202e", result.stderr)
                    self.assertFalse(output.exists())

    def test_xml_noncharacters_fail_with_the_affected_input_path(self):
        fields = (((), "title", "title"), ((), "description", "description"),
                  (("nodes", 0), "label", "nodes[0].label"),
                  (("nodes", 0), "detail", "nodes[0].detail"),
                  (("edges", 0), "label", "edges[0].label"),
                  (("sources", 0), "title", "sources[0].title"),
                  (("sources", 0), "url", "sources[0].url"))
        for char in ("\ufffe", "\uffff"):
            for parents, field, path in fields:
                data = brief()
                target = data
                for key in parents:
                    target = target[key]
                target[field] = "Text" + char
                with self.subTest(char=ascii(char), field=path):
                    with self.assertRaises(SceneError) as raised:
                        parse_scene(data)
                    self.assertIn(path, str(raised.exception))
                    self.assertIn("invalid XML/Unicode", str(raised.exception))
            data = brief()
            data["nodes"][0]["detail"] = "Text" + char
            scene = self.write_scene(data)
            output = self.work / ("bad-xml-" + str(ord(char)))
            for command in ("validate", "build"):
                args = ("--json",) if command == "validate" else ("--out", output)
                result = self.run_cli(command, scene, *args, expected=2)
                self.assertIn(b"nodes[0].detail", result.stderr)
                self.assertIn(b"invalid XML/Unicode", result.stderr)
                self.assertFalse(output.exists())

    def test_valid_polish_and_non_bmp_text_survive_svg_rendering(self):
        data = brief()
        data["nodes"][0]["detail"] = "Zażółć gęślą jaźń. \U0001f680 \U00020000"
        composition = layout_scene(parse_scene(data))
        root = ET.fromstring(SvgRenderer().render(composition, build_timeline(composition)))
        node = root.find('.//s:g[@data-node-id="a"]', NS)
        rendered = " ".join("".join(span.itertext()) for span in node.findall(".//s:tspan", NS))
        for part in ("Zażółć", "gęślą", "jaźń.", "\U0001f680", "\U00020000"):
            self.assertIn(part, rendered)

    def test_force_rejects_unsupported_manifest_versions_without_changing_any_file(self):
        data = brief()
        scene = self.write_scene(data)
        output = self.work / "bundle"
        self.run_cli("build", scene, "--out", output)
        manifest_path = output / "manifest.json"
        original_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        data["title"] = "Changed process"
        self.write_scene(data)
        (output / "notes.txt").write_text("Keep this independent review.", encoding="utf-8")
        for version in (999, "1", 1.0, True, False, None, [], {}):
            manifest = copy.deepcopy(original_manifest)
            manifest["format_version"] = version
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            before = {path.name: path.read_bytes() for path in output.iterdir()}
            with self.subTest(version=repr(version)):
                result = self.run_cli("build", scene, "--out", output, "--force", expected=2)
                self.assertIn(b"format_version", result.stderr)
                self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir()})
                self.assertFalse((self.work / ".bundle.asvg.lock").exists())
        manifest = copy.deepcopy(original_manifest)
        del manifest["format_version"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        before = {path.name: path.read_bytes() for path in output.iterdir()}
        self.run_cli("build", scene, "--out", output, "--force", expected=2)
        self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir()})
        manifest_path.write_text(json.dumps(original_manifest), encoding="utf-8")
        self.run_cli("build", scene, "--out", output, "--force")
        replaced = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(replaced["format_version"], 1)
        self.assertEqual(replaced["title"], data["title"])
        self.assertEqual((output / "notes.txt").read_text(encoding="utf-8"), "Keep this independent review.")


if __name__ == "__main__":
    unittest.main()
