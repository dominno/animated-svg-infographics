"""Optional trusted bundle -> GIF adapter (Chromium + Pillow), not a runtime dependency."""
from __future__ import annotations

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import math
import os
import shutil
import tempfile

from ..core.contracts import FORMAT_VERSION, GENERATOR
from ..core.scene import SceneError, parse_scene, layout_scene
from .svg import HtmlRenderer

_MAX_HTML = 8_000_000
_MAX_MANIFEST = 100_000
_MAX_SCENE = 1_000_000
_MAX_FRAME_PIXELS = 80_000_000


def _read_bounded(path: Path, limit: int) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise SceneError("GIF export requires a regular generated file within size limits: " + path.name)
    return path.read_bytes()


def _trusted_html(html: Path) -> bytes:
    """Recreate the exact installed HTML before allowing any JavaScript execution."""
    html = Path(html)
    if html.name != "index.html":
        raise SceneError("Expected generated index.html inside its bundle directory")
    html_bytes = _read_bounded(html, _MAX_HTML)
    scene_bytes = _read_bounded(html.parent / "scene.json", _MAX_SCENE)
    manifest_bytes = _read_bounded(html.parent / "manifest.json", _MAX_MANIFEST)
    try:
        manifest = json.loads(manifest_bytes)
        if (type(manifest["format_version"]) is not int
                or manifest["format_version"] != FORMAT_VERSION
                or manifest["generator"] != GENERATOR):
            raise SceneError("Unrecognized generated manifest format")
        artifacts = manifest["artifacts"]
        if not isinstance(artifacts, list) or len({item["path"] for item in artifacts}) != len(artifacts):
            raise SceneError("Malformed or duplicate artifact entries")
        by_name = {item["path"]: item for item in artifacts}
        for name, raw in (("index.html", html_bytes), ("scene.json", scene_bytes)):
            record = by_name[name]
            if record["sha256"] != sha256(raw).hexdigest() or type(record["bytes"]) is not int or record["bytes"] != len(raw):
                raise SceneError("Bundle hash/size mismatch: " + name)
        if manifest["scene_sha256"] != sha256(scene_bytes).hexdigest():
            raise SceneError("Bundle scene hash mismatch")
        scene = parse_scene(json.loads(scene_bytes))
        layout_scene(scene, compact=True)
        rendered = HtmlRenderer().render(layout_scene(scene)).encode("utf-8")
    except SceneError:
        raise
    except (ValueError, KeyError, TypeError, UnicodeError, IndexError, AttributeError, RecursionError) as exc:
        raise SceneError("GIF export requires an intact generated scene and manifest") from exc
    if rendered != html_bytes:
        raise SceneError("HTML does not match the installed trusted player; rebuild the bundle")
    return html_bytes


def _frame_delays(count: int, fps: int, hold_seconds: float) -> list[int]:
    boundaries = [round(index * 100 / fps) for index in range(count + 1)]
    durations = [(boundaries[i + 1] - boundaries[i]) * 10 for i in range(count)]
    durations[-1] += round(hold_seconds * 100) * 10
    return durations


def export_gif(html: Path, destination: Path, fps: int = 12, hold_seconds: float = .8,
               overwrite: bool = False, max_width: int = 960):
    if type(fps) is not int or not 1 <= fps <= 30:
        raise SceneError("GIF fps must be an integer from 1 to 30")
    if (type(hold_seconds) not in (int, float) or not math.isfinite(hold_seconds)
            or not 0 <= hold_seconds <= 5):
        raise SceneError("GIF hold must be 0–5 seconds")
    if type(max_width) is not int or not 320 <= max_width <= 3840:
        raise SceneError("GIF width must be an integer from 320 to 3840")
    if destination.suffix.lower() != ".gif":
        raise SceneError("GIF destination must end in .gif")
    if destination.exists() and not overwrite:
        raise SceneError("Output exists: use --force to replace it")
    if destination.resolve() == html.resolve():
        raise SceneError("GIF destination cannot be the HTML input")
    source = _trusted_html(html)
    try:
        from PIL import Image
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SceneError("GIF requires optional Pillow and Playwright") from exc
    frames = []
    binary = os.environ.get("ASVG_CHROMIUM_EXECUTABLE") or shutil.which("chromium") or shutil.which("google-chrome")
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, **({"executable_path": binary} if binary else {}))
            try:
                page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
                page.route("**/*", lambda route: route.abort())
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.set_content(source.decode("utf-8"), wait_until="load")
                page.evaluate("document.fonts.ready")
                duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
                if (type(duration) not in (int, float) or not math.isfinite(duration)
                        or not 2 <= duration <= 12):
                    raise SceneError("Unexpected HTML animation duration")
                svg = page.locator(".asvg-wide .asvg-bento-svg")
                if svg.count() != 1 or not svg.is_visible():
                    raise SceneError("Expected visible generated SVG")
                dimensions = svg.bounding_box()
                if not dimensions or dimensions["width"] <= 0 or dimensions["height"] <= 0:
                    raise SceneError("Invalid SVG bounds")
                scale = min(1.0, max_width / dimensions["width"])
                expected = (max(1, round(dimensions["width"] * scale)),
                            max(1, round(dimensions["height"] * scale)))
                count = max(2, math.ceil(duration * fps) + 1)
                if count * expected[0] * expected[1] > _MAX_FRAME_PIXELS:
                    raise SceneError("GIF exceeds frame memory budget: reduce fps or --width")
                for index in range(count):
                    seconds = min(duration, index / fps)
                    page.evaluate("time => window.infographic.renderAt(time)", seconds)
                    with Image.open(BytesIO(svg.screenshot(animations="allow"))) as img:
                        frame = img.convert("RGB")
                        if frame.size != expected:
                            frame = frame.resize(expected, Image.Resampling.LANCZOS)
                        frames.append(frame)
                if errors:
                    raise SceneError("Player JavaScript error: " + errors[0])
            finally:
                browser.close()
    except SceneError:
        raise
    except Exception as exc:
        raise SceneError("GIF browser export failed: " + str(exc)) from exc
    # One stable palette minimizes color flicker between frames.
    source_palette = Image.new("RGB", (frames[0].width, 318))
    for i, frame in enumerate((frames[0], frames[len(frames)//2], frames[-1])):
        source_palette.paste(frame.resize((source_palette.width, 106)), (0, i*106))
    palette = source_palette.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    delays = _frame_delays(len(indexed), fps, hold_seconds)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".asvg-gif-", suffix=".gif", dir=destination.parent)
    os.close(fd)
    try:
        indexed[0].save(temporary, format="GIF", save_all=True, append_images=indexed[1:],
                        duration=delays, loop=0, disposal=2, optimize=True)
        with Image.open(temporary) as image:
            if image.format != "GIF" or image.n_frames < 2 or image.size != frames[0].size:
                raise SceneError("GIF encoding produced invalid output")
            encoded_count = image.n_frames
            actual_duration = 0
            for i in range(encoded_count):
                image.seek(i)
                actual_duration += image.info.get("duration", 0)
        if abs(actual_duration - sum(delays)) > 20:
            raise SceneError("GIF encoded duration drifted from sample times")
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    result = destination.read_bytes()
    return {"status": "exported", "format": "gif", "file": str(destination.resolve()),
            "source_sha256": sha256(source).hexdigest(), "sha256": sha256(result).hexdigest(),
            "bytes": len(result), "sampled_frames": len(frames), "encoded_frames": encoded_count,
            "duration_ms": actual_duration, "width": frames[0].width, "height": frames[0].height,
            "browser": "chromium", "visual_review": "not_run"}
