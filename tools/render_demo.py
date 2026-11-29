#!/usr/bin/env python3
"""Rebuild a documentation GIF from the real scene, renderer, and HTML player.

Developer tool only: Python + Pillow, Node.js, and Inkscape are required.
This samples player states; it is not a substitute for browser inspection.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude/skills/animated-svg-infographics"
DATASET = {
    "data-motion-target": "motionTarget", "data-arrow-for": "arrowFor",
    "data-edge-label-for": "edgeLabelFor", "data-path-target": "pathTarget",
}
ET.register_namespace("", "http://www.w3.org/2000/svg")


def command(arguments: list[str], **kwargs) -> str:
    return subprocess.run(arguments, check=True, capture_output=True, text=True,
                          **kwargs).stdout.strip()


def sample_states(svg: ET.Element, html: str, fps: int, node: str):
    match = re.search(r'<script id="asvg-data" type="application/json">(.*?)</script>',
                      html, re.S)
    if match is None:
        raise ValueError("Generated HTML has no timeline specification")
    specification = json.loads(match.group(1))
    elements, paths, lengths = [], {}, {}
    for element in svg.iter():
        data = {value: element.attrib[key] for key, value in DATASET.items()
                if key in element.attrib}
        if not data:
            continue
        elements.append({"id": element.attrib["id"], "dataset": data})
        if element.tag.endswith("}path") and "motionTarget" in data:
            path = element.attrib["d"]
            if re.search(r"[^ML\d\s,.+-]", path):
                raise ValueError("Preview supports the renderer's M/L polylines only")
            values = list(map(float, re.findall(r"[-+]?\d+(?:\.\d+)?", path)))
            if len(values) < 4 or len(values) % 2:
                raise ValueError("Generated path has invalid polyline coordinates")
            points = list(zip(values[::2], values[1::2]))
            paths[data["motionTarget"]] = points
            lengths[element.attrib["id"]] = sum(math.dist(a, b) for a, b in
                                                  zip(points, points[1:]))
    duration = specification["durationSeconds"]
    times = [duration] + [index / fps for index in range(round(duration * fps) + 1)]
    request = {"specification": specification, "elements": elements, "paths": paths,
               "times": times, "player": str(SKILL / "assets/player.js")}
    states = json.loads(command([node, str(ROOT / "tools/sample_player.cjs")],
                                input=json.dumps(request)))
    if len(states) != len(times):
        raise ValueError("Player returned an incomplete frame sequence")
    return states, lengths, duration


def render_frame(svg: ET.Element, state: dict, lengths: dict, destination: Path,
                 inkscape: str, width: int) -> Path:
    tree = copy.deepcopy(svg)
    for element in tree.iter():
        item = state.get(element.get("id"))
        if item is None:
            continue
        declarations = []
        for key, value in item["style"].items():
            if key == "transform":
                if value != "none":
                    offset = re.fullmatch(r"translateY\(([-\d.e]+)px\)", value)
                    if offset is None:
                        raise ValueError("Player uses an unsupported preview transform")
                    element.set("transform", "translate(0 " + offset.group(1) + ")")
            elif key == "strokeDashoffset":
                length = lengths[element.attrib["id"]]
                element.attrib.pop("pathLength", None)
                declarations.extend([f"stroke-dasharray:{length}",
                                     f"stroke-dashoffset:{float(value) * length}"])
            else:
                declarations.append(key + ":" + str(value))
        for key, value in item["attributes"].items():
            element.set(key, str(value))
        element.set("style", ";".join(declarations))
    destination.write_text(ET.tostring(tree, encoding="unicode"), encoding="utf-8")
    png = destination.with_suffix(".png")
    command([inkscape, str(destination), "--export-type=png", f"--export-width={width}",
             "--export-filename=" + str(png)])
    return png


def encode_gif(pngs: list[Path], svg_text: str, target: Path, fps: int) -> dict:
    from PIL import Image

    frames = []
    for path in pngs:
        with Image.open(path) as source:
            frames.append(source.convert("RGB"))
    width, height = frames[0].size
    thumbnail = (max(1, width // 2), max(1, height // 2))
    palette_source = Image.new("RGB", (thumbnail[0], thumbnail[1] * 4))
    for row, fraction in enumerate((0, .2, .5, .72)):
        index = round(fraction * (len(frames) - 1))
        palette_source.paste(frames[index].resize(thumbnail), (0, row * thumbnail[1]))
    palette = palette_source.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    colors = list(dict.fromkeys(re.findall(r"#[0-9a-fA-F]{6}", svg_text)))[:32]
    reserved = [int(color[index:index + 2], 16) for color in colors for index in (1, 3, 5)]
    palette.putpalette(reserved + palette.getpalette()[:768 - len(reserved)])
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    delays = [800] + [1000 // fps] * (len(indexed) - 2) + [1600]
    indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=delays,
                    loop=0, optimize=True, disposal=1)
    distinct, duration = set(), 0
    with Image.open(target) as result:
        for index in range(result.n_frames):
            result.seek(index)
            duration += result.info.get("duration", 0)
            distinct.add(hashlib.sha256(result.convert("RGB").tobytes()).hexdigest())
        if result.size != (width, height) or duration != sum(delays) or len(distinct) < 2:
            raise ValueError("Encoded preview lost dimensions, timing, or animation")
        return {"width": width, "height": height, "frames": result.n_frames,
                "distinct_frames": len(distinct), "duration_ms": duration,
                "bytes": target.stat().st_size, "loop": result.info.get("loop")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", choices=("process", "architecture", "comparison", "polish"),
                        default="process")
    parser.add_argument("--docs-dir", type=Path, default=ROOT / "docs",
                        help="Output root containing examples/ and images/ (default: repo docs)")
    parser.add_argument("--force", action="store_true", help="Regenerate an existing managed example")
    args = parser.parse_args()
    node, inkscape = shutil.which("node"), shutil.which("inkscape")
    if node is None or inkscape is None:
        parser.error("Documentation generation requires Node.js and Inkscape on PATH")
    try:
        importlib.metadata.version("Pillow")
    except importlib.metadata.PackageNotFoundError:
        parser.error("Documentation generation requires Pillow (see requirements-dev.txt)")
    docs = args.docs_dir.resolve()
    example = docs / "examples" / args.template
    images = docs / "images"
    images.mkdir(parents=True, exist_ok=True)
    gif = images / f"{args.template}-animation.gif"
    overview = images / f"{args.template}.svg"
    report_path = images / f"{args.template}-preview.json"
    if not args.force and any(path.exists() for path in (gif, overview, report_path)):
        parser.error("Preview already exists; use --force for intentional regeneration")
    fixture = SKILL / "assets/examples" / f"{args.template}.json"
    build = [sys.executable, str(SKILL / "scripts/asvg.py"), "build", str(fixture),
             "--out", str(example)]
    if args.force:
        build.append("--force")
    command(build)
    svg_text = (example / "static.svg").read_text(encoding="utf-8")
    svg = ET.fromstring(svg_text)
    html = (example / "index.html").read_text(encoding="utf-8")
    fps = 25  # An exact 40 ms GIF delay; no timestamp quantization drift.
    states, lengths, scene_duration = sample_states(svg, html, fps, node)
    width = 1120
    with tempfile.TemporaryDirectory(prefix="asvg-preview-") as temporary:
        work = Path(temporary)
        def draw(index: int) -> Path:
            return render_frame(svg, states[index], lengths, work / f"frame-{index:03d}.svg",
                                inkscape, width)
        with ThreadPoolExecutor(max_workers=4) as pool:
            pngs = list(pool.map(draw, range(len(states))))
        candidate = work / "preview.gif"
        report = encode_gif(pngs, svg_text, candidate, fps)
        shutil.copyfile(candidate, gif)
    shutil.copyfile(example / "static.svg", overview)
    source_files = {"scene.json": example / "scene.json", "static.svg": example / "static.svg",
                    "index.html": example / "index.html", "player.js": SKILL / "assets/player.js",
                    "render_demo.py": Path(__file__),
                    "sample_player.cjs": ROOT / "tools/sample_player.cjs"}
    report.update({"method": "production player sampled in a DOM adapter; Inkscape rasterization",
                   "browser_inspection": "not_performed_by_this_tool", "fps": fps,
                   "scene_duration_seconds": scene_duration,
                   "tools": {"node": command([node, "--version"]),
                             "inkscape": command([inkscape, "--version"]),
                             "Pillow": importlib.metadata.version("Pillow")},
                   "input_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest()
                                    for name, path in source_files.items()},
                   "gif_sha256": hashlib.sha256(gif.read_bytes()).hexdigest()})
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"gif": str(gif), "report": str(report_path), **report}, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        detail = error.stderr.strip() if isinstance(error, subprocess.CalledProcessError) else str(error)
        print("Preview failed: " + detail, file=sys.stderr)
        raise SystemExit(2)
