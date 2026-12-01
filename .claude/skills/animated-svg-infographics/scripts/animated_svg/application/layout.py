"""Layout export use case: the renderer's own geometry, serialised for other renderers.

No geometry is computed here; it calls ``layout_scene`` and ``flow_geometry``,
the same functions the SVG adapter uses. Flow node/edge coordinates are
panel-local, exactly as drawn inside the panel group; panel boxes are canvas
coordinates.
"""
from ..core.scene import parse_scene, layout_scene
from ..core.flow import flow_geometry


def _num(value):
    return round(float(value), 3)


def _point(point):
    return [_num(point[0]), _num(point[1])]


def _panel(placed, compact, mobile=False):
    box = {"id": placed.panel.id, "kind": placed.panel.kind, "title": placed.panel.title,
           "x": _num(placed.x), "y": _num(placed.y),
           "width": _num(placed.width), "height": _num(placed.height)}
    if placed.panel.kind == "artboard":
        from ..core.artboard import visible_objects
        box["objects"] = [{"id": o["id"], "kind": o["kind"],
                           "transform": {k: (o.get("mobile", {}).get(k, o.get(k)) if mobile else o.get(k))
                                         for k in ("x", "y", "rotation", "scale") if k in o or (mobile and k in o.get("mobile", {}))}}
                          for o in visible_objects(placed.panel.data["objects"], mobile)]
        return box
    if placed.panel.kind != "flow":
        return box
    data = placed.panel.data
    nodes, paths = flow_geometry(data, placed.width, placed.height, compact)
    box["nodes"] = []
    for key, node in nodes.items():
        item = node.data
        entry = {"id": key, "label": item["label"], "x": _num(node.x - node.width / 2),
                 "y": _num(node.y - node.height / 2), "width": _num(node.width),
                 "height": _num(node.height), "cx": _num(node.x), "cy": _num(node.y),
                 "shape": item.get("shape", "card"), "accent": int(item.get("accent", 0))}
        if "motif" in item:
            entry["motif"] = True
        else:
            entry["icon"] = item.get("icon", "dot")
        box["nodes"].append(entry)
    box["edges"] = []
    for edge, points in zip(data["edges"], paths):
        pts = [_point(p) for p in points]
        box["edges"].append({"from": edge["from"], "to": edge["to"], "points": pts,
                             "arrow_end": pts[-1], "motion": edge.get("motion", "flow")})
    return box


def export_layout(data: dict) -> dict:
    """Parse and validate ``data``, then describe the wide and compact layouts."""
    scene = parse_scene(data)
    layouts = {}
    for name, compact in (("wide", False), ("compact", True)):
        composition = layout_scene(scene, compact=compact)
        layouts[name] = {"canvas": {"width": composition.width, "height": composition.height},
                         "panels": [_panel(p, compact, compact and bool(scene.mobile_size)) for p in composition.panels]}
    return {"title": scene.title, "layouts": layouts, "units": "svg user units",
            "coordinates": "panel boxes: canvas; flow nodes and edges: panel-local; artboard object transforms: parent-local"}
