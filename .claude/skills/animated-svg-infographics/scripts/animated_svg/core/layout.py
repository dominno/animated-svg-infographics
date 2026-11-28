"""Deterministic layouts with complete text and obstacle-free orthogonal routes."""
import math
import unicodedata

from .models import Composition, PlacedEdge, PlacedNode, SceneError

LABEL_FONT_SIZE = 18
LABEL_LINE_HEIGHT = 24
DETAIL_FONT_SIZE = 14
DETAIL_LINE_HEIGHT = 20
TITLE_FONT_SIZE = 28
TITLE_LINE_HEIGHT = 34
NODE_PADDING = 20
ROW_GAP = 88
COLUMN_GAP = 96


def text_width(text, size):
    """Conservative layout estimate; real-font bounding boxes need browser QA."""
    units = 0.0
    for char in text:
        if unicodedata.combining(char):
            continue
        if unicodedata.east_asian_width(char) in ('W', 'F'):
            units += 1.05
        elif char in 'MW@%#&':
            units += 0.95
        elif char in "ilItfj.,:;!'|` ":
            units += 0.38
        else:
            units += 0.70
    return units * size


def wrap_text(text, width, size):
    """Wrap words without ellipses or dropped content; refuse unbreakable overflow."""
    lines = []
    current = ''
    for word in text.split():
        if text_width(word, size) > width:
            raise SceneError('Unbreakable text cannot fit at readable size: ' + repr(word))
        candidate = (current + ' ' + word).strip()
        if current and text_width(candidate, size) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return tuple(lines)


def _chunks(nodes, count):
    return [nodes[i:i + count] for i in range(0, len(nodes), count)]


def _architecture_rows(scene, columns):
    """Stable dependency ranks; cyclic remainder remains in declared input order."""
    remaining = {node.id for node in scene.nodes}
    incoming = {node.id: {e.from_id for e in scene.edges if e.to_id == node.id} for node in scene.nodes}
    rows = []
    while remaining:
        ready = [node for node in scene.nodes if node.id in remaining and not incoming[node.id] & remaining]
        if not ready:
            ready = [node for node in scene.nodes if node.id in remaining]
        rows.extend(_chunks(ready, columns))
        remaining.difference_update(node.id for node in ready)
    return rows


def _node_geometry(node, width):
    available = width - 2 * NODE_PADDING
    labels = wrap_text(node.label, available, LABEL_FONT_SIZE)
    details = wrap_text(node.detail, available, DETAIL_FONT_SIZE)
    height = 2 * NODE_PADDING + len(labels) * LABEL_LINE_HEIGHT
    if details:
        height += 8 + len(details) * DETAIL_LINE_HEIGHT
    return max(80, height), labels, details


def _place_nodes(scene, width, title_lines, compact):
    left = 24 if compact else 32
    right = left if scene.layout == 'comparison' else (96 if compact else 104)
    available = width - left - right
    limit = 2 if scene.layout == 'comparison' else 3
    columns = 1 if compact else max(1, min(limit, int((available + COLUMN_GAP) // (216 + COLUMN_GAP))))
    card_width = min(440 if scene.layout == 'comparison' else 320,
                     (available - (columns - 1) * COLUMN_GAP) / columns)
    rows = _architecture_rows(scene, columns) if scene.layout == 'architecture' and not compact else _chunks(scene.nodes, columns)
    y = 96 + len(title_lines) * TITLE_LINE_HEIGHT + 3 * len(scene.edges)
    placed, row_bounds = {}, {}
    for row in rows:
        shapes = [(node, _node_geometry(node, card_width)) for node in row]
        row_height = max(shape[0] for _, shape in shapes)
        offset = (available - (len(row) * card_width + (len(row) - 1) * COLUMN_GAP)) / 2
        start_x = left + offset if scene.layout in ('architecture', 'comparison') and not compact else left
        for index, (node, (height, labels, details)) in enumerate(shapes):
            x = start_x + index * (card_width + COLUMN_GAP)
            placed[node.id] = PlacedNode(node, x, y, card_width, row_height, labels, details)
            row_bounds[node.id] = (y, y + row_height)
        y += row_height + ROW_GAP
    return tuple(placed[node.id] for node in scene.nodes), row_bounds, y


def _intersects(a, b, node):
    left, top = node.x - 6, node.y - 6
    right, bottom = node.x + node.width + 6, node.y + node.height + 6
    if a[0] == b[0]:
        return left < a[0] < right and max(min(a[1], b[1]), top) < min(max(a[1], b[1]), bottom)
    return top < a[1] < bottom and max(min(a[0], b[0]), left) < min(max(a[0], b[0]), right)


def _direct_route(source, target, edge, nodes):
    sx, sy = source.x + source.width / 2, source.y + source.height / 2
    tx, ty = target.x + target.width / 2, target.y + target.height / 2
    if abs(sy - ty) < 0.001 and source.x + source.width < target.x:
        points = ((source.x + source.width, sy), (target.x, ty))
        if edge.label and text_width(edge.label, DETAIL_FONT_SIZE) + 16 > target.x - source.x - source.width:
            return None
    elif abs(sx - tx) < 0.001 and source.y + source.height < target.y:
        points = ((sx, source.y + source.height), (tx, target.y))
    else:
        return None
    obstacles = [n for n in nodes if n.node.id not in (source.node.id, target.node.id)]
    return None if any(_intersects(*points, node) for node in obstacles) else points


def _outside_route(source, target, index, bounds, outer_x):
    sx, tx = source.x + source.width / 2, target.x + target.width / 2
    source_lane = bounds[source.node.id][1] + 18 + index * 3
    target_lane = bounds[target.node.id][0] - 18 - index * 3
    return ((sx, source.y + source.height), (sx, source_lane), (outer_x, source_lane),
            (outer_x, target_lane), (tx, target_lane), (tx, target.y))


def _label_position(points, label, width):
    label_width = text_width(label, DETAIL_FONT_SIZE)
    if label_width > 210:
        raise SceneError('Edge label is too wide; shorten it or move detail to a node: ' + repr(label))
    segments = list(zip(points, points[1:]))
    horizontal = [(a, b) for a, b in segments if a[1] == b[1]]
    if horizontal:
        a, b = max(horizontal, key=lambda pair: abs(pair[1][0] - pair[0][0]))
        x, y = (a[0] + b[0]) / 2, a[1] - 8
    else:
        a, b = max(segments, key=lambda pair: abs(pair[1][1] - pair[0][1]))
        x, y = a[0] + 12 + label_width / 2, (a[1] + b[1]) / 2 + 4
    x = max(16 + label_width / 2, min(width - 16 - label_width / 2, x))
    return x, y


def _place_edges(scene, nodes, bounds, width):
    by_id = {node.node.id: node for node in nodes}
    right = max(node.x + node.width for node in nodes)
    edges = []
    for index, edge in enumerate(scene.edges):
        source, target = by_id[edge.from_id], by_id[edge.to_id]
        points = _direct_route(source, target, edge, nodes)
        if points is None:
            points = _outside_route(source, target, index, bounds, right + 18 + index * 4)
        label_x, label_y = _label_position(points, edge.label, width)
        edges.append(PlacedEdge(edge, points, label_x, label_y))
    return tuple(edges)


def layout_scene(scene, compact=False):
    """Lay out a complete desktop or compact scene; height grows to fit content."""
    width = 360 if compact else scene.width
    compact = compact or width < 560
    title_lines = wrap_text(scene.title, width - 64, TITLE_FONT_SIZE)
    nodes, bounds, bottom = _place_nodes(scene, width, title_lines, compact)
    edges = _place_edges(scene, nodes, bounds, width)
    height = max(scene.height, math.ceil(bottom + 32))
    return Composition(scene, width, height, title_lines, nodes, edges)
