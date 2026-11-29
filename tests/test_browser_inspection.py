"""Regression tests for production inspection rules; synthetic measurements are not browser QA."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.support import SKILL
from animated_svg.adapters import browser
from animated_svg.adapters.browser_checks import (animation_issues, geometry_issues, inventory_issues,
                                                   motion_issues, seek_issues, state_issues)
from animated_svg.adapters.presentation import translations


def rectangle(left, top, right, bottom):
    return {"left": left, "top": top, "right": right, "bottom": bottom}


def expected_scene(edges=True):
    return {"title": "A measured scene", "nodes": {
        "first": {"label": "First", "detail": ""}, "last": {"label": "Last", "detail": ""}},
        "edges": ["edge-link"] if edges else [],
        "targets": ["node-first", "node-last"] + (["edge-link", "pulse-link"] if edges else []),
        "labels": {"edge-link": "Send"} if edges else {}}


def observation(edges=True):
    nodes = [{"id": identifier, "box": rectangle(x, 100, x + 200, 200), "texts": [
        {"role": "label", "text": title, "bounds": rectangle(x + 20, 120, x + 100, 145)}]}
        for identifier, title, x in (("first", "First", 20), ("last", "Last", 380))]
    targets = [{"target": target, "opacity": 0 if target.startswith("pulse-") else 1,
                "dash": 0, "transform": "none", "x": 300, "y": 150, "rendered": True}
               for target in expected_scene(edges)["targets"]]
    root = {"variant": "wide", "bounds": rectangle(0, 0, 600, 400), "nodes": nodes,
            "titles": [{"text": "A measured scene", "bounds": rectangle(20, 20, 500, 60)}],
            "edges": ["edge-link"] if edges else [], "targets": targets,
            "labels": [{"target": "edge-link", "text": "Send", "bounds": rectangle(260, 125, 340, 150)}] if edges else []}
    animations = [{"target": target, "iterations": 1, "delay": 0, "duration": 500}
                  for target in expected_scene(edges)["targets"]]
    return {"variants": [root], "horizontal_overflow": False, "animations": animations}


class InspectionRuleTests(unittest.TestCase):
    def test_complete_scene_and_comparison_without_edges_are_valid(self):
        for edges in (True, False):
            with self.subTest(edges=edges):
                measured, expected = observation(edges), expected_scene(edges)
                self.assertEqual(inventory_issues(measured, expected, "wide"), [])
                self.assertEqual(geometry_issues(measured, expected, "wide"), [])
                self.assertEqual(state_issues(measured, expected, "wide", "final"), [])
                self.assertEqual(animation_issues(measured, expected, 4), [])

    def test_missing_nodes_edges_and_targets_are_rejected_by_real_rules(self):
        cases = (("nodes", "Missing nodes: first"), ("edges", "Missing edges: edge-link"),
                 ("targets", "Missing motion targets: node-first"))
        for field, diagnostic in cases:
            with self.subTest(field=field):
                measured = observation()
                measured["variants"][0][field].pop(0)
                for check in (inventory_issues, geometry_issues):
                    self.assertIn(diagnostic, check(measured, expected_scene(), "wide"))
                self.assertIn(diagnostic, state_issues(measured, expected_scene(), "wide", "final"))
                self.assertIn(diagnostic, seek_issues(measured, measured, expected_scene(), "wide"))

    def test_missing_pulse_does_not_remove_the_motion_requirement(self):
        measured = observation()
        measured["variants"][0]["targets"].pop()
        self.assertTrue(any("pulse-link" in issue for issue in
                            motion_issues(measured, measured, expected_scene(), "wide", "pulse-link")))

    def test_empty_observations_and_wrong_active_variant_never_pass(self):
        measured = {"variants": [], "animations": [], "horizontal_overflow": False}
        expected = expected_scene(False)
        self.assertTrue(inventory_issues(measured, expected, "wide"))
        self.assertTrue(geometry_issues(measured, expected, "wide"))
        self.assertTrue(state_issues(measured, expected, "wide", "initial"))
        self.assertTrue(state_issues(measured, expected, "wide", "final"))
        self.assertTrue(seek_issues(measured, measured, expected, "wide"))
        self.assertTrue(animation_issues(measured, expected, 4))
        self.assertTrue(inventory_issues(observation(), expected_scene(), "compact"))

    def test_duplicate_ids_are_not_hidden_by_set_comparison(self):
        measured = observation()
        measured["variants"][0]["targets"].append(copy.deepcopy(measured["variants"][0]["targets"][0]))
        self.assertIn("Unexpected or duplicate motion targets: node-first",
                      inventory_issues(measured, expected_scene(), "wide"))

    def test_visible_but_frozen_token_fails_motion_independently_of_seek(self):
        first = observation()
        first["variants"][0]["targets"][-1]["opacity"] = 1
        second = copy.deepcopy(first)
        self.assertEqual(seek_issues(first, second, expected_scene(), "wide"), [])
        issues = motion_issues(first, second, expected_scene(), "wide", "pulse-link")
        self.assertTrue(any("did not move" in issue for issue in issues))
        second["variants"][0]["targets"][-1]["x"] = 340
        self.assertEqual(motion_issues(first, second, expected_scene(), "wide", "pulse-link"), [])
        second["variants"][0]["targets"][-1]["opacity"] = 0
        self.assertTrue(motion_issues(first, second, expected_scene(), "wide", "pulse-link"))

    def test_title_edge_label_node_bounds_and_collision_are_measured(self):
        cases = (
            (lambda root: root["titles"][0].update(bounds=rectangle(20, 20, 640, 60)), "Title outside SVG canvas"),
            (lambda root: root["labels"][0].update(bounds=rectangle(260, 125, 640, 150)), "edge label outside"),
            (lambda root: root["labels"][0].update(bounds=rectangle(200, 125, 280, 150)), "edge label overlaps node"),
            (lambda root: root["nodes"][0].update(box=rectangle(-20, 100, 220, 200)), "node outside SVG canvas"),
            (lambda root: root["nodes"][0]["texts"].clear(), "missing or unexpected label text"),
        )
        for mutate, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                measured = observation()
                mutate(measured["variants"][0])
                self.assertTrue(any(diagnostic in issue for issue in geometry_issues(measured, expected_scene(), "wide")))

    def test_missing_animation_and_infinite_animation_fail(self):
        measured = observation()
        measured["animations"].pop()
        self.assertIn("Missing animated motion targets: pulse-link", animation_issues(measured, expected_scene(), 4))
        measured = observation()
        measured["animations"][0]["iterations"] = None
        self.assertTrue(animation_issues(measured, expected_scene(), 4))


class InspectionReportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.html = self.root / "index.html"
        self.html.write_text("<!doctype html><title>Fixture</title>", encoding="utf-8")
        (self.root / "animated.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        (self.root / "scene.json").write_text(json.dumps({"version": 1, "title": "Fixture", "nodes": [
            {"id": "one", "label": "One"}]}), encoding="utf-8")
        (self.root / "manifest.json").write_text(json.dumps({"generator": "animated-svg-infographics",
            "version": "fixture-version", "format_version": 1}), encoding="utf-8")
        (self.root / "validation.json").write_text('structural evidence must remain unchanged\n', encoding="utf-8")

    def inspect_without_dependency(self, directory):
        with patch.dict(sys.modules, {"playwright.sync_api": None}):
            return browser.inspect_document(self.html, self.root / directory)

    def test_not_run_identifies_all_actual_bytes_and_does_not_backfill_validation(self):
        report = self.inspect_without_dependency("qa")
        self.assertEqual(report["status"], "not_run")
        self.assertEqual(report["visual_review"]["status"], "not_run")
        self.assertEqual(report["checks"], [])
        self.assertEqual(report["frames"], [])
        self.assertEqual(set(report["inputs"]), {"index.html", "animated.svg", "scene.json", "manifest.json"})
        for name, identity in report["inputs"].items():
            actual = (self.root / name).read_bytes()
            self.assertEqual(identity, {"sha256": hashlib.sha256(actual).hexdigest(), "bytes": len(actual)})
        self.assertEqual(report["build"]["version"], "fixture-version")
        self.assertGreaterEqual(report["inspector"]["version"], 1)
        self.assertEqual(report["input_integrity"]["status"], "passed")
        self.assertEqual((self.root / "validation.json").read_text(), 'structural evidence must remain unchanged\n')
        self.assertEqual(json.loads((self.root / "qa/browser-report.json").read_bytes()), report)

    def test_one_byte_change_is_identified_for_each_input(self):
        previous = self.inspect_without_dependency("qa-first")
        for index, name in enumerate(previous["inputs"]):
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(path.read_bytes() + b" ")
                current = self.inspect_without_dependency(f"qa-{index}")
                self.assertEqual(current["status"], "not_run")
                self.assertNotEqual(previous["inputs"][name]["sha256"], current["inputs"][name]["sha256"])

    def test_change_during_unavailable_browser_start_keeps_not_run_and_reports_mismatch(self):
        def launch():
            self.html.write_bytes(self.html.read_bytes() + b" ")
            raise RuntimeError("Deliberately unavailable test browser")

        class Context:
            def __enter__(self):
                return SimpleNamespace(chromium=SimpleNamespace(launch=launch))

            def __exit__(self, *_args):
                return False

        with patch.dict(sys.modules, {"playwright.sync_api": SimpleNamespace(sync_playwright=Context)}):
            report = browser.inspect_document(self.html, self.root / "qa")
        self.assertEqual(report["status"], "not_run")
        self.assertIn("could not start", report["reason"])
        self.assertEqual(report["input_integrity"]["status"], "failed")
        self.assertEqual(report["input_integrity"]["changed"], ["index.html"])

    def test_input_change_invalidates_a_successful_measurement_report(self):
        report = self.inspect_without_dependency("qa")
        report["status"] = "passed"  # Simulate completed measurement, not a browser execution.
        (self.root / "animated.svg").write_bytes(b"changed")
        paths = {name: self.root / name for name in report["inputs"]}
        browser._save_report(self.root / "qa", report, paths)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["input_integrity"]["changed"], ["animated.svg"])


class PlayerControlRegressionTests(unittest.TestCase):
    def test_play_name_tracks_end_middle_and_overview_in_production_player(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node is optional and unavailable")
        result = subprocess.run([node, str(Path(__file__).with_name("fixtures") / "player_labels.js"),
                                 str(SKILL / "assets/player.js"), json.dumps(translations("en"))],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
