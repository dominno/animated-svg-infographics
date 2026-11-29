"""Finite absolute-time beats shared by every output adapter."""
from .models import Beat, Chapter


def build_timeline(composition):
    """Reveal structure, draw its edges, show one flow at a time, then hold."""
    duration = composition.scene.duration
    beats = []
    nodes = composition.nodes
    node_span = duration * 0.32
    node_step = node_span / max(1, len(nodes))
    reveal_duration = min(duration * 0.12, max(duration * 0.05, node_step))
    for index, node in enumerate(nodes):
        beats.append(Beat('node-' + node.node.id, 'reveal', index * node_step, reveal_duration))
    edges = composition.edges
    if edges:
        draw_step = duration * 0.14 / len(edges)
        draw_duration = duration * 0.09
        flow_duration = duration * 0.26 / len(edges)
        for index, edge in enumerate(edges):
            beats.append(Beat('edge-' + edge.edge.id, 'draw',
                              duration * 0.35 + index * draw_step, draw_duration))
            beats.append(Beat('pulse-' + edge.edge.id, 'flow',
                              duration * 0.60 + index * flow_duration, flow_duration))
    return tuple(sorted(beats, key=lambda beat: (beat.start, beat.target)))


def build_chapters(beats, duration):
    """Derive a few meaningful stages from the same absolute-time beats.

    The domain determines when an explanation becomes visible; adapters
    only translate keys and navigate these positions. Individual edges
    are *not* separate chapters, even in a dense graph.
    """
    chapters = []
    reveals = [beat for beat in beats if beat.effect == 'reveal']
    draws = [beat for beat in beats if beat.effect == 'draw']
    flows = [beat for beat in beats if beat.effect == 'flow']
    if reveals:
        chapters.append(Chapter('elements', max(beat.start + beat.duration for beat in reveals)))
    if draws:
        chapters.append(Chapter('connections', max(beat.start + beat.duration for beat in draws)))
    if flows:
        central = flows[len(flows) // 2]
        chapters.append(Chapter('flow', central.start + central.duration / 2))
    chapters.append(Chapter('overview', duration))
    return tuple(chapters)
