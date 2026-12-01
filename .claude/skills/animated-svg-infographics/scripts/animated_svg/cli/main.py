"""Single-scene CLI: one validator, one builder, optional browser/media adapters."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

from .. import __version__
from ..core.scene import SceneError, parse_scene, layout_scene
from ..adapters.filesystem import FileArtifactStore
from ..adapters.svg import SvgRenderer, HtmlRenderer
from ..application.build import build_bundle
from ..application.layout import export_layout

SKILL_DIR = Path(__file__).resolve().parents[3]
MAX_INPUT_BYTES = 1_000_000
TEMPLATES = ("living-workflow", "bento-showcase", "trend", "freeform")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SceneError("Duplicate JSON field: " + ascii(key))
        result[key] = value
    return result


def _nonfinite(value):
    raise SceneError("Nonfinite JSON value: " + str(value))


def load_json(path: Path):
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise SceneError("Scene exceeds 1 MB input limit")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object,
                          parse_constant=_nonfinite)
    except json.JSONDecodeError as exc:
        raise SceneError(f"Invalid JSON at {exc.lineno}:{exc.colno}: {exc.msg}") from exc
    except RecursionError as exc:
        raise SceneError("Scene JSON nesting exceeds parser limit") from exc


def parser():
    p = argparse.ArgumentParser(prog="asvg", description="Animated SVG infographic generator")
    p.add_argument("--version", action="version", version=__version__)
    commands = p.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Copy an editable example scene")
    init.add_argument("--template", choices=TEMPLATES, default="living-workflow")
    init.add_argument("--output", type=Path, required=True)
    composer = commands.add_parser("compose", help="Compile a data composition recipe into a canonical scene")
    composer.add_argument("recipe", type=Path)
    composer.add_argument("--out", type=Path, required=True)
    style_pack = commands.add_parser("apply-style", help="Embed a reusable local style pack in a new scene")
    style_pack.add_argument("scene", type=Path)
    style_pack.add_argument("pack", type=Path)
    style_pack.add_argument("--out", type=Path, required=True)
    importer = commands.add_parser("import-svg", help="Convert supported local static SVG to an editable artboard")
    importer.add_argument("svg", type=Path)
    importer.add_argument("--out", type=Path, required=True)
    validate = commands.add_parser("validate", help="Validate a scene and responsive composition")
    validate.add_argument("scene", type=Path)
    validate.add_argument("--json", action="store_true")
    layout = commands.add_parser("layout", help="Print node/edge/panel geometry of a scene as JSON")
    layout.add_argument("scene", type=Path)
    layout.add_argument("--json", action="store_true", help="Accepted for symmetry; output is always JSON")
    build = commands.add_parser("build", help="Build SVG, HTML, and manifest artifacts")
    build.add_argument("scene", type=Path)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--force", action="store_true")
    inspect = commands.add_parser("inspect", help="Optional Chromium validation")
    inspect.add_argument("html", type=Path)
    inspect.add_argument("--out", type=Path, required=True)
    export = commands.add_parser("export", help="Optional trusted local GIF, MP4, WebM or PNG export")
    export.add_argument("html", type=Path)
    export.add_argument("--format", choices=("gif", "mp4", "webm", "png"), default="gif")
    export.add_argument("--out", type=Path, required=True)
    export.add_argument("--fps", type=int, help="Defaults: GIF 12, MP4 30")
    export.add_argument("--width", type=int, help="Defaults: GIF 960, MP4 1280")
    export.add_argument("--hold", type=float, help="Final hold (GIF .8, MP4 1)")
    export.add_argument("--variant", choices=("wide","compact"), default="wide")
    export.add_argument("--time", type=float, help="PNG only: animation time; omitted exports static artwork")
    export.add_argument("--force", action="store_true")
    doctor = commands.add_parser("doctor", help="Report environment without installing dependencies")
    doctor.add_argument("--json", action="store_true")
    return p


def _json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        if args.command == "init":
            example = SKILL_DIR / "assets" / "examples" / (args.template + ".json")
            content = example.read_text(encoding="utf-8")
            parse_scene(json.loads(content))
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(content)
            print(str(args.output.resolve()))
        elif args.command == "compose":
            from ..core.compositions import compose
            source = compose(load_json(args.recipe))
            if args.out.suffix.lower() != ".json":
                raise SceneError("Composition output must be a new .json file")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(_json(source) + "\n")
            print(_json({"status":"composed","file":str(args.out.resolve())}))
        elif args.command == "apply-style":
            from ..core.style import apply_style_pack
            source = apply_style_pack(load_json(args.scene), load_json(args.pack))
            if args.out.suffix.lower() != ".json":
                raise SceneError("Styled output must be a new .json file")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(_json(source) + "\n")
            print(_json({"status":"styled","file":str(args.out.resolve())}))
        elif args.command == "import-svg":
            from ..adapters.svg_import import import_file
            source = import_file(args.svg)
            if args.out.suffix.lower() != ".json":
                raise SceneError("Import output must be a new .json file")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(_json(source) + "\n")
            print(_json({"status":"imported","file":str(args.out.resolve()),"playback":"once",
                         "notes":"Static subset imported; edit object tracks to animate. Visual review required."}))
        elif args.command == "validate":
            scene = parse_scene(load_json(args.scene))
            composition = layout_scene(scene)
            layout_scene(scene, compact=True)
            from ..core.artboard import track_count
            object_tracks = sum(track_count(p.data) for p in scene.panels if p.kind == "artboard")
            report = {"status": "passed", "panels": len(scene.panels), "object_tracks": object_tracks,
                      "animations": len(scene.animations),
                      "canvas": {"width": composition.width, "height": composition.height},
                      "browser": "not_run", "visual_review": "not_run", "factual_support": "not_verified"}
            print(_json(report) if args.json else
                  f"PASS: {len(scene.panels)} panels, {len(scene.animations)} effects; browser and factual review not run")
        elif args.command == "layout":
            print(_json(export_layout(load_json(args.scene))))
        elif args.command == "build":
            result = build_bundle(load_json(args.scene), args.out,
                                  {"static.svg": SvgRenderer(False),
                                   "animated.svg": SvgRenderer(True),
                                   "index.html": HtmlRenderer()},
                                  FileArtifactStore(), overwrite=args.force)
            print(_json({"status": "built", "files": [str(path) for path in result.paths],
                         "browser": result.validation["browser"]["status"],
                         "visual_review": result.validation["visual_review"]["status"]}))
        elif args.command == "inspect":
            from ..adapters.browser import inspect_document
            report = inspect_document(args.html, args.out)
            print(_json(report))
            return {"passed": 0, "failed": 2, "not_run": 3}[report["status"]]
        elif args.command == "export":
            if args.format == "png":
                from ..adapters.png_export import export_png
                if args.fps is not None or args.hold is not None:
                    raise SceneError("PNG does not use FPS or final hold")
                print(_json(export_png(args.html,args.out,max_width=args.width,time=args.time,
                                       variant=args.variant,overwrite=args.force)))
            else:
                if args.time is not None:
                    raise SceneError("--time is only supported for PNG")
                if args.format in ("mp4","webm"):
                    from ..adapters.mp4_export import export_mp4, export_webm
                    export_media = export_mp4 if args.format=="mp4" else export_webm
                    defaults = (30,1280,1.0)
                    extra = {"variant":args.variant}
                else:
                    from ..adapters.gif_export import export_gif as export_media
                    if args.variant!="wide":
                        raise SceneError("GIF currently exports only the wide layout")
                    defaults = (12,960,.8)
                    extra = {}
                fps = defaults[0] if args.fps is None else args.fps
                width = defaults[1] if args.width is None else args.width
                hold = defaults[2] if args.hold is None else args.hold
                print(_json(export_media(args.html,args.out,fps=fps,hold_seconds=hold,
                                         overwrite=args.force,max_width=width,**extra)))
        elif args.command == "doctor":
            report = {"version": __version__, "python": sys.version.split()[0],
                      "core": "available", "runtime_dependencies": "Python standard library only",
                      "playwright": "installed" if importlib.util.find_spec("playwright") else "not_installed",
                      "browser_binary": "not_checked", "network_required_for_build": False}
            print(_json(report) if args.json else "Core available. Optional Playwright: " + report["playwright"])
        return 0
    except (SceneError, OSError, UnicodeError, ValueError) as exc:
        print("asvg: " + str(exc), file=sys.stderr)
        return 2
