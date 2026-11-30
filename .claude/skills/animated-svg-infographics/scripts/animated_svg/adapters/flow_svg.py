"""Typed flow primitives rendered with shared SVG/CSS timeline."""
import math
from ..core.flow import flow_geometry


def render_flow(box, palette, prefix, animated, compact, duration, n, xml, textblock):
    data = box.panel.data
    pid = f"{prefix}-{box.panel.id}"
    nodes, paths = flow_geometry(data, box.width, box.height, compact)
    colors, ink = palette["colors"], palette["ink"]
    parts, css = [], []
    if animated:
        css.extend((
            f'@keyframes {pid}-stream{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-24}}}}',
            f'@keyframes {pid}-spin{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}',
            f'@keyframes {pid}-pulse{{0%,100%{{opacity:.85;transform:scale(1)}}50%{{opacity:.45;transform:scale(1.13)}}}}',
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
            parts.append(f'<path id="{eid}" data-living-motion="{motion}" d="{path}" fill="none" '
                         f'stroke="{color}" stroke-width="3.3" stroke-linecap="round" '
                         f'stroke-linejoin="round" stroke-dasharray="7 17"/>')
            period = duration / edge.get("cycles", 2)
            effect = "stream" if motion == "flow" else "edgepulse"
            css.append(f'#{eid}{{animation:{pid}-{effect} {n(period)}s '
                       f'{n(-period * (i % 5) / 5)}s infinite {"linear" if motion == "flow" else "ease-in-out"}}}')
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
                         f'rx="12" fill="{palette["card"]}" stroke="{color}" stroke-opacity=".7" stroke-width="1.5"/>')
        cy = y - 15
        if shape == "diamond":
            diamond = f"{n(x)},{n(cy-13)} {n(x+13)},{n(cy)} {n(x)},{n(cy+13)} {n(x-13)},{n(cy)}"
            parts.append(f'<polygon points="{diamond}" fill="{color}" fill-opacity=".20" stroke="{color}" stroke-width="1.6"/>')
        else:
            parts.append(f'<circle cx="{n(x)}" cy="{n(cy)}" r="13" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{n(x)}" cy="{n(cy)}" r="4" fill="{color}"/>')
        mark = f"{nid}-mark"
        parts.append(f'<circle id="{mark}" data-living-motion="{motion}" cx="{n(x)}" cy="{n(cy)}" r="18" '
                     f'fill="none" stroke="{color}" stroke-width="1.8" stroke-dasharray="19 9 3 12" opacity=".85"/>')
        if animated and motion != "none":
            period = duration / item.get("cycles", 2)
            css.append(f'#{mark}{{transform-box:fill-box;transform-origin:center;'
                       f'animation:{pid}-{motion} {n(period)}s {n(-period*(i%4)/4)}s infinite '
                       f'{"linear" if motion == "spin" else "ease-in-out"}}}')
        if shape != "card":
            parts.append(f'<rect x="{n(x-w/2)}" y="{n(y+4)}" width="{n(w)}" height="32" rx="8" fill="{palette["card"]}"/>')
        parts.append('<g text-anchor="middle">'+textblock(item["label"], x, y+15, w-14, 12, ink,
                                                        "650", lines=2, step=14)+'</g></g>')
    return "\n".join(parts), css
