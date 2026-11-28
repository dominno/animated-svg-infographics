"""Optional real Chromium checks. Missing infrastructure never becomes a pass."""
import json
from pathlib import Path
from ..core.models import SceneError


def inspect_document(html: Path, output: Path) -> dict:
    html = html.resolve(strict=True)
    if html.suffix.lower() != ".html":
        raise SceneError("inspect expects a generated local HTML document")
    if output.exists() or output.is_symlink():
        raise SceneError("Inspection output already exists; choose a new directory")
    output.mkdir(parents=True)
    report = {"status": "not_run", "document": html.name, "checks": [], "frames": [],
              "visual_review": {"status": "not_run", "reason": "A reviewer must inspect the captured frames"}}
    try:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            report["reason"] = "Optional dependency missing: install playwright and its Chromium browser"
            return _save_report(output, report)
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch()
            except Exception as exc:
                report["reason"] = "Chromium could not start: " + str(exc).splitlines()[0]
                return _save_report(output, report)
            try:
                page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
                errors, blocked = [], []
                page.on("pageerror", lambda error: errors.append(str(error)))

                def route_request(route):
                    if route.request.url.startswith(("file:", "data:", "about:")):
                        route.continue_()
                    else:
                        blocked.append(route.request.url.split("?", 1)[0])
                        route.abort()

                page.route("**/*", route_request)
                page.goto(html.as_uri(), wait_until="load")
                page.evaluate("document.fonts.ready")
                duration = page.evaluate("window.infographic && window.infographic.durationSeconds")
                if not isinstance(duration, (int, float)) or duration <= 0:
                    raise SceneError("Generated player did not expose its timeline API")
                for width in (1280, 360):
                    page.set_viewport_size({"width": width, "height": 900})
                    for index, fraction in enumerate((0, 0.25, 0.65, 1)):
                        page.evaluate("t => window.infographic.renderAt(t)", duration * fraction)
                        filename = f"{width}-frame-{index}.png"
                        page.screenshot(path=str(output / filename), full_page=True, animations="allow")
                        report["frames"].append(filename)
                    geometry = page.evaluate("""() => {
                        const problems = [];
                        for (const group of document.querySelectorAll('[data-node-id]')) {
                            if (!group.getClientRects().length) continue;
                            const box = group.querySelector('[data-node-box]');
                            if (!box) { problems.push('Missing node box'); continue; }
                            const r = box.getBoundingClientRect();
                            for (const text of group.querySelectorAll('[data-node-text]')) {
                                const b = text.getBoundingClientRect();
                                if (b.left < r.left - 1 || b.right > r.right + 1 ||
                                    b.top < r.top - 1 || b.bottom > r.bottom + 1)
                                    problems.push(group.dataset.nodeId + ': text outside node');
                            }
                        }
                        if (document.documentElement.scrollWidth > window.innerWidth + 1)
                            problems.push('Horizontal page overflow');
                        return problems;
                    }""")
                    report["checks"].append({"name": f"text-bounds-{width}",
                                             "status": "passed" if not geometry else "failed", "issues": geometry})
                # Read DOM state after arbitrary seeking, without disabling animation.
                state_script = """t => {
                    window.infographic.renderAt(t);
                    return Array.from(document.querySelectorAll('[data-motion-target]')).map(el => ({
                        target: el.dataset.motionTarget, style: el.getAttribute('style'),
                        opacity: el.getAttribute('opacity'), transform: el.getAttribute('transform'),
                        cx: el.getAttribute('cx'), cy: el.getAttribute('cy'),
                        dash: el.getAttribute('stroke-dashoffset')
                    }));
                }"""
                first = page.evaluate(state_script, duration * 0.8)
                page.evaluate(state_script, duration * 0.2)
                second = page.evaluate(state_script, duration * 0.8)
                report["checks"].append({"name": "backward-seek", "status": "passed" if first == second else "failed"})
                page.emulate_media(reduced_motion="reduce")
                page.reload(wait_until="load")
                page.evaluate("document.fonts.ready")
                visible = page.evaluate("""() => Array.from(document.querySelectorAll('[data-node-id]'))
                    .filter(el => el.getClientRects().length)
                    .every(el => Number(getComputedStyle(el).opacity) === 1)""")
                report["checks"].append({"name": "reduced-motion-overview", "status": "passed" if visible else "failed"})
                page.screenshot(path=str(output / "reduced-motion.png"), full_page=True, animations="allow")
                report["frames"].append("reduced-motion.png")
                _inspect_portable_svg(page, html.with_name("animated.svg"), output, duration, report)
                report["checks"].extend([
                    {"name": "javascript-runtime", "status": "passed" if not errors else "failed", "issues": errors},
                    {"name": "offline-assets", "status": "passed" if not blocked else "failed", "issues": blocked},
                ])
                report["status"] = "passed" if all(item["status"] == "passed" for item in report["checks"]) else "failed"
            finally:
                browser.close()
    except Exception as exc:
        report["status"] = "failed"
        report["reason"] = f"Browser inspection failed: {exc}"
    return _save_report(output, report)


def _inspect_portable_svg(page, svg: Path, output: Path, duration: float, report: dict) -> None:
    """Check actual CSS animation states, independently of the HTML player."""
    page.emulate_media(reduced_motion="no-preference")
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(svg.as_uri(), wait_until="load")
    page.evaluate("document.fonts.ready")
    finite = page.evaluate("""duration => {
        const animations = document.getAnimations();
        return animations.length > 0 && animations.every(animation => {
            const timing = animation.effect.getTiming();
            return timing.iterations === 1 && timing.delay + timing.duration <= duration * 1000 + 1;
        });
    }""", duration)
    report["checks"].append({"name": "svg-finite-animation", "status": "passed" if finite else "failed"})
    state_script = """seconds => {
        for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = seconds * 1000;
        }
        return Array.from(document.querySelectorAll('[data-motion-target]')).map(element => {
            const style = getComputedStyle(element);
            return {target: element.dataset.motionTarget, opacity: Number(style.opacity),
                dash: Number.parseFloat(style.strokeDashoffset), transform: style.transform};
        });
    }"""
    initial = page.evaluate(state_script, 0)
    starts_hidden = all(item["opacity"] == 0 for item in initial
                        if item["target"].startswith(("node-", "pulse-")))
    report["checks"].append({"name": "svg-initial-state", "status": "passed" if starts_hidden else "failed"})
    middle = page.evaluate(state_script, duration * 0.65)
    page.evaluate(state_script, duration * 0.2)
    repeated = page.evaluate(state_script, duration * 0.65)
    report["checks"].append({"name": "svg-backward-seek", "status": "passed" if middle == repeated else "failed"})
    has_pulses = any(item["target"].startswith("pulse-") for item in middle)
    visible_pulse = any(item["opacity"] > 0 for item in middle if item["target"].startswith("pulse-"))
    if has_pulses:
        report["checks"].append({"name": "svg-moving-token", "status": "passed" if visible_pulse else "failed"})
    page.screenshot(path=str(output / "svg-motion.png"), full_page=True, animations="allow")
    report["frames"].append("svg-motion.png")
    final = page.evaluate(state_script, duration)
    complete = all(item["opacity"] == (0 if item["target"].startswith("pulse-") else 1)
                   and (item["dash"] == 0 if item["target"].startswith("edge-") else True)
                   for item in final)
    report["checks"].append({"name": "svg-final-state", "status": "passed" if complete else "failed"})
    page.screenshot(path=str(output / "svg-complete.png"), full_page=True, animations="allow")
    report["frames"].append("svg-complete.png")
    page.emulate_media(reduced_motion="reduce")
    page.reload(wait_until="load")
    reduced = page.evaluate("""() => document.getAnimations().length === 0 &&
        Array.from(document.querySelectorAll('[data-node-id]')).every(element =>
            Number(getComputedStyle(element).opacity) === 1) &&
        Array.from(document.querySelectorAll('.asvg-pulse')).every(element =>
            Number(getComputedStyle(element).opacity) === 0)""")
    report["checks"].append({"name": "svg-reduced-motion", "status": "passed" if reduced else "failed"})


def _save_report(output: Path, report: dict) -> dict:
    (output / "browser-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return report
