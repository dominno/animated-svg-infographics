"""Optional real-browser scene verification, recorded separately from build status."""
from hashlib import sha256
from pathlib import Path
import json
import os
import shutil

from ..core.scene import parse_scene


def inspect_document(html: Path, destination: Path):
    """Never claim a passed check if Chromium was not actually exercised."""
    from ..core.scene import SceneError
    html = Path(html)
    destination = Path(destination)
    if destination.exists():
        raise SceneError("Inspector destination already exists; choose an empty path")
    raw = html.read_bytes()
    scene_raw = (html.parent / "scene.json").read_bytes()
    scene = parse_scene(json.loads(scene_raw))
    report = {"format_version": 3, "scene_version": 1, "status": "not_run",
              "input_sha256": {"html": sha256(raw).hexdigest(), "scene": sha256(scene_raw).hexdigest()},
              "checks": [], "frames": [], "visual_review": "not_run"}
    destination.mkdir(parents=True, exist_ok=False)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        report["reason"] = "Playwright is not installed"
        (destination / "browser-report.json").write_text(json.dumps(report, indent=2) + "\n")
        return report
    issues = []
    try:
        with sync_playwright() as pw:
            launch = {"headless": True}
            browser_path = (os.environ.get("ASVG_CHROMIUM_EXECUTABLE") or
                            shutil.which("chromium") or shutil.which("google-chrome"))
            if browser_path:
                launch["executable_path"] = browser_path
            browser = pw.chromium.launch(**launch)
            try:
                page = browser.new_page(viewport={"width": 1520, "height": 1100})
                js_errors = []
                requests = []
                page.on("pageerror", lambda exc: js_errors.append(str(exc)))
                page.route("**/*", lambda route: (requests.append(route.request.url), route.abort()))
                page.set_content(raw.decode("utf-8"), wait_until="load")
                page.evaluate("document.fonts.ready")
                duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
                if duration != scene.duration:
                    issues.append("HTML timeline duration does not match the scene")
                for width, variant in ((1520, ".asvg-wide"), (390, ".asvg-compact")):
                    page.set_viewport_size({"width": width, "height": 1100})
                    page.evaluate("document.fonts.ready")
                    page.wait_for_timeout(60)  # let responsive CSS and animation targets settle
                    for step, t in enumerate((0.0, scene.duration * .48, scene.duration)):
                        page.evaluate("t => window.infographic.renderAt(t)", t)
                        root = page.locator(f"{variant} .asvg-bento-svg")
                        ids = root.locator("[data-panel-id]").evaluate_all("els => els.map(el => el.dataset.panelId)")
                        if sorted(ids) != sorted(panel.id for panel in scene.panels):
                            issues.append(f"{width}px: expected panel inventory differs: {ids}")
                        sample = page.evaluate("""() => ({overflow:document.documentElement.scrollWidth > window.innerWidth + 2,
                          activeAnimations:document.getAnimations().length})""")
                        if sample["overflow"]:
                            issues.append(f"{width}px: horizontal overflow")
                        expected_motion = len(scene.animations)
                        if scene.playback == "loop":
                            expected_motion += sum(sum(item.get("motion", "flow" if "from" in item else "none") != "none"
                                                       for item in p.data["nodes"] + p.data["edges"])
                                                   for p in scene.panels if p.kind == "flow")
                        if scene.layout_kind == "canvas":
                            from ..core.artboard import track_count, visible_objects
                            mobile = width == 390 and bool(scene.mobile_size)
                            expected_motion += track_count(scene.panels[0].data, mobile)
                            actual = root.locator("[data-art-object]").count()
                            if actual != len(list(visible_objects(scene.panels[0].data["objects"], mobile))):
                                issues.append(f"{width}px: object inventory differs")
                            outside = root.evaluate("""svg => {
                              const bounds = svg.getBoundingClientRect();
                              return [...svg.querySelectorAll('text')].filter(el => {
                                const r = el.getBoundingClientRect();
                                return r.left < bounds.left - 2 || r.right > bounds.right + 2 ||
                                       r.top < bounds.top - 2 || r.bottom > bounds.bottom + 2;
                              }).map(el => el.textContent);
                            }""")
                            if outside:
                                issues.append(f"{width}px: text outside the artboard: {outside}")
                        if sample["activeAnimations"] < expected_motion:
                            issues.append(f"{width}px: not all animations have active DOM targets")
                        file = f"{width}-{step}.png"
                        screenshot = root.screenshot(path=str(destination / file), animations="allow")
                        report["frames"].append({"file": file, "sha256": sha256(screenshot).hexdigest(),
                                                 "time": round(t, 3), "width": width})
                    # Confirm the captured initial, middle and final frames differ.
                    local = report["frames"][-3:]
                    if len({x["sha256"] for x in local}) < 2 and (expected_motion > 0):
                        issues.append(f"{width}px: sampled images show no visible change")
                if scene.playback == "loop":
                    page.evaluate("window.infographic.renderAt(window.infographic.durationSeconds - 0.1); window.infographic.play()")
                    page.wait_for_timeout(350)
                    if not page.evaluate("window.infographic.isPlaying() && window.infographic.getTime() < window.infographic.durationSeconds - 0.1"):
                        issues.append("Loop playback did not wrap and continue")
                page.emulate_media(reduced_motion="reduce")
                page.evaluate("window.infographic.showStatic()")
                reduced = page.evaluate("""() => [...document.querySelectorAll('.asvg-compact .scene-counter-frame')]
                  .every(e => getComputedStyle(e).opacity === '0')""")
                if not reduced:
                    issues.append("Reduced motion did not retain a static counter overview")
                if scene.layout_kind == "canvas" and page.evaluate("document.getAnimations().length"):
                    issues.append("Reduced motion left active artboard animations")
                if js_errors:
                    issues.extend("JavaScript error: " + err for err in js_errors)
                if requests:
                    issues.extend("Blocked network request: " + url for url in requests)
                if html.read_bytes() != raw or (html.parent / "scene.json").read_bytes() != scene_raw:
                    issues.append("Input files changed while inspection was running")
                report["checks"].append({"name": "panel-inventory-and-motion", "status": "failed" if issues else "passed",
                                         "issues": issues})
                report["status"] = "failed" if issues else "passed"
            finally:
                browser.close()
    except Exception as exc:
        reason = str(exc)
        report["status"] = "not_run" if ("Executable doesn't exist" in reason or "browserType.launch" in reason and "download" in reason) else "failed"
        report["reason"] = f"Chromium inspection failed: {exc}"
    (destination / "browser-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    return report
