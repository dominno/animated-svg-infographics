"""Optional adapter: export a trusted generated HTML player to looping GIF.

Playwright and Pillow are imported only when export is requested. Core validation,
SVG rendering, and HTML building retain their stdlib-only runtime.
"""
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
from ..core.layout import layout_scene
from ..core.models import SceneError
from ..core.timeline import build_timeline
from ..core.validation import parse_scene
from .html import HtmlRenderer

_MAX_HTML_BYTES = 8_000_000
_MAX_MANIFEST_BYTES = 100_000
_MAX_SCENE_BYTES = 1_000_000
_MAX_TOTAL_FRAME_PIXELS = 80_000_000


def _read_bounded(path: Path, limit: int) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise SceneError("GIF export requires a regular generated file within size limits: " + path.name)
    return path.read_bytes()


def _trusted_html(html: Path) -> bytes:
    """Verify identities and actual rendered content; hashes alone are not authorization."""
    if html.name != "index.html":
        raise SceneError("GIF export requires generated index.html inside its bundle directory")
    html_bytes = _read_bounded(html, _MAX_HTML_BYTES)
    scene_bytes = _read_bounded(html.parent / "scene.json", _MAX_SCENE_BYTES)
    manifest_bytes = _read_bounded(html.parent / "manifest.json", _MAX_MANIFEST_BYTES)
    try:
        manifest = json.loads(manifest_bytes)
        if (type(manifest["format_version"]) is not int
                or manifest["format_version"] != FORMAT_VERSION
                or manifest["generator"] != GENERATOR):
            raise SceneError("GIF export requires a recognized generated bundle manifest")
        artifacts = manifest["artifacts"]
        if (not isinstance(artifacts, list)
                or len({item["path"] for item in artifacts}) != len(artifacts)):
            raise SceneError("GIF bundle manifest contains duplicate artifact names")
        by_name = {item["path"]: item for item in artifacts}
        for name, content in (("index.html", html_bytes), ("scene.json", scene_bytes)):
            record = by_name[name]
            if (record["sha256"] != sha256(content).hexdigest()
                    or type(record["bytes"]) is not int
                    or record["bytes"] != len(content)):
                raise SceneError("GIF bundle artifact hash/size mismatch: " + name)
        if manifest["scene_sha256"] != sha256(scene_bytes).hexdigest():
            raise SceneError("GIF bundle scene hash mismatch")
        data = json.loads(scene_bytes)
        if isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 2:
            from ..core.v2_scene import parse_v2, layout_v2
            from .v2_svg import BentoHtmlRenderer
            scene = parse_v2(data)
            composition = layout_v2(scene)
            layout_v2(scene, compact=True)
            rendered = BentoHtmlRenderer().render(composition).encode("utf-8")
        else:
            scene = parse_scene(data)
            composition = layout_scene(scene)
            layout_scene(scene, compact=True)
            rendered = HtmlRenderer().render(composition, build_timeline(composition)).encode("utf-8")
    except SceneError:
        raise
    except (ValueError, KeyError, TypeError, UnicodeError, IndexError, AttributeError,
            RecursionError) as exc:
        raise SceneError("GIF export requires an intact generated scene and manifest") from exc
    if rendered != html_bytes:
        raise SceneError("HTML does not match the installed trusted player; rebuild the bundle")
    return html_bytes


def _gif_frame_delays(frame_count: int, fps: int, hold_seconds: float) -> list[int]:
    """Quantize cumulative sample time, avoiding drift from fixed 10-ms GIF ticks.

    The final sampled overview remains visible for one frame interval plus the
    requested hold. The number of encoded frames may be lower if Pillow merges
    identical frames, but decoded duration must remain unchanged.
    """
    if frame_count < 2 or not 1 <= fps <= 30:
        raise SceneError("GIF frame timing requires at least two frames and valid fps")
    tick_bounds = [round(index * 100 / fps) for index in range(frame_count + 1)]
    durations = [(tick_bounds[i + 1] - tick_bounds[i]) * 10
                 for i in range(frame_count)]
    if any(delay < 20 for delay in durations):
        raise SceneError("GIF frame timing is below the supported browser minimum")
    durations[-1] += round(hold_seconds * 100) * 10
    return durations


def export_gif(html: Path, destination: Path, fps: int = 12, hold_seconds: float = 0.8,
               overwrite: bool = False, max_width: int = 960) -> dict:
    if type(fps) is not int or not 1 <= fps <= 30:
        raise SceneError("GIF fps must be an integer from 1 to 30")
    if (isinstance(hold_seconds, bool) or not isinstance(hold_seconds, (int, float))
            or not math.isfinite(hold_seconds) or not 0 <= hold_seconds <= 5):
        raise SceneError("GIF hold must be a number from 0 to 5 seconds")
    if type(max_width) is not int or not 320 <= max_width <= 3840:
        raise SceneError("GIF maximum width must be an integer from 320 to 3840")
    if destination.suffix.lower() != ".gif":
        raise SceneError("GIF destination must end with .gif")
    if destination.exists() and not overwrite:
        raise SceneError("GIF output already exists; pass --force to replace it")
    if destination.resolve() == html.resolve():
        raise SceneError("GIF destination cannot be the HTML input")
    # Preflight without importing optional browser dependencies or executing JS.
    html_bytes = _trusted_html(html)
    try:
        from PIL import Image
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SceneError("GIF export requires optional Pillow and Playwright; install with pip") from exc

    frames = []
    browser_path = (os.environ.get("ASVG_CHROMIUM_EXECUTABLE") or
                    shutil.which("chromium") or shutil.which("google-chrome"))
    try:
        with sync_playwright() as playwright:
            launch = {"headless": True}
            if browser_path:
                launch["executable_path"] = browser_path
            browser = playwright.chromium.launch(**launch)
            try:
                page = browser.new_page(viewport={"width": 1440, "height": 1100},
                                        device_scale_factor=1)
                # A verified bundle is self-contained; no external request is needed.
                page.route("**/*", lambda route: route.abort())
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.set_content(html_bytes.decode("utf-8"), wait_until="load")
                page.evaluate("document.fonts.ready")
                if errors:
                    raise SceneError("GIF player JavaScript failed: " + errors[0])
                duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
                if (isinstance(duration, bool) or not isinstance(duration, (int, float))
                        or not math.isfinite(duration) or not 0 < duration <= 12):
                    raise SceneError("HTML player has no valid finite timeline")
                svg = page.locator(".asvg-wide svg")
                if svg.count() != 1 or not svg.is_visible():
                    raise SceneError("Expected one visible wide asvg SVG in the generated player")
                dimensions = svg.bounding_box()
                if not dimensions or dimensions["width"] <= 0 or dimensions["height"] <= 0:
                    raise SceneError("GIF scene has invalid SVG dimensions")
                count = max(2, int(math.ceil(duration * fps)) + 1)
                scale = min(1.0, max_width / dimensions["width"])
                target_width = max(1, round(dimensions["width"] * scale))
                target_height = max(1, round(dimensions["height"] * scale))
                if count * target_width * target_height > _MAX_TOTAL_FRAME_PIXELS:
                    raise SceneError("GIF exceeds safe frame memory budget; reduce fps or --width")
                for index in range(count):
                    seconds = min(duration, index / fps)
                    page.evaluate("seconds => window.infographic.renderAt(seconds)", seconds)
                    # Preserve explicitly seeked CSS animations in Scene v2.
                    with Image.open(BytesIO(svg.screenshot(animations="allow"))) as image:
                        frame = image.convert("RGB")
                        if frame.size != (target_width, target_height):
                            frame = frame.resize((target_width, target_height), Image.Resampling.LANCZOS)
                        frames.append(frame)
                if errors:
                    raise SceneError("GIF player JavaScript failed: " + errors[0])
            finally:
                browser.close()
    except SceneError:
        raise
    except Exception as exc:
        raise SceneError("GIF browser export failed: " + str(exc)) from exc

    # Shared palette avoids color shifts between frames.
    palette_source = Image.new("RGB", (frames[0].width, 318))
    for index, frame in enumerate((frames[0], frames[len(frames) // 2], frames[-1])):
        palette_source.paste(frame.resize((palette_source.width, 106)), (0, index * 106))
    palette = palette_source.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    durations = _gif_frame_delays(len(indexed), fps, hold_seconds)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, tempname = tempfile.mkstemp(prefix=".asvg-gif-", suffix=".gif", dir=destination.parent)
    os.close(fd)
    try:
        indexed[0].save(tempname, format="GIF", save_all=True, append_images=indexed[1:],
                        duration=durations, loop=0, disposal=2, optimize=True)
        with Image.open(tempname) as decoded:
            if decoded.format != "GIF" or decoded.n_frames < 2 or decoded.size != frames[0].size:
                raise SceneError("GIF encoding produced an invalid or static preview")
            encoded_frames = decoded.n_frames
            actual_duration = 0
            for index in range(decoded.n_frames):
                decoded.seek(index)
                actual_duration += decoded.info.get("duration", 0)
        if abs(actual_duration - sum(durations)) > 20:
            raise SceneError("GIF timing changed unexpectedly during encoding")
        os.replace(tempname, destination)
    finally:
        if os.path.exists(tempname):
            os.unlink(tempname)
    result = destination.read_bytes()
    return {"status": "exported", "format": "gif", "file": str(destination.resolve()),
            "source_sha256": sha256(html_bytes).hexdigest(), "sha256": sha256(result).hexdigest(),
            "bytes": len(result), "sampled_frames": len(frames), "encoded_frames": encoded_frames,
            "duration_ms": actual_duration, "width": frames[0].width, "height": frames[0].height,
            "browser": "chromium", "visual_review": "not_run"}
