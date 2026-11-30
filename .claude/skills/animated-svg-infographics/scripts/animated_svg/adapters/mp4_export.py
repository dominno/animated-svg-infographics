"""Optional trusted-player MP4 export, independent of the core builder."""
from fractions import Fraction
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..core.scene import SceneError
from .gif_export import _trusted_html


def sample_times(duration, fps, loop=False):
    count = math.ceil(duration * fps)
    return [min(duration, index / fps) for index in range(count if loop else count + 1)]


def validate_options(destination, fps, hold_seconds, max_width):
    if type(fps) is not int or not 1 <= fps <= 60:
        raise SceneError("MP4 fps must be 1–60")
    if (type(hold_seconds) not in (int, float) or not math.isfinite(hold_seconds)
            or not 0 <= hold_seconds <= 5):
        raise SceneError("MP4 final hold must be 0–5 seconds")
    if type(max_width) is not int or not 320 <= max_width <= 1920:
        raise SceneError("MP4 width must be 320–1920 pixels")
    if destination.suffix.lower() != ".mp4":
        raise SceneError("MP4 destination must end in .mp4")


def encoding_command(ffmpeg, frames, output, fps, width, hold_frames):
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-framerate", str(fps), "-i", str(frames / "%06d.png"),
            "-vf", f"scale={width}:-2:flags=lanczos,tpad=stop_mode=clone:stop={hold_frames}",
            "-an", "-c:v", "libx264", "-threads", "2", "-preset", "medium",
            "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]


def verify_video(ffprobe, path, fps, count, width):
    result = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-of", "json", str(path)],
                            check=True, capture_output=True, text=True, timeout=60)
    streams = json.loads(result.stdout)["streams"]
    if len(streams) != 1 or streams[0].get("codec_type") != "video":
        raise SceneError("MP4 must contain one video stream and no audio")
    video = streams[0]
    duration = float(video["duration"])
    if (video["codec_name"] != "h264" or video["pix_fmt"] != "yuv420p"
            or int(video["width"]) != width or int(video["height"]) % 2
            or int(video["height"]) <= 0 or Fraction(video["avg_frame_rate"]) != fps
            or int(video["nb_frames"]) != count or not math.isfinite(duration)
            or abs(duration - count / fps) > .02):
        raise SceneError("MP4 encoding did not match the requested video contract")
    return video


def export_mp4(html: Path, destination: Path, fps: int = 30, hold_seconds: float = 1.0,
               overwrite: bool = False, max_width: int = 1280):
    html, destination = Path(html), Path(destination)
    validate_options(destination, fps, hold_seconds, max_width)
    if destination.exists() and not overwrite:
        raise SceneError("Output exists: use --force to replace it")
    source = _trusted_html(html)
    loop = json.loads((html.parent / "scene.json").read_bytes()).get("playback", "once") == "loop"
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SceneError("MP4 requires FFmpeg and ffprobe on PATH")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SceneError("MP4 requires optional Playwright and Chromium") from exc
    destination.parent.mkdir(parents=True, exist_ok=True)
    chromium = (os.environ.get("ASVG_CHROMIUM_EXECUTABLE") or shutil.which("chromium")
                or shutil.which("google-chrome"))
    with tempfile.TemporaryDirectory(prefix=".asvg-mp4-", dir=destination.parent) as temp:
        work = Path(temp)
        frames = work / "frames"
        frames.mkdir()
        encoded = work / "video.mp4"
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, **({"executable_path": chromium} if chromium else {}))
                try:
                    page = browser.new_page(viewport={"width": max(1440, max_width + 32),
                                                       "height": 1100}, device_scale_factor=1)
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
                    width = min(max_width, int(dimensions["width"])) // 2 * 2
                    times = sample_times(duration, fps, loop=loop and hold_seconds == 0)
                    if len(times) * dimensions["width"] * dimensions["height"] > 1_600_000_000:
                        raise SceneError("MP4 capture exceeds frame budget: reduce fps")
                    for index, seconds in enumerate(times):
                        page.evaluate("time => window.infographic.renderAt(time)", seconds)
                        svg.screenshot(path=str(frames / f"{index:06d}.png"), animations="allow")
                    if errors:
                        raise SceneError("Player JavaScript error: " + errors[0])
                finally:
                    browser.close()
            hold_frames = round(hold_seconds * fps)
            frame_count = len(times) + hold_frames
            subprocess.run(encoding_command(ffmpeg, frames, encoded, fps, width, hold_frames),
                           check=True, capture_output=True, text=True, timeout=300)
            info = verify_video(ffprobe, encoded, fps, frame_count, width)
        except SceneError:
            raise
        except subprocess.CalledProcessError as exc:
            raise SceneError("MP4 encoder/probe failed: " + (exc.stderr or str(exc))[-2000:]) from exc
        except Exception as exc:
            raise SceneError("MP4 export failed: " + str(exc)) from exc
        if destination.exists() and not overwrite:
            raise SceneError("Output exists: use --force to replace it")
        os.replace(encoded, destination)
    with destination.open("rb") as stream:
        checksum = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return {"status": "exported", "format": "mp4", "file": str(destination.resolve()),
            "source_sha256": sha256(source).hexdigest(), "sha256": checksum.hexdigest(),
            "bytes": destination.stat().st_size, "codec": "h264", "pixel_format": "yuv420p",
            "sampled_frames": len(times), "encoded_frames": frame_count, "fps": fps,
            "duration_ms": round(float(info["duration"]) * 1000),
            "width": int(info["width"]), "height": int(info["height"]),
            "browser": "chromium", "visual_review": "not_run"}
