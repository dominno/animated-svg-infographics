"""Keep the editor schema aligned with the Python authoring contract.

jsonschema is a development-only dependency. The installed CLI does not import it.
"""
import copy
import json
import unittest

from tests.support import SKILL
from animated_svg.core.models import SceneError
from animated_svg.core.validation import ROOT_FIELDS, parse_scene

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None

SCHEMA = json.loads((SKILL / "assets/scene.schema.json").read_text(encoding="utf-8"))


def brief():
    return {
        "version": 1, "title": "Scene",
        "nodes": [{"id": "a", "label": "First"}, {"id": "b", "label": "Second"}],
        "edges": [{"id": "next", "from": "a", "to": "b"}],
        "sources": [{"id": "paper", "title": "Paper", "url": "https://example.com/paper"}],
    }


class SchemaResourceTests(unittest.TestCase):
    def test_schema_is_versioned_and_keeps_external_editor_association(self):
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(SCHEMA["$id"], "urn:animated-svg-infographics:scene:v1")
        self.assertEqual(set(SCHEMA["properties"]), ROOT_FIELDS)
        self.assertFalse(SCHEMA["additionalProperties"])
        self.assertNotIn("$schema", SCHEMA["properties"])

    def test_schema_defaults_match_the_omitted_python_fields(self):
        scene = parse_scene({"version": 1, "title": "Scene", "nodes": [{"id": "a", "label": "A"}]})
        for field in ("description", "layout", "theme", "width", "height", "duration", "language"):
            with self.subTest(field=field):
                self.assertEqual(SCHEMA["properties"][field]["default"], getattr(scene, field))
        for field in ("edges", "sources"):
            self.assertEqual(SCHEMA["properties"][field]["default"], list(getattr(scene, field)))
        node = scene.nodes[0]
        for field in ("detail", "evidence"):
            self.assertEqual(SCHEMA["$defs"]["node"]["properties"][field]["default"], getattr(node, field))
        self.assertEqual(SCHEMA["$defs"]["node"]["properties"]["source_ids"]["default"], list(node.source_ids))
        edge = parse_scene(brief()).edges[0]
        self.assertEqual(SCHEMA["$defs"]["edge"]["properties"]["label"]["default"], edge.label)


@unittest.skipIf(Draft202012Validator is None, "Optional development dependency jsonschema is unavailable")
class SchemaValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Draft202012Validator.check_schema(SCHEMA)
        cls.validator = Draft202012Validator(SCHEMA)

    def assert_invalid_in_both(self, data):
        self.assertFalse(self.validator.is_valid(data))
        with self.assertRaises(SceneError):
            parse_scene(data)

    def test_all_shipped_examples_pass_schema_and_runtime_without_mutation(self):
        examples = sorted((SKILL / "assets/examples").glob("*.json"))
        self.assertTrue(examples)
        for path in examples:
            with self.subTest(example=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                before = copy.deepcopy(data)
                self.validator.validate(data)
                parse_scene(data)
                self.assertEqual(data, before)

    def test_required_fields_and_closed_records_match_runtime(self):
        paths = (((), ("version", "title", "nodes")),
                 (("nodes", 0), ("id", "label")),
                 (("edges", 0), ("id", "from", "to")),
                 (("sources", 0), ("id", "title", "url")))
        for parents, fields in paths:
            for field in (*fields, "$schema"):
                data = brief()
                target = data
                for key in parents:
                    target = target[key]
                if field == "$schema":
                    target[field] = "scene.schema.json"
                else:
                    del target[field]
                with self.subTest(parents=parents, field=field):
                    self.assert_invalid_in_both(data)

    def test_numeric_bounds_and_boolean_rejection_match_runtime(self):
        for field, low, high in (("width", 360, 3840), ("height", 240, 4096), ("duration", 2, 5)):
            for value in (low, high):
                data = brief()
                data[field] = value
                with self.subTest(field=field, value=value):
                    self.validator.validate(data)
                    parse_scene(data)
            for value in (low - 1, high + 1, True, False, "4", None):
                data = brief()
                data[field] = value
                with self.subTest(field=field, invalid=value):
                    self.assert_invalid_in_both(data)
        for field in ("width", "height"):
            data = brief()
            data[field] = 720.5
            self.assert_invalid_in_both(data)
            data[field] = 720.0
            self.validator.validate(data)
            self.assertEqual(getattr(parse_scene(data), field), 720)
        for value in (0, 2, True, False, "1", None):
            data = brief()
            data["version"] = value
            self.assert_invalid_in_both(data)

    def test_enums_and_their_defaults_match_runtime(self):
        for field, choices in (("layout", ("process", "architecture", "comparison")),
                               ("theme", ("light", "dark", "blueprint")),
                               ("language", ("en", "pl"))):
            for value in choices:
                data = brief()
                data[field] = value
                data["edges"] = []
                self.validator.validate(data)
                self.assertEqual(getattr(parse_scene(data), field), value)
            data[field] = "unknown"
            self.assert_invalid_in_both(data)
        for evidence in ("illustrative", "user-provided", "sourced"):
            data = brief()
            data["nodes"][0].update(evidence=evidence, source_ids=["paper"])
            self.validator.validate(data)
            self.assertEqual(parse_scene(data).nodes[0].evidence, evidence)
        data["nodes"][0]["evidence"] = "verified"
        self.assert_invalid_in_both(data)

    def test_string_character_limits_and_identifier_syntax_match_runtime(self):
        fields = (((), "title", 180), ((), "description", 1600),
                  (("nodes", 0), "label", 120), (("nodes", 0), "detail", 360),
                  (("edges", 0), "label", 40), (("sources", 0), "title", 200),
                  (("sources", 0), "url", 2048))
        for parents, field, limit in fields:
            data = brief()
            target = data
            for key in parents:
                target = target[key]
            prefix = "https://example.com/" if field == "url" else ""
            target[field] = prefix + "a" * (limit - len(prefix))
            # Character limits do not guarantee that text fits the rendered layout.
            with self.subTest(field=(*parents, field), limit=limit):
                self.validator.validate(data)
                target[field] += "a"
                self.assert_invalid_in_both(data)
        for value in ("", "Upper", "a_b", "a ", "a\n", "a" * 41):
            data = brief()
            data["nodes"][0]["id"] = value
            self.assert_invalid_in_both(data)
        data = brief()
        data["sources"][0]["id"] = "a" * 40
        self.validator.validate(data)
        parse_scene(data)

    def test_array_shapes_bounds_and_local_source_requirements_match_runtime(self):
        for field in ("nodes", "edges", "sources"):
            data = brief()
            data[field] = {}
            self.assert_invalid_in_both(data)
        data = brief()
        data["nodes"] = []
        self.assert_invalid_in_both(data)
        data["nodes"] = [{"id": "n-" + str(i), "label": "A"} for i in range(9)]
        self.assert_invalid_in_both(data)
        data = brief()
        data["edges"] = [{"id": "e-" + str(i), "from": "a", "to": "b"} for i in range(13)]
        self.assert_invalid_in_both(data)
        for value in ("paper", ["paper", "paper"], [42]):
            data = brief()
            data["nodes"][0]["source_ids"] = value
            self.assert_invalid_in_both(data)
        data = brief()
        data["nodes"][0]["evidence"] = "sourced"
        self.assert_invalid_in_both(data)
        data["nodes"][0]["source_ids"] = []
        self.assert_invalid_in_both(data)

    def test_text_controls_xml_noncharacters_and_valid_unicode_match_runtime(self):
        for value in ("", "   ", "A\tB", "A\nB", "A\x1bB", "A\ufffe", "A\uffff"):
            data = brief()
            data["nodes"][0]["label"] = value
            with self.subTest(value=ascii(value)):
                self.assert_invalid_in_both(data)
        data = brief()
        data["nodes"][0]["detail"] = "Zażółć gęślą jaźń.\n\U0001f680 \U00020000"
        self.validator.validate(data)
        parse_scene(data)
        for value in ("a\r\nb", "a\t b", "a\ufffe", "a\uffff"):
            data["nodes"][0]["detail"] = value
            self.assert_invalid_in_both(data)

    def test_python_retains_graph_geometry_and_stricter_parser_rules(self):
        cases = []
        data = brief()
        data["edges"][0]["to"] = "missing"
        cases.append(data)
        data = brief()
        data["edges"][0]["to"] = "a"
        cases.append(data)
        data = brief()
        data["nodes"][1]["id"] = "a"
        cases.append(data)
        data = brief()
        data["layout"] = "comparison"
        cases.append(data)
        data = brief()
        data["nodes"][0]["source_ids"] = ["missing"]
        cases.append(data)
        data = brief()
        data["nodes"][0]["label"] = "W" * 40
        cases.append(data)
        data = brief()
        data["sources"][0]["url"] = "https://example.com:bad/"
        cases.append(data)
        data = brief()
        data["nodes"][0]["label"] = "A\u202eB"
        cases.append(data)
        data = brief()
        data["nodes"][0]["label"] = "A\ud800B"
        cases.append(data)
        data = brief()
        data["version"] = 1.0
        cases.append(data)
        for index, data in enumerate(cases):
            with self.subTest(case=index):
                self.validator.validate(data)
                with self.assertRaises(SceneError):
                    parse_scene(data)


if __name__ == "__main__":
    unittest.main()
