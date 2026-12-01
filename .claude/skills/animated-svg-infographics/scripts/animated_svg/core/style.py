"""Bounded custom visual style and SVG geometry, never executable markup."""
import re
from copy import deepcopy
from .scene import SceneError, _record, _number, _items, _id, _string

HEX = re.compile(r"#[0-9a-fA-F]{6}\Z")
PALETTE_KEYS = ("background", "card", "ink", "subtle", "stroke", "soft", "colors")
PATTERNS = ("plain", "grid", "dots", "diagonal")
FRAMES = ("rounded", "square", "open")
RINGS = ("dashed", "segmented", "orbit")
COMMANDS = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0}
MOTIF_TYPES = ("circle", "ellipse", "rect", "polyline", "polygon", "path")


def _color(value, path):
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise SceneError(path + ": expected #RRGGBB")


def validate_style(value, theme):
    _record(value, ("palette", "pattern", "frame", "ring", "font_family"), "style")
    if theme not in ("dark", "editorial"):
        raise SceneError("Custom style requires dark or editorial base theme")
    palette = _record(value.get("palette", {}), PALETTE_KEYS, "style.palette")
    for key, color in palette.items():
        if key == "colors":
            for i, accent in enumerate(_items(color, "style.palette.colors", 6, 6)):
                _color(accent, f"style.palette.colors[{i}]")
        else:
            _color(color, "style.palette." + key)
    for key, values, default in (("pattern", PATTERNS, "plain"),
                                  ("frame", FRAMES, "rounded"),
                                  ("ring", RINGS, "dashed")):
        if value.get(key, default) not in values:
            raise SceneError("style." + key + ": unsupported option")
    if value.get("font_family", "system-ui") not in ("system-ui","sans-serif","serif","monospace"):
        raise SceneError("style.font_family must be a generic local font")
    return value


def apply_style_pack(scene_data, pack):
    """Embed a reusable visual identity into a self-contained scene."""
    from .scene import parse_scene
    _record(pack, ("id","name","theme","style"), "style pack")
    _id(pack.get("id"), "style pack.id")
    _string(pack.get("name"), "style pack.name", 80)
    theme = pack.get("theme")
    validate_style(pack.get("style"), theme)
    parse_scene(scene_data)
    result = deepcopy(scene_data)
    result["theme"] = theme
    result["style"] = deepcopy(pack["style"])
    parse_scene(result)
    return result


def _coord(value, path):
    return _number(value, path, -10, 10)


def validate_motif(value, path):
    for i, primitive in enumerate(_items(value, path, 1, 16)):
        p = f"{path}[{i}]"
        if not isinstance(primitive, dict):
            raise SceneError(p + ": expected a primitive object")
        kind = primitive.get("kind")
        if kind not in MOTIF_TYPES:
            raise SceneError(p + ": unknown SVG primitive")
        keys = {
            "circle": ("cx", "cy", "r"), "ellipse": ("cx", "cy", "rx", "ry"),
            "rect": ("x", "y", "width", "height", "rx"),
            "polygon": ("points",), "polyline": ("points",), "path": ("commands",),
        }
        _record(primitive, ("kind", "fill") + keys[kind], p)
        if primitive.get("fill", "none") not in ("none", "accent"):
            raise SceneError(p + ": fill must be none or accent")
        if kind in ("circle", "ellipse"):
            x, y = (_coord(primitive.get(k), p + "." + k) for k in ("cx", "cy"))
            rx = _number(primitive.get("r" if kind == "circle" else "rx"), p + ".radius", .1, 10)
            ry = rx if kind == "circle" else _number(primitive.get("ry"), p + ".ry", .1, 10)
            if abs(x) + rx > 10 or abs(y) + ry > 10:
                raise SceneError(p + ": primitive exceeds the -10..10 icon canvas")
        elif kind == "rect":
            x, y = (_coord(primitive.get(k), p + "." + k) for k in ("x", "y"))
            w, h = (_number(primitive.get(k), p + "." + k, .1, 20) for k in ("width", "height"))
            if x + w > 10 or y + h > 10:
                raise SceneError(p + ": rectangle exceeds the icon canvas")
            _number(primitive.get("rx", 0), p + ".rx", 0, min(w, h) / 2)
        elif kind in ("polyline", "polygon"):
            for j, pair in enumerate(_items(primitive.get("points"), p + ".points", 3 if kind == "polygon" else 2, 32)):
                for coord in _items(pair, f"{p}.points[{j}]", 2, 2):
                    _coord(coord, p + ".coordinate")
        else:
            commands = _items(primitive.get("commands"), p + ".commands", 2, 32)
            opened = False
            for j, command in enumerate(commands):
                cp = f"{p}.commands[{j}]"
                _items(command, cp, 1, 7)
                name = command[0]
                if not isinstance(name, str) or name not in COMMANDS or len(command) != COMMANDS[name] + 1:
                    raise SceneError(cp + ": use M, L, Q, C or Z with the required numeric coordinates")
                if name == "M":
                    opened = True
                elif not opened:
                    raise SceneError(cp + ": start each path with M")
                elif name == "Z":
                    opened = False
                for coord in command[1:]:
                    _coord(coord, cp + ".coordinate")
    return value
