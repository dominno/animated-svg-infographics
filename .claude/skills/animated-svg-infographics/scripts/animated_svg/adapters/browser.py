"""Optional Chromium measurements, bound to captured input bytes and separate from visual review."""
import base64
import hashlib
import json
from pathlib import Path

from .. import __version__
from ..core.layout import layout_scene
from ..core.models import SceneError
from ..core.timeline import build_timeline
from ..core.validation import parse_scene
from .browser_checks import (animation_issues, geometry_issues, inventory_issues,
                             motion_issues, seek_issues, state_issues)

INSPECTOR_VERSION = 2

# This is measurement only. Acceptance rules live in browser_checks and are also
# exercised with missing elements and frozen positions, without a browser dependency.
_MEASURE = r"""() => {
    const finite = value => Number.isFinite(value) ? value : null;
    const bounds = (element, padding = 0) => {
        const r = element.getBoundingClientRect();
        return {left: r.left - padding, right: r.right + padding,
            top: r.top - padding, bottom: r.bottom + padding};
    };
    const rendered = element => {
        const r = element.getBoundingClientRect(), style = getComputedStyle(element);
        return element.getClientRects().length > 0 && r.width + r.height > 0 &&
            style.display !== 'none' && !['hidden', 'collapse'].includes(style.visibility);
    };
    const text = element => {
        const lines = Array.from(element.querySelectorAll('tspan'));
        return lines.length ? lines.map(line => line.textContent).join(' ') : element.textContent;
    };
    const roots = Array.from(document.querySelectorAll('svg[data-asvg-variant]')).filter(rendered);
    const variants = roots.map(root => ({
        variant: root.dataset.asvgVariant, bounds: bounds(root),
        nodes: Array.from(root.querySelectorAll('[data-node-id]')).map(node => {
            const box = node.querySelector('[data-node-box]');
            return {id: node.dataset.nodeId, box: box ? bounds(box) : null,
                texts: Array.from(node.querySelectorAll('[data-node-text]')).map(element => ({
                    role: element.classList.contains('asvg-label') ? 'label' : 'detail',
                    text: text(element), bounds: bounds(element)
                }))};
        }),
        edges: Array.from(root.querySelectorAll('.asvg-edge')).map(element => element.dataset.motionTarget || ''),
        titles: Array.from(root.querySelectorAll('.asvg-title')).map(element => ({text: text(element), bounds: bounds(element)})),
        labels: Array.from(root.querySelectorAll('[data-edge-label-for]')).map(element => ({
            target: element.dataset.edgeLabelFor, text: text(element),
            bounds: bounds(element, (Number.parseFloat(getComputedStyle(element).strokeWidth) || 0) / 2)
        })),
        targets: Array.from(root.querySelectorAll('[data-motion-target]')).map(element => {
            const style = getComputedStyle(element), r = element.getBoundingClientRect();
            return {target: element.dataset.motionTarget, opacity: finite(Number(style.opacity)),
                dash: finite(Number.parseFloat(style.strokeDashoffset)), transform: style.transform,
                x: r.left + r.width / 2, y: r.top + r.height / 2, rendered: rendered(element)};
        })
    }));
    const animations = document.getAnimations().map(animation => {
        const timing = animation.effect.getTiming();
        return {target: animation.effect.target.dataset.motionTarget || null,
            iterations: finite(timing.iterations), delay: finite(timing.delay), duration: timing.duration};
    });
    return {variants, animations, horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth + 1};
}"""

_SEEK = """({seconds, portable}) => {
    if (portable) {
        for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = seconds * 1000;
        }
    } else {
        window.infographic.renderAt(seconds);
    }
}"""


def _capture_inputs(paths):
    contents, identities = {}, {}
    for name, path in paths.items():
        try:
            contents[name] = path.read_bytes()
            identities[name] = {"sha256": hashlib.sha256(contents[name]).hexdigest(),
                                "bytes": len(contents[name])}
        except OSError as exc:
            identities[name] = {"sha256": None, "error": str(exc)}
    return contents, identities


def _expected_scene(content):
    scene = parse_scene(json.loads(content))
    composition = layout_scene(scene)
    beats = build_timeline(composition)
    return {
        "title": scene.title, "duration": scene.duration, "canvas_width": composition.width,
        "nodes": {node.id: {"label": node.label, "detail": node.detail} for node in scene.nodes},
        "edges": ["edge-" + edge.id for edge in scene.edges],
        "targets": [beat.target for beat in beats],
        "labels": {"edge-" + edge.id: edge.label for edge in scene.edges if edge.label},
        "flows": [{"target": beat.target, "start": beat.start, "duration": beat.duration}
                  for beat in beats if beat.effect == "flow"],
    }


def _data_url(content, mime):
    return f"data:{mime};base64," + base64.b64encode(content).decode("ascii")


def _check(report, name, issues, **evidence):
    report["checks"].append({"name": name, "status": "failed" if issues else "passed",
                             "issues": issues, **evidence})


def _sample(page, seconds, portable=False):
    page.evaluate(_SEEK, {"seconds": seconds, "portable": portable})
    return page.evaluate(_MEASURE)


def _frame(page, output, report, filename, **evidence):
    content = page.screenshot(path=str(output / filename), full_page=True, animations="allow")
    report["frames"].append(filename)
    report["frame_observations"].append({"path": filename, "sha256": hashlib.sha256(content).hexdigest(),
                                         **evidence})


def _motion_checks(page, output, report, expected, variant, prefix, portable=False):
    if not expected["flows"]:
        report["checks"].append({"name": prefix + "moving-token", "status": "not_applicable",
                                 "reason": "The scene has no edges or flow beats", "expected_tokens": 0})
        return
    issues, measurements = [], []
    for index, beat in enumerate(expected["flows"]):
        times = [beat["start"] + beat["duration"] * fraction for fraction in (0.25, 0.75)]
        samples = []
        for sample_index, seconds in enumerate(times):
            observation = _sample(page, seconds, portable)
            samples.append(observation)
            if index == 0:
                _frame(page, output, report, f"{prefix}flow-{sample_index}.png",
                       document="animated.svg" if portable else "html", variant=variant,
                       time_seconds=seconds, clock="explicit seek", target=beat["target"])
        issues.extend(motion_issues(*samples, expected, variant, beat["target"]))
        measurements.append({"target": beat["target"], "beat": beat, "samples": [
            {"time_seconds": seconds, "states": [item for root in observation["variants"]
                                                   for item in root["targets"] if item["target"] == beat["target"]]}
            for seconds, observation in zip(times, samples)]})
    _check(report, prefix + "moving-token", issues, measurements=measurements, units="CSS pixels")


def _inspect_html(page, output, report, expected):
    duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
    if not isinstance(duration, (int, float)) or duration != expected["duration"]:
        raise SceneError("Generated player did not expose the expected timeline API and duration")
    for width, variant in ((1280, "wide"), (360, "compact")):
        page.set_viewport_size({"width": width, "height": 900})
        for index, fraction in enumerate((0, 0.25, 0.65, 1)):
            observation = _sample(page, duration * fraction)
            _frame(page, output, report, f"{width}-frame-{index}.png", document="html", variant=variant,
                   time_seconds=duration * fraction, clock="explicit seek")
            if fraction in (0, 1):
                phase = "initial" if fraction == 0 else "final"
                _check(report, f"html-{phase}-state-{width}", state_issues(observation, expected, variant, phase))
        _check(report, f"inventory-{width}", inventory_issues(observation, expected, variant),
               expected_nodes=list(expected["nodes"]), expected_edges=expected["edges"],
               expected_targets=expected["targets"])
        _check(report, f"text-bounds-{width}", geometry_issues(observation, expected, variant),
               measurements=observation["variants"])
        first = _sample(page, duration * 0.8)
        _sample(page, duration * 0.2)
        repeated = _sample(page, duration * 0.8)
        _check(report, f"backward-seek-{width}", seek_issues(first, repeated, expected, variant))
        _motion_checks(page, output, report, expected, variant, f"html-{width}-")
    page.emulate_media(reduced_motion="reduce")
    page.reload(wait_until="load")
    page.evaluate("document.fonts.ready")
    for width, variant in ((1280, "wide"), (360, "compact")):
        page.set_viewport_size({"width": width, "height": 900})
        observation = page.evaluate(_MEASURE)
        _check(report, f"reduced-motion-overview-{width}", state_issues(observation, expected, variant, "final"))
        _frame(page, output, report, f"reduced-motion-{width}.png", document="html", variant=variant,
               reduced_motion=True)


def _inspect_portable_svg(page, svg_url, output, expected, report):
    """Measure CSS animation states and positions independently of the HTML player."""
    duration, variant = expected["duration"], "asvg"
    page.emulate_media(reduced_motion="no-preference")
    page.set_viewport_size({"width": max(1280, expected["canvas_width"]), "height": 900})
    page.goto(svg_url, wait_until="load")
    page.evaluate("document.fonts.ready")
    initial = _sample(page, 0, portable=True)
    _check(report, "svg-inventory", inventory_issues(initial, expected, variant))
    _check(report, "svg-finite-animation", animation_issues(initial, expected, duration))
    _check(report, "svg-initial-state", state_issues(initial, expected, variant, "initial"))
    _frame(page, output, report, "svg-initial.png", document="animated.svg", time_seconds=0, clock="explicit seek")
    middle = _sample(page, duration * 0.65, portable=True)
    _sample(page, duration * 0.2, portable=True)
    repeated = _sample(page, duration * 0.65, portable=True)
    _check(report, "svg-backward-seek", seek_issues(middle, repeated, expected, variant))
    _motion_checks(page, output, report, expected, variant, "svg-", portable=True)
    final = _sample(page, duration, portable=True)
    _check(report, "svg-final-state", state_issues(final, expected, variant, "final"))
    _check(report, "svg-text-bounds", geometry_issues(final, expected, variant), measurements=final["variants"])
    _frame(page, output, report, "svg-complete.png", document="animated.svg", time_seconds=duration, clock="explicit seek")
    page.emulate_media(reduced_motion="reduce")
    page.reload(wait_until="load")
    page.evaluate("document.fonts.ready")
    reduced = page.evaluate(_MEASURE)
    issues = state_issues(reduced, expected, variant, "final")
    if reduced["animations"]:
        issues.append("Animations remain active under reduced motion")
    _check(report, "svg-reduced-motion", issues)
    _frame(page, output, report, "svg-reduced-motion.png", document="animated.svg", reduced_motion=True)


def _inspect_svg_image(page, svg_url, output, expected, report):
    """An img has no accessible inner SVG DOM; capture wall-clock frames without claiming inner measurements."""
    page.emulate_media(reduced_motion="no-preference")
    page.goto("about:blank")
    page.set_content('<!doctype html><html><body style="margin:0"><img id="asvg-image" alt="Animated infographic"></body></html>')
    dimensions = page.evaluate("""async url => {
        const img = document.getElementById('asvg-image');
        window.asvgImageStart = performance.now();
        img.src = url;
        await img.decode();
        const r = img.getBoundingClientRect();
        return {complete: img.complete, natural_width: img.naturalWidth, natural_height: img.naturalHeight,
            width: r.width, height: r.height};
    }""", svg_url)
    loaded = dimensions["complete"] and all(dimensions[key] > 0 for key in ("natural_width", "natural_height", "width", "height"))
    _check(report, "svg-img-load", [] if loaded else ["Embedded SVG did not load with positive dimensions"], dimensions=dimensions)
    times = [0, expected["duration"]]
    if expected["flows"]:
        beat = expected["flows"][0]
        times[1:1] = [beat["start"] + beat["duration"] * fraction for fraction in (0.25, 0.75)]
    for index, seconds in enumerate(times):
        elapsed = page.evaluate("(performance.now() - window.asvgImageStart) / 1000")
        if seconds > elapsed:
            page.wait_for_timeout((seconds - elapsed) * 1000)
        elapsed = page.evaluate("(performance.now() - window.asvgImageStart) / 1000")
        _frame(page, output, report, f"svg-img-{index}.png", document="animated.svg in img",
               requested_time_seconds=seconds, elapsed_time_seconds=elapsed, clock="wall time; not deterministic seek")
    report["img_animation_measurement"] = {
        "status": "not_run", "reason": "The inner SVG DOM is unavailable through img; timed screenshots require visual review"
    }


def _run_browser(playwright, contents, html_name, output, expected, report):
    try:
        browser = playwright.chromium.launch()
    except Exception as exc:
        report["reason"] = "Chromium could not start: " + str(exc).splitlines()[0]
        return
    try:
        report["browser"] = {"name": "Chromium", "version": browser.version}
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        errors, blocked = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def route_request(route):
            if route.request.url.startswith(("data:", "about:")):
                route.continue_()
            else:
                blocked.append(route.request.url.split("?", 1)[0])
                route.abort()

        page.route("**/*", route_request)
        # Data URLs load the captured bytes whose hashes are in this report, even
        # if the original bundle is regenerated concurrently. No external assets.
        page.goto(_data_url(contents[html_name], "text/html"), wait_until="load")
        page.evaluate("document.fonts.ready")
        _inspect_html(page, output, report, expected)
        svg_url = _data_url(contents["animated.svg"], "image/svg+xml")
        _inspect_portable_svg(page, svg_url, output, expected, report)
        _inspect_svg_image(page, svg_url, output, expected, report)
        _check(report, "javascript-runtime", errors)
        _check(report, "offline-assets", blocked)
        report["status"] = "passed" if report["checks"] and all(
            item["status"] in ("passed", "not_applicable") for item in report["checks"]) else "failed"
    finally:
        browser.close()


def inspect_document(html: Path, output: Path) -> dict:
    html = html.resolve(strict=True)
    if html.suffix.lower() != ".html":
        raise SceneError("inspect expects a generated local HTML document")
    if output.exists() or output.is_symlink():
        raise SceneError("Inspection output already exists; choose a new directory")
    output.mkdir(parents=True)
    paths = {name: html.with_name(name) for name in (html.name, "animated.svg", "scene.json", "manifest.json")}
    contents, identities = _capture_inputs(paths)
    report = {
        "format_version": 2, "status": "not_run", "document": html.name,
        "inspector": {"name": "animated-svg-infographics-browser", "version": INSPECTOR_VERSION,
                      "package_version": __version__},
        "inputs": identities, "input_delivery": "Browser navigation uses captured input bytes through data URLs",
        "checks": [], "frames": [], "frame_observations": [],
        "visual_review": {"status": "not_run", "reason": "A reviewer must inspect the captured frames; measurements are not visual approval"},
    }
    try:
        missing = sorted(set(paths) - set(contents))
        if missing:
            raise SceneError("Missing inspection inputs: " + ", ".join(missing))
        expected = _expected_scene(contents["scene.json"])
        manifest = json.loads(contents["manifest.json"])
        report["build"] = {key: manifest.get(key) for key in ("generator", "version", "format_version", "scene_sha256")}
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            report["reason"] = "Optional dependency missing: install playwright and its Chromium browser"
        else:
            with sync_playwright() as playwright:
                _run_browser(playwright, contents, html.name, output, expected, report)
    except Exception as exc:
        report["status"] = "failed"
        report["reason"] = f"Browser inspection failed: {exc}"
    return _save_report(output, report, paths)


def _save_report(output: Path, report: dict, paths) -> dict:
    _, after = _capture_inputs(paths)
    changed = [name for name in paths if report["inputs"][name] != after[name]]
    report["input_integrity"] = {"status": "failed" if changed else "passed", "changed": changed, "after": after}
    if changed and report["status"] == "passed":
        report["status"] = "failed"
        report["reason"] = "Input files changed during inspection; inspect the final bundle again"
    (output / "browser-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                                               encoding="utf-8", newline="\n")
    return report
