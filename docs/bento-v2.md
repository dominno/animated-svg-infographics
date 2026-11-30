# Rich Bento Infographics — Scene v2 (development)

Scene v2 adds **multi-panel editorial infographics** with independently timed SVG animations. It does **not** replace Scene v1's process, architecture and comparison diagrams. Both versions use the same thin CLI and existing renderer/artifact-store ports; the pure Python core owns validation, panel geometry, deterministic particle coordinates and animation schedules.

## Visual themes

Choose `editorial` for a restrained light document style, `dark` for a neutral dark surface, or **`aurora`** for the premium dark showcase with scoped SVG gradients, luminous network clusters, bold data accents and numbered panels. The theme changes presentation only: source values, timelines, panel inventory, and validation rules remain the same. All effects are self-contained in SVG, without downloaded images or fonts.

The [Aurora showcase](examples/bento-showcase/animated.svg) and [mobile/desktop HTML player](examples/bento-showcase/index.html) use fictional metrics and a deliberately paced 12-second animation.

## See it

- [Slow advanced showcase GIF](images/advanced-bento-smooth.gif) — current
  first README image, sampled from the actual CSS player at 18 FPS.
- [Slow twelve-second animated SVG](examples/bento-showcase/animated.svg) and
  [interactive HTML](examples/bento-showcase/index.html) — same scene,
  with a [static fallback](examples/bento-showcase/static.svg).
- [Editable showcase scene](../.claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json)
  — fourteen carefully paced effects across seven panels, all illustrative. 


- [Animated README GIF preview](images/bento-animation.gif) — compressed sample,
  not a substitute for checking the complete SVG frames

- [Seven-panel animated SVG](examples/bento/animated.svg) — portable CSS animation, no script or external assets
- [Static overview](examples/bento/static.svg) — complete readable fallback
- [HTML player](examples/bento/index.html) — self-contained play, pause, seek and narrow-screen layout (open the downloaded HTML locally; GitHub's file viewer is not a hosted player)
- [Editable source](../.claude/skills/animated-svg-infographics/assets/examples/bento.json)

The sample has **7 panels**, **214 deterministically placed points**, **300 links**, 14 independent animation declarations, an animated bar chart, a donut that fills over time, a counter that increases through discrete SVG frames, tiles, and a progress bar. **All numbers are illustrative**, not observed GitHub or Anthropic statistics.

## Getting started

```sh
ASVG_SKILL_DIR="$PWD/.claude/skills/animated-svg-infographics"
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template bento --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out out/bento
# Optional, requires Playwright + Chromium:
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" inspect out/bento/index.html --out qa/bento
# Optional, also requires Pillow:
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export out/bento/index.html --format gif --out out/bento.gif --fps 8 --width 720
```

The basic `init`, `validate`, and `build` commands use **Python 3.10+ standard library only**. All generated files are self-contained and have no build-time network requests.

## Scene contract

`version: 2` selects the bento model. A scene has `title`, optional `description`, `theme: editorial|dark`, `duration` (2–12 seconds), `width` (960–2400 units), `layout`, `panels`, and optional `animations`. The [JSON Schema](../.claude/skills/animated-svg-infographics/assets/scene-v2.schema.json) supplies editor completion; Python validation enforces all semantic constraints.

`layout` defines `type: bento`, `columns` (4–12), `gap`, `padding`, and `row_height`. Panels use 1-indexed `grid.col`, `grid.row`, `grid.col_span`, and `grid.row_span`. Overlap, out-of-bounds positions, duplicate IDs and unfit text are errors. Narrow HTML reflows panels into a 390-unit one-column composition rather than shrinking the desktop canvas.

Supported typed panels:

| Panel | `data` contract | Animation |
| --- | --- | --- |
| `network` | `clusters: [{label,count}]`, optional `links`, `seed`; max 240 nodes/400 links | `draw` links, `stagger` points, `fade`, `rise`, `pulse` |
| `bars` | `items: [{label,value}]` (max 8) | `grow`, `fade`, `rise`, `pulse` |
| `donut` | `segments: [{label,value}]`, optional `center` | `grow` ring segments, `fade`, `rise`, `pulse` |
| `counter` | integer `value`, optional `suffix`, `caption` | `count-up`, `fade`, `rise`, `pulse` |
| `progress` | `value`, optional `maximum`, `caption` | `grow`, `fade`, `rise`, `pulse` |
| `tiles` | `items: [text]` (max 9) | `stagger`, `fade`, `rise`, `pulse` |
| `list` | `items: [text]` (max 9) | `fade`, `rise`, `pulse` |
| `text` | `body: text` | `fade`, `rise`, `pulse` |
| `sparkline` | `points: [number]` (3–32), optional `caption` | `draw`, `fade`, `rise`, `pulse` |

Animations reference **panel IDs**; supported effects: `fade`, `rise`, `pulse`, `stagger`, `draw`, `grow`, `count-up`. Each declares absolute `start` and `duration` seconds, may overlap others, must finish within scene duration, and must be applicable to its target panel. Unrecognized fields, arbitrary SVG markup, scripts, external images, and arbitrary CSS are never accepted as scene instructions. Factual source support is **not** checked automatically.

The timeline is represented by the same scene data in portable SVG and HTML. Standalone `animated.svg` uses finite CSS keyframes; the HTML player's JavaScript **only seeks and controls those CSS animations** via the Web Animations API. SVG counters use discrete intermediate text snapshots to make numeric changes visible without scripts. No simulation of actual process duration is implied by animation timing.

## Trend example (0.6.0 development)

The additional [trend source](../.claude/skills/animated-svg-infographics/assets/examples/trend.json)
demonstrates four panels: a sparkline with `draw`, animated bars, progress
and a counter. The values are fictional. Use:

```sh
python3 ".claude/skills/animated-svg-infographics/scripts/asvg.py" init --template trend --output trend.json
python3 ".claude/skills/animated-svg-infographics/scripts/asvg.py" build trend.json --out out/trend
```

The compact layout keeps the complete user-authored description visible
and allocates additional header height. This is important when captions
contain limitations or factual qualifications. The HTML player's accessible
panel transcript lists the actual entered values. When authoring animation,
`fade`, `rise`, and `pulse` cannot be combined on the *same* panel
because they compete for the same opacity property. Separate panels can
still animate concurrently.

### Rendering efficiency

The original 214-point/300-link fixture now animates its network links with
one scoped CSS rule instead of 300 repeated rules. Local builds reduced the
animated SVG from approximately 118 KB to 91 KB and the HTML player from
approximately 248 KB to 190 KB, without removing links or points. These are
artifact-size measurements, **not** benchmarks of peak memory or frame rate.

## What v2 deliberately does not do

Video/MP4 output, general-purpose SVG import, arbitrary downloaded logos and fonts, a drag-and-drop editor, unlimited particle simulations, multi-scene composition, conditional branching, and audio/narration are not part of this development release. GIF uses optional Chromium/Pillow and has bounded output resolution and total frame memory; high-density GIF performance needs real benchmarks.

## Hexagonal architecture

- **Core**: `core/v2_scene.py` — typed scene values, validation, layout, deterministic graph geometry; no I/O.
- **Ports**: existing `Renderer` and `ArtifactStore` contracts; neither refers to a particular scene version.
- **Application**: `application/v2_build.py` — builds validated artifact bundles through injected renderers and storage.
- **Adapters**: `adapters/v2_svg.py` renders SVG/HTML, `adapters/browser_v2.py` measures and captures actual Chromium frames, existing `gif_export.py` converts a trusted complete bundle into GIF.
- **CLI**: reads the `version` field and composes v1 or v2 adapters; no duplicated user-facing CLI or framework.

A successful structural build writes `browser: not_run` and `visual_review: not_run`. Running the browser inspector writes a **separate** hash-bound report. A captured screenshot is evidence of rendering, not automatic human visual approval. See [0.5.0 verification](verification-0.5.0.md).
