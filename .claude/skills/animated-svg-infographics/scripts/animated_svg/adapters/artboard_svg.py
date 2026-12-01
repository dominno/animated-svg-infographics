"""Freeform SVG graph adapter; uses the same scene, player and export pipeline."""
from ..core.artboard import motion_samples


def path_string(commands, n):
    return " ".join(row[0] + (" " + " ".join(n(v) for v in row[1:]) if len(row) > 1 else "") for row in commands)


def _number(value):
    return f"{float(value):.9f}".rstrip("0").rstrip(".")


def resolve_paint(value, palette):
    if value.startswith("@accent-"):
        return palette["colors"][int(value[-1])]
    if value.startswith("@"):
        return palette[value[1:]]
    return value


def _declaration(prop, val, n, palette):
    if prop in ("fill", "stroke"):
        return prop + ":" + resolve_paint(val, palette)
    if prop == "morph":
        return 'd:path("' + path_string(val, n) + '")'
    if prop == "translate":
        return f"transform:translate({n(val[0])}px,{n(val[1])}px)"
    if prop == "rotate":
        return f"transform:rotate({n(val)}deg)"
    if prop == "scale":
        return f"transform:scale({n(val[0])},{n(val[1])})"
    return ("stroke-dashoffset" if prop == "dash-offset" else prop) + ":" + str(val)


def _css_track(track, name, scene, n, palette):
    prop = track["property"]
    if prop == "motion-path":
        frames = []
        for at, x, y, angle in motion_samples(track["path"], track.get("orient", False)):
            declaration = f"transform:translate({n(x)}px,{n(y)}px)"
            if angle is not None:
                declaration += f" rotate({n(angle)}deg)"
            frames.append(f"{_number(at*100)}%{{{declaration}}}")
    else:
        frames = [f'{_number(frame["at"]*100)}%{{{_declaration(prop, frame["value"], n, palette)}}}'
                  for frame in track["keyframes"]]
    if scene.playback == "loop":
        period = scene.duration / track.get("cycles", 1)
        delay = -period * track.get("phase", 0)
        repeat = "infinite"
        fill = "both"
    else:
        delay = track.get("start", 0)
        period = track.get("duration", scene.duration - delay)
        repeat = "1"
        fill = "forwards"
    timing = f'{name} {_number(period)}s {_number(delay)}s {track.get("easing","linear")} {repeat} {track.get("direction","normal")} {fill}'
    return f'@keyframes {name}{{{"".join(frames)}}}', timing


def render_artboard(composition, palette, prefix, animated, xml, n, background_pattern):
    scene = composition.scene
    panel = scene.panels[0]
    family = (scene.style or {}).get("font_family", 'system-ui,-apple-system,"Segoe UI",sans-serif')
    css = [f'#{prefix}-root{{font-family:{family}}}']
    defs, body = [], []
    w, h = composition.width, composition.height
    for gradient in panel.data.get("gradients", []):
        gid = f"{prefix}-gradient-{gradient['id']}"
        if gradient["kind"] == "linear":
            x1,y1 = gradient["from"]
            x2,y2 = gradient["to"]
            tag = "linearGradient"
            attrs = f'x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"'
        else:
            cx,cy = gradient["center"]
            tag = "radialGradient"
            attrs = f'cx="{n(cx)}" cy="{n(cy)}" r="{n(gradient["radius"])}"'
        stops = "".join(f'<stop offset="{n(stop["at"])}" stop-color="{resolve_paint(stop["color"], palette)}" stop-opacity="{n(stop.get("opacity",1))}"/>' for stop in gradient["stops"])
        defs.append(f'<{tag} id="{gid}" {attrs}>{stops}</{tag}>')

    def clip_geometry(clip):
        kind = clip["kind"]
        transform = f'translate({n(clip.get("x",0))} {n(clip.get("y",0))})'
        if kind == "rect":
            attrs = f'width="{n(clip["width"])}" height="{n(clip["height"])}" rx="{n(clip.get("rx",0))}"'
        elif kind in ("circle","ellipse"):
            attrs = " ".join(f'{key}="{n(clip[key])}"' for key in (("r",) if kind == "circle" else ("rx","ry")))
        elif kind == "polygon":
            attrs = 'points="' + " ".join(",".join(n(v) for v in point) for point in clip["points"]) + '"'
        else:
            attrs = f'd="{path_string(clip["commands"], n)}"'
        return f'<{kind} transform="{transform}" {attrs}/>'

    def draw(obj):
        oid = f"{prefix}-object-{obj['id']}"
        kind = obj["kind"]
        placement = {**obj, **obj.get("mobile", {})} if composition.compact and scene.mobile_size else obj
        if not placement.get("visible", True):
            return ""
        sx, sy = placement.get("scale", [1, 1])
        transform = (f'translate({n(placement.get("x",0))} {n(placement.get("y",0))}) '
                     f'rotate({n(placement.get("rotation",0))}) scale({n(sx)} {n(sy)})')
        label = f' aria-label="{xml(obj["label"])}"' if "label" in obj else ""
        clip_attr = ""
        if "clip" in obj:
            cid = oid + "_clip"
            defs.append(f'<clipPath id="{cid}" clipPathUnits="userSpaceOnUse">{clip_geometry(obj["clip"])}</clipPath>')
            clip_attr = f' clip-path="url(#{cid})"'
        out = [f'<g id="{oid}" data-art-object="{xml(obj["id"])}" transform="{transform}" opacity="{n(obj.get("opacity",1))}"{label}{clip_attr}>']
        wrappers, paint_tracks = 0, []
        # Translation, rotation and scaling live on separate nested groups.
        # Their order is canonical, not dependent on authoring order.
        transform_order = ("motion-path", "translate", "rotate", "scale", "opacity")
        tracks = {t["property"]: t for t in obj.get("tracks", [])}
        if animated:
            for prop in transform_order:
                if prop not in tracks:
                    continue
                tid = f"{oid}_{prop}"
                key, timing = _css_track(tracks[prop], tid + "_key", scene, n, palette)
                css.extend([key, f'#{tid}{{transform-origin:0 0;animation:{timing}}}'])
                out.append(f'<g id="{tid}" data-art-track="{prop}">')
                wrappers += 1
            for prop in ("fill", "stroke", "stroke-width", "dash-offset", "morph"):
                if prop in tracks:
                    key, timing = _css_track(tracks[prop], f"{oid}_{prop}_key", scene, n, palette)
                    css.append(key)
                    paint_tracks.append(timing)
        if kind == "group":
            for child in obj["children"]:
                out.append(draw(child))
        else:
            sid = oid + "_shape"
            def paint_value(channel, fallback):
                ref = obj.get(channel + "_gradient")
                return f"url(#{prefix}-gradient-{ref})" if ref else resolve_paint(obj.get(channel, fallback), palette)
            attrs = [f'id="{sid}"', f'fill="{paint_value("fill", palette["ink"] if kind == "text" else "none")}"',
                     f'stroke="{paint_value("stroke","none")}"', f'stroke-width="{n(obj.get("stroke_width",2))}"',
                     f'stroke-linecap="{obj.get("linecap","round")}"', f'stroke-linejoin="{obj.get("linejoin","round")}"']
            for key, attr in (("fill_opacity","fill-opacity"),("stroke_opacity","stroke-opacity"),("fill_rule","fill-rule")):
                if key in obj:
                    attrs.append(f'{attr}="{n(obj[key])}"')
            if "dash" in obj:
                attrs.append('stroke-dasharray="' + " ".join(n(v) for v in obj["dash"]) + '"')
            if paint_tracks:
                css.append(f'#{sid}{{animation:{",".join(paint_tracks)}}}')
            if obj.get("arrow"):
                marker = oid + "_arrow"
                defs.append(f'<marker id="{marker}" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0 0L6 3L0 6Z" fill="{resolve_paint(obj["stroke"], palette)}"/></marker>')
                attrs.append(f'marker-end="url(#{marker})"')
            if kind == "rect":
                attrs += [f'x="0"', 'y="0"', f'width="{n(obj["width"])}"', f'height="{n(obj["height"])}"', f'rx="{n(obj.get("rx",0))}"']
            elif kind in ("circle", "ellipse"):
                attrs += ['cx="0"', 'cy="0"'] + [f'{key}="{n(obj[key])}"' for key in (("r",) if kind == "circle" else ("rx","ry"))]
            elif kind == "line":
                attrs += ['x1="0"', 'y1="0"', f'x2="{n(obj["x2"])}"', f'y2="{n(obj["y2"])}"']
            elif kind in ("polygon","polyline"):
                attrs.append('points="' + " ".join(",".join(n(v) for v in point) for point in obj["points"]) + '"')
            elif kind == "path":
                attrs.append(f'd="{path_string(obj["commands"], n)}"')
            elif kind == "text":
                attrs += [f'font-size="{n(obj.get("font_size",24))}"', f'font-weight="{obj.get("weight",400)}"', f'text-anchor="{obj.get("anchor","start")}"']
                if "font_family" in obj:
                    attrs.append(f'font-family="{obj["font_family"]}"')
            start = f'<{kind} {" ".join(attrs)}'
            out.append(start + f'>{xml(obj["text"])}</text>' if kind == "text" else start + '/>')
        out.extend("</g>" for _ in range(wrappers + 1))
        return "\n".join(out)

    body = [draw(obj) for obj in panel.data["objects"]]
    if animated:
        css.append(f'@media(prefers-reduced-motion:reduce){{#{prefix}-root *{{animation:none!important}}}}')
        css.append(f'.asvg-overview #{prefix}-root *{{animation:none!important}}')
    lang = xml(scene.labels.lang)
    root = [f'<svg xmlns="http://www.w3.org/2000/svg" id="{prefix}-root" class="asvg-bento-svg" data-asvg-scene="{prefix}" '
            f'lang="{lang}" xml:lang="{lang}" role="img" aria-labelledby="{prefix}-title {prefix}-desc" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            f'<title id="{prefix}-title">{xml(scene.title)}</title>',
            f'<desc id="{prefix}-desc">{xml(scene.description or scene.title)}</desc>',
            '<style>' + "\n".join(css) + '</style>',
            '<defs>' + "".join(defs) + '</defs>',
            f'<rect width="{w}" height="{h}" fill="{palette["background"]}"/>',
            background_pattern(composition, palette, prefix, n),
            f'<g data-panel-id="{panel.id}" data-panel-type="artboard">', *body, '</g></svg>']
    return "\n".join(root) + "\n"
