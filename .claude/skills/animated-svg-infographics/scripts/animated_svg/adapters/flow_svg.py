"""Typed flow primitives rendered with shared SVG/CSS timeline."""
import math
from ..core.flow import flow_geometry
from .style_svg import render_motif

# Fixed semantic vector primitives; input data can select only an enum.
GLYPHS = {
    "person": '<circle cx="0" cy="-4" r="3"/><path d="M-7 8v-2a7 7 0 0 1 14 0v2"/>',
    "gear": '<circle r="5"/><path d="M0-10v4M0 6v4M-10 0h4M6 0h4M-7-7l3 3M7 7l-3-3M-7 7l3-3M7-7l-3 3"/>',
    "chip": '<rect x="-7" y="-7" width="14" height="14" rx="2"/><path d="M-4-10v3M4-10v3M-4 7v3M4 7v3M-10-4h3M-10 4h3M7-4h3M7 4h3"/><rect x="-2.5" y="-2.5" width="5" height="5"/>',
    "database": '<ellipse cy="-6" rx="8" ry="3"/><path d="M-8-6v12a8 3 0 0 0 16 0V-6M-8 0a8 3 0 0 0 16 0"/>',
    "cloud": '<path d="M-8 7a5 5 0 0 1-1-10 7 7 0 0 1 13-2 6 6 0 0 1 2 12z"/>',
    "document": '<rect x="-7" y="-10" width="14" height="20" rx="2"/><path d="M-4-4h8M-4 0h8M-4 4h5"/>',
    "check": '<path d="M-8 0l5 5 11-11"/>',
    "lock": '<rect x="-7" y="-1" width="14" height="11" rx="2"/><path d="M-4-1v-4a4 4 0 0 1 8 0v4M0 3v3"/>',
    "box": '<path d="M-9-5 0-10 9-5 9 5 0 10-9 5zM-9-5 0 0 9-5M0 0v10"/>',
    "bolt": '<path d="M2-10-7 2h7l-2 8L8-2H1z"/>',
    "sun": '<circle r="4"/><path d="M0-10v3M0 7v3M-10 0h3M7 0h3M-7-7l2 2M7 7l-2-2M-7 7l2-2M7-7l-2 2"/>',
    "wind": '<path d="M-10-4h13a3 3 0 1 0-3-3M-10 1h17a3 3 0 1 1-3 3M-10 6h7"/>',
    "eye": '<path d="M-10 0Q0-12 10 0 0 12-10 0z"/><circle r="3"/>',
    "chart": '<path d="M-9-8v16H9M-5 4v-4M0 4v-8M5 4v-12"/>',
    "arrow": '<path d="M-9 0H9M3-6 9 0 3 6"/>',
    "target": '<circle r="9"/><circle r="5"/><circle r="1"/>',
    "dot": '<circle r="3"/>',
}


def render_flow(box, palette, prefix, animated, compact, duration, n, xml, textblock, style=None):
    style = style or {}
    data = box.panel.data
    pid = f"{prefix}-{box.panel.id}"
    nodes, paths = flow_geometry(data, box.width, box.height, compact)
    colors, ink = palette["colors"], palette["ink"]
    parts, css = [], []
    if animated:
        css.extend((
            f'@keyframes {pid}-stream{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-96}}}}',
            f'@keyframes {pid}-packet{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-100}}}}',
            f'@keyframes {pid}-spin{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}',
            f'@keyframes {pid}-pulse{{0%,100%{{opacity:.85;transform:scale(1)}}50%{{opacity:.45;transform:scale(1.18)}}}}',
            f'@keyframes {pid}-blink{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}',
            f'@keyframes {pid}-float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}',
            f'@keyframes {pid}-edgepulse{{0%,100%{{opacity:.95}}50%{{opacity:.4}}}}',
        ))
    for i, (edge, points) in enumerate(zip(data["edges"], paths)):
        color = colors[int(nodes[edge["from"]].data.get("accent", 0))]
        eid = f"{pid}-edge-{i}"
        path = "M" + " L".join(f"{n(x)} {n(y)}" for x, y in points)
        x, y = points[-1]
        ax, ay = points[-2]
        length = math.hypot(x - ax, y - ay)
        dx, dy = (x - ax) / length, (y - ay) / length
        arrow = [(x, y), (x - 9*dx + 4*dy, y - 9*dy - 4*dx),
                 (x - 9*dx - 4*dy, y - 9*dy + 4*dx)]
        tip = " ".join(f"{n(px)},{n(py)}" for px, py in arrow)
        parts.append(f'<g data-flow-edge="{xml(edge["from"])}:{xml(edge["to"])}">'
                     f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.2" '
                     f'stroke-opacity=".55" stroke-linejoin="round"/>'
                     f'<polygon points="{tip}" fill="{color}"/>')
        motion = edge.get("motion", "flow")
        if animated and motion != "none":
            dash = 'pathLength="100" stroke-dasharray="1.8 98.2"' if motion == "packet" else 'stroke-dasharray="7 17"'
            cls = ' class="pkt"' if motion == "packet" else ""
            parts.append(f'<path id="{eid}"{cls} data-living-motion="{motion}" d="{path}" fill="none" '
                         f'stroke="{color}" stroke-width="3.3" stroke-linecap="round" '
                         f'stroke-linejoin="round" {dash}/>')
            period = duration / edge.get("cycles", 2)
            effect = {"flow": "stream", "packet": "packet", "pulse": "edgepulse"}[motion]
            css.append(f'#{eid}{{animation:{pid}-{effect} {period:.9f}s '
                       f'{-period * (i % 5) / 5:.9f}s infinite {"linear" if motion in ("flow", "packet") else "ease-in-out"}}}')
        parts.append('</g>')
    for i, (key, node) in enumerate(nodes.items()):
        item = node.data
        x, y, w, h = node.x, node.y, node.width, node.height
        color = colors[int(item.get("accent", 0))]
        nid = f"{pid}-node-{key}"
        shape = item.get("shape", "card")
        motion = item.get("motion", "none")
        parts.append(f'<g id="{nid}" data-flow-node="{key}">')
        if shape == "card":
            parts.append(f'<rect x="{n(x-w/2)}" y="{n(y-h/2)}" width="{n(w)}" height="{n(h)}" '
                         f'rx="{0 if style.get("frame") == "square" else 12}" fill="{palette["card"]}" stroke="{color}" stroke-opacity=".7" stroke-width="1.5"/>')
        scale = 1 if compact else 1.55
        cy = y - (15 if compact else 20)
        radius = 13 * scale
        if shape == "diamond":
            diamond = f"{n(x)},{n(cy-radius)} {n(x+radius)},{n(cy)} {n(x)},{n(cy+radius)} {n(x-radius)},{n(cy)}"
            parts.append(f'<polygon points="{diamond}" fill="{color}" fill-opacity=".20" stroke="{color}" stroke-width="1.6"/>')
        else:
            parts.append(f'<circle cx="{n(x)}" cy="{n(cy)}" r="{n(radius)}" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="1.4"/>')
        glyph = render_motif(item["motif"], color, n) if "motif" in item else GLYPHS[item.get("icon", "dot")]
        parts.append(f'<g transform="translate({n(x)} {n(cy)}) scale({n(scale)})" '
                     f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" '
                     f'stroke-linejoin="round">{glyph}</g>')
        mark = f"{nid}-mark"
        dash = {"dashed": (19, 9, 3, 12), "segmented": (8, 6), "orbit": (88, 25)}[style.get("ring", "dashed")]
        ring_dashes = " ".join(n(v * scale) for v in dash)
        parts.append(f'<circle id="{mark}" data-living-motion="{motion}" cx="{n(x)}" cy="{n(cy)}" r="{n(18*scale)}" '
                     f'fill="none" stroke="{color}" stroke-width="{n(1.8*scale)}" stroke-dasharray="{ring_dashes}" opacity=".85"/>')
        if animated and motion != "none":
            period = duration / item.get("cycles", 2)
            css.append(f'#{mark}{{transform-box:fill-box;transform-origin:center;'
                       f'animation:{pid}-{motion} {period:.9f}s {-period*(i%4)/4:.9f}s infinite '
                       f'{"linear" if motion == "spin" else "ease-in-out"}}}')
        if shape != "card":
            parts.append(f'<rect x="{n(x-w/2)}" y="{n(y+(4 if compact else 12))}" width="{n(w)}" height="{32 if compact else 42}" rx="8" fill="{palette["card"]}"/>')
        parts.append('<g text-anchor="middle">'+textblock(item["label"], x, y+(15 if compact else 29), w-14,
                                                        12 if compact else 18, ink, "650", lines=2,
                                                        step=14 if compact else 19)+'</g></g>')
    return "\n".join(parts), css
