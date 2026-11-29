"""Small CLI: parse arguments, connect ports, and report actual outcomes."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path
from .. import __version__
from ..adapters.filesystem import FileArtifactStore
from ..adapters.html import HtmlRenderer
from ..adapters.svg import SvgRenderer
from ..application.build import build_bundle, json_text
from ..core.layout import layout_scene
from ..core.models import SceneError
from ..core.v2_scene import parse_v2, layout_v2, SceneV2Error
from ..core.validation import parse_scene

SKILL_DIR = Path(__file__).resolve().parents[3]
MAX_INPUT_BYTES = 1_000_000


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SceneError(f"Duplicate JSON field: {key!a}")
        result[key] = value
    return result


def _nonfinite_number(value):
    raise SceneError(f"Nonfinite JSON number: {value}")


def load_json(path: Path) -> dict:
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise SceneError("Scene JSON exceeds the 1 MB input limit")
    content = path.read_text(encoding="utf-8")
    if len(content.encode("utf-8")) > MAX_INPUT_BYTES:
        raise SceneError("Scene JSON exceeds the 1 MB input limit")
    try:
        return json.loads(content, object_pairs_hook=_unique_object,
                          parse_constant=_nonfinite_number)
    except json.JSONDecodeError as exc:
        raise SceneError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc
    except SceneError:
        raise
    except RecursionError as exc:
        raise SceneError("Scene JSON nesting exceeds the parser limit") from exc
    except ValueError as exc:
        raise SceneError(f"Invalid JSON value: {exc}") from exc


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="asvg", description="Build portable animated SVG infographics")
    result.add_argument("--version", action="version", version=__version__)
    commands = result.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Copy an editable scene example")
    init.add_argument("--template", choices=["process", "architecture", "comparison", "polish", "bento", "trend", "bento-showcase"], default="process")
    init.add_argument("--output", type=Path, required=True)
    validate = commands.add_parser("validate", help="Validate scene, references, and layout")
    validate.add_argument("scene", type=Path)
    validate.add_argument("--json", action="store_true")
    build = commands.add_parser("build", help="Create SVGs, interactive HTML, and evidence manifests")
    build.add_argument("scene", type=Path)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--force", action="store_true", help="Replace only a recognized managed bundle")
    inspect = commands.add_parser("inspect", help="Optional real-browser checks and frame captures")
    inspect.add_argument("html", type=Path)
    inspect.add_argument("--out", type=Path, required=True)
    export = commands.add_parser("export", help="Export trusted generated HTML to a looping GIF (optional dependencies)")
    export.add_argument("html", type=Path)
    export.add_argument("--format", choices=["gif"], default="gif")
    export.add_argument("--out", type=Path, required=True)
    export.add_argument("--fps", type=int, default=12)
    export.add_argument("--width", type=int, default=960, help="Maximum GIF width; full-resolution SVG is unchanged")
    export.add_argument("--hold", type=float, default=0.8, help="Final overview hold in seconds")
    export.add_argument("--force", action="store_true", help="Replace an existing GIF")
    doctor = commands.add_parser("doctor", help="Report core and optional browser requirements")
    doctor.add_argument("--json", action="store_true")
    return result


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "init":
            example = SKILL_DIR / "assets" / "examples" / (args.template + ".json")
            content = example.read_text(encoding="utf-8")
            data = json.loads(content)
            parse_v2(data) if args.template in ("bento", "trend", "bento-showcase") else parse_scene(data)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(content)
            print(str(args.output.resolve()))
        elif args.command == "validate":
            data = load_json(args.scene)
            if isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 2:
                scene = parse_v2(data)
                layout = layout_v2(scene)
                report = {"status": "passed", "scene_version": 2, "panels": len(scene.panels),
                          "animations": len(scene.animations),
                          "canvas": {"width": layout.width, "height": layout.height},
                          "factual_support": "not_verified", "visual_review": "not_run"}
                print(json_text(report).rstrip() if args.json else
                      f"PASS bento scene: {len(scene.panels)} panels, {len(scene.animations)} effects; browser and factual review not run")
            else:
                scene = parse_scene(data)
                layout = layout_scene(scene)
                layout_scene(scene, compact=True)
                report = {"status": "passed", "nodes": len(scene.nodes), "edges": len(scene.edges),
                          "canvas": {"width": layout.width, "height": layout.height},
                          "factual_support": "not_verified", "visual_review": "not_run"}
                print(json_text(report).rstrip() if args.json else
                      f"PASS scene and layout: {len(scene.nodes)} nodes, {len(scene.edges)} edges; factual support and rendered appearance not verified")
        elif args.command == "build":
            data = load_json(args.scene)
            if isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 2:
                from ..adapters.v2_svg import BentoSvgRenderer, BentoHtmlRenderer
                from ..application.v2_build import build_v2_bundle
                result = build_v2_bundle(data, args.out,
                                         {"static.svg": BentoSvgRenderer(animated=False),
                                          "animated.svg": BentoSvgRenderer(animated=True),
                                          "index.html": BentoHtmlRenderer()},
                                         FileArtifactStore(), overwrite=args.force)
            else:
                result = build_bundle(data, args.out,
                                      {"static.svg": SvgRenderer(animated=False),
                                       "animated.svg": SvgRenderer(animated=True),
                                       "index.html": HtmlRenderer()},
                                      FileArtifactStore(), overwrite=args.force)
            print(json_text({"status": "built", "files": [str(path) for path in result.paths],
                             "browser": result.validation["browser"]["status"],
                             "visual_review": result.validation["visual_review"]["status"]}).rstrip())
        elif args.command == "inspect":
            data = load_json(args.html.parent / "scene.json")
            if isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 2:
                from ..adapters.browser_v2 import inspect_v2
                report = inspect_v2(args.html, args.out)
            else:
                from ..adapters.browser import inspect_document
                report = inspect_document(args.html, args.out)
            print(json_text(report).rstrip())
            return {"passed": 0, "failed": 2, "not_run": 3}[report["status"]]
        elif args.command == "export":
            from ..adapters.gif_export import export_gif
            result = export_gif(args.html, args.out, fps=args.fps,
                                hold_seconds=args.hold, overwrite=args.force,
                                max_width=args.width)
            print(json_text(result).rstrip())
        elif args.command == "doctor":
            report = {"version": __version__, "python": sys.version.split()[0], "core": "available",
                      "runtime_dependencies": "Python standard library only",
                      "playwright": "installed" if importlib.util.find_spec("playwright") else "not_installed",
                      "browser_binary": "not_checked", "network_required_for_build": False}
            print(json_text(report).rstrip() if args.json else
                  "Core available (Python standard library). Optional Playwright: " + report["playwright"] +
                  ". Browser binary is checked by inspect; no packages are installed automatically.")
        return 0
    except (SceneError, SceneV2Error, OSError, UnicodeError) as exc:
        print(f"asvg: {exc}", file=sys.stderr)
        return 2
