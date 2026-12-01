"""Data-driven composition recipes compile to the same freeform SVG scene.

No additional renderer, code evaluation, browser or network dependencies.
"""
import math
from .scene import SceneError, _record, _number, _items, _id, _string, parse_scene

TYPES = ("sankey", "hierarchy", "timeline", "radial", "funnel", "heatmap", "treemap", "comparison")
W, H = 1280, 800


def label(value, path, limit=28):
    return _string(value, path, limit)


def value(v, path, low=0):
    return _number(v, path, low, 1_000_000_000)


def fmt(v):
    return str(v) if v % 1 else f"{int(v):,}"


def text(oid, x, y, content, size=22, color="@ink", anchor="start", weight=500):
    return {"id":oid,"kind":"text","x":x,"y":y,"text":content,"font_size":size,
            "fill":color,"anchor":anchor,"weight":weight}


def rect(oid,x,y,w,h,fill="none",stroke=None,rx=0,**extra):
    return {"id":oid,"kind":"rect","x":x,"y":y,"width":w,"height":h,"rx":rx,"fill":fill,
            **({"stroke":stroke,"stroke_width":2} if stroke else {}),**extra}


def path(oid,commands,stroke="none",fill="none",**extra):
    return {"id":oid,"kind":"path","commands":commands,"fill":fill,"stroke":stroke,**extra}


def track(prop, frames, cycles=3):
    return {"property":prop,"cycles":cycles,"keyframes":[{"at":at,"value":v} for at,v in frames]}


def flow(oid,commands,accent="@accent-0",arrow=True):
    return path(oid,commands,accent,stroke_width=3,dash=[8,12],arrow=arrow,
                tracks=[track("dash-offset",[(0,0),(1,-80)])])


def pulse():
    return [track("opacity",[(0,.55),(.5,1),(1,.55)])]


def named_items(data, where, minimum, maximum, field="value"):
    _record(data, ("items", "unit"), where)
    unit = label(data.get("unit",""),where+".unit",12) if data.get("unit") else ""
    rows=[]
    for i,item in enumerate(_items(data.get("items"),where+".items",minimum,maximum)):
        _record(item,("label",field),where+".item")
        rows.append((label(item.get("label"),where+".label",24),value(item.get(field),where+"."+field)))
    if len({n for n,_ in rows})!=len(rows):
        raise SceneError(where+": duplicate labels")
    return rows,unit


def sankey(data):
    _record(data,("stages","links","unit"),"sankey")
    unit=label(data.get("unit"),"sankey.unit",12)
    stages=_items(data.get("stages"),"sankey.stages",2,4)
    links=_items(data.get("links"),"sankey.links",1,24)
    nodes, columns, titles = {}, [], []
    for c,stage in enumerate(stages):
        _record(stage,("label","nodes"),"stage")
        titles.append(label(stage.get("label"),"stage.label",24))
        col=[]
        for node in _items(stage.get("nodes"),"stage.nodes",1,6):
            _record(node,("id","label"),"node")
            key=_id(node.get("id"),"node.id")
            if key in nodes:
                raise SceneError("Duplicate Sankey node "+key)
            nodes[key]={"label":label(node.get("label"),"node.label",20),"col":c,"in":0,"out":0}
            col.append(key)
        columns.append(col)
    pairs=set()
    for link in links:
        _record(link,("from","to","value"),"link")
        a,b=link.get("from"),link.get("to")
        if not isinstance(a,str) or not isinstance(b,str) or a not in nodes or b not in nodes or (a,b) in pairs:
            raise SceneError("Invalid or duplicate Sankey link")
        if nodes[b]["col"]!=nodes[a]["col"]+1:
            raise SceneError("Sankey links must connect consecutive stages")
        v=value(link.get("value"),"link.value",.001)
        pairs.add((a,b))
        nodes[a]["out"]+=v
        nodes[b]["in"]+=v
    for node in nodes.values():
        if node["col"] not in (0,len(columns)-1) and not math.isclose(node["in"],node["out"],rel_tol=1e-8,abs_tol=1e-7):
            raise SceneError("Intermediate Sankey nodes must balance incoming and outgoing values")
        node["total"]=max(node["in"],node["out"])
        if node["total"]<=0:
            raise SceneError("Sankey nodes must participate in a flow")
    # Every ribbon has the same value-to-pixel scale across the diagram.
    gap=24
    scale=min((515-gap*(len(col)-1))/sum(nodes[k]["total"] for k in col) for col in columns)
    for c,col in enumerate(columns):
        x=130+c*(1020/(len(columns)-1))
        height=sum(nodes[k]["total"]*scale for k in col)+gap*(len(col)-1)
        y=193+(515-height)/2
        for i,k in enumerate(col):
            node=nodes[k]
            node.update(x=x,y=y,h=node["total"]*scale,in_y=y,out_y=y,color=f"@accent-{i%6}")
            y+=node["h"]+gap
    out=[]
    # Stable ordering by destination/source vertical order prevents nondeterministic allocations.
    ordered=sorted(links,key=lambda l:(nodes[l["from"]]["col"],nodes[l["from"]]["y"],nodes[l["to"]]["y"]))
    for i,link in enumerate(ordered):
        a,b=nodes[link["from"]],nodes[link["to"]]
        h=link["value"]*scale
        x1,x2=a["x"]+13,b["x"]-13
        y1,y2=a["out_y"],b["in_y"]
        a["out_y"]+=h;b["in_y"]+=h
        mid=(x1+x2)/2
        commands=[["M",x1,y1],["C",mid,y1,mid,y2,x2,y2],["L",x2,y2+h],
                  ["C",mid,y2+h,mid,y1+h,x1,y1+h],["Z"]]
        out.append(path(f"ribbon-{i}",commands,fill=a["color"],fill_opacity=.42))
        out.append(flow(f"stream-{i}",[["M",x1,y1+h/2],["C",mid,y1+h/2,mid,y2+h/2,x2,y2+h/2]],a["color"],False))
    for c,col in enumerate(columns):
        x=nodes[col[0]]["x"]
        out.append(text(f"stage-{c}",x,160,titles[c],22,"@subtle","middle",700))
        for i,k in enumerate(col):
            node=nodes[k];y=node["y"];h=node["h"]
            out.append(rect(f"node-{c}-{i}",x-13,y,26,h,node["color"]))
            # Labels above each node use the reserved inter-node gap.
            out.append(text(f"node-label-{c}-{i}",x,y-6,node["label"]+" "+fmt(node["total"]),17,"@ink","middle",650))
    out.append(text("unit",65,765,"Ribbon width represents "+unit+"; motion shows direction.",19,"@subtle"))
    return out


def hierarchy(data):
    _record(data,("nodes",),"hierarchy")
    rows=_items(data.get("nodes"),"hierarchy.nodes",2,15)
    nodes={};children={};roots=[]
    for row in rows:
        _record(row,("id","label","parent"),"hierarchy node")
        key=_id(row.get("id"),"node.id")
        if key in nodes:raise SceneError("Duplicate hierarchy node")
        parent=row.get("parent")
        if parent is not None:_id(parent,"node.parent")
        nodes[key]={"label":label(row.get("label"),"node.label",20),"parent":parent}
        children[key]=[]
    for key,node in nodes.items():
        parent=node["parent"]
        if parent is None:roots.append(key)
        elif parent not in nodes or parent==key:raise SceneError("Invalid hierarchy parent")
        else:children[parent].append(key)
    if len(roots)!=1:raise SceneError("Hierarchy must have exactly one root")
    active=set();seen=set();leaves=[]
    def visit(k,d):
        if k in active or k in seen or d>4:raise SceneError("Hierarchy cycle or excessive depth")
        active.add(k);seen.add(k);nodes[k]["depth"]=d
        if not children[k]:leaves.append(k)
        else:
            for c in children[k]:visit(c,d+1)
        active.remove(k)
    visit(roots[0],0)
    if len(seen)!=len(nodes) or len(leaves)>8:raise SceneError("Disconnected hierarchy or more than eight leaves")
    cell=1140/len(leaves)
    for i,k in enumerate(leaves):nodes[k]["x"]=70+(i+.5)*cell
    def locate(k):
        if children[k]:
            for c in children[k]:locate(c)
            nodes[k]["x"]=sum(nodes[c]["x"] for c in children[k])/len(children[k])
    locate(roots[0])
    maxdepth=max(n["depth"] for n in nodes.values())
    step=min(154,510/max(1,maxdepth))
    for n in nodes.values():n["y"]=190+n["depth"]*step
    out=[]
    for i,(k,n) in enumerate(nodes.items()):
        if n["parent"] is not None:
            a=nodes[n["parent"]];x1,y1=a["x"],a["y"]+29;x2,y2=n["x"],n["y"]-31
            mid=(y1+y2)/2
            out.append(flow(f"edge-{i}",[["M",x1,y1],["L",x1,mid],["L",x2,mid],["L",x2,y2]],"@accent-1"))
    width=min(190,cell-12)
    for i,(k,n) in enumerate(nodes.items()):
        size=17 if len(n["label"])>12 or width<160 else 21
        if len(n["label"])*size*.62>width-12:raise SceneError("Hierarchy label too long for leaf width")
        out.append(rect(f"node-{i}",n["x"]-width/2,n["y"]-29,width,58,"@card","@accent-0",12))
        out.append(text(f"label-{i}",n["x"],n["y"]+7,n["label"],size,"@ink","middle",650))
    out.append(text("legend",65,765,"Directed links represent parent-to-child relationships.",19,"@subtle"))
    return out


def timeline(data):
    _record(data,("milestones",),"timeline")
    milestones=_items(data.get("milestones"),"timeline.milestones",2,7)
    out=[path("timeline-axis",[["M",94,400],["L",1186,400]],"@stroke",stroke_width=3)]
    for i,m in enumerate(milestones):
        _record(m,("date","label"),"milestone")
        date=label(m.get("date"),"date",18);name=label(m.get("label"),"label",20)
        x=110+i*1060/(len(milestones)-1)
        up=i%2==0;y=265 if up else 542
        color=f"@accent-{i%6}"
        out.append(path(f"stem-{i}",[["M",x,400],["L",x,y+(35 if up else -55)]],color,stroke_width=2))
        out.append({"id":f"dot-{i}","kind":"circle","x":x,"y":400,"r":10,"fill":color})
        out.append({"id":f"halo-{i}","kind":"circle","x":x,"y":400,"r":19,"fill":"none","stroke":color,
                    "stroke_width":2,"tracks":[track("scale",[(0,[.8,.8]),(.5,[1.25,1.25]),(1,[.8,.8])],2)]})
        out.append(text(f"date-{i}",x,y,date,20,color,"middle",700))
        out.append(text(f"milestone-{i}",x,y+29,name,18,"@ink","middle",550))
    out.append(text("legend",65,765,"Milestones are ordered as supplied; spacing is categorical, not time-scaled.",19,"@subtle"))
    return out


def radial(data):
    _record(data,("steps",),"radial")
    steps=[label(v,"radial.step",20) for v in _items(data.get("steps"),"radial.steps",3,8)]
    if len(set(steps))!=len(steps):raise SceneError("Cycle steps must be distinct")
    cx,cy,rx,ry=640,445,385,225
    points=[(cx+rx*math.cos(-math.pi/2+i*2*math.pi/len(steps)),cy+ry*math.sin(-math.pi/2+i*2*math.pi/len(steps))) for i in range(len(steps))]
    out=[]
    for i,(x,y) in enumerate(points):
        nx,ny=points[(i+1)%len(points)]
        dx,dy=nx-x,ny-y;d=math.hypot(dx,dy)
        a=(x+dx*90/d,y+dy*90/d);b=(nx-dx*100/d,ny-dy*100/d)
        out.append(flow(f"arc-{i}",[["M",*a],["Q",(a[0]+b[0])/2,(a[1]+b[1])/2,*b]],f"@accent-{i%6}"))
    for i,(x,y) in enumerate(points):
        color=f"@accent-{i%6}"
        out.append(rect(f"step-{i}",x-88,y-40,176,80,"@card",color,20))
        out.append(text(f"number-{i}",x,y-7,str(i+1),17,color,"middle",750))
        size=16 if len(steps[i])>14 else 19
        out.append(text(f"name-{i}",x,y+19,steps[i],size,"@ink","middle",650))
    out.extend([text("center",cx,cy-5,"CONTINUOUS",24,"@subtle","middle",700),
                text("center-2",cx,cy+30,"CYCLE",34,"@ink","middle",750)])
    return out


def funnel(data):
    rows,unit=named_items(data,"funnel",2,7)
    if any(v<=0 for _,v in rows) or any(b>a for (_,a),(_,b) in zip(rows,rows[1:])):
        raise SceneError("Funnel values must be positive and non-increasing")
    maximum=rows[0][1];out=[];height=505/len(rows)
    for i,(name,v) in enumerate(rows):
        w=700*v/maximum;y=190+i*height;x=445-w/2
        color=f"@accent-{i%6}"
        out.append(rect(f"stage-{i}",x,y,w,height-12,color,rx=min(5,(height-12)/2),fill_opacity=.75))
        out.append(path(f"highlight-{i}",[["M",x,y+3],["L",x+w,y+3]],color,stroke_width=3,tracks=pulse()))
        out.append(text(f"name-{i}",830,y+height*.37,name,24,"@ink","start",650))
        out.append(text(f"value-{i}",830,y+height*.72,fmt(v)+(" "+unit if unit else "")+" · "+f"{100*v/maximum:.1f}%",19,"@subtle"))
    out.append(text("legend",65,765,"Stage width is proportional to its value; percentages use the first stage.",19,"@subtle"))
    return out


def heatmap(data):
    _record(data,("rows","columns","values","unit"),"heatmap")
    rows=[label(x,"row",17) for x in _items(data.get("rows"),"rows",2,8)]
    cols=[label(x,"column",15) for x in _items(data.get("columns"),"columns",2,8)]
    matrix=[]
    for row in _items(data.get("values"),"values",len(rows),len(rows)):
        matrix.append([value(v,"cell") for v in _items(row,"matrix row",len(cols),len(cols))])
    unit=label(data.get("unit"),"unit",12)
    flat=[v for row in matrix for v in row];low=min(flat);high=max(flat)
    cw=970/len(cols);ch=488/len(rows);out=[]
    for j,c in enumerate(cols):out.append(text(f"column-{j}",248+(j+.5)*cw,182,c,17,"@subtle","middle",650))
    for i,row in enumerate(rows):
        y=207+i*ch
        out.append(text(f"row-{i}",229,y+ch*.56,row,19,"@ink","end",650))
        for j,v in enumerate(matrix[i]):
            x=248+j*cw;ratio=(v-low)/(high-low) if high>low else .5
            out.append(rect(f"cell-{i}-{j}",x+2,y+2,cw-4,ch-4,"@accent-0",rx=5,fill_opacity=.15+.85*ratio))
            if v==high:
                out.append(rect(f"max-{i}-{j}",x+3,y+3,cw-6,ch-6,"none","@accent-1",5,tracks=pulse()))
            out.append(text(f"value-{i}-{j}",x+cw/2,y+ch*.57,fmt(v),20,"@ink","middle",700))
    out.append(text("legend",65,765,f"Opacity encodes {unit}: {fmt(low)} to {fmt(high)}. Exact values are shown.",19,"@subtle"))
    return out


def treemap(data):
    rows,unit=named_items(data,"treemap",2,8)
    if any(v<=0 for _,v in rows):raise SceneError("Treemap values must be positive")
    total=sum(v for _,v in rows);out=[]
    # Recursive binary partition; every leaf area is proportional to its value.
    def split(items,x,y,w,h):
        if len(items)==1:
            i,name,v=items[0]
            if w<132 or h<90:raise SceneError("Treemap cell too small for a readable label")
            color=f"@accent-{i%6}"
            out.append(rect(f"cell-{i}",x,y,w,h,color,fill_opacity=.36,stroke="@background",stroke_width=2))
            out.append(text(f"name-{i}",x+10,y+28,name,17,"@ink","start",650))
            if len(name)*10>w-20:raise SceneError("Treemap label too long for its cell")
            out.append(text(f"value-{i}",x+10,y+55,fmt(v),20,"@ink","start",700))
            if v==max(v for _,v in rows):
                out.append(rect(f"focus-{i}",x+2,y+2,w-4,h-4,"none","@accent-0",3,tracks=pulse()))
            return
        total_here=sum(v for _,_,v in items)
        pivot=min(range(1,len(items)),key=lambda i:abs(sum(v for _,_,v in items[:i])-total_here/2))
        ratio=sum(v for _,_,v in items[:pivot])/total_here
        if w>=h:
            split(items[:pivot],x,y,w*ratio,h);split(items[pivot:],x+w*ratio,y,w*(1-ratio),h)
        else:
            split(items[:pivot],x,y,w,h*ratio);split(items[pivot:],x,y+h*ratio,w,h*(1-ratio))
    split(sorted([(i,n,v) for i,(n,v) in enumerate(rows)],key=lambda x:-x[2]),65,190,1150,510)
    out.append(text("legend",65,765,"Area represents "+(unit or "value")+"; total "+fmt(total)+".",19,"@subtle"))
    return out


def comparison(data):
    _record(data,("left","right","metrics"),"comparison")
    left=label(data.get("left"),"left",24);right=label(data.get("right"),"right",24)
    metrics=_items(data.get("metrics"),"metrics",2,6)
    out=[text("left",360,180,left,29,"@accent-0","middle",750),text("right",920,180,right,29,"@accent-1","middle",750)]
    h=510/len(metrics)
    for i,m in enumerate(metrics):
        _record(m,("label","left","right","unit"),"metric")
        name=label(m.get("label"),"metric.label",26);unit=label(m.get("unit"),"metric.unit",12)
        a=value(m.get("left"),"metric.left");b=value(m.get("right"),"metric.right")
        y=219+i*h;mx=max(a,b,1)
        out.append(text(f"metric-{i}",640,y+23,name,19,"@subtle","middle",650))
        for j,(v,color) in enumerate(((a,"@accent-0"),(b,"@accent-1"))):
            x=100 if j==0 else 760
            out.append(rect(f"bar-base-{i}-{j}",x,y+35,420,12,"@soft",rx=6))
            if v>0:out.append(rect(f"bar-{i}-{j}",x,y+35,420*v/mx,12,color,rx=min(6,210*v/mx),tracks=pulse()))
            out.append(text(f"value-{i}-{j}",x+210,y+25,fmt(v)+" "+unit,22,"@ink","middle",700))
    out.append(text("legend",65,765,"Each metric has its own common scale for the two values.",19,"@subtle"))
    return out


BUILDERS={name:globals()[name] for name in TYPES}


def compose(recipe):
    _record(recipe,("type","title","description","theme","style","data"),"composition")
    kind=recipe.get("type")
    if not isinstance(kind,str) or kind not in BUILDERS:
        raise SceneError("Unknown composition type; choose "+", ".join(TYPES))
    title=label(recipe.get("title"),"title",48)
    description=_string(recipe.get("description",""),"description",110,True)
    objects=[text("title",65,74,title,38,"@ink","start",750)]
    if description:objects.append(text("subtitle",65,112,description,20,"@subtle"))
    objects.extend(BUILDERS[kind](recipe.get("data")))
    result={"version":1,"title":title,"description":description,
            "theme":recipe.get("theme","dark"),"playback":"loop","duration":12,
            "width":W,"layout":{"type":"canvas","height":H},
            "panels":[{"id":"art","type":"artboard","title":title,"data":{"objects":objects}}],"animations":[]}
    if "style" in recipe:result["style"]=recipe["style"]
    from .artboard import track_count
    if not track_count(result["panels"][0]["data"]):
        result["playback"] = "once"
    parse_scene(result)
    return result
