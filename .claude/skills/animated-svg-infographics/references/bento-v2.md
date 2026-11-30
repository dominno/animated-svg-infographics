# Rich bento infographic authoring — Scene v2

Use Scene v2 when the brief requests a multi-panel infographic with independently moving charts, networks, numbers, cards, and decorative points. For a small process, architecture or comparison graph, continue using v1; do not silently migrate it.

## Theme selection

Scene v2 accepts `editorial`, `dark`, and **`aurora`**. For a vivid, high-contrast portfolio-style bento infographic, choose `aurora`: luminous cluster accents, layered dark panels and a consistent palette. This affects rendering, not the underlying numbers or the domain timeline. Avoid claiming illustrative data is live or sourced. Keep the complete static fallback readable.

## Author from the example

For advanced **calm and smooth** README-style dashboards, start with
[`assets/examples/bento-showcase.json`](../assets/examples/bento-showcase.json)
instead of shortening the original `bento.json`. Its 12-second
narrative distributes particle, network, chart, ring and counter animations
overlapping at deliberate intervals. For GIF documentation, sample
the real player at 16–20 fps with an ending hold; do not make a sluggish
10-frame GIF by lengthening frame durations. Keep the static overview and
respect `prefers-reduced-motion`.


Open [assets/examples/bento.json](../assets/examples/bento.json) and change only the content needed by the user. Associate [Scene v2 JSON Schema](../assets/scene-v2.schema.json) in an editor if useful. Keep seven primary areas or fewer when the audience needs a compact, easily scanned overview; v2 supports 1–12 panels, not unlimited complexity.

- Pick grid positions, spans and clear titles first. Layout is a 12-column desktop bento grid with a separate 390-unit stacked mobile view. Do not assign intersecting cells or hide required labels.
- Choose only implemented panels: network, bars, donut, counter, progress, tiles, list, text, sparkline. Match each panel to its type-specific data; do not inject SVG/JS/CSS strings or download external assets.
- Use explicit per-panel effects: fade, rise, pulse, stagger, draw, grow, count-up.
  A sparkline accepts 3–32 bounded numeric points and optional caption; `draw`
  reveals its line. For one panel, `fade`, `rise` and `pulse` are mutually
  exclusive because they otherwise overwrite the same CSS opacity property.
  Use separate panels to animate them independently. Effects can overlap in absolute seconds within the 2–12-second finite timeline. Count-up is implemented with script-free discrete SVG values.
- For a network, choose deterministic cluster counts, link count and seed. Nodes are bounded at 240 and links at 400; positions are calculated in pure core and must not imply a measured statistical layout.
- Keep essential qualifications and descriptions visible in both layouts;
  the compact header expands rather than replacing long author text. The
  HTML panel transcript includes data values, not just titles.
- Make source status clear. Built-in data is illustrative. A cited URL or user-provided number is not independent factual verification; retain qualifications in visible text or accompanying explanation.

Commands (using the resolved skill directory):

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template bento --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out out/bento
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" inspect out/bento/index.html --out qa/bento
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export out/bento/index.html --format gif --out out/bento.gif --fps 8 --width 720
```

The first three commands require only Python 3.10+ standard library. `inspect` requires Playwright/Chromium; GIF export also requires Pillow. If Chromium isn't available, report `not_run`; do not assert visual QA from a structural pass. Inspect first/middle/final frames and wide/compact text sizes. Keep v1's no-network and unsafe-overwrite safeguards.

This skill does not implement MP4, multi-scene film production, external logos or arbitrary SVG import. Make a change in the pure domain when it alters layout/animation semantics; keep SVG/HTML/GIF/Chromium output mechanisms in adapters. Avoid adding a second parallel animation engine.
