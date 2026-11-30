"""Pure, deterministic Scene v2 contracts, bento placement and motion timeline.

No network, filesystem, browser, or rendering dependencies. Scene v1 is unchanged.
"""
from dataclasses import dataclass
from math import isfinite
import re
import unicodedata
from typing import Any, Tuple


class SceneV2Error(ValueError):
    """An invalid or unrenderable rich infographic scene."""


ID = re.compile(r"[a-z][a-z0-9-]{0,39}\Z")
TYPES = frozenset(("network", "bars", "donut", "counter", "progress", "tiles", "list", "text", "sparkline"))
EFFECTS = frozenset(("fade", "rise", "pulse", "stagger", "draw", "grow", "count-up"))
SUPPORTED = {
    "stagger": ("network", "tiles"), "draw": ("network", "sparkline"),
    "grow": ("bars", "donut", "progress"), "count-up": ("counter",),
}


def _record(value, keys, path):
    if not isinstance(value, dict):
        raise SceneV2Error(f"{path} must be an object")
    extra = set(value) - set(keys)
    if extra:
        raise SceneV2Error(f"{path} has unknown fields: {', '.join(sorted(map(ascii, extra)))}")
    return value


def _number(value, path, low, high, integer=False):
    if (type(value) not in (int, float) or not isfinite(value)
            or not low <= value <= high or (integer and int(value) != value)):
        raise SceneV2Error(f"{path} must be {'an integer' if integer else 'a number'} in [{low}, {high}]")
    return int(value) if integer else float(value)


def _string(value, path, limit=120, allow_empty=False):
    if not isinstance(value, str) or len(value) > limit or (not allow_empty and not value.strip()):
        raise SceneV2Error(f"{path} must be {'a' if allow_empty else 'a nonempty'} string up to {limit} chars")
    for char in value:
        code = ord(char)
        if (code < 32 or 0x7F <= code <= 0x9F or 0xD800 <= code <= 0xDFFF
                or code in (0xFFFE, 0xFFFF) or unicodedata.category(char) in ("Cf", "Cs")):
            raise SceneV2Error(f"{path} contains invalid XML/Unicode content")
    return value


def _id(value, path):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise SceneV2Error(f"{path} must be a lowercase ASCII slug (max 40 chars)")
    return value


def _items(value, path, low, high):
    if not isinstance(value, list) or not low <= len(value) <= high:
        raise SceneV2Error(f"{path} must contain {low}–{high} items")
    return value


def _data(kind, value, path):
    if not isinstance(value, dict):
        raise SceneV2Error(f"{path} must be an object")
    keys = {
        "network": {"clusters", "links", "seed"}, "bars": {"items"},
        "donut": {"segments", "center"}, "counter": {"value", "suffix", "caption"},
        "progress": {"value", "maximum", "caption"}, "tiles": {"items"},
        "list": {"items"}, "text": {"body"}, "sparkline": {"points", "caption"},
    }
    _record(value, keys[kind], path)
    if kind == "network":
        clusters = _items(value.get("clusters"), path + ".clusters", 1, 8)
        total = 0
        for i, cluster in enumerate(clusters):
            c = _record(cluster, ("label", "count"), f"{path}.clusters[{i}]")
            _string(c.get("label"), f"{path}.clusters[{i}].label", 25)
            total += _number(c.get("count"), f"{path}.clusters[{i}].count", 1, 80, True)
        if total > 240:
            raise SceneV2Error("network cannot exceed 240 points")
        _number(value.get("links", min(total * 2, 300)), path + ".links", 0, 400, True)
        _number(value.get("seed", 21), path + ".seed", 0, 1_000_000, True)
    elif kind in ("bars", "donut"):
        key = "items" if kind == "bars" else "segments"
        seq = _items(value.get(key), f"{path}.{key}", 1, 8)
        for i, obj in enumerate(seq):
            entry = _record(obj, ("label", "value"), f"{path}.{key}[{i}]")
            _string(entry.get("label"), f"{path}.{key}[{i}].label", 10 if kind == "bars" else 28)
            _number(entry.get("value"), f"{path}.{key}[{i}].value", 0, 1_000_000)
        if kind == "donut" and sum(item["value"] for item in seq) <= 0:
            raise SceneV2Error("donut values must have positive total")
        if kind == "donut":
            _string(value.get("center", ""), path + ".center", 20, True)
    elif kind == "sparkline":
        points = _items(value.get("points"), path + ".points", 3, 32)
        for i, point in enumerate(points):
            _number(point, f"{path}.points[{i}]", 0, 1_000_000)
        _string(value.get("caption", ""), path + ".caption", 75, True)
    elif kind == "counter":
        _number(value.get("value"), path + ".value", 0, 1_000_000_000, True)
        _string(value.get("suffix", ""), path + ".suffix", 8, True)
        _string(value.get("caption", ""), path + ".caption", 75, True)
    elif kind == "progress":
        maximum = _number(value.get("maximum", 100), path + ".maximum", .01, 1_000_000)
        _number(value.get("value"), path + ".value", 0, maximum)
        _string(value.get("caption", ""), path + ".caption", 75, True)
    elif kind in ("tiles", "list"):
        seq = _items(value.get("items"), f"{path}.items", 1, 9)
        for i, text in enumerate(seq):
            _string(text, f"{path}.items[{i}]", 48)
    elif kind == "text":
        _string(value.get("body"), path + ".body", 360)
    return value


@dataclass(frozen=True)
class BentoPanel:
    id: str
    kind: str
    title: str
    col: int
    row: int
    col_span: int
    row_span: int
    data: dict


@dataclass(frozen=True)
class BentoMotion:
    target: str
    effect: str
    start: float
    duration: float


@dataclass(frozen=True)
class BentoScene:
    title: str
    description: str
    theme: str
    duration: float
    width: int
    columns: int
    gap: int
    padding: int
    row_height: int
    panels: Tuple[BentoPanel, ...]
    animations: Tuple[BentoMotion, ...]


@dataclass(frozen=True)
class PlacedPanel:
    panel: BentoPanel
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class BentoComposition:
    scene: BentoScene
    panels: Tuple[PlacedPanel, ...]
    width: int
    height: int
    compact: bool


def parse_v2(data):
    item = _record(data, ("version", "title", "description", "theme", "duration", "width", "layout", "panels", "animations"), "scene")
    if type(item.get("version")) is not int or item["version"] != 2:
        raise SceneV2Error("scene version must be integer 2")
    title = _string(item.get("title"), "title", 90)
    description = _string(item.get("description", ""), "description", 300, True)
    theme = item.get("theme", "editorial")
    if theme not in ("editorial", "dark", "aurora"):
        raise SceneV2Error("theme must be editorial, dark or aurora")
    duration = _number(item.get("duration", 7), "duration", 2, 12)
    width = _number(item.get("width", 1440), "width", 960, 2400, True)
    layout = _record(item.get("layout"), ("type", "columns", "gap", "padding", "row_height"), "layout")
    if layout.get("type") != "bento":
        raise SceneV2Error("layout.type must be bento")
    columns = _number(layout.get("columns", 12), "layout.columns", 4, 12, True)
    gap = _number(layout.get("gap", 16), "layout.gap", 8, 36, True)
    padding = _number(layout.get("padding", 26), "layout.padding", 12, 72, True)
    row_height = _number(layout.get("row_height", 215), "layout.row_height", 150, 360, True)
    panels = []
    used = set()
    ids = set()
    for i, obj in enumerate(_items(item.get("panels"), "panels", 1, 12)):
        pth = f"panels[{i}]"
        p = _record(obj, ("id", "type", "title", "grid", "data"), pth)
        pid = _id(p.get("id"), pth + ".id")
        if pid in ids:
            raise SceneV2Error(f"duplicate panel id {pid}")
        ids.add(pid)
        kind = p.get("type")
        if kind not in TYPES:
            raise SceneV2Error(f"{pth}.type must be one of {', '.join(sorted(TYPES))}")
        panel_title = _string(p.get("title"), pth + ".title", 56)
        g = _record(p.get("grid"), ("col", "row", "col_span", "row_span"), pth + ".grid")
        col = _number(g.get("col"), pth + ".grid.col", 1, columns, True)
        row = _number(g.get("row"), pth + ".grid.row", 1, 8, True)
        col_span = _number(g.get("col_span", 1), pth + ".grid.col_span", 1, columns, True)
        row_span = _number(g.get("row_span", 1), pth + ".grid.row_span", 1, 4, True)
        if col + col_span - 1 > columns or row + row_span - 1 > 8:
            raise SceneV2Error(f"{pth}.grid exceeds bento bounds")
        cells = {(x, y) for x in range(col, col + col_span) for y in range(row, row + row_span)}
        if used & cells:
            raise SceneV2Error(f"{pth}.grid overlaps another panel")
        used.update(cells)
        panels.append(BentoPanel(pid, kind, panel_title, col, row, col_span, row_span, _data(kind, p.get("data"), pth + ".data")))
    animations = []
    pairs = set()
    for i, obj in enumerate(_items(item.get("animations", []), "animations", 0, 60)):
        pth = f"animations[{i}]"
        a = _record(obj, ("target", "effect", "start", "duration"), pth)
        target = _id(a.get("target"), pth + ".target")
        effect = a.get("effect")
        if effect not in EFFECTS:
            raise SceneV2Error(f"{pth}.effect is unsupported")
        target_panel = next((p for p in panels if p.id == target), None)
        if not target_panel:
            raise SceneV2Error(f"{pth}.target references unknown panel")
        if effect in SUPPORTED and target_panel.kind not in SUPPORTED[effect]:
            raise SceneV2Error(f"{effect} is incompatible with {target_panel.kind}")
        start = _number(a.get("start"), pth + ".start", 0, duration)
        length = _number(a.get("duration"), pth + ".duration", .1, duration)
        if start + length > duration + 1e-8:
            raise SceneV2Error(f"{pth} extends past scene duration")
        if (target, effect) in pairs:
            raise SceneV2Error(f"{pth} duplicates target/effect")
        pairs.add((target, effect))
        animations.append(BentoMotion(target, effect, start, length))
    # Parent-level opacity animations all own the same CSS properties. The
    # browser would otherwise silently let the last animation win, discarding
    # valid authoring intent. Reject rather than pretend both effects played.
    by_target = {}
    for motion in animations:
        if motion.effect in ("fade", "rise", "pulse"):
            if motion.target in by_target:
                raise SceneV2Error(
                    f"{motion.target} has conflicting panel-level opacity effects: "
                    f"{by_target[motion.target]} and {motion.effect}")
            by_target[motion.target] = motion.effect
    scene = BentoScene(title, description, theme, duration, width, columns, gap, padding, row_height, tuple(panels), tuple(animations))
    layout_v2(scene)
    layout_v2(scene, compact=True)
    return scene


def wrap_lines_v2(value, width, size, maximum=3):
    """One text-fit contract shared by validation and both SVG variants."""
    space = max(8, int(width / (size * .59)))
    lines, current = [], ""
    for word in str(value).split():
        if len(word) > space:
            raise SceneV2Error(f"Unbreakable text will not fit: {word!r}")
        candidate = (current + " " + word).strip()
        if len(candidate) > space and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    if len(lines) > maximum:
        raise SceneV2Error(f"Too much text for panel: {value!r}; shorten or enlarge")
    return lines


def _check_text_fit(composition):
    scene = composition.scene
    compact = composition.compact
    wrap_lines_v2(scene.title, composition.width - 44, 27 if compact else 38, 2 if compact else 1)
    # Descriptions are authored claims/caveats, never replace them with a
    # generic message on narrow screens. The compact header grows to fit.
    wrap_lines_v2(scene.description, composition.width - 40,
                  13 if compact else 17, 8 if compact else 2)
    for box in composition.panels:
        p, w = box.panel, box.width
        wrap_lines_v2(p.title, w - 32, 13 if compact else 15, 2)
        if p.kind == "donut":
            for seg in p.data["segments"][:4]:
                wrap_lines_v2(seg["label"], w * .26 - 10, 11, 1)
        elif p.kind == "tiles":
            count = len(p.data["items"])
            cols = min(3, count)
            cellw = (w - 32 - (cols - 1) * 9) / cols
            for label in p.data["items"]:
                wrap_lines_v2(label, cellw - 14, 11, 2)
        elif p.kind in ("list", "text"):
            values = p.data["items"] if p.kind == "list" else [p.data["body"]]
            for value in values:
                wrap_lines_v2(value, w - 52, 13, 2)
        elif p.kind in ("counter", "progress", "sparkline"):
            wrap_lines_v2(p.data.get("caption", ""), w - 32, 13, 2)


def layout_v2(scene, compact=False):
    if compact:
        width = 390
        x = 14
        title_lines = wrap_lines_v2(scene.title, width - 44, 27, 2)
        subtitle_lines = wrap_lines_v2(scene.description, width - 40, 13, 8)
        subtitle_y = max(90, 43 + (len(title_lines) - 1) * 29 + 35)
        y = max(146, subtitle_y + max(0, len(subtitle_lines) - 1) * 19 + 39)
        positions = []
        for panel in scene.panels:
            h = 330 if panel.kind == "network" else 222 if panel.kind in ("bars", "tiles", "list", "sparkline") else 190
            positions.append(PlacedPanel(panel, x, y, width - 28, h))
            y += h + 14
        height = y + 30
    else:
        width = scene.width
        step = (width - 2 * scene.padding - scene.gap * (scene.columns - 1)) / scene.columns
        if step < 25:
            raise SceneV2Error("bento grid columns are too narrow")
        positions = [PlacedPanel(panel,
                    scene.padding + (panel.col - 1) * (step + scene.gap),
                    130 + (panel.row - 1) * (scene.row_height + scene.gap),
                    panel.col_span * step + (panel.col_span - 1) * scene.gap,
                    panel.row_span * scene.row_height + (panel.row_span - 1) * scene.gap)
                    for panel in scene.panels]
        height = max(410, 160 + max((p.row + p.row_span - 1 for p in scene.panels), default=1) * (scene.row_height + scene.gap) - scene.gap + 40)
    for p in positions:
        if p.width < 160 or p.height < 130:
            raise SceneV2Error(f"panel {p.panel.id} cannot fit readable content")
    composition = BentoComposition(scene, tuple(positions), width, int(height), compact)
    _check_text_fit(composition)
    return composition


def network_geometry(panel, width, height):
    """Deterministic, bounded particle geometry, independent of SVG/browser."""
    import math
    import random
    clusters = panel.data["clusters"]
    rng = random.Random(panel.data.get("seed", 21))
    points = []
    cx, cy = width / 2, height / 2
    usable_x = max(40, width * .31)
    usable_y = max(28, height * .27)
    for group_index, group in enumerate(clusters):
        a = (group_index * 2 * math.pi) / len(clusters) - math.pi / 2
        center_x = cx + math.cos(a) * usable_x * .65
        center_y = cy + math.sin(a) * usable_y * .72
        for _ in range(group["count"]):
            radius = math.sqrt(rng.random())
            angle = rng.random() * 2 * math.pi
            x = max(14, min(width - 14, center_x + math.cos(angle) * radius * usable_x * .47))
            y = max(15, min(height - 15, center_y + math.sin(angle) * radius * usable_y * .52))
            points.append((round(x, 2), round(y, 2), group_index))
    links = []
    if len(points) > 1:
        for _ in range(panel.data.get("links", min(len(points) * 2, 300))):
            source = rng.randrange(len(points))
            dest = rng.randrange(len(points) - 1)
            if dest >= source:
                dest += 1
            links.append((source, dest))
    return tuple(points), tuple(links)
