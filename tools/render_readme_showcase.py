#!/usr/bin/env python3
"""Sample the actual canonical HTML player into a smooth README GIF.

Only optional developer tools: Playwright, Chromium and Pillow. No duplicate
motion engine. The final poster is held and crossfades into the first frame.
"""
from __future__ import annotations
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import os
import tempfile
import sys
from PIL import Image
from playwright.sync_api import sync_playwright


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(html: Path, output: Path, *, fps=18, width=720, hold=1.8, crossfade=.6, intro=.4):
    if not (10 <= fps <= 24 and 400 <= width <= 960 and 0 <= hold <= 5 and 0 <= crossfade <= 1):
        raise ValueError('fps 10-24, width 400-960, hold 0-5, crossfade 0-1 required')
    # The installed export adapter owns the trust boundary. Do not copy its
    # validation logic into this developer-only preview tool.
    skill_scripts = Path(__file__).resolve().parents[1] / '.claude/skills/animated-svg-infographics/scripts'
    if not skill_scripts.is_dir():
        raise ValueError('Run this helper from a full repository checkout')
    sys.path.insert(0, str(skill_scripts))
    from animated_svg.adapters.gif_export import _trusted_html
    raw = _trusted_html(html)
    if b'id="bento-player"' not in raw:
        raise ValueError('Expected a trusted generated canonical HTML player')
    frames=[]
    errors=[]
    with sync_playwright() as pw:
        executable=os.environ.get('ASVG_CHROMIUM_EXECUTABLE') or shutil.which('chromium')
        browser=pw.chromium.launch(headless=True, executable_path=executable)
        try:
            page=browser.new_page(viewport={'width':850,'height':1000},device_scale_factor=1)
            page.route('**/*',lambda route:route.abort())
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.set_content(raw.decode('utf-8'),wait_until='load')
            page.evaluate('document.fonts.ready')
            # This preview captures only the wide SVG. Remove the hidden compact
            # variant to avoid seeking and painting hundreds of duplicate CSS
            # animations on every frame. The actual generated HTML is untouched.
            page.evaluate("document.querySelector('.asvg-compact')?.remove()")
            duration=page.evaluate('window.infographic.durationSeconds')
            if not isinstance(duration,(int,float)) or not 2 <= duration <= 12:
                raise ValueError('Invalid scene duration')
            target=page.locator('.asvg-wide .asvg-bento-svg')
            if not target.is_visible():
                raise ValueError('Wide production SVG is not visible')
            count=round(duration*fps)+1
            for i in range(count):
                sec=min(duration,i/fps)
                page.evaluate('(time) => window.infographic.renderAt(time)',sec)
                pixels=target.screenshot(animations='allow')
                with Image.open(BytesIO(pixels)) as image:
                    frame=image.convert('RGB')
                    out_height=round(frame.height*width/frame.width)
                    frame=frame.resize((width,out_height),Image.Resampling.LANCZOS)
                    frames.append(frame)
                if i%30==0 or i==count-1:
                    print(f'Chromium: {i+1}/{count} frames at {sec:.2f}s',flush=True)
            if errors:
                raise ValueError('JavaScript errors: '+str(errors))
        finally:
            browser.close()
    out_frames=list(frames)
    transition_count=round(crossfade*fps)
    for i in range(1,transition_count+1):
        out_frames.append(Image.blend(frames[-1],frames[0],i/transition_count))
    palette_samples=Image.new('RGB',(width,frames[0].height*4))
    for slot,index in enumerate((0,len(frames)//3,2*len(frames)//3,len(frames)-1)):
        palette_samples.paste(frames[index],(0,slot*frames[0].height))
    # A frame-wide median-cut palette is dominated by dark card pixels and
    # can erase the distinctive cyan/violet/pink nodes. Reserve accent hues
    # before adding the sampled color distribution. This is one global,
    # deterministic palette shared by all frames (no frame-to-frame flicker).
    base_palette = palette_samples.quantize(colors=210, method=Image.Quantize.MEDIANCUT)
    base = base_palette.getpalette()
    sampled_colors = [tuple(base[i*3:i*3+3]) for i in range(210)]
    brand = ("#45e0f5", "#aa8bff", "#fc86b8", "#ffca73", "#65e6bb",
             "#ff9b7a", "#f0f7ff", "#a9b9d1", "#33476d", "#121a2e", "#080e1e")
    reserved = []
    for value in brand:
        rgb = tuple(int(value[i:i+2], 16) for i in (1, 3, 5))
        for factor in (.52, .75, 1, 1.17):
            reserved.append(tuple(min(255, round(channel*factor)) for channel in rgb))
    colors = []
    for color in reserved + sampled_colors:
        if color not in colors:
            colors.append(color)
    colors = (colors[:256] + [(0, 0, 0)] * 256)[:256]
    palette = Image.new('P', (1, 1))
    palette.putpalette([channel for color in colors for channel in color])
    indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in out_frames]
    centis=[round((i+1)*100/fps)-round(i*100/fps) for i in range(len(indexed))]
    delays=[value*10 for value in centis]
    delays[0]+=round(intro*100)*10
    delays[len(frames)-1]+=round(hold*100)*10
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,temporary=tempfile.mkstemp(suffix='.gif',prefix='.readme-gif-',dir=output.parent)
    os.close(fd)
    try:
        indexed[0].save(temporary,format='GIF',save_all=True,
                        append_images=indexed[1:],duration=delays,
                        loop=0,disposal=1,optimize=True)
        with Image.open(temporary) as image:
            if image.format!='GIF' or image.size!=(width,frames[0].height):
                raise ValueError('Decoded GIF size mismatch')
            actual_frames=image.n_frames
            actual_duration=0
            for i in range(image.n_frames):
                image.seek(i)
                actual_duration+=image.info.get('duration',0)
        if actual_frames < len(indexed)*.7:
            raise ValueError('Excessively coalesced encoded frames')
        if abs(actual_duration-sum(delays))>50:
            raise ValueError('GIF playback duration drift')
        os.replace(temporary,output)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)
    report={'source_html_sha256':sha256(html),'gif_sha256':sha256(output),
            'fps_target':fps,'source_duration_seconds':duration,
            'decoded_duration_ms':actual_duration,'width':width,
            'height':frames[0].height,'sampled_frames':len(frames),
            'encoded_frames':actual_frames,'loop_transition_frames':transition_count,
            'hold_seconds':hold,'initial_hold_seconds':intro,
            'bytes':output.stat().st_size,'visual_review':'not_run'}
    report_path=output.with_suffix('.preview.json')
    report_path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('GIF:',output,report,flush=True)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--html',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--fps',type=int,default=18)
    p.add_argument('--width',type=int,default=720)
    p.add_argument('--hold',type=float,default=1.8)
    p.add_argument('--crossfade',type=float,default=.6)
    p.add_argument('--intro',type=float,default=.4)
    args=p.parse_args()
    render(args.html,args.out,fps=args.fps,width=args.width,hold=args.hold,crossfade=args.crossfade,intro=args.intro)
