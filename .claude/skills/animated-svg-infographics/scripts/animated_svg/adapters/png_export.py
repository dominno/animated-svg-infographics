"""Trusted local PNG export of the static overview or an exact animation frame."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import struct
import tempfile

from ..core.scene import SceneError, parse_scene, layout_scene
from .gif_export import _trusted_html
from .svg import SvgRenderer


def choose_variant(page, variant, width):
    """Render the requested SVG at its actual target width, independent of media queries."""
    page.evaluate("""({variant,width}) => {
      for(const name of ["wide","compact"]){
        const container=document.querySelector(".asvg-"+name);
        container.style.display=name===variant?"block":"none";
      }
      const root=document.querySelector(".asvg-"+variant+" .asvg-bento-svg");
      root.style.width=width+"px";
      root.style.height="auto";
      root.style.maxWidth="none";
      document.querySelector("main").style.maxWidth="none";
    }""", {"variant":variant,"width":width})
    return page.locator(f".asvg-{variant} .asvg-bento-svg")


def png_dimensions(raw):
    if len(raw)<24 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR":
        raise SceneError("Invalid PNG output")
    return struct.unpack(">II",raw[16:24])


def export_png(html, destination, max_width=None, time=None, variant="wide", overwrite=False):
    html,destination=Path(html),Path(destination)
    if destination.suffix.lower()!=".png":
        raise SceneError("PNG destination must end in .png")
    if destination.exists() and not overwrite:
        raise SceneError("Output exists: use --force to replace it")
    if variant not in ("wide","compact"):
        raise SceneError("Unknown output variant")
    if max_width is not None and (type(max_width) is not int or not 320<=max_width<=3840):
        raise SceneError("PNG width must be 320–3840 pixels")
    source=_trusted_html(html)
    scene=parse_scene(json.loads((html.parent/"scene.json").read_bytes()))
    if time is not None and (type(time) not in (int,float) or not math.isfinite(time) or not 0<=time<=scene.duration):
        raise SceneError("PNG time must lie within the scene duration")
    comp=layout_scene(scene,compact=variant=="compact")
    width=comp.width if max_width is None else min(max_width,comp.width)
    height=math.ceil(comp.height*width/comp.width)
    if width*height>16_000_000 or height>8192:
        raise SceneError("PNG output exceeds pixel budget")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SceneError("PNG export requires Playwright and Chromium") from exc
    chromium=os.environ.get("ASVG_CHROMIUM_EXECUTABLE") or shutil.which("chromium") or shutil.which("google-chrome")
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,**({"executable_path":chromium} if chromium else {}))
            try:
                page=browser.new_page(viewport={"width":max(1440,width+32),"height":max(1100,height+32)},device_scale_factor=1)
                page.route("**/*",lambda route:route.abort())
                if time is None:
                    # Re-render the source as static SVG; no animated phase or external input.
                    graphic=SvgRenderer(False).render(comp)
                    page.set_content('<html><body style="margin:0">'+graphic+'</body></html>')
                    root=page.locator("svg.asvg-bento-svg")
                    root.evaluate("(svg,w)=>{svg.style.width=w+'px';svg.style.height='auto';svg.style.display='block'}",width)
                else:
                    page.set_content(source.decode("utf-8"),wait_until="load")
                    root=choose_variant(page,variant,width)
                    page.evaluate("t=>window.infographic.renderAt(t)",time)
                page.evaluate("document.fonts.ready")
                raw=root.screenshot(animations="allow",type="png")
            finally:
                browser.close()
    except Exception as exc:
        raise SceneError("PNG render failed: "+str(exc)) from exc
    actual=png_dimensions(raw)
    if actual[0]!=width or abs(actual[1]-height)>1:
        raise SceneError("PNG dimensions differ from requested artboard")
    destination.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".asvg-png-",suffix=".png",dir=destination.parent)
    try:
        with os.fdopen(fd,"wb") as stream:stream.write(raw)
        if destination.exists() and not overwrite:raise SceneError("Output exists")
        os.replace(tmp,destination)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return {"status":"exported","format":"png","file":str(destination.resolve()),"variant":variant,
            "time":time,"width":actual[0],"height":actual[1],"bytes":len(raw),
            "sha256":hashlib.sha256(raw).hexdigest(),"visual_review":"not_run"}
