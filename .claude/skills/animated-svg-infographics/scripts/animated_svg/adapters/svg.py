"""SVG/HTML output adapters for Scene; only typed, escaped primitives."""
from html import escape
import math

from ..core.scene import network_geometry, SceneError, wrap_lines
from .style_svg import palette_for, background_pattern


def xml(value):
    return escape(str(value), quote=True)


def n(value):
    return f"{value:.3f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)


PALETTES = {
    "editorial": {"background": "#efece6", "card": "#fbfaf6", "ink": "#292721",
                  "subtle": "#736d63", "stroke": "#332f2a", "soft": "#d8d2c8",
                  "colors": ("#c87450", "#618994", "#9ba66e", "#d8a53d", "#9e7fad", "#567a69")},
    "dark": {"background": "#121722", "card": "#202735", "ink": "#f6f1e8",
             "subtle": "#bbc4cd", "stroke": "#d6dde4", "soft": "#445160",
             "colors": ("#fba47c", "#75b4cc", "#b0c986", "#fbd185", "#cba5ea", "#9ec9ad")},
    "aurora": {"background": "#080e1e", "card": "#131d35", "ink": "#f0f7ff",
               "subtle": "#a9b9d1", "stroke": "#364665", "soft": "#304260",
               "colors": ("#45e0f5", "#aa8bff", "#fc86b8", "#ffca73", "#65e6bb", "#ff9b7a")},
}


split_lines = wrap_lines


def textblock(value, x, y, width, size, color, weight="400", lines=3, step=None):
    runs = split_lines(value, width, size, lines)
    height = step or round(size * 1.28)
    inner = "".join(f'<tspan x="{n(x)}" y="{n(y + i * height)}">{xml(line)}</tspan>'
                    for i, line in enumerate(runs))
    return f'<text font-size="{size}" font-weight="{weight}" fill="{color}">{inner}</text>'


def render_panel_content(box, palette, prefix, animated):
    panel, width, height = box.panel, box.width, box.height
    kind, data, pid = panel.kind, panel.data, f"{prefix}-{panel.id}"
    body_top = 54
    body_height = height - body_top - 13
    usable_width = width - 32
    ink, muted, colors = palette["ink"], palette["subtle"], palette["colors"]
    parts = []
    aurora = palette is PALETTES["aurora"]
    # Stable class names for data-local effects; panel-level motion remains separate.
    if kind == "network":
        pts, links = network_geometry(panel, usable_width, body_height)
        if aurora:
            # Static, clipped glows sit behind the geometry; the CSS animation
            # still acts on the exact same 214 points and links.
            for i, (cx, cy, radius) in enumerate(((usable_width*.29,body_height*.43,body_height*.48),
                                                   (usable_width*.70,body_height*.52,body_height*.41),
                                                   (usable_width*.48,body_height*.77,body_height*.30))):
                parts.append(f'<circle cx="{n(cx+16)}" cy="{n(cy+body_top)}" '
                             f'r="{n(radius)}" fill="url(#{prefix}-network-glow-{i})" opacity=".8"/>')
            if width > 510:
                for i, cluster in enumerate(data["clusters"]):
                    lx = 23 + i * min(128, (width - 38)/len(data["clusters"]))
                    parts.append(f'<circle cx="{n(lx)}" cy="69" r="3" fill="{colors[i % len(colors)]}"/>')
                    parts.append(f'<text x="{n(lx+9)}" y="72" font-size="10" '
                                 f'fill="{muted}" font-weight="550">{xml(cluster["label"].upper())}</text>')
        parts.append(f'<g transform="translate(16 {body_top})">')
        for i, (src, dst) in enumerate(links):
            ax, ay, ga = pts[src]
            bx, by, gb = pts[dst]
            parts.append(f'<path id="{pid}-link-{i}" class="scene-link" pathLength="1" '
                         f'd="M{n(ax)} {n(ay)} L{n(bx)} {n(by)}" stroke="{palette["soft"]}"/>' )
        for i, (x, y, group) in enumerate(pts):
            radius = (2.9 + (i % 11 == 0) * 2.0) if aurora else (2.2 + (i % 7 == 0) * 1.3)
            if aurora and i % 19 == 0:
                parts.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(radius*2.7)}" '
                             f'fill="{colors[group % len(colors)]}" opacity=".13"/>')
            parts.append(f'<circle id="{pid}-particle-{i}" class="scene-particle" '
                         f'cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{colors[group % len(colors)]}"/>')
        parts.append('</g>')
        parts.append(f'<text x="{n(width-14)}" y="{n(height-12)}" text-anchor="end" '
                     f'font-size="11" fill="{muted}">{len(pts)} particles · {len(links)} relations</text>')
    elif kind == "bars":
        seq = data["items"]
        count = len(seq)
        chart_top = body_top + 9
        chart_bottom = height - 31
        chart_h = chart_bottom - chart_top
        cell = usable_width / count
        maximum = max((item["value"] for item in seq), default=1) or 1
        if aurora:
            for frac in (.25, .5, .75):
                yy = chart_bottom - chart_h * frac
                parts.append(f'<path d="M16 {n(yy)} H{n(width-16)}" '
                             f'stroke="{palette["soft"]}" stroke-width=".7" '
                             f'opacity=".7" stroke-dasharray="3 6"/>')
        for i, item in enumerate(seq):
            bar_w = min(36, cell * .48)
            val_h = max(4, chart_h * item["value"] / maximum)
            x = 16 + (i + .5) * cell - bar_w / 2
            y = chart_bottom - val_h
            parts.append(f'<rect id="{pid}-bar-{i}" class="scene-grow" x="{n(x)}" y="{n(y)}" '
                         f'width="{n(bar_w)}" height="{n(val_h)}" rx="4" fill="{colors[i % len(colors)]}"/>')
            if aurora:
                parts.append(f'<text x="{n(x+bar_w/2)}" y="{n(max(body_top+8,y-8))}" '
                             f'text-anchor="middle" font-size="10" font-weight="700" '
                             f'fill="{colors[i%len(colors)]}">{n(item["value"])}</text>')
            parts.append(f'<text x="{n(x+bar_w/2)}" y="{n(height-11)}" text-anchor="middle" '
                         f'font-size="10" fill="{muted}">{xml(item["label"])}</text>')
    elif kind == "donut":
        total = sum(x["value"] for x in data["segments"])
        radius = min(body_height * .37, width * .20)
        center_x = width * .38
        center_y = body_top + body_height * .48
        circumference = 2 * math.pi * radius
        acc = 0
        if aurora:
            parts.append(f'<circle cx="{n(center_x)}" cy="{n(center_y)}" '
                         f'r="{n(radius+10)}" fill="none" stroke="{palette["soft"]}" '
                         f'stroke-width=".7" opacity=".65"/>')
        parts.append(f'<circle cx="{n(center_x)}" cy="{n(center_y)}" r="{n(radius)}" fill="none" '
                     f'stroke="{palette["soft"]}" stroke-width="15"/>')
        for i, item in enumerate(data["segments"]):
            arc = item["value"] / total * circumference
            parts.append(f'<circle id="{pid}-arc-{i}" class="scene-arc" '
                         f'cx="{n(center_x)}" cy="{n(center_y)}" r="{n(radius)}" fill="none" '
                         f'stroke="{colors[i % len(colors)]}" stroke-width="15" '
                         f'stroke-dasharray="{n(arc)} {n(circumference)}" '
                         f'stroke-dashoffset="{n(-acc)}" '
                         f'transform="rotate(-90 {n(center_x)} {n(center_y)})"/>')
            acc += arc
        parts.append(textblock(data.get("center") or "MIX", center_x-radius*.64,
                               center_y+5, radius*1.35, 18, ink, "700", 2))
        for i, item in enumerate(data["segments"][:4]):
            parts.append(f'<circle cx="{n(width*.70)}" cy="{n(body_top+18+i*24)}" r="5" '
                         f'fill="{colors[i % len(colors)]}"/>')
            parts.append(textblock(item["label"], width*.70+12, body_top+22+i*24,
                                   width*.26-10, 11, muted, lines=1))
    elif kind == "sparkline":
        series = data["points"]
        low, high = min(series), max(series)
        spread = high - low or 1
        x0, x1 = 21, width - 21
        y0, y1 = body_top + 18, height - 46
        for fraction in (0, .5, 1):
            yy = y0 + (y1 - y0) * fraction
            parts.append(f'<path d="M{n(x0)} {n(yy)} H{n(x1)}" stroke="{palette["soft"]}" '
                         f'stroke-width=".8" stroke-dasharray="3 5" fill="none"/>')
        coordinates = [(x0 + (x1-x0)*i/(len(series)-1),
                        y1 - (float(value)-low)/spread * (y1-y0))
                       for i, value in enumerate(series)]
        direction = ' '.join(f'{"M" if i == 0 else "L"}{n(x)} {n(y)}'
                             for i, (x, y) in enumerate(coordinates))
        parts.append(f'<path id="{pid}-trend" class="scene-trend" pathLength="1" '
                     f'd="{direction}" fill="none" stroke="{colors[0]}" '
                     f'stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
        last_x, last_y = coordinates[-1]
        parts.append(f'<circle cx="{n(last_x)}" cy="{n(last_y)}" r="4" '
                     f'fill="{colors[0]}" stroke="{palette["card"]}" stroke-width="2"/>')
        if data.get("caption"):
            caption_lines = wrap_lines(data["caption"], usable_width, 13, 2)
            parts.append(textblock(data["caption"], x0,
                                   height - 14 - 17 * (len(caption_lines)-1),
                                   usable_width, 13, muted, lines=2))
    elif kind == "counter":
        val = data["value"]
        if val >= 1000000:
            shown = f'{val/1000000:,.1f}M'
        elif val >= 1000:
            shown = f'{val/1000:,.0f}K'
        else:
            shown = f'{val:,}'
        shown += data.get("suffix", "")
        x, y = 16, body_top + min(68, body_height*.60)
        size = min(58, max(32, width * .17))
        parts.append(f'<text id="{pid}-counter-final" class="scene-counter-final" x="{x}" y="{n(y)}" '
                     f'font-size="{n(size)}" font-weight="760" fill="{colors[0]}">{xml(shown)}</text>')
        if animated:
            # Discrete numerical SVG frames make count-up visible in standalone
            # script-free SVG and in the HTML player through the same CSS timeline.
            for i in range(36):
                interim = round(val * i / 36)
                if val >= 1000000:
                    label = f'{interim/1000000:,.1f}M'
                elif val >= 1000:
                    label = f'{interim/1000:,.0f}K'
                else:
                    label = f'{interim:,}'
                label += data.get("suffix", "")
                parts.append(f'<text id="{pid}-counter-frame-{i}" class="scene-counter-frame" '
                             f'x="{x}" y="{n(y)}" font-size="{n(size)}" font-weight="760" '
                             f'fill="{colors[0]}" opacity="0">{xml(label)}</text>')
        if data.get("caption"):
            parts.append(textblock(data["caption"], x, min(height-20, y+28), usable_width, 13, muted, lines=2))
    elif kind == "progress":
        fraction = data["value"] / data.get("maximum", 100)
        y = body_top + body_height * .47
        parts.append(f'<rect x="16" y="{n(y)}" width="{n(usable_width)}" height="19" rx="8" fill="{palette["soft"]}"/>')
        parts.append(f'<rect id="{pid}-progress" class="scene-grow-x" x="16" y="{n(y)}" '
                     f'width="{n(usable_width*fraction)}" height="19" rx="8" fill="{colors[2]}"/>')
        parts.append(f'<text x="17" y="{n(y-13)}" font-size="24" font-weight="700" fill="{ink}">{n(round(fraction*100,1))}%</text>')
        if data.get("caption"):
            parts.append(textblock(data["caption"], 16, min(y+49,height-18), usable_width, 13, muted, lines=2))
    elif kind == "tiles":
        seq = data["items"]
        cols = min(3, len(seq))
        rows = math.ceil(len(seq) / cols)
        tile_h = min(55, max(26, (body_height - (rows - 1)*8) / rows))
        tile_w = (usable_width - (cols - 1)*9) / cols
        for i, label in enumerate(seq):
            x, y = 16 + (i%cols)*(tile_w+9), body_top+5+(i//cols)*(tile_h+8)
            tile_fill = "#1c2a48" if aurora else palette["card"]
            parts.append(f'<g id="{pid}-tile-{i}" class="scene-tile"><rect x="{n(x)}" y="{n(y)}" '
                         f'width="{n(tile_w)}" height="{n(tile_h)}" rx="8" '
                         f'fill="{tile_fill}" stroke="{palette["soft"]}"/>')
            if aurora:
                parts.append(f'<rect x="{n(x+6)}" y="{n(y+8)}" width="4" '
                             f'height="{n(max(10,tile_h-16))}" rx="2" '
                             f'fill="{colors[i % len(colors)]}" opacity=".9"/>')
            parts.append(textblock(label, x+(14 if aurora else 7), y+tile_h/2+4,
                                   tile_w-(21 if aurora else 14), 11, ink, "650", lines=2))
            parts.append('</g>')
    elif kind in ("list", "text"):
        seq = data["items"] if kind == "list" else [data["body"]]
        if len(seq) > 7 and body_height < 250:
            raise SceneError(f"{panel.id} needs more height for list items")
        row_h = min(31, body_height / max(1,len(seq)))
        if aurora and kind == "list" and len(seq) > 1:
            parts.append(f'<path d="M23 {n(body_top+13)} V{n(body_top+13+(len(seq)-1)*row_h)}" '
                         f'stroke="{palette["soft"]}" stroke-width="2"/>')
        for i, item in enumerate(seq):
            y = body_top + 17 + i*row_h
            parts.append(f'<circle cx="23" cy="{n(y-4)}" r="3" fill="{colors[i%len(colors)]}"/>')
            parts.append(textblock(item, 36, y, width-52, 13, ink, lines=2))
    return "\n".join(parts)


class SvgRenderer:
    def __init__(self, animated=False, prefix="bento"):
        self.animated = animated
        self.prefix = prefix

    def render(self, composition, beats=None):
        scene = composition.scene
        palette = palette_for(scene, PALETTES)
        if scene.layout_kind == "canvas":
            from .artboard_svg import render_artboard
            return render_artboard(composition, palette, self.prefix, self.animated, xml, n, background_pattern)
        p = self.prefix
        bg, ink, muted = palette["background"], palette["ink"], palette["subtle"]
        css = [f'#{p}-root{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}}',
               f'#{p}-root text{{font-family:inherit}}',
               f'#{p}-root .scene-link{{fill:none;stroke-width:{.85 if scene.theme == "aurora" else .7};'
               f'opacity:{.42 if scene.theme == "aurora" else .6}}}']
        if self.animated:
            css += [f'@keyframes {p}-fade{{from{{opacity:0}}to{{opacity:1}}}}',
                    f'@keyframes {p}-rise{{from{{opacity:0;transform:translateY(17px)}}to{{opacity:1;transform:translateY(0)}}}}',
                    f'@keyframes {p}-pulse{{0%,100%{{opacity:1}}50%{{opacity:.45}}}}',
                    f'@keyframes {p}-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}',
                    f'@keyframes {p}-grow{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}',
                    f'@keyframes {p}-growx{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}',
                    f'@keyframes {p}-countframe{{0%{{opacity:0}}.1%{{opacity:1}}99.9%{{opacity:1}}100%{{opacity:0}}}}',
                    f'@keyframes {p}-counterfinal{{from{{opacity:0}}to{{opacity:1}}}}',
                    f'#{p}-root .scene-grow{{transform-box:fill-box;transform-origin:center bottom}}',
                    f'#{p}-root .scene-grow-x{{transform-box:fill-box;transform-origin:left center}}']
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" id="{p}-root" class="asvg-bento-svg" '
                 f'data-asvg-scene="{p}" lang="{xml(scene.labels.lang)}" xml:lang="{xml(scene.labels.lang)}" role="img" '
                 f'aria-labelledby="{p}-title {p}-desc" '
                 f'width="{composition.width}" height="{composition.height}" '
                 f'viewBox="0 0 {composition.width} {composition.height}">',
                 f'<title id="{p}-title">{xml(scene.title)}</title>',
                 f'<desc id="{p}-desc">{xml(scene.description or "Illustrative rich infographic with multiple animated panels.")}</desc>',
                 f'<rect width="{composition.width}" height="{composition.height}" fill="{bg}"/>']
        if scene.style is not None:
            pattern = background_pattern(composition, palette, p, n)
            if pattern:
                parts.append(pattern)
        if scene.theme == "aurora":
            # Gradient IDs are scoped to this SVG instance: the wide and
            # compact variants coexist in one HTML document.
            defs = f'''<defs>
            <linearGradient id="{p}-backdrop" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#0c142b"/><stop offset=".58" stop-color="#080f22"/>
              <stop offset="1" stop-color="#11122d"/>
            </linearGradient>
            <linearGradient id="{p}-card" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#192540"/><stop offset="1" stop-color="#111a2e"/>
            </linearGradient>
            <linearGradient id="{p}-card-network" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#151e38"/><stop offset=".6" stop-color="#121d33"/>
              <stop offset="1" stop-color="#11182c"/>
            </linearGradient>
            <linearGradient id="{p}-hero-accent" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stop-color="#45e0f5"/><stop offset=".52" stop-color="#aa8bff"/>
              <stop offset="1" stop-color="#fc86b8"/>
            </linearGradient>
            <radialGradient id="{p}-hero-halo"><stop stop-color="#6844a7" stop-opacity=".36"/>
              <stop offset="1" stop-color="#6844a7" stop-opacity="0"/></radialGradient>
            <radialGradient id="{p}-network-glow-0"><stop stop-color="#7e69ec" stop-opacity=".32"/>
              <stop offset="1" stop-color="#7e69ec" stop-opacity="0"/></radialGradient>
            <radialGradient id="{p}-network-glow-1"><stop stop-color="#30dce8" stop-opacity=".22"/>
              <stop offset="1" stop-color="#30dce8" stop-opacity="0"/></radialGradient>
            <radialGradient id="{p}-network-glow-2"><stop stop-color="#ffaf5d" stop-opacity=".16"/>
              <stop offset="1" stop-color="#ffaf5d" stop-opacity="0"/></radialGradient>
            </defs>'''
            parts.append(defs)
            parts.append(f'<rect width="{composition.width}" height="{composition.height}" '
                         f'fill="url(#{p}-backdrop)"/>')
            parts.append(f'<circle cx="{n(composition.width*.76)}" cy="20" '
                         f'r="{n(composition.width*.43)}" '
                         f'fill="url(#{p}-hero-halo)" opacity=".7"/>')
            if not composition.compact:
                parts.append(f'<path d="M{scene.padding} 112 H{composition.width-scene.padding}" '
                             f'stroke="url(#{p}-hero-accent)" opacity=".30" stroke-width="1"/>')
        header_size = 27 if composition.compact else (42 if scene.theme == "aurora" else 38)
        parts.append(textblock(scene.title, 18 if composition.compact else scene.padding,
                               43 if composition.compact else 47,
                               composition.width - 44, header_size, ink, "800",
                               lines=2 if composition.compact else 1, step=29))
        # Keep the full user-authored explanation visible, including important
        # qualifications; the compact canvas grows with wrapped header text.
        title_lines = wrap_lines(scene.title, composition.width - 44,
                                    header_size, 2 if composition.compact else 1)
        subtitle_y = max(90, 43 + (len(title_lines) - 1) * 29 + 35) if composition.compact else 79
        parts.append(textblock(scene.description, 18 if composition.compact else scene.padding,
                               subtitle_y, composition.width - 40,
                               13 if composition.compact else 17,
                               muted, lines=8 if composition.compact else 2, step=19))
        if scene.theme != "aurora" and scene.labels.eyebrow:
            parts.append(f'<text x="{composition.width-18}" y="25" text-anchor="end" '
                         f'font-size="11" fill="{muted}">{xml(scene.labels.eyebrow)}</text>')
        if scene.theme == "aurora":
            # Small brand mark and an accent rail make the hero legible without
            # relying on any external icon or font asset.
            hero_x = 18 if composition.compact else scene.padding
            parts.append(f'<rect x="{hero_x}" y="6" width="21" height="4" rx="2" '
                         f'fill="url(#{p}-hero-accent)"/>')
            if not composition.compact:
                parts.append(f'<rect x="{n(composition.width-276)}" y="13" width="244" height="27" '
                             f'rx="13.5" fill="#1c2743" stroke="#344767" stroke-width=".9"/>')
                parts.append(f'<circle cx="{n(composition.width-257)}" cy="26" r="4" fill="#65e6bb"/>')
                particle_count = sum(sum(c["count"] for c in item.data["clusters"])
                                     for item in scene.panels if item.kind == "network")
                if scene.playback == "loop":
                    node_count = sum(len(item.data["nodes"]) for item in scene.panels if item.kind == "flow")
                    badge = f"{node_count} NODES / CONTINUOUS LOOP"
                else:
                    badge = (f"{len(scene.panels)} PANELS / {particle_count} NODES / "
                             f"{n(scene.duration)} SEC")
                parts.append(f'<text x="{n(composition.width-243)}" y="30" font-size="10.5" '
                             f'letter-spacing=".7" font-weight="700" fill="#b9cbeb">'
                             f'{xml(badge)}</text>')
            underline_y = (subtitle_y + len(wrap_lines(scene.description,
                           composition.width - 40, 13, 8))*19 + 10) if composition.compact else 100
            parts.append(f'<rect x="{hero_x}" y="{n(underline_y)}" '
                         f'width="{75 if composition.compact else 116}" height="3.5" '
                         f'rx="1.75" fill="url(#{p}-hero-accent)"/>')
        for panel_index, box in enumerate(composition.panels):
            panel = box.panel
            x,y,w,h = box.x,box.y,box.width,box.height
            pid = f"{p}-{panel.id}"
            parts.append(f'<g transform="translate({n(x)} {n(y)})"><g id="{pid}" class="scene-panel" '
                         f'data-panel-id="{panel.id}" data-panel-type="{panel.kind}">')
            if scene.theme == "aurora":
                accent = palette["colors"][panel_index % len(palette["colors"])]
                bg_id = f"{p}-card-network" if panel.kind == "network" else f"{p}-card"
                # Cheap vector shadow; avoid a filter across hundreds of animated nodes.
                parts.append(f'<rect x="2" y="5" width="{n(w-3)}" height="{n(h-6)}" '
                             f'rx="19" fill="#020715" opacity=".40"/>')
                parts.append(f'<rect x=".75" y=".75" width="{n(w-1.5)}" height="{n(h-1.5)}" '
                             f'rx="18" fill="url(#{bg_id})" stroke="{palette["stroke"]}" stroke-width="1.15"/>')
                # Short color rail plus a subtle status pill instead of a thick top bar.
                parts.append(f'<rect x="17" y="0" width="{n(min(106,w*.27))}" height="3" '
                             f'rx="1.5" fill="{accent}"/>')
                heading = panel.title.split("  ", 1)
                idx = heading[0] if len(heading)>1 and heading[0].isdigit() else "•"
                title = heading[1] if len(heading)>1 and heading[0].isdigit() else panel.title
                parts.append(f'<rect x="16" y="15" width="29" height="23" rx="7" '
                             f'fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".5"/>')
                parts.append(f'<text x="30.5" y="31" text-anchor="middle" font-size="11" '
                             f'font-weight="800" fill="{accent}">{xml(idx)}</text>')
                parts.append(textblock(title, 54, 31, w-70,
                                       12 if composition.compact else 14, ink, "750", lines=2))
                parts.append(f'<path d="M16 49 H{n(w-16)}" stroke="{palette["soft"]}" '
                             f'opacity=".70" stroke-width=".8"/>')
            else:
                frame = (scene.style or {}).get("frame", "rounded")
                if frame != "open":
                    parts.append(f'<rect x="0.75" y="0.75" width="{n(w-1.5)}" height="{n(h-1.5)}" '
                                 f'rx="{0 if frame == "square" else 13}" fill="{palette["card"]}" stroke="{palette["stroke"]}" stroke-width="1.6"/>')
                parts.append(f'<rect x="0" y="0" width="{n(w)}" height="4" rx="2" '
                             f'fill="{palette["colors"][sum(map(ord,panel.id)) % 6]}"/>')
                parts.append(textblock(panel.title, 16, 29, w-32, 13 if composition.compact else 15, ink, "750", lines=2))
                parts.append(f'<path d="M13 44 H{n(w-13)}" stroke="{palette["soft"]}" stroke-width="1"/>')
            if panel.kind == "flow":
                from .flow_svg import render_flow
                graphic, motion_css = render_flow(box, palette, p, self.animated, composition.compact,
                                                  scene.duration, n, xml, textblock, scene.style)
                parts.append(graphic)
                css.extend(motion_css)
            else:
                parts.append(render_panel_content(box, palette, p, self.animated))
            parts.append('</g></g>')
        if scene.labels.footer:
            parts.append(f'<text x="{scene.padding if not composition.compact else 16}" y="{composition.height-12}" '
                         f'font-size="11" fill="{muted}">{xml(scene.labels.footer)}</text>')
        if self.animated:
            by_panel = {box.panel.id: box for box in composition.panels}
            for a in scene.animations:
                target = f'#{p}-{a.target}'
                start, duration = n(a.start),n(a.duration)
                if a.effect in ("fade","rise","pulse"):
                    css.append(f'{target}{{animation:{p}-{a.effect} {duration}s {start}s 1 both ease-out}}')
                elif a.effect == "stagger":
                    box = by_panel[a.target]
                    count = sum(x["count"] for x in box.panel.data["clusters"]) if box.panel.kind=="network" else len(box.panel.data["items"])
                    suffix = "particle" if box.panel.kind=="network" else "tile"
                    local_d = min(.7, max(.38, a.duration / max(2, count//12)))
                    for i in range(count):
                        delay = a.start+(a.duration-local_d)*i/max(1,count-1)
                        css.append(f'#{p}-{a.target}-{suffix}-{i}{{animation:{p}-rise {n(local_d)}s {n(delay)}s 1 both ease-out}}')
                elif a.effect == "draw":
                    box = by_panel[a.target]
                    # All links draw together: one scoped CSS selector instead
                    # of up to 400 identical rules. Geometry is unchanged.
                    if box.panel.kind == "sparkline":
                        css.append(f'#{p}-{a.target}-trend{{stroke-dasharray:1;animation:{p}-draw '
                                   f'{duration}s {start}s 1 both ease-in-out}}')
                    else:
                        css.append(f'{target} .scene-link{{stroke-dasharray:1;animation:{p}-draw '
                                   f'{duration}s {start}s 1 both ease-in-out}}')
                elif a.effect == "grow":
                    box = by_panel[a.target]
                    if box.panel.kind=="bars":
                        count = len(box.panel.data["items"])
                        # Keep every bar *inside* the validated animation window.
                        # Previously an extra .08s per bar extended past the
                        # scene end when the author used its entire duration.
                        step = min(.08, a.duration * .25 / max(1, count - 1))
                        local_d = a.duration - step * (count - 1)
                        for i in range(count):
                            css.append(f'#{p}-{a.target}-bar-{i}{{animation:{p}-grow '
                                       f'{n(local_d)}s {n(a.start + step*i)}s 1 both ease-out}}')
                    elif box.panel.kind=="progress":
                        css.append(f'#{p}-{a.target}-progress{{animation:{p}-growx {duration}s {start}s 1 both ease-out}}')
                    elif box.panel.kind=="donut":
                        values = box.panel.data["segments"]
                        total = sum(item["value"] for item in values)
                        body_h = box.height - 67
                        circumference = 2 * math.pi * min(body_h * .37, box.width * .20)
                        for i, item in enumerate(values):
                            arc = item["value"] / total * circumference
                            key = f'{p}-arc-{a.target}-{i}'
                            css.append(f'@keyframes {key}{{from{{stroke-dasharray:0 {n(circumference)}}}'
                                       f'to{{stroke-dasharray:{n(arc)} {n(circumference)}}}}}')
                            css.append(f'#{p}-{a.target}-arc-{i}{{animation:{key} '
                                       f'{duration}s {start}s 1 both ease-out}}')
                elif a.effect == "count-up":
                    for i in range(36):
                        delay=a.start + i*a.duration/36
                        css.append(f'#{p}-{a.target}-counter-frame-{i}{{animation:{p}-countframe '
                                   f'{n(a.duration/36)}s {n(delay)}s 1 both linear}}')
                    css.append(f'#{p}-{a.target}-counter-final{{animation:{p}-counterfinal .08s '
                               f'{n(a.start+a.duration-.08)}s 1 both linear}}')
            if scene.playback == "loop":
                # Opt-in motion: every keyframe and animation declaration lives
                # inside no-preference; packets stay hidden unless it matches.
                motion = [c for c in css if c.startswith('@keyframes') or 'animation:' in c]
                css = [c for c in css if c not in motion]
                css.append('.pkt{display:none}')
                css.append('@media(prefers-reduced-motion:no-preference){'
                           + "\n".join(motion + [f'#{p}-root .pkt{{display:inline}}'])
                           + '}')
            else:
                css.append(f'@media(prefers-reduced-motion:reduce){{#{p}-root *{{animation:none!important}} '
                           f'#{p}-root .scene-counter-frame{{opacity:0!important}}}}')
        parts.insert(3, '<style>'+"\n".join(css)+'</style>')
        parts.append('</svg>')
        return '\n'.join(parts)+'\n'


def panel_transcript(panel):
    """Describe every visual data value in an accessible HTML text equivalent.

    This is deliberately plain text: escaping happens at the HTML boundary,
    and the graph still reflects illustrative/user-supplied values only.
    """
    data = panel.data
    kind = panel.kind
    if kind == "artboard":
        from ..core.artboard import flatten
        details = "; ".join(dict.fromkeys(obj.get("label") or obj.get("text") for obj in flatten(data["objects"])
                                         if obj.get("label") or obj.get("text")))
    elif kind == "network":
        clusters = "; ".join(f"{item['label']}: {item['count']} points"
                             for item in data["clusters"])
        details = f"Clusters: {clusters}; links: {data.get('links', 'automatic')}"
    elif kind == "flow":
        labels = {item["id"]: item["label"] for item in data["nodes"]}
        details = "; ".join(f"{labels[edge['from']]} → {labels[edge['to']]}" for edge in data["edges"])
    elif kind == "bars":
        details = "; ".join(f"{item['label']}: {item['value']}" for item in data["items"])
    elif kind == "donut":
        details = "; ".join(f"{item['label']}: {item['value']}" for item in data["segments"])
    elif kind == "counter":
        details = f"Value: {data['value']}{data.get('suffix', '')}; {data.get('caption', '')}"
    elif kind == "progress":
        details = f"Value: {data['value']} of {data.get('maximum', 100)}; {data.get('caption', '')}"
    elif kind == "sparkline":
        details = "Trend values: " + ", ".join(str(value) for value in data["points"])
        if data.get("caption"):
            details += "; " + data["caption"]
    elif kind in ("list", "tiles"):
        details = "; ".join(data["items"])
    else:
        details = data["body"]
    return f'<li><strong>{xml(panel.title)}</strong> — {xml(kind)}: {xml(details)}</li>'


class HtmlRenderer:
    """HTML player owns controls, not timing or graphic data."""
    def render(self, composition, beats=None):
        from ..core.scene import layout_scene
        scene = composition.scene
        wide = SvgRenderer(True, "wide2").render(composition)
        compact = SvgRenderer(True, "compact2").render(layout_scene(scene, compact=True))
        transcript = '\n'.join(panel_transcript(p) for p in scene.panels)
        player_script = LOOP_PLAYER_SCRIPT if scene.playback == "loop" else PLAYER_SCRIPT
        if scene.layout_kind == "canvas":
            player_script = artboard_player(player_script)
        palette = palette_for(scene, PALETTES)
        button_bg = "#33476d" if scene.theme == "aurora" else "#292721"
        button_focus = "#45e0f5" if scene.theme == "aurora" else "#618994"
        return f'''<!doctype html>
<html lang="{xml(scene.labels.lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{xml(scene.title)}</title><style>
body{{margin:0;color:{palette["ink"]};background:{palette["background"]};font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1480px;margin:auto;padding:16px}}.asvg-wide svg,.asvg-compact svg{{width:100%;height:auto;display:block}}
.asvg-compact{{display:none}}.controls{{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:18px auto;max-width:760px}}
.controls button{{padding:10px 15px;min-height:44px;background:{button_bg};color:#fff;border:0;border-radius:8px;font:inherit;cursor:pointer}}
.controls input{{flex:1;min-width:100px}}.controls button:disabled{{opacity:.45}}button:focus-visible,input:focus-visible{{outline:3px solid {button_focus};outline-offset:3px}}
.sr-only{{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}}
@media(max-width:780px){{.asvg-wide{{display:none}}.asvg-compact{{display:block}}main{{padding:5px}}}}
@media print{{.controls{{display:none}}}}
</style></head><body><main id="bento-player"><h1 class="sr-only">{xml(scene.title)}</h1>
<div class="asvg-wide">{wide}</div><div class="asvg-compact">{compact}</div>
<div class="controls" aria-label="Animation controls"><button id="bento-play">Play</button>
<button id="bento-overview">Overview</button><input id="bento-seek" type="range" min="0" max="{n(scene.duration)}" value="{n(scene.duration)}" step="0.01" aria-label="Time in seconds">
<output id="bento-clock" for="bento-seek">{n(scene.duration)} s</output></div>
<p id="bento-status" role="status" aria-live="polite">Complete overview</p>
<details><summary>Accessible panel descriptions</summary><p>{xml(scene.description)}</p><ul>{transcript}</ul></details>
<noscript>The complete overview is available in static.svg. Interactive playback requires JavaScript.</noscript>
</main><script>{player_script}</script></body></html>'''


PLAYER_SCRIPT = r'''(() => {
"use strict";
const duration = Number(document.getElementById("bento-seek").max);
const playButton = document.getElementById("bento-play");
const seek = document.getElementById("bento-seek");
const clock = document.getElementById("bento-clock");
const status = document.getElementById("bento-status");
const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
const animations = () => document.getAnimations().filter(a =>
  a.effect && a.effect.target && a.effect.target.closest(".asvg-bento-svg"));
let time = duration, playing = false, frame = 0, epoch = 0;
function applyAt(t) {
  if (!Number.isFinite(t)) throw new TypeError("Time must be finite");
  time = Math.max(0, Math.min(duration, t));
  for (const animation of animations()) { animation.pause(); animation.currentTime = time * 1000; }
  seek.value = String(time);
  seek.setAttribute("aria-valuetext", `${time.toFixed(1)} of ${duration.toFixed(1)} seconds`);
  clock.textContent = `${time.toFixed(1)} / ${duration.toFixed(1)} s`;
}
function pause() {
  playing = false; cancelAnimationFrame(frame);
  playButton.textContent = "Play";
  status.textContent = time >= duration ? "Complete overview" : "Paused";
}
function renderAt(t){applyAt(t);pause();}
function showStatic(){renderAt(duration);}
function tick(now){if (!playing) return; applyAt((now-epoch)/1000);
  if (time >= duration) pause(); else frame=requestAnimationFrame(tick);}
function play(){if(motionPreference.matches){showStatic();return;}
  if(playing){pause();return;}
  if(time >= duration)applyAt(0);
  epoch=performance.now()-time*1000;playing=true;playButton.textContent="Pause";
  status.textContent="Playing";frame=requestAnimationFrame(tick);}
function preferenceChanged(){if(motionPreference.matches)showStatic();
  playButton.disabled=motionPreference.matches;}
playButton.addEventListener("click",play);
document.getElementById("bento-overview").addEventListener("click",showStatic);
seek.addEventListener("input",()=>renderAt(Number(seek.value)));
motionPreference.addEventListener("change",preferenceChanged);
document.addEventListener("visibilitychange",()=>{if(document.hidden)pause();});
window.addEventListener("beforeprint",showStatic);
window.addEventListener("resize", () => requestAnimationFrame(() => { if (!playing) applyAt(time); }));
window.infographic=Object.freeze({durationSeconds:duration,renderAt,showStatic,play,pause,
  getTime:()=>time,isPlaying:()=>playing});
showStatic();preferenceChanged();
})();'''

# Preserve finite-player bytes for existing generated bundles.
LOOP_PLAYER_SCRIPT = PLAYER_SCRIPT.replace(
    'applyAt((now-epoch)/1000);\n  if (time >= duration) pause(); else frame=requestAnimationFrame(tick);}',
    'applyAt(((now-epoch)/1000) % duration);\n  frame=requestAnimationFrame(tick);}'
).replace(
    'showStatic();preferenceChanged();',
    'showStatic();preferenceChanged();if(!motionPreference.matches)play();'
)

def artboard_player(script):
    # Overview restores the original artwork, not a phase-shifted loop frame.
    return script.replace(
        'function applyAt(t) {',
        'function applyAt(t) { document.getElementById("bento-player").classList.remove("asvg-overview");'
    ).replace(
        'function showStatic(){renderAt(duration);}',
        'function showStatic(){renderAt(duration);document.getElementById("bento-player").classList.add("asvg-overview");}'
    ).replace(
        'if(time >= duration)applyAt(0);',
        'document.getElementById("bento-player").classList.remove("asvg-overview");if(time >= duration)applyAt(0);'
    )
