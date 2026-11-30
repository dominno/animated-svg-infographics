# Aurora showcase — animated infographic

A complete, **illustrative** seven-panel SVG infographic demonstrating the optional `aurora` Scene v2 theme: layered midnight surfaces, neon chart accents, color-coded clusters, a 214-point/300-link network and a deliberately slow 12-second animation. The numbers are synthetic sample values, not live account statistics.

[Animated SVG](animated.svg) · [Static fallback](static.svg) · [Interactive player](index.html) · [Editable scene](scene.json) · [README GIF](../../images/advanced-bento-smooth.gif)

The full-resolution SVG uses CSS-only motion, without external assets or runtime network requests. The HTML player supports play, pause, seeking and a mobile layout. The README GIF is sampled from this exact generated HTML at 18 FPS and adds a short reading hold and a crossfade for looping; this crossfade is not part of the one-shot SVG.

To regenerate from a repository checkout:

```bash
ASVG=.claude/skills/animated-svg-infographics/scripts/asvg.py
python3 "$ASVG" build .claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json --out out/showcase
python3 tools/render_readme_showcase.py --html out/showcase/index.html \
  --out docs/images/advanced-bento-smooth.gif --fps 18 --width 720
```

GIF conversion and browser inspection are optional dependencies. Source hashes are recorded in [manifest.json](manifest.json); browser inspection remains separate from deterministic build validation.
