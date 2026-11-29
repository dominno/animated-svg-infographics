"""Standalone, script-free SVG delivery with a complete static base state."""
from dataclasses import asdict
import json
import math
import re

from animated_svg.core.layout import (DETAIL_FONT_SIZE, DETAIL_LINE_HEIGHT, EDGE_FONT_SIZE,
                                      LABEL_FONT_SIZE, LABEL_LINE_HEIGHT,
                                      NODE_PADDING, TITLE_FONT_SIZE,
                                      TITLE_LINE_HEIGHT)
from animated_svg.core.models import Composition, Beat
from animated_svg.adapters.presentation import THEMES, number, text, translations


def _polyline(points):
    return " ".join(f"{'M' if i == 0 else 'L'}{number(x)} {number(y)}"
                    for i, (x, y) in enumerate(points))


def _arrow(points):
    end = points[-1]
    previous = next((p for p in reversed(points[:-1]) if p != end), points[0])
    dx, dy = end[0] - previous[0], end[1] - previous[1]
    length = math.hypot(dx, dy) or 1
    ux, uy = dx / length, dy / length
    base = (end[0] - 9 * ux, end[1] - 9 * uy)
    vertices = (end, (base[0] - 4 * uy, base[1] + 4 * ux),
                (base[0] + 4 * uy, base[1] - 4 * ux))
    return " ".join(f"{number(x)},{number(y)}" for x, y in vertices)


def _motion_keyframes(name, points):
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    total = sum(lengths) or 1
    travelled = 0.0
    stops = []
    for i, (x, y) in enumerate(points):
        if i:
            travelled += lengths[i - 1]
        percent = travelled / total * 100
        opacity = 0 if i in (0, len(points) - 1) else 1
        stops.append(f"{number(percent)}%{{transform:translate({number(x)}px,{number(y)}px);opacity:{opacity}}}")
    # Keep the token visible until just before arrival instead of fading along the final segment.
    x, y = points[-1]
    stops.insert(1, "0.1%{opacity:1}")
    stops.insert(-1, "99.9%{opacity:1}")
    return f"@keyframes {name}{{{''.join(stops)}}}"


class SvgRenderer:
    """Render the same composition as a poster or a finite CSS animation."""

    def __init__(self, animated=False, prefix="asvg"):
        if not re.fullmatch(r"[a-z][a-z0-9-]*", prefix):
            raise ValueError("SVG namespace prefix must be lowercase ASCII")
        self.animated = animated
        self.prefix = prefix

    def render(self, composition: Composition, beats: tuple[Beat, ...]) -> str:
        scene, p = composition.scene, self.prefix
        palette, ui = THEMES[scene.theme], translations(scene.language)
        css = self._styles(scene.theme)
        if self.animated:
            css += self._motion_styles(composition, beats)
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" id="{p}-root" class="asvg-svg" '
            f'viewBox="0 0 {composition.width} {composition.height}" '
            f'width="{composition.width}" height="{composition.height}" '
            f'lang="{text(scene.language)}" xml:lang="{text(scene.language)}" '
            f'role="img" aria-labelledby="{p}-title {p}-desc" '
            f'data-asvg-variant="{p}">',
            f'<title id="{p}-title">{text(scene.title)}</title>',
            f'<desc id="{p}-desc">{text(scene.description)}</desc>',
            f'<metadata>{text(json.dumps(asdict(scene), ensure_ascii=False, sort_keys=True))}</metadata>',
            f'<style>{css}</style>',
            f'<rect class="asvg-background" width="{composition.width}" height="{composition.height}"/>',
        ]
        if scene.theme == "blueprint":
            parts.extend([
                f'<defs><pattern id="{p}-grid" width="32" height="32" patternUnits="userSpaceOnUse">'
                f'<path d="M32 0H0V32" fill="none" stroke="{palette["line"]}" stroke-width="0.5" opacity="0.16"/>'
                '</pattern></defs>',
                f'<rect width="{composition.width}" height="{composition.height}" fill="url(#{p}-grid)"/>',
            ])
        eyebrow = ui["layouts"][scene.layout] + " / " + ui["infographic"]
        parts.append(f'<text class="asvg-eyebrow" x="32" y="20">{text(eyebrow)}</text>')
        parts.append(self._lines(composition.title_lines, 32, 48, "asvg-title", TITLE_LINE_HEIGHT))
        parts.append(f'<path class="asvg-header-rule" d="M32 {72 + (len(composition.title_lines) - 1) * TITLE_LINE_HEIGHT}H{composition.width - 32}"/>')
        parts.append(f'<g id="{p}-connections">')
        for edge in composition.edges:
            target = "edge-" + edge.edge.id
            parts.append(f'<path id="{p}-path-{edge.edge.id}" class="asvg-edge" data-motion-target="{target}" '
                         f'pathLength="1" d="{_polyline(edge.points)}"/>')
            parts.append(f'<polygon id="{p}-head-{edge.edge.id}" class="asvg-arrow" '
                         f'data-arrow-for="{target}" points="{_arrow(edge.points)}"/>')
            if edge.edge.label:
                parts.append(f'<text id="{p}-edge-label-{edge.edge.id}" class="asvg-edge-label" '
                             f'data-edge-label-for="{target}" x="{number(edge.label_x)}" '
                             f'y="{number(edge.label_y)}" text-anchor="middle">{text(edge.edge.label)}</text>')
        parts.append('</g>')
        parts.append(f'<g id="{p}-nodes">')
        for node in composition.nodes:
            parts.append(f'<g id="{p}-node-{node.node.id}" class="asvg-node" '
                         f'data-node-id="{node.node.id}" data-motion-target="node-{node.node.id}" '
                         f'aria-label="{text(node.node.label + (": " + node.node.detail if node.node.detail else ""))}">')
            parts.append(f'<rect data-node-box="" class="asvg-node-box" x="{number(node.x)}" '
                         f'y="{number(node.y)}" width="{number(node.width)}" '
                         f'height="{number(node.height)}" rx="12"/>')
            x = node.x + NODE_PADDING
            baseline = node.y + NODE_PADDING + LABEL_FONT_SIZE
            parts.append(self._lines(node.label_lines, x, baseline, "asvg-label", LABEL_LINE_HEIGHT, True))
            if node.detail_lines:
                detail_y = baseline + len(node.label_lines) * LABEL_LINE_HEIGHT + 10
                parts.append(self._lines(node.detail_lines, x, detail_y, "asvg-detail", DETAIL_LINE_HEIGHT, True))
            parts.append('</g>')
        parts.append('</g>')
        for edge in composition.edges:
            parts.append(f'<circle id="{p}-pulse-{edge.edge.id}" class="asvg-pulse" '
                         f'data-motion-target="pulse-{edge.edge.id}" data-path-target="edge-{edge.edge.id}" '
                         'cx="0" cy="0" r="5" opacity="0" aria-hidden="true"/>')
        parts.append('</svg>')
        return "\n".join(parts) + "\n"

    @staticmethod
    def _lines(lines, x, y, css_class, height, node_text=False):
        mark = ' data-node-text=""' if node_text else ''
        inner = ''.join(f'<tspan x="{number(x)}" y="{number(y + i * height)}">{text(line)}</tspan>'
                        for i, line in enumerate(lines))
        return f'<text class="{css_class}"{mark}>{inner}</text>'

    def _styles(self, theme):
        root = f"#{self.prefix}-root"
        palette = THEMES[theme]
        return f"""
{root}{{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;color:{palette['ink']}}}
{root} .asvg-background{{fill:{palette['background']}}}
{root} text{{fill:{palette['ink']}}}
{root} .asvg-title{{font-size:{TITLE_FONT_SIZE}px;font-weight:650;letter-spacing:-0.5px}}
{root} .asvg-eyebrow{{font-size:10px;font-weight:600;letter-spacing:1.6px;fill:{palette['muted']}}}
{root} .asvg-header-rule{{stroke:{palette['border']};stroke-width:1}}
{root} .asvg-node-box{{fill:{palette['surface']};stroke:{palette['border']};stroke-width:1.5}}
{root} .asvg-label{{font-size:{LABEL_FONT_SIZE}px;font-weight:600}}
{root} .asvg-detail{{font-size:{DETAIL_FONT_SIZE}px;fill:{palette['muted']}}}
{root} .asvg-edge{{fill:none;stroke:{palette['line']};stroke-width:2;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:0}}
{root} .asvg-arrow{{fill:{palette['line']}}}
{root} .asvg-edge-label{{font-size:{EDGE_FONT_SIZE}px;font-weight:500;fill:{palette['muted']};stroke:{palette['background']};stroke-width:5;stroke-linejoin:round;paint-order:stroke}}
{root} .asvg-pulse{{fill:{palette['accent']};stroke:{palette['surface']};stroke-width:2;opacity:0}}
"""

    def _motion_styles(self, composition, beats):
        p = self.prefix
        css = [f"@keyframes {p}-reveal{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}",
               f"@keyframes {p}-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}",
               f"@keyframes {p}-fade{{from{{opacity:0}}to{{opacity:1}}}}"]
        edge_by_id = {"pulse-" + e.edge.id: e for e in composition.edges}
        for beat in beats:
            selector = f"#{p}-{beat.target}"
            timing = f"{number(beat.duration)}s {number(beat.start)}s 1 both"
            if beat.effect == "reveal":
                css.append(f"{selector}{{animation:{p}-reveal {timing} ease-out}}")
            elif beat.effect == "draw":
                edge_id = beat.target.removeprefix("edge-")
                css.append(f"#{p}-path-{edge_id}{{animation:{p}-draw {timing} ease-in-out}}")
                end = number(beat.start + beat.duration)
                css.append(f"#{p}-head-{edge_id},#{p}-edge-label-{edge_id}{{animation:{p}-fade .12s {end}s 1 both}}")
            elif beat.effect == "flow" and beat.target in edge_by_id:
                name = f"{p}-flow-{beat.target}"
                css.append(_motion_keyframes(name, edge_by_id[beat.target].points))
                css.append(f"{selector}{{animation:{name} {timing} linear}}")
        css.append(f"@media(prefers-reduced-motion:reduce){{#{p}-root *{{animation:none!important}}"
                   f"#{p}-root .asvg-node,#{p}-root .asvg-arrow,#{p}-root .asvg-edge-label{{opacity:1!important;transform:none!important}}"
                   f"#{p}-root .asvg-edge{{stroke-dashoffset:0!important}}#{p}-root .asvg-pulse{{opacity:0!important}}}}")
        return "\n".join(css)
