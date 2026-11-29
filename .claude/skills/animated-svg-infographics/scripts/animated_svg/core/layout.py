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
COLUMN_GAP = 104
EDGE_FONT_SIZE = 13
EDGE_LANE_HEIGHT = 32
EDGE_LABEL_PADDING = 4


def text_width(text, size):
    """Budget for the supported system sans fonts, including their bold faces.

    Unknown glyphs receive a full-em allowance instead of the Latin average.
    This is deliberately independent of installed fonts; real painting still
    needs renderer QA because a host can substitute a different font.
    """
    units = 0.0
    for char in text:
        if unicodedata.category(char) in ('Mn', 'Me'):
            continue
        base = unicodedata.normalize('NFD', char)[0]
        base = {'ł': 'l', 'Ł': 'L'}.get(base, base)
        if base in 'MWmw@%&#':
            units += 1.15 if base in 'MWm@' else 1.0
        elif base in "ilI.,:;!'|` ":
            units += 0.45
        elif base in 'ftjr()[]{}':
            units += 0.55
        elif 'A' <= base <= 'Z':
            units += 0.90
        elif 'a' <= base <= 'z' or '0' <= base <= '9':
            units += 0.75
        elif base in '-_/\\+<=>?*\"':
            units += 0.85
        else:
            units += 1.25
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


def _gap_slots(scene, rows):
    """Reserve an outgoing and incoming lane before choosing shorter routes."""
    row_for = {node.id: index for index, row in enumerate(rows) for node in row}
    column_for = {node.id: index for row in rows for index, node in enumerate(row)}
    source_for = {edge.id: edge.from_id for edge in scene.edges}
    outgoing, incoming = [[] for _ in range(len(rows) + 1)], [[] for _ in range(len(rows) + 1)]
    for edge in scene.edges:
        outgoing[row_for[edge.from_id] + 1].append((edge.id, 'source'))
        incoming[row_for[edge.to_id]].append((edge.id, 'target'))
    # Rightmost departures finish first, so their vertical stems cannot cut
    # through labels on the later, left-hand departures in the same gap.
    return [sorted(starts, key=lambda slot: -column_for[source_for[slot[0]]]) + ends
            for starts, ends in zip(outgoing, incoming)]


def _place_nodes(scene, width, title_lines, compact):
    left = 24 if compact else 32
    right = left if scene.layout == 'comparison' else (96 if compact else 104)
    available = width - left - right
    limit = 2 if scene.layout == 'comparison' else 3
    columns = 1 if compact else max(1, min(limit, int((available + COLUMN_GAP) // (216 + COLUMN_GAP))))
    card_width = min(440 if scene.layout == 'comparison' else 320,
                     (available - (columns - 1) * COLUMN_GAP) / columns)
    rows = _architecture_rows(scene, columns) if scene.layout == 'architecture' and not compact else _chunks(scene.nodes, columns)
    slots = _gap_slots(scene, rows)
    top = 96 + len(title_lines) * TITLE_LINE_HEIGHT
    lanes = {slot: top + index * EDGE_LANE_HEIGHT for index, slot in enumerate(slots[0])}
    y = top + len(slots[0]) * EDGE_LANE_HEIGHT
    placed = {}
    for row_index, row in enumerate(rows):
        shapes = [(node, _node_geometry(node, card_width)) for node in row]
        row_height = max(shape[0] for _, shape in shapes)
        offset = (available - (len(row) * card_width + (len(row) - 1) * COLUMN_GAP)) / 2
        start_x = left + offset if scene.layout in ('architecture', 'comparison') and not compact else left
        for index, (node, (height, labels, details)) in enumerate(shapes):
            x = start_x + index * (card_width + COLUMN_GAP)
            placed[node.id] = PlacedNode(node, x, y, card_width, row_height, labels, details)
        bottom = y + row_height
        gap = slots[row_index + 1]
        lanes.update({slot: bottom + (index + 1) * EDGE_LANE_HEIGHT
                      for index, slot in enumerate(gap)})
        y = bottom + max(ROW_GAP, (len(gap) + 1) * EDGE_LANE_HEIGHT)
    return tuple(placed[node.id] for node in scene.nodes), lanes, y


def _intersects(a, b, node):
    left, top = node.x - 6, node.y - 6
    right, bottom = node.x + node.width + 6, node.y + node.height + 6
    if a[0] == b[0]:
        return left < a[0] < right and max(min(a[1], b[1]), top) < min(max(a[1], b[1]), bottom)
    return top < a[1] < bottom and max(min(a[0], b[0]), left) < min(max(a[0], b[0]), right)


def _ports(scene, nodes):
    """Separate attachment points keep arrowheads and parallel paths distinct."""
    ports = {}
    for node in nodes:
        for side, field in (('source', 'from_id'), ('target', 'to_id')):
            edges = [edge for edge in scene.edges if getattr(edge, field) == node.node.id]
            for index, edge in enumerate(edges):
                ports[edge.id, side] = node.x + 24 + (node.width - 48) * (index + 1) / (len(edges) + 1)
    return ports


def _direct_route(source, target, edge, nodes, ports, parallel, single_departure):
    sx, tx = ports[edge.id, 'source'], ports[edge.id, 'target']
    sy, ty = source.y + source.height / 2, target.y + target.height / 2
    rank, count = parallel.index(edge), len(parallel)
    if abs(sy - ty) < 0.001 and source.x + source.width < target.x:
        if (count - 1) * EDGE_LANE_HEIGHT + 32 > min(source.height, target.height):
            return None
        sy += (rank - (count - 1) / 2) * EDGE_LANE_HEIGHT
        ty = sy
        points = ((source.x + source.width, sy), (target.x, ty))
        if edge.label and text_width(edge.label, EDGE_FONT_SIZE) + 16 > target.x - source.x - source.width:
            return None
    elif (single_departure and count == 1 and abs(sx - tx) < 0.001
          and source.y + source.height < target.y
          and not any(source.y < node.y < target.y for node in nodes)):
        points = ((sx, source.y + source.height), (tx, target.y))
    else:
        return None
    obstacles = [n for n in nodes if n.node.id not in (source.node.id, target.node.id)]
    return None if any(_intersects(*points, node) for node in obstacles) else points


def _outside_route(source, target, edge, lanes, ports, outer_x):
    # A shared departure stem leaves a full-width shelf for every label.
    # The horizontal lanes, outer tracks and destination arrowheads are distinct.
    sx, tx = source.x + NODE_PADDING, ports[edge.id, 'target']
    source_lane, target_lane = lanes[edge.id, 'source'], lanes[edge.id, 'target']
    return ((sx, source.y + source.height), (sx, source_lane), (outer_x, source_lane),
            (outer_x, target_lane), (tx, target_lane), (tx, target.y))


def _label_box(x, y, width):
    # Include the SVG text halo, ascenders, descenders and a small clear margin.
    return (x - width / 2 - EDGE_LABEL_PADDING, y - 18,
            x + width / 2 + EDGE_LABEL_PADDING, y + 6)


def _overlaps(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def _label_position(points, label, width, nodes, occupied, source_lane, label_right):
    if not label:
        return points[0]
    label_width = text_width(label, EDGE_FONT_SIZE)
    if label_width > 210:
        raise SceneError('Edge label is too wide; shorten it or move detail to a node: ' + repr(label))
    segments = list(zip(points, points[1:]))
    horizontal = [(a, b) for a, b in segments if a[1] == b[1]]
    horizontal.sort(key=lambda pair: (abs(pair[0][1] - source_lane), -abs(pair[1][0] - pair[0][0])))
    candidates = []
    for a, b in horizontal:
        # Keep labels clear of every vertical outer track, including tracks
        # belonging to connections drawn after this label.
        x = max(16 + label_width / 2, min(label_right - EDGE_LABEL_PADDING - label_width / 2,
                                        (a[0] + b[0]) / 2))
        candidates.extend(((x, a[1] - 8), (x, a[1] + 24)))
    for a, b in segments:
        if a[0] == b[0]:
            low, high = sorted((a[1], b[1]))
            if high - low >= 32:
                y = max(low + 24, min(high - 12, source_lane - 8))
                candidates.extend(((a[0] + 12 + label_width / 2, y),
                                   (a[0] - 12 - label_width / 2, y)))
    obstacles = [(node.x - 6, node.y - 6, node.x + node.width + 6, node.y + node.height + 6)
                 for node in nodes]
    for x, y in candidates:
        box = _label_box(x, y, label_width)
        if (box[0] >= 12 and box[2] <= label_right and box[1] >= 0
                and not any(_overlaps(box, obstacle) for obstacle in obstacles + occupied)):
            return x, y
    return None


def _place_edges(scene, nodes, lanes, width):
    by_id = {node.node.id: node for node in nodes}
    right = max(node.x + node.width for node in nodes)
    ports = _ports(scene, nodes)
    edges, occupied = [], []
    for index, edge in enumerate(scene.edges):
        source, target = by_id[edge.from_id], by_id[edge.to_id]
        parallel = [item for item in scene.edges if (item.from_id, item.to_id) == (edge.from_id, edge.to_id)]
        single_departure = (sum(item.from_id == edge.from_id for item in scene.edges) == 1
                            and sum(node.y == source.y for node in nodes) == 1)
        points = _direct_route(source, target, edge, nodes, ports, parallel, single_departure)
        label_right = min(width - 12, right + 10)
        position = (_label_position(points, edge.label, width, nodes, occupied, lanes[edge.id, 'source'], label_right)
                    if points is not None else None)
        if position is None:
            points = _outside_route(source, target, edge, lanes, ports, right + 18 + index * 6)
            position = _label_position(points, edge.label, width, nodes, occupied, lanes[edge.id, 'source'], label_right)
        if position is None:
            raise SceneError('Edge label cannot fit without overlap at width {}: {}'.format(width, repr(edge.label)))
        label_x, label_y = position
        if edge.label:
            occupied.append(_label_box(label_x, label_y, text_width(edge.label, EDGE_FONT_SIZE)))
        edges.append(PlacedEdge(edge, points, label_x, label_y))
    return tuple(edges)


def layout_scene(scene, compact=False):
    """Lay out a complete desktop or compact scene; height grows to fit content."""
    width = 360 if compact else scene.width
    compact = compact or width < 560
    title_lines = wrap_text(scene.title, width - 64, TITLE_FONT_SIZE)
    nodes, lanes, bottom = _place_nodes(scene, width, title_lines, compact)
    edges = _place_edges(scene, nodes, lanes, width)
    height = max(scene.height, math.ceil(bottom + 32))
    return Composition(scene, width, height, title_lines, nodes, edges)
