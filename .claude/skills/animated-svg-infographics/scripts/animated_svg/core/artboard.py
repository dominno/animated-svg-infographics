"""Bounded freeform SVG scene graph and property tracks. Pure data, no I/O."""
import math
import re
from .scene import SceneError, _record, _number, _items, _id, _string

KINDS = ("group", "rect", "circle", "ellipse", "line", "polyline", "polygon", "path", "text")
PROPERTIES = ("translate", "rotate", "scale", "opacity", "fill", "stroke", "stroke-width", "dash-offset", "motion-path", "morph")
EASINGS = ("linear", "ease", "ease-in", "ease-out", "ease-in-out")
PATH_COMMANDS = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0}
COLOR = re.compile(r"#[0-9a-fA-F]{6}\Z")
PAINT_TOKENS = ("@background", "@card", "@ink", "@subtle", "@stroke", "@soft") + tuple(f"@accent-{i}" for i in range(6))
TRANSFORM = ("x", "y", "rotation", "scale", "visible")


def number(value, path, low=-10000, high=10000):
    return _number(value, path, low, high)


def pair(value, path, low=-10000, high=10000):
    return tuple(number(v, path, low, high) for v in _items(value, path, 2, 2))


def paint(value, path):
    if not isinstance(value, str) or (value != "none" and value not in PAINT_TOKENS and not COLOR.fullmatch(value)):
        raise SceneError(path + ": use #RRGGBB, a supported palette token, or none")
    return value


def transform(value, path):
    if "visible" in value and type(value["visible"]) is not bool:
        raise SceneError(path + ".visible must be boolean")
    for key in ("x", "y"):
        if key in value:
            number(value[key], path + "." + key)
    if "rotation" in value:
        number(value["rotation"], path + ".rotation", -36000, 36000)
    if "scale" in value:
        pair(value["scale"], path + ".scale", .01, 20)


def path_commands(commands, path, single=False):
    """Absolute numeric commands only. No raw SVG path strings."""
    opened, starts, drawn = False, 0, False
    for i, row in enumerate(_items(commands, path, 2, 128)):
        p = f"{path}[{i}]"
        _items(row, p, 1, 7)
        op = row[0]
        if not isinstance(op, str) or op not in PATH_COMMANDS or len(row) != PATH_COMMANDS[op] + 1:
            raise SceneError(p + ": invalid path command/arity; use M L Q C Z")
        if op == "M":
            if single and starts:
                raise SceneError(path + ": motion path must be one continuous subpath")
            starts += 1
            opened = True
        elif not opened:
            raise SceneError(p + ": path must begin with M")
        elif op == "Z":
            opened = False
        else:
            drawn = True
        for v in row[1:]:
            number(v, p)
    if not drawn:
        raise SceneError(path + ": path must include a drawn segment")
    return commands


def flatten(objects):
    for obj in objects:
        yield obj
        if obj["kind"] == "group":
            yield from flatten(obj["children"])


def visible_objects(objects, mobile=False):
    """Visible hierarchy in a specific authored layout."""
    for obj in objects:
        placement = {**obj, **obj.get("mobile", {})} if mobile else obj
        if not placement.get("visible", True):
            continue
        yield obj
        if obj["kind"] == "group":
            yield from visible_objects(obj["children"], mobile)


def _track_value(prop, value, path):
    if prop == "morph":
        return tuple(tuple(row) for row in path_commands(value, path))
    if prop == "stroke-width":
        return number(value, path, .1, 100)
    if prop == "translate":
        return pair(value, path)
    if prop == "scale":
        return pair(value, path, .01, 20)
    if prop in ("fill", "stroke"):
        color = paint(value, path)
        if color == "none":
            raise SceneError(path + ": animated colors must be hex colors")
        return color.lower()
    if prop == "opacity":
        return number(value, path, 0, 1)
    if prop == "rotate":
        return number(value, path, -36000, 36000)
    return number(value, path)


def motion_samples(commands, orient=False, count=96):
    """Approximate Bézier curves then sample uniform arc length, deterministically."""
    points = []
    current = start = None
    for row in commands:
        op, *v = row
        if op == "M":
            current = start = tuple(v)
            points.append(current)
            continue
        end = start if op == "Z" else tuple(v[-2:])
        if op in ("L", "Z"):
            points.append(end)
        else:
            control = list(zip(v[::2], v[1::2]))
            for i in range(1, 33):
                t = i / 32
                u = 1 - t
                if op == "Q":
                    points.append(tuple(u*u*current[k] + 2*u*t*control[0][k] + t*t*end[k] for k in (0, 1)))
                else:
                    points.append(tuple(u**3*current[k] + 3*u*u*t*control[0][k] + 3*u*t*t*control[1][k] + t**3*end[k] for k in (0, 1)))
        current = end
    segments, total = [], 0.0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if length > 1e-8:
            segments.append((total, length, a, b))
            total += length
    if not segments:
        raise SceneError("Motion path has zero length")
    result, index, angle = [], 0, None
    for i in range(count + 1):
        dist = total * i / count
        while index < len(segments) - 1 and dist > segments[index][0] + segments[index][1]:
            index += 1
        offset, length, a, b = segments[index]
        f = min(1.0, max(0.0, (dist - offset) / length))
        x, y = (a[k] + f * (b[k] - a[k]) for k in (0, 1))
        if orient:
            next_angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if angle is not None:
                next_angle = angle + ((next_angle - angle + 180) % 360 - 180)
            angle = next_angle
        result.append((i / count, x, y, angle if orient else None))
    return result


def _validate_track(track, path, obj, playback, duration):
    _record(track, ("property", "keyframes", "path", "orient", "cycles", "phase",
                    "start", "duration", "easing", "direction"), path)
    prop = track.get("property")
    if prop not in PROPERTIES:
        raise SceneError(path + ": unknown animation property")
    direction = track.get("direction", "normal")
    if direction not in ("normal", "reverse", "alternate"):
        raise SceneError(path + ": unsupported direction")
    if track.get("easing", "linear") not in EASINGS:
        raise SceneError(path + ": unsupported easing")
    if playback == "loop":
        if "start" in track or "duration" in track:
            raise SceneError(path + ": loop tracks use cycles and phase, not start/duration")
        cycles = _number(track.get("cycles", 1), path + ".cycles", 1, 12, True)
        if duration / cycles < 1:
            raise SceneError(path + ": minimum loop period is one second")
        number(track.get("phase", 0), path + ".phase", 0, 1)
        if direction == "alternate" and cycles % 2:
            raise SceneError(path + ": alternate needs an even cycle count for a seamless loop")
    else:
        if "cycles" in track or "phase" in track:
            raise SceneError(path + ": finite tracks use start/duration, not cycles/phase")
        start = number(track.get("start", 0), path + ".start", 0, duration)
        length = number(track.get("duration", duration - start), path + ".duration", .1, duration)
        if start + length > duration + 1e-8:
            raise SceneError(path + ": track extends beyond scene")
        if direction == "alternate":
            raise SceneError(path + ": use explicit finite keyframes instead of alternate")
    if prop == "motion-path":
        if "keyframes" in track or type(track.get("orient", False)) is not bool:
            raise SceneError(path + ": motion-path uses path and optional boolean orient")
        commands = path_commands(track.get("path"), path + ".path", single=True)
        samples = motion_samples(commands, track.get("orient", False))
        if playback == "loop" and direction != "alternate":
            if math.dist(samples[0][1:3], samples[-1][1:3]) > 1e-6:
                raise SceneError(path + ": close the motion path or use even alternate cycles")
            if track.get("orient", False) and abs((samples[-1][3] - samples[0][3] + 180) % 360 - 180) > 2:
                raise SceneError(path + ": auto-oriented loop must have matching endpoint tangents")
        return
    if "path" in track or "orient" in track:
        raise SceneError(path + ": path/orient require motion-path")
    if prop in ("fill", "stroke", "stroke-width", "dash-offset", "morph") and obj["kind"] == "group":
        raise SceneError(path + ": animate paint on a shape, not a group")
    if prop == "morph" and obj["kind"] != "path":
        raise SceneError(path + ": morph requires a path")
    if prop in ("fill", "stroke") and prop + "_gradient" in obj:
        raise SceneError(path + ": animate a solid paint, not a gradient reference")
    if prop == "dash-offset" and not obj.get("dash"):
        raise SceneError(path + ": dash-offset requires a dash pattern on the object")
    frames = _items(track.get("keyframes"), path + ".keyframes", 2, 16)
    prev, values = -1, []
    for i, frame in enumerate(frames):
        fp = f"{path}.keyframes[{i}]"
        _record(frame, ("at", "value"), fp)
        at = number(frame.get("at"), fp + ".at", 0, 1)
        if at <= prev or (i == 0 and at != 0) or (i == len(frames) - 1 and at != 1):
            raise SceneError(fp + ": keyframes must increase strictly from 0 to 1")
        prev = at
        value = _track_value(prop, frame.get("value"), fp + ".value")
        if prop == "morph" and tuple(row[0] for row in value) != tuple(row[0] for row in obj["commands"]):
            raise SceneError(fp + ": morph paths must have identical command sequences")
        values.append(value)
    if playback == "loop" and direction != "alternate":
        a, b = values[0], values[-1]
        if prop == "rotate":
            closed = abs((b-a+180) % 360 - 180) < 1e-7
        elif prop == "dash-offset":
            pattern = sum(obj["dash"]) * (2 if len(obj["dash"]) % 2 else 1)
            closed = abs((b-a+pattern/2) % pattern - pattern/2) < 1e-7
        else:
            closed = a == b
        if not closed:
            raise SceneError(path + ": loop endpoints must match (or use even alternate cycles)")


def validate_gradients(gradients, path):
    identifiers = set()
    for i, g in enumerate(_items(gradients, path, 0, 24)):
        p = f"{path}[{i}]"
        _record(g, ("id", "kind", "from", "to", "center", "radius", "stops"), p)
        identifier = _id(g.get("id"), p + ".id")
        if identifier in identifiers:
            raise SceneError(p + ": duplicate gradient id")
        identifiers.add(identifier)
        if g.get("kind") == "linear":
            pair(g.get("from"), p + ".from", 0, 1)
            pair(g.get("to"), p + ".to", 0, 1)
            if g["from"] == g["to"] or "center" in g or "radius" in g:
                raise SceneError(p + ": invalid linear gradient geometry")
        elif g.get("kind") == "radial":
            pair(g.get("center"), p + ".center", 0, 1)
            number(g.get("radius"), p + ".radius", .01, 2)
            if "from" in g or "to" in g:
                raise SceneError(p + ": invalid radial gradient geometry")
        else:
            raise SceneError(p + ": gradient must be linear or radial")
        prev = -1
        for stop in _items(g.get("stops"), p + ".stops", 2, 12):
            _record(stop, ("at", "color", "opacity"), p + ".stop")
            at = number(stop.get("at"), p + ".stop.at", 0, 1)
            if at < prev or paint(stop.get("color"), p + ".stop.color") == "none":
                raise SceneError(p + ": ordered gradient stops require solid colors")
            prev = at
            number(stop.get("opacity", 1), p + ".stop.opacity", 0, 1)
    return identifiers


def validate_clip(clip, path):
    if not isinstance(clip, dict):
        raise SceneError(path + ": expected clip geometry")
    kind = clip.get("kind")
    if kind == "rect":
        _record(clip, ("kind", "x", "y", "width", "height", "rx"), path)
        w = number(clip.get("width"), path + ".width", .1, 5000)
        h = number(clip.get("height"), path + ".height", .1, 5000)
        number(clip.get("rx", 0), path + ".rx", 0, min(w,h)/2)
    elif kind in ("circle", "ellipse"):
        keys = ("r",) if kind == "circle" else ("rx", "ry")
        _record(clip, ("kind", "x", "y") + keys, path)
        for key in keys:
            number(clip.get(key), path + "." + key, .1, 5000)
    elif kind == "polygon":
        _record(clip, ("kind", "x", "y", "points"), path)
        for point in _items(clip.get("points"), path + ".points", 3, 128):
            pair(point, path + ".point")
    elif kind == "path":
        _record(clip, ("kind", "x", "y", "commands"), path)
        path_commands(clip.get("commands"), path + ".commands")
    else:
        raise SceneError(path + ": unsupported clip geometry")
    for key in ("x", "y"):
        number(clip.get(key, 0), path + "." + key)


def validate_artboard(data, path):
    _record(data, ("objects", "gradients"), path)
    gradients = validate_gradients(data.get("gradients", []), path + ".gradients")
    ids, count, tracks = set(), 0, 0

    def visit(items, where, depth):
        nonlocal count, tracks
        if depth > 8:
            raise SceneError(where + ": group nesting exceeds eight levels")
        for i, obj in enumerate(_items(items, where, 1, 256)):
            p = f"{where}[{i}]"
            if not isinstance(obj, dict):
                raise SceneError(p + ": expected an object")
            kind = obj.get("kind")
            fields = {
                "group": ("children",), "rect": ("width", "height", "rx"),
                "circle": ("r",), "ellipse": ("rx", "ry"),
                "line": ("x2", "y2", "arrow"), "polyline": ("points", "arrow"),
                "polygon": ("points",), "path": ("commands", "arrow"),
                "text": ("text", "font_size", "weight", "anchor", "font_family"),
            }
            if not isinstance(kind, str) or kind not in fields:
                raise SceneError(p + ": unsupported object kind")
            _record(obj, ("id", "kind", "label", "mobile", "tracks", "opacity", "clip") + TRANSFORM
                    + (() if kind == "group" else ("fill", "stroke", "stroke_width", "dash", "fill_gradient", "stroke_gradient",
                         "fill_opacity", "stroke_opacity", "linecap", "linejoin", "fill_rule")) + fields[kind], p)
            identifier = _id(obj.get("id"), p + ".id")
            if identifier in ids:
                raise SceneError(p + ": duplicate object id")
            ids.add(identifier)
            count += 1
            if count > 256:
                raise SceneError(path + ": maximum 256 objects")
            transform(obj, p)
            if "mobile" in obj:
                transform(_record(obj["mobile"], TRANSFORM, p + ".mobile"), p + ".mobile")
            if "label" in obj:
                _string(obj["label"], p + ".label", 120)
            number(obj.get("opacity", 1), p + ".opacity", 0, 1)
            if "clip" in obj:
                validate_clip(obj["clip"], p + ".clip")
            if kind != "group":
                for channel in ("fill", "stroke"):
                    key = channel + "_gradient"
                    if key in obj:
                        reference = _id(obj[key], p + "." + key)
                        if channel in obj or reference not in gradients:
                            raise SceneError(p + ": gradient reference must exist and not compete with solid paint")
                paint(obj.get("fill", "none"), p + ".fill")
                paint(obj.get("stroke", "none"), p + ".stroke")
                number(obj.get("stroke_width", 2), p + ".stroke_width", .1, 100)
                for key in ("fill_opacity", "stroke_opacity"):
                    number(obj.get(key, 1), p + "." + key, 0, 1)
                for key, options in (("linecap", ("butt","round","square")),
                                     ("linejoin", ("miter","round","bevel")),
                                     ("fill_rule", ("nonzero","evenodd"))):
                    if key in obj and obj[key] not in options:
                        raise SceneError(p + ": invalid " + key)
                if "dash" in obj:
                    for v in _items(obj["dash"], p + ".dash", 1, 12):
                        number(v, p + ".dash", .1, 1000)
            if "arrow" in obj and type(obj["arrow"]) is not bool:
                raise SceneError(p + ".arrow must be boolean")
            if obj.get("arrow") and obj.get("stroke", "none") == "none":
                raise SceneError(p + ": arrows require a visible stroke")
            if kind == "group":
                visit(obj.get("children"), p + ".children", depth + 1)
            elif kind == "rect":
                w = number(obj.get("width"), p + ".width", .1, 5000)
                h = number(obj.get("height"), p + ".height", .1, 5000)
                number(obj.get("rx", 0), p + ".rx", 0, min(w,h)/2)
            elif kind in ("circle", "ellipse"):
                for key in (("r",) if kind == "circle" else ("rx", "ry")):
                    number(obj.get(key), p + "." + key, .1, 5000)
            elif kind == "line":
                number(obj.get("x2"), p + ".x2")
                number(obj.get("y2"), p + ".y2")
            elif kind in ("polygon", "polyline"):
                for point in _items(obj.get("points"), p + ".points", 3 if kind == "polygon" else 2, 128):
                    pair(point, p + ".point")
            elif kind == "path":
                path_commands(obj.get("commands"), p + ".commands")
            elif kind == "text":
                _string(obj.get("text"), p + ".text", 300)
                number(obj.get("font_size", 24), p + ".font_size", 8, 160)
                if obj.get("anchor", "start") not in ("start", "middle", "end"):
                    raise SceneError(p + ": invalid text anchor")
                _number(obj.get("weight", 400), p + ".weight", 100, 900, True)
                if obj.get("font_family", "system-ui") not in ("system-ui","sans-serif","serif","monospace"):
                    raise SceneError(p + ": font_family must be a generic local font")
            local_tracks = _items(obj.get("tracks", []), p + ".tracks", 0, 8)
            tracks += len(local_tracks)
            if tracks > 128:
                raise SceneError(path + ": maximum 128 animation tracks")
            # Full timing validation happens with scene playback and duration.
            props = []
            for track in local_tracks:
                if not isinstance(track, dict) or track.get("property") not in PROPERTIES:
                    raise SceneError(p + ": invalid property track")
                props.append(track["property"])
            if len(set(props)) != len(props):
                raise SceneError(p + ": one track per property")
    visit(data.get("objects"), path + ".objects", 1)
    return data


def validate_artboard_timing(data, playback, duration):
    count = 0
    for obj in flatten(data["objects"]):
        for i, track in enumerate(obj.get("tracks", [])):
            _validate_track(track, f"{obj['id']}.tracks[{i}]", obj, playback, duration)
            count += 1
    return count


def track_count(data, mobile=None):
    objects = flatten(data["objects"]) if mobile is None else visible_objects(data["objects"], mobile)
    return sum(len(obj.get("tracks", [])) for obj in objects)
