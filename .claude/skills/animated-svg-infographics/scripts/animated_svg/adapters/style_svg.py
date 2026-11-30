"""Render validated style tokens and numeric vector primitives as SVG."""


def palette_for(scene, palettes):
    base = palettes[scene.theme]
    return {**base, **scene.style.get("palette", {})} if scene.style is not None else base


def background_pattern(composition, palette, prefix, n):
    pattern = (composition.scene.style or {}).get("pattern", "plain")
    if pattern == "plain":
        return ""
    pid = f"{prefix}-custom-pattern"
    color = palette["soft"]
    if pattern == "grid":
        mark = f'<path d="M24 0H0V24" fill="none" stroke="{color}" stroke-width="1"/>'
    elif pattern == "dots":
        mark = f'<circle cx="12" cy="12" r="1.5" fill="{color}"/>'
    else:
        mark = f'<path d="M-6 6L6 -6M0 24L24 0M18 30L30 18" fill="none" stroke="{color}" stroke-width="1"/>'
    return (f'<defs><pattern id="{pid}" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'{mark}</pattern></defs><rect width="{composition.width}" height="{composition.height}" '
            f'fill="url(#{pid})" opacity=".65"/>')


def render_motif(primitives, color, n):
    result = []
    for item in primitives:
        kind = item["kind"]
        fill = color if item.get("fill") == "accent" else "none"
        if kind in ("circle", "ellipse", "rect"):
            keys = {"circle": ("cx", "cy", "r"), "ellipse": ("cx", "cy", "rx", "ry"),
                    "rect": ("x", "y", "width", "height")}[kind]
            attrs = " ".join(f'{key}="{n(item[key])}"' for key in keys)
            if kind == "rect" and "rx" in item:
                attrs += f' rx="{n(item["rx"])}"'
        elif kind in ("polygon", "polyline"):
            attrs = 'points="' + " ".join(",".join(n(v) for v in point) for point in item["points"]) + '"'
        else:
            attrs = 'd="' + " ".join(command[0] + (" " + " ".join(n(v) for v in command[1:]) if len(command) > 1 else "")
                                      for command in item["commands"]) + '"'
        result.append(f'<{kind} {attrs} fill="{fill}"/>')
    return "".join(result)
