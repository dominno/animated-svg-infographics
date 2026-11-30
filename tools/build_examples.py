#!/usr/bin/env python3
"""Build a browsable, offline gallery using the existing ASVG CLI."""
import argparse
from html import escape
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "examples"
CLI = ROOT / ".claude" / "skills" / "animated-svg-infographics" / "scripts" / "asvg.py"


def build_gallery(output: Path, force: bool = False) -> None:
    output = output.resolve()
    # Sources and checked-in examples must remain untouched.
    if output == EXAMPLES or EXAMPLES in output.parents or output in EXAMPLES.parents:
        raise ValueError("Choose an output directory separate from docs/examples")
    output.mkdir(parents=True, exist_ok=True)
    index = output / "index.html"
    if index.exists() and not force:
        raise FileExistsError(f"Gallery already exists: {index}; choose --out or --force")
    if index.exists() and '<meta name="generator" content="asvg-example-gallery">' not in index.read_text(encoding="utf-8"):
        raise ValueError("Refusing to overwrite an unrelated index.html")
    cards = []
    for path in sorted(EXAMPLES.glob("*/scene.json")):
        slug = path.parent.name
        data = json.loads(path.read_text(encoding="utf-8"))
        command = [sys.executable, str(CLI), "build", str(path), "--out", str(output / slug)]
        if force:
            command.append("--force")
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
        safe_slug = escape(slug, quote=True)
        title = escape(data["title"])
        description = escape(data.get("description", ""))
        theme = escape(data["theme"])
        cards.append(
            f'<article><a href="{safe_slug}/index.html"><img loading="lazy" src="{safe_slug}/static.svg" alt="{title} static preview"></a>'
            f'<h2>{title}</h2><p>{description}</p><small>{theme} · {data["duration"]} seconds</small>'
            f'<nav><a href="{safe_slug}/index.html">Play animation</a> · '
            f'<a href="{safe_slug}/animated.svg">SVG</a> · <a href="{safe_slug}/scene.json">Scene JSON</a></nav></article>'
        )
        print(f"Built {slug}")
    if not cards:
        raise ValueError("No example scenes found")
    html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="asvg-example-gallery"><title>Animated SVG Infographics | Gallery</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#111827;color:#e5e7eb;font:16px/1.6 system-ui,sans-serif}
main{max-width:1400px;margin:auto;padding:clamp(16px,4vw,48px)}
h1{font-size:clamp(28px,5vw,48px);line-height:1.15}h2{font-size:19px;line-height:1.3;margin:16px 0 6px}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:22px}
article{border:1px solid #374151;border-radius:16px;padding:18px;background:#1f2937;overflow:hidden}
img{display:block;width:100%;height:auto;border-radius:10px}p,small{color:#cbd5e1}
nav{margin-top:14px}a{color:#93c5fd}a:focus-visible{outline:2px solid #93c5fd;outline-offset:3px}
</style></head><body><main><h1>Animated SVG Infographics</h1>
<p>Explore reproducible scenes. All demonstration values are fictional. Select a preview to open its interactive animation.</p>
<div class="gallery">""" + "\n".join(cards) + "</div></main></body></html>\n"
    index.write_text(html, encoding="utf-8")
    print(f"Gallery: {index}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "out" / "examples")
    parser.add_argument("--force", action="store_true", help="Rebuild recognized bundles")
    args = parser.parse_args()
    build_gallery(args.out, args.force)


if __name__ == "__main__":
    main()
