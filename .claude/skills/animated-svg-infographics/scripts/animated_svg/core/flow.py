"""Pure directed diagram validation and deterministic routing."""
from dataclasses import dataclass
import math
from .scene import SceneError, _record, _number, _id, _items, _string, wrap_lines

NODE_MOTIONS = ("none", "spin", "pulse", "blink", "float")
EDGE_MOTIONS = ("none", "flow", "packet", "pulse")
SHAPES = ("card", "circle", "diamond")
ICONS = ("dot", "person", "gear", "chip", "database", "cloud", "document", "check",
         "lock", "box", "bolt", "sun", "wind", "eye", "chart", "arrow", "target")


def validate_flow(data, path):
    _record(data, ("columns", "rows", "mobile_rows", "nodes", "edges"), path)
    cols = _number(data.get("columns"), path + ".columns", 2, 5, True)
    rows = _number(data.get("rows"), path + ".rows", 1, 4, True)
    mrows = _number(data.get("mobile_rows"), path + ".mobile_rows", 1, 8, True)
    ids, used, mobile_used = set(), set(), set()
    for i, node in enumerate(_items(data.get("nodes"), path + ".nodes", 2, 12)):
        p = f"{path}.nodes[{i}]"
        _record(node, ("id", "label", "col", "row", "mobile_col", "mobile_row",
                       "shape", "motion", "cycles", "accent", "icon", "motif"), p)
        identifier = _id(node.get("id"), p + ".id")
        _string(node.get("label"), p + ".label", 30)
        desktop = (_number(node.get("col"), p + ".col", 1, cols, True),
                   _number(node.get("row"), p + ".row", 1, rows, True))
        mobile = (_number(node.get("mobile_col"), p + ".mobile_col", 1, 2, True),
                  _number(node.get("mobile_row"), p + ".mobile_row", 1, mrows, True))
        if identifier in ids or desktop in used or mobile in mobile_used:
            raise SceneError(p + ": duplicate node ID or occupied desktop/mobile cell")
        ids.add(identifier)
        used.add(desktop)
        mobile_used.add(mobile)
        if node.get("shape", "card") not in SHAPES or node.get("motion", "none") not in NODE_MOTIONS:
            raise SceneError(p + ": invalid node shape or motion")
        if "motif" in node:
            if "icon" in node:
                raise SceneError(p + ": use either icon or motif, not both")
            from .style import validate_motif
            validate_motif(node["motif"], p + ".motif")
        if node.get("icon", "dot") not in ICONS:
            raise SceneError(p + ": invalid built-in icon")
        _number(node.get("cycles", 2), p + ".cycles", 1, 12, True)
        _number(node.get("accent", 0), p + ".accent", 0, 5, True)
    pairs = set()
    for i, edge in enumerate(_items(data.get("edges"), path + ".edges", 1, 24)):
        p = f"{path}.edges[{i}]"
        _record(edge, ("from", "to", "motion", "cycles"), p)
        source, target = _id(edge.get("from"), p + ".from"), _id(edge.get("to"), p + ".to")
        if source not in ids or target not in ids or source == target or (source, target) in pairs:
            raise SceneError(p + ": unknown, self or duplicate directed edge")
        if (target, source) in pairs:
            raise SceneError(p + ": use an intermediate node for a reverse path")
        pairs.add((source, target))
        if edge.get("motion", "flow") not in EDGE_MOTIONS:
            raise SceneError(p + ": invalid edge motion")
        _number(edge.get("cycles", 2), p + ".cycles", 1, 12, True)


def mobile_height(data):
    return 74 + int(data["mobile_rows"]) * 116 + 12


@dataclass(frozen=True)
class Node:
    data: dict
    x: float
    y: float
    width: float
    height: float


def _touches(a, b, node, padding=5):
    low, high = 0.0, 1.0
    for start, end, center, half in ((a[0], b[0], node.x, node.width / 2 + padding),
                                     (a[1], b[1], node.y, node.height / 2 + padding)):
        delta = end - start
        if abs(delta) < 1e-8:
            if abs(start - center) > half:
                return False
            continue
        t1, t2 = sorted(((center - half - start) / delta, (center + half - start) / delta))
        low, high = max(low, t1), min(high, t2)
        if low > high:
            return False
    return True


def _boundary(node, toward, padding):
    dx, dy = toward[0] - node.x, toward[1] - node.y
    scale = min((node.width / 2 + padding) / abs(dx) if dx else math.inf,
                (node.height / 2 + padding) / abs(dy) if dy else math.inf)
    return (node.x + dx * scale, node.y + dy * scale)


def _overlap(a, b, c, d, tolerance=1e-6):
    """True when segments a-b and c-d are collinear and share a stretch of non-zero length."""
    for axis in (0, 1):
        other = 1 - axis
        if (abs(a[axis] - b[axis]) < tolerance and abs(c[axis] - d[axis]) < tolerance
                and abs(a[axis] - c[axis]) < tolerance):
            low = max(min(a[other], b[other]), min(c[other], d[other]))
            high = min(max(a[other], b[other]), max(c[other], d[other]))
            if high - low > tolerance:
                return True
    return False


def _clash(points, routed):
    """Name of the first already-routed edge that shares a collinear stretch with points, else None."""
    for name, other in routed:
        if any(_overlap(u, v, w, z) for u, v in zip(points, points[1:]) for w, z in zip(other, other[1:])):
            return name
    return None


def _route(source, target, others, xlanes, ylanes, routed=()):
    a, b = (source.x, source.y), (target.x, target.y)
    candidates = [[a, b], [a, (a[0], b[1]), b], [a, (b[0], a[1]), b]]
    candidates += [[a, (x, a[1]), (x, b[1]), b] for x in xlanes]
    candidates += [[a, (a[0], y), (b[0], y), b] for y in ylanes]
    candidates += [[a, (x, a[1]), (x, y), (b[0], y), b] for x in xlanes for y in ylanes]
    candidates += [[a, (a[0], y), (x, y), (x, b[1]), b] for x in xlanes for y in ylanes]
    valid, clashes = [], []
    for candidate in candidates:
        points = [candidate[0]]
        for point in candidate[1:]:
            if point != points[-1]:
                points.append(point)
        if len(points) < 2:
            continue
        if any(_touches(u, v, source) for u, v in zip(points[1:], points[2:])):
            continue
        if any(_touches(u, v, target) for u, v in zip(points[:-2], points[1:-1])):
            continue
        if any(_touches(u, v, node) for node in others for u, v in zip(points, points[1:])):
            continue
        points[0] = _boundary(source, points[1], 5)
        points[-1] = _boundary(target, points[-2], 7)
        if any(math.dist(u, v) < 3 for u, v in zip(points, points[1:])):
            continue
        clash = _clash(points, routed)
        if clash:
            clashes.append(clash)
            continue
        length = sum(math.dist(u, v) for u, v in zip(points, points[1:]))
        valid.append((length + 18 * (len(points) - 2), points))
    if not valid and clashes:
        raise SceneError(f"Edge {source.data['id']} to {target.data['id']} overlaps edge {clashes[0]} on "
                         f"every possible route; change the grid or move a node")
    if not valid:
        raise SceneError(f"No clear route from {source.data['id']} to {target.data['id']}; change the grid")
    return min(valid, key=lambda x: x[0])[1]


def flow_geometry(data, width, height, compact):
    cols = 2 if compact else int(data["columns"])
    rows = int(data["mobile_rows"] if compact else data["rows"])
    top, side, bottom = 67, 16, 15
    cell_w, cell_h = (width - 2 * side) / cols, (height - top - bottom) / rows
    nw, nh = (min(178, cell_w - 32), 76) if compact else (min(222, cell_w - 48), 110)
    if nw < 105 or cell_h < nh + 24:
        raise SceneError("Flow grid is too small: enlarge the panel or reduce its rows/columns")
    nodes = {}
    for item in data["nodes"]:
        col = item["mobile_col" if compact else "col"]
        row = item["mobile_row" if compact else "row"]
        wrap_lines(item["label"], nw - 14, 12 if compact else 18, 2)
        nodes[item["id"]] = Node(item, side + (col - .5) * cell_w,
                                top + (row - .5) * cell_h, nw, nh)
    xs = [side + i * cell_w for i in range(cols + 1)]
    ys = [top + i * cell_h for i in range(rows + 1)]
    paths, routed = [], []
    for edge in data["edges"]:
        source, target = nodes[edge["from"]], nodes[edge["to"]]
        others = [node for key, node in nodes.items() if key not in (edge["from"], edge["to"])]
        path = _route(source, target, others, xs, ys, routed)
        routed.append((f"{edge['from']} to {edge['to']}", path))
        paths.append(path)
    return nodes, paths
