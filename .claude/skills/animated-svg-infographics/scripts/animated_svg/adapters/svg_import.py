"""Convert a strictly allowlisted static SVG subset to the canonical artboard.

No original markup is kept, no browser is started, no file/network references are read.
Reject unsupported constructs rather than silently discarding them.
"""
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from ..core.scene import SceneError, parse_scene

NS = "{http://www.w3.org/2000/svg}"
NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
NUMBER = re.compile(NUM)
TOKENS = re.compile(NUM + r"|[A-Za-z]")
GAPS = re.compile(r"[\s,]*")
MAX_BYTES = 1_000_000
KINDS = {"g", "rect", "circle", "ellipse", "line", "polygon", "polyline", "path", "text"}
STYLES = {"fill", "stroke", "stroke-width", "stroke-dasharray", "stroke-linecap",
          "stroke-linejoin", "fill-rule", "fill-opacity", "stroke-opacity", "font-size",
          "font-weight", "font-family", "text-anchor", "opacity", "display", "color"}
DEFAULTS = {"fill": "#000000", "stroke": "none", "stroke-width": "1",
            "stroke-linecap": "butt", "stroke-linejoin": "miter", "fill-rule": "nonzero",
            "font-size": "16", "font-weight": "400", "font-family": "sans-serif",
            "text-anchor": "start", "color": "#000000"}


def fail(message):
    raise SceneError("SVG import: " + message)


def number(value):
    text = str(value).strip()
    if text.endswith("px"):
        text = text[:-2]
    if not NUMBER.fullmatch(text):
        fail("expected a numeric user unit or px, got " + repr(value))
    x = float(text)
    if not math.isfinite(x) or abs(x) > 10000:
        fail("numeric coordinate exceeds import bounds")
    return x


def tokenize(value, pattern):
    out, end = [], 0
    for m in pattern.finditer(value):
        if not GAPS.fullmatch(value[end:m.start()]):
            fail("unsupported numeric/path syntax")
        out.append(m.group())
        end = m.end()
    if not GAPS.fullmatch(value[end:]):
        fail("unsupported trailing syntax")
    return out


def numbers(value):
    return [number(x) for x in tokenize(value, NUMBER)]


def path_data(value):
    tokens = tokenize(value, TOKENS)
    if len(tokens) > 1024:
        fail("path token limit exceeded")
    out, i, cmd = [], 0, None
    pos = start = (0.0, 0.0)
    previous = None
    c2 = q1 = None
    arity = {"M":2,"L":2,"H":1,"V":1,"C":6,"S":4,"Q":4,"T":2}
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd.upper() == "Z":
                if not out:
                    fail("path must start with M")
                out.append(["Z"])
                pos = start
                previous, cmd = "Z", None
                continue
        if not cmd or cmd.upper() not in arity:
            fail("unsupported path command (arcs must be converted to curves): " + str(cmd))
        op = cmd.upper()
        if not out and op != "M":
            fail("path must start with M")
        n = arity[op]
        vals = tokens[i:i+n]
        if len(vals) != n or any(not NUMBER.fullmatch(v) for v in vals):
            fail("incomplete path command")
        v = [number(x) for x in vals]
        i += n
        relative = cmd.islower()
        if op == "H":
            end = (v[0] + (pos[0] if relative else 0), pos[1])
            row = ["L", *end]
        elif op == "V":
            end = (pos[0], v[0] + (pos[1] if relative else 0))
            row = ["L", *end]
        else:
            if relative:
                v = [x + pos[k % 2] for k, x in enumerate(v)]
            end = tuple(v[-2:])
            if op == "S":
                reflected = tuple(2*pos[k]-c2[k] for k in (0,1)) if previous in ("C","S") else pos
                row = ["C", *reflected, *v]
            elif op == "T":
                reflected = tuple(2*pos[k]-q1[k] for k in (0,1)) if previous in ("Q","T") else pos
                row = ["Q", *reflected, *v]
            else:
                row = [op, *v]
            if op == "M":
                start = end
                cmd = "l" if relative else "L"
        if row[0] == "C":
            c2 = tuple(row[3:5])
        if row[0] == "Q":
            q1 = tuple(row[1:3])
        out.append(row)
        pos, previous = end, op
        if len(out) > 128:
            fail("path command limit exceeded")
    return out


def transforms(value):
    """Preserve the order of transforms as nested groups; reject shear/reflection."""
    out, end = [], 0
    for match in re.finditer(r"([A-Za-z]+)\s*\(([^()]*)\)", value):
        if not GAPS.fullmatch(value[end:match.start()]):
            fail("unsupported transform syntax")
        name, v = match.group(1), numbers(match.group(2))
        end = match.end()
        if name == "translate" and len(v) in (1,2):
            out.append({"x":v[0], "y":v[1] if len(v)==2 else 0})
        elif name == "scale" and len(v) in (1,2):
            sx, sy = v[0], v[-1]
            if sx <= 0 or sy <= 0:
                fail("negative/zero scale is not supported")
            out.append({"scale":[sx,sy]})
        elif name == "rotate" and len(v) in (1,3):
            if len(v)==3:
                out.extend([{"x":v[1],"y":v[2]}, {"rotation":v[0]}, {"x":-v[1],"y":-v[2]}])
            else:
                out.append({"rotation":v[0]})
        elif name == "matrix" and len(v)==6:
            a,b,c,d,e,f = v
            sx,sy = math.hypot(a,b), math.hypot(c,d)
            if sx == 0 or sy == 0 or a*d-b*c <= 0 or abs(a*c+b*d) > 1e-6*sx*sy:
                fail("sheared or reflected matrix is not supported")
            out.append({"x":e,"y":f,"rotation":math.degrees(math.atan2(b,a)),"scale":[sx,sy]})
        else:
            fail("unsupported transform: " + name)
        if len(out) > 12:
            fail("too many transforms")
    if not GAPS.fullmatch(value[end:]):
        fail("unsupported transform syntax")
    return out


def color(value, inherited):
    value = value.strip()
    if value == "currentColor":
        value = inherited
    named = {"black":"#000000","white":"#ffffff","red":"#ff0000","blue":"#0000ff",
             "green":"#008000","gray":"#808080","grey":"#808080","none":"none"}
    value = named.get(value.lower(), value)
    if re.fullmatch(r"#[0-9a-fA-F]{3}", value):
        return "#" + "".join(c*2 for c in value[1:]).lower()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", value) or value == "none":
        return value.lower()
    match = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", value)
    if match:
        vals = [int(x) for x in match.groups()]
        if all(x<=255 for x in vals):
            return "#" + "".join(f"{x:02x}" for x in vals)
    fail("unsupported paint (use solid colors): " + repr(value))


def styles(attrs, parent):
    inherited = dict(parent)
    local = {k:attrs[k] for k in STYLES if k in attrs}
    for declaration in attrs.get("style","").split(";"):
        if not declaration.strip():
            continue
        key, sep, value = declaration.partition(":")
        key = key.strip()
        if not sep or key not in STYLES or not value.strip():
            fail("unsupported inline style declaration: " + key)
        local[key] = value.strip()
    for key,value in local.items():
        if key not in ("opacity","display"):
            inherited[key] = value
    inherited["color"] = color(inherited["color"], "#000000")
    opacity = number(local.get("opacity","1"))
    display = local.get("display","inline")
    if not 0 <= opacity <= 1 or display not in ("inline","none","block"):
        fail("invalid opacity/display")
    return inherited, opacity, display != "none"


def text_content(el):
    if list(el):
        fail("nested text/tspan is not supported; flatten text first")
    return " ".join((el.text or "").split())


def import_svg(raw, title="Imported SVG"):
    if len(raw) > MAX_BYTES:
        fail("input exceeds 1 MB")
    try:
        source = raw.decode("utf-8-sig")
    except UnicodeError as exc:
        raise SceneError("SVG import requires UTF-8") from exc
    if re.search(r"<!\s*(DOCTYPE|ENTITY)\b", source, re.I):
        fail("DTD/entity declarations are forbidden")
    # XML declaration is safe; other processing instructions are not part of this subset.
    if re.search(r"<\?(?!xml\s)", source, re.I):
        fail("processing instructions are forbidden")
    try:
        root = ET.fromstring(source)
    except ET.ParseError as exc:
        raise SceneError("SVG import: invalid XML: " + str(exc)) from exc
    if root.tag != NS+"svg":
        fail("expected an SVG namespace root")
    if len(list(root.iter())) > 512:
        fail("element count limit exceeded")
    if "viewBox" in root.attrib:
        vb = numbers(root.attrib["viewBox"])
        if len(vb) != 4:
            fail("viewBox requires four numbers")
        vx,vy,w,h = vb
    else:
        vx=vy=0
        w,h = number(root.get("width","")), number(root.get("height",""))
    if w <= 0 or h <= 0:
        fail("viewBox dimensions must be positive")
    scale = max(min(1,2400/w,3840/h), 320/w, 240/h)
    if scale > 20 or w*scale > 2400.00001 or h*scale > 3840.00001:
        fail("viewBox aspect ratio or scale exceeds artboard limits")
    width,height = round(w*scale),round(h*scale)
    ids, original_ids = set(), set()
    serial = 0

    def uid(raw_id=None):
        nonlocal serial
        serial += 1
        stem = re.sub(r"[^a-z0-9-]+","-", (raw_id or "shape").lower()).strip("-") or "shape"
        if not stem[0].isalpha():
            stem = "svg-"+stem
        candidate = stem[:40]
        while candidate in ids:
            candidate = stem[:30] + "-" + str(serial)
            serial += 1
        ids.add(candidate)
        return candidate

    def inspect_attrs(el, allowed):
        extra = set(el.attrib) - allowed
        if extra:
            fail("unsupported attributes on " + el.tag.split("}")[-1] + ": " + ", ".join(sorted(extra)))

    def meta(el, tag):
        children = [c for c in el if c.tag == NS+tag]
        if len(children) > 1:
            fail("multiple " + tag + " elements")
        if not children:
            return ""
        inspect_attrs(children[0], set())
        return text_content(children[0])

    root_allowed = STYLES | {"id","style","width","height","viewBox","version","preserveAspectRatio","role","aria-label","{http://www.w3.org/XML/1998/namespace}lang"}
    inspect_attrs(root, root_allowed)
    if root.get("preserveAspectRatio","xMidYMid meet") not in ("xMidYMid","xMidYMid meet"):
        fail("unsupported preserveAspectRatio")
    root_style, root_opacity, root_visible = styles(root.attrib, DEFAULTS)

    def visit(el, inherited, depth=1):
        if depth > 7:
            fail("group nesting exceeds import limit")
        if not el.tag.startswith(NS) or el.tag[len(NS):] not in KINDS:
            fail("unsupported element: " + el.tag)
        kind = el.tag[len(NS):]
        geometry = {"g":set(),"rect":{"x","y","width","height","rx","ry"},
                    "circle":{"cx","cy","r"},"ellipse":{"cx","cy","rx","ry"},
                    "line":{"x1","y1","x2","y2"},"polygon":{"points"},"polyline":{"points"},
                    "path":{"d"},"text":{"x","y"}}[kind]
        inspect_attrs(el, STYLES | geometry | {"id","transform","style","aria-label","role"})
        raw_id = el.get("id")
        if raw_id:
            if raw_id in original_ids:
                fail("duplicate SVG id")
            original_ids.add(raw_id)
        oid = uid(raw_id)
        st, opacity, visible = styles(el.attrib,inherited)
        label = el.get("aria-label") or meta(el,"title")
        desc = meta(el,"desc")
        if desc:
            label = (label + ". " + desc).strip(". ")
        obj = {"id":oid,"kind":"group" if kind=="g" else kind}
        if label:
            obj["label"] = label
        if opacity != 1:
            obj["opacity"] = opacity
        if not visible:
            obj["visible"] = False
        children = [c for c in el if c.tag not in (NS+"title",NS+"desc")]
        def attr(key,default=None):
            val=el.get(key)
            if val is None and default is None:
                fail(kind+" requires "+key)
            return number(default if val is None else val)
        if kind=="g":
            if el.text and el.text.strip() or any(c.tail and c.tail.strip() for c in el):
                fail("unexpected text in group")
            obj["children"] = [visit(c,st,depth+1) for c in children]
            if not obj["children"]:
                fail("empty group")
        else:
            if children or (kind!="text" and el.text and el.text.strip()):
                fail("unexpected nested content in "+kind)
            obj.update(fill=color(st["fill"],st["color"]), stroke=color(st["stroke"],st["color"]),
                       stroke_width=number(st["stroke-width"]), linecap=st["stroke-linecap"],
                       linejoin=st["stroke-linejoin"], fill_rule=st["fill-rule"])
            for key in ("fill-opacity","stroke-opacity"):
                if key in st:
                    obj[key.replace("-","_")]=number(st[key])
            if st.get("stroke-dasharray","none")!="none":
                obj["dash"]=numbers(st["stroke-dasharray"])
            if kind=="rect":
                obj.update(x=attr("x",0),y=attr("y",0),width=attr("width"),height=attr("height"))
                rx,ry=el.get("rx"),el.get("ry")
                if rx is not None or ry is not None:
                    if rx is not None and ry is not None and number(rx)!=number(ry):
                        fail("elliptical corner radii are not supported")
                    obj["rx"]=number(rx if rx is not None else ry)
            elif kind in ("circle","ellipse"):
                obj.update(x=attr("cx",0),y=attr("cy",0))
                for key in (("r",) if kind=="circle" else ("rx","ry")):
                    obj[key]=attr(key)
            elif kind=="line":
                x,y=attr("x1",0),attr("y1",0)
                obj.update(x=x,y=y,x2=attr("x2",0)-x,y2=attr("y2",0)-y)
            elif kind in ("polygon","polyline"):
                pts=numbers(el.get("points",""))
                if len(pts)%2:
                    fail("odd coordinate count in points")
                obj["points"]=[pts[i:i+2] for i in range(0,len(pts),2)]
            elif kind=="path":
                obj["commands"]=path_data(el.get("d",""))
            elif kind=="text":
                if list(el):
                    fail("nested text/tspan is not supported")
                family=st["font-family"]
                weight=st["font-weight"]
                obj.update(x=attr("x",0),y=attr("y",0),text=text_content(el),
                           font_size=number(st["font-size"]),
                           weight={"normal":400,"bold":700}.get(weight,number(weight) if weight not in ("normal","bold") else 400),
                           anchor=st["text-anchor"],font_family=family)
        for t in reversed(transforms(el.get("transform",""))):
            obj={"id":uid(oid+"-transform"),"kind":"group",**t,"children":[obj]}
        return obj

    objects=[visit(c,root_style) for c in root if c.tag not in (NS+"title",NS+"desc")]
    if not objects:
        fail("no drawable objects")
    if root.text and root.text.strip() or any(c.tail and c.tail.strip() for c in root):
        fail("unexpected root text")
    if vx or vy:
        objects=[{"id":uid("viewbox-origin"),"kind":"group","x":-vx,"y":-vy,"children":objects}]
    if scale!=1 or root_opacity!=1 or not root_visible:
        objects=[{"id":uid("viewport"),"kind":"group","scale":[scale,scale],"opacity":root_opacity,
                  "visible":root_visible,"children":objects}]
    scene={"version":1,"title":meta(root,"title") or title,"description":meta(root,"desc"),
           "theme":"editorial","style":{"palette":{"background":"#ffffff"}},"playback":"once",
           "duration":7,"width":width,"layout":{"type":"canvas","height":height},
           "panels":[{"id":"imported","type":"artboard","title":"Imported artwork","data":{"objects":objects}}],
           "animations":[]}
    parse_scene(scene)
    return scene


def import_file(path: Path):
    if not path.is_file() or path.stat().st_size>MAX_BYTES:
        fail("expected a local SVG file up to 1 MB")
    return import_svg(path.read_bytes(), title=path.stem[:90] or "Imported SVG")
