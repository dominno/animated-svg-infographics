# Advanced animated bento showcase — deliberately paced

This standalone **Scene v2** sample illustrates seven coordinated panels: a network of 214 fictional particles with 300 fictional links, tiles, bars, a ring chart, a progress indicator, a count-up and a workflow list. **All numbers and relationships are illustrative; no live GitHub or Anthropic account data is represented.**

- [Animated SVG](animated.svg): 12-second finite, script-free SVG animation.
- [Static SVG](static.svg): complete motion-free overview.
- [Interactive HTML](index.html): native SVG playback and timeline seeking, with a mobile layout.
- [scene.json](scene.json): editable authoring input. The canonical source is [`assets/examples/bento-showcase.json`](../../../.claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json).
- [manifest.json](manifest.json): SHA-256 integrity identities for all generated text artifacts.
- [README GIF](../../images/advanced-bento-smooth.gif): 720 px, 18 fps sampling, approximately 14.87 seconds with deliberate holds and a gentle loop transition.

The GIF is a developer-only rendering of **actual player states in Chromium**, rather than a pre-rendered illustration of what the system might do. The GIF contains a short crossfade between the final and first state, which is not part of the one-shot SVG. Visual review and exact browser behavior in other host applications still require destination-specific checks.

To regenerate from a repository checkout:

```sh
ASVG=.claude/skills/animated-svg-infographics/scripts/asvg.py
python3 "$ASVG" build .claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json --out qa/showcase
python3 tools/render_readme_showcase.py --html qa/showcase/index.html \
  --out docs/images/advanced-bento-smooth.gif --fps 18 --width 720
```

The GIF command requires Pillow, Playwright and Chromium, and verifies that the generated HTML matches the trusted installed renderer before running scripts in Chromium.
