"""Optional adapter: export a trusted generated HTML player to looping GIF.

Playwright and Pillow are imported only when export is requested. Core validation,
SVG rendering, and HTML building retain their stdlib-only runtime.
"""
from __future__ import annotations

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import math
import os
import shutil
import tempfile

from ..core.models import SceneError


def export_gif(html: Path, destination: Path, fps: int = 12, hold_seconds: float = 0.8,
               overwrite: bool = False) -> dict:
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 30:
        raise SceneError("GIF fps must be an integer from 1 to 30")
    if not math.isfinite(hold_seconds) or not 0 <= hold_seconds <= 5:
        raise SceneError("GIF hold must be a number from 0 to 5 seconds")
    if not html.is_file():
        raise SceneError("Generated HTML player does not exist: " + str(html))
    html_bytes = html.read_bytes()
    if b'id="asvg-player"' not in html_bytes or b'id="asvg-data"' not in html_bytes:
        raise SceneError("GIF export accepts only generated asvg HTML player files")
    if destination.exists() and not overwrite:
        raise SceneError("GIF output already exists; pass --force to replace it")
    if destination.resolve() == html.resolve():
        raise SceneError("GIF destination cannot be the HTML input")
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
                page.route("**/*", lambda route: route.continue_()
                           if route.request.url.startswith(("file:", "data:")) else route.abort())
                # set_content works even in restricted environments that block
                # file/data navigations, and generated HTML is fully self-contained.
                page.set_content(html_bytes.decode("utf-8"), wait_until="load")
                page.evaluate("document.fonts.ready")
                duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
                if not isinstance(duration, (int, float)) or not math.isfinite(duration) or not 0 < duration <= 600:
                    raise SceneError("HTML player has no valid finite timeline")
                svg = page.locator(".asvg-wide svg")
                if svg.count() != 1 or not svg.is_visible():
                    raise SceneError("Expected one visible wide asvg SVG in the generated player")
                count = max(2, int(math.ceil(duration * fps)) + 1)
                for index in range(count):
                    seconds = min(duration, index / fps)
                    page.evaluate("seconds => window.infographic.renderAt(seconds)", seconds)
                    with Image.open(BytesIO(svg.screenshot(animations="disabled"))) as image:
                        frames.append(image.convert("RGB"))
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
    delay = max(20, round(1000 / fps / 10) * 10)
    durations = [delay] * len(indexed)
    durations[-1] += round(hold_seconds * 1000 / 10) * 10
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, tempname = tempfile.mkstemp(prefix=".asvg-gif-", suffix=".gif", dir=destination.parent)
    os.close(fd)
    try:
        indexed[0].save(tempname, format="GIF", save_all=True, append_images=indexed[1:],
                        duration=durations, loop=0, disposal=2, optimize=True)
        os.replace(tempname, destination)
    finally:
        if os.path.exists(tempname):
            os.unlink(tempname)
    result = destination.read_bytes()
    return {"status": "exported", "format": "gif", "file": str(destination.resolve()),
            "source_sha256": sha256(html_bytes).hexdigest(), "sha256": sha256(result).hexdigest(),
            "bytes": len(result), "sampled_frames": len(frames), "duration_ms": sum(durations),
            "browser": "chromium", "visual_review": "not_run"}
