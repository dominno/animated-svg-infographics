# User guide

Create an animated vector infographic by describing the message, then choosing a suitable composition, visual identity and motion. The skill and CLI work with one editable JSON scene format. No hosted rendering service is needed.

## Quick start with a coding agent

1. [Install the skill](../.claude/skills/animated-svg-infographics/references/installation.md).
2. Open Claude Code, Codex or Cursor in your project and ask it to use `animated-svg-infographics`.
3. Describe what should be explained, the relationships or source data, the desired style and the output files.
4. Open the generated `index.html` in a browser. Review the static diagram and motion; ask the agent to adjust the scene and rebuild it.

> Use the animated-svg-infographics skill to explain a CI/CD pipeline. Show source control, build, parallel tests and security checks, deployment and monitoring. Keep every element visible, use moving packets for data transfer and gently pulse the monitoring node. Use editorial colors and a 12-second loop. Deliver animated SVG, static SVG, HTML and editable JSON.

You do not need to know JSON or write SVG by hand. The agent should select the template, author the scene, validate, build and inspect the outputs.

[Copy more prompts for different compositions and formats](../.claude/skills/animated-svg-infographics/references/prompts.md).

## Freeform illustrations and custom object motion

Choose `freeform` for original illustrated scenes that should not look like a dashboard. The canvas layout supports explicit width/height, nested groups, ordered layers, custom geometry and independent property tracks. A compact layout can be separately authored using per-object mobile transforms. The original source is rendered with the same SVG and HTML player as other scenes.

[Freeform artboard authoring and animation reference](../.claude/skills/animated-svg-infographics/references/artboards.md) · [Living energy landscape](examples/freeform-energy/).

## Types and animation modes

A **template** is a starting scene, a **playback mode** determines how time behaves, a **panel type** determines the visual content, and a **style** determines the visual identity. These are separate choices.

| Template | Playback | When to use |
| --- | --- | --- |
| `living-workflow` (default) | `loop` | Living directed diagrams; architecture, parallel work, routing, cycles |
| `bento-showcase` | `once` | Multiple related visuals; dashboards and staged explanations |
| `trend` | `once` | A compact data-driven chart explanation |

In a living diagram, all arrows, icons and labels are already present when playback starts. Flow and decorative accents move independently. In finite playback, authored tracks run through a 2–12-second timeline and finish with the complete overview. A Bento loop scene uses at least one moving `flow` panel and no finite tracks. A freeform canvas loop instead uses local object tracks. Other panel types may be added as static supporting information. For a completely static deliverable, use `static.svg` from any scene.

### Grid panel types

| Panel type | What it shows | Example use |
| --- | --- | --- |
| `flow` | Explicit directed nodes and edges | API architecture, RAG, event streaming, feedback cycles |
| `network` | Seeded particle clusters and generated links | Illustrative ecosystem, abstract relationships |
| `bars` | Bar comparison | Sales by product, latency by stage |
| `donut` | Segments of a whole | Budget or market composition |
| `sparkline` | Compact ordered numerical series | Growth, traffic, change over time |
| `counter` | Headline integer, optional suffix and caption | Users, orders, processed jobs |
| `progress` | A value relative to its maximum | Completion, capacity, goal attainment |
| `tiles` | Compact labeled cards | Features, categories, building blocks |
| `list` | Short ordered content as supplied | Milestones, steps, takeaways |
| `text` | Short explanatory text | Context, caveats, conclusions |

Use `flow` when relationships must be exact. A `network` panel's generated links are illustrative, not evidence of actual topology. Data panels represent supplied values, not invented measurements.

### Living-diagram motion

All motion is local to the node accent or edge overlay, not the label or the whole diagram.

| Effect | Applies to | Appearance |
| --- | --- | --- |
| `flow` | Edge | Dashes move in the direction of the arrow |
| `packet` | Edge | A short impulse travels along a connection |
| `pulse` | Node / edge | A node ring gently expands and dims, or an edge overlay changes brightness |
| `spin` | Node | Decorative ring rotates |
| `blink` | Node | Gentle periodic change in opacity |
| `float` | Node | Decorative ring moves slightly up and down |
| `none` | Node / edge | Element remains still |

`cycles` sets the number of cycles per scene duration. For a 12-second scene, 4 cycles means a 3-second period. Keep each period at least one second. Motion can have different periods and automatically offset phases; elements move concurrently.

Choose shapes `card`, `circle` or `diamond`, and one of the 17 built-in vector icons or your own motif. See the [complete icon and scene reference](../.claude/skills/animated-svg-infographics/references/authoring.md#living-flow-panels).

### Finite animation effects

These go in the scene's `animations` array with a panel ID target, effect, start time and duration.

| Effect | Compatible panels |
| --- | --- |
| `fade`, `rise`, `pulse` | Any non-flow panel in finite playback |
| `stagger` | `network`, `tiles` |
| `draw` | `network`, `sparkline` |
| `grow` | `bars`, `donut`, `progress` |
| `count-up` | `counter` |

Finite tracks can overlap when they animate distinct properties. Do not combine finite tracks with loop playback. The two uses of `pulse` are distinct: a finite panel track versus a continuous local node or edge effect.

## Visual style and custom SVG motifs

Three presets are available: `aurora` (vivid dark gradients), `dark` (subdued dark colors), and `editorial` (light muted colors).

For a custom design, choose `dark` or `editorial` and supply the optional `style` object: hex color palette, background pattern, frame and ring treatment. For a custom pictogram replace the built-in node `icon` with `motif`, a list of typed SVG primitives. The renderer converts that geometry into SVG; it does not accept arbitrary markup. Pictograms remain static while their decorative rings move.

The style examples are complete, editable scenes: [Blueprint](../.claude/skills/animated-svg-infographics/assets/styles/blueprint.json), [Botanical](../.claude/skills/animated-svg-infographics/assets/styles/botanical.json), [Orbital](../.claude/skills/animated-svg-infographics/assets/styles/orbital.json).

**[Custom SVG design tutorial](../.claude/skills/animated-svg-infographics/references/custom-svg.md)** — how to define a palette, design your own vector geometry, convert an SVG path into typed coordinates, and extend the trusted renderer for more advanced artwork.

For workflows, choose a chain, branching pipeline, fan-out, hub-and-spoke or feedback cycle. These are composition choices, not separate renderer types or CLI templates. Use the mobile grid explicitly to keep the graph readable on narrow screens. Do not simply recolor an unsuitable layout.

## CLI quick start

From a repository clone:

```bash
ASVG=.claude/skills/animated-svg-infographics/scripts/asvg.py
python3 "$ASVG" doctor --json
python3 "$ASVG" init --template living-workflow --output scene.json
python3 "$ASVG" validate scene.json --json
python3 "$ASVG" build scene.json --out output
```

For an installed skill, use its actual `scripts/asvg.py` path. `init` without `--template` uses `living-workflow`. Use `bento-showcase` or `trend` to start a finite scene. The full contract is in the [scene reference](../.claude/skills/animated-svg-infographics/references/authoring.md), with an [editor JSON schema](../.claude/skills/animated-svg-infographics/assets/scene.schema.json). The CLI validator is authoritative.

To rebuild an existing managed output after editing its source:

```bash
python3 "$ASVG" validate scene.json --json
python3 "$ASVG" build scene.json --out output --force
```

Use a new output directory by default. Keep the source JSON outside the generated bundle. Do not hand-edit generated SVG or HTML if you need to rebuild or export it.

## Import, compose and restyle locally

```bash
python3 "$ASVG" import-svg drawing.svg --out drawing.json
python3 "$ASVG" compose .claude/skills/animated-svg-infographics/assets/compositions/sankey.json --out flow.json
python3 "$ASVG" apply-style flow.json .claude/skills/animated-svg-infographics/assets/packs/blueprint.json --out styled.json
python3 "$ASVG" build styled.json --out output
```

These are independent authoring options; choose the appropriate starting point. The importer accepts a restricted static SVG subset, the composer validates data semantics, and style packs replace visual tokens without modifying geometry. See [SVG import](../.claude/skills/animated-svg-infographics/references/svg-import.md), [composition recipes](../.claude/skills/animated-svg-infographics/references/compositions.md) and [style packs](../.claude/skills/animated-svg-infographics/references/style-packs.md).

## Preview and verify

- Open `output/index.html`: living scenes start looping unless reduced motion is enabled; finite scenes have play controls. Both support pause, seeking and the complete overview.
- Use `output/animated.svg` where CSS SVG animations are supported, and `output/static.svg` as a motion-free fallback.
- Verify labels, values, arrow directions, contrast, desktop and narrow-screen composition, and several moments in the animation.

Optional Chromium inspection:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 "$ASVG" inspect output/index.html --out qa
```

The inspector verifies the generated player before opening Chromium, samples desktop/mobile states, checks inventories and motion, and captures frames. For freeform artwork it checks off-canvas text and reports possible text overlap and small labels. If Pillow is installed, loop endpoint image differences are reported. These diagnostics are not a full accessibility or visual review. It does not replace factual or human visual review. Build reports mark browser and visual review `not_run`; inspect the separate browser report and images for actual results.

## Export GIF (optional)

Install Playwright, Chromium and Pillow:

```bash
python3 -m pip install playwright Pillow
python3 -m playwright install chromium
python3 "$ASVG" export output/index.html --format gif --out infographic.gif --fps 16 --width 720 --hold 0
```

This recipe is for a living diagram. The GIF defaults are 12 FPS, width up to 960 pixels and a 0.8-second final hold. For finite reveals, a final hold is useful. GIF has a limited palette; inspect the actual exported file.

## Export MP4 (optional)

Install Playwright and Chromium as above, plus FFmpeg with `ffmpeg` and `ffprobe` on PATH (for example `brew install ffmpeg` on macOS).

```bash
python3 "$ASVG" export output/index.html --format mp4 --out infographic.mp4 --fps 30 --width 1280 --hold 0
```

This records a living loop with no final hold. A 12-second scene at 30 FPS produces 360 frames; the viewer or social platform controls whether MP4 repeats. For finite scenes, omit `--hold 0` to use the default one-second final hold. MP4 defaults: H.264, 30 FPS, width up to 1280 pixels, yuv420p, fast start, no audio. The exporter checks encoded stream metadata using ffprobe.

## Export PNG and WebM (optional)

PNG needs Playwright and Chromium. WebM also needs FFmpeg/ffprobe with VP9 support.

```bash
# Static base artwork
python3 "$ASVG" export output/index.html --format png --out overview.png
# Specific animation time and compact layout
python3 "$ASVG" export output/index.html --format png --out frame.png --variant compact --time 2 --width 640
# VP9 video loop
python3 "$ASVG" export output/index.html --format webm --out infographic.webm --fps 30 --width 1280 --hold 0
```

PNG omits `--time` for static artwork. Width is capped at the authored variant width. PNG and both video formats support wide/compact variants; GIF currently supports wide only. The video exporters verify encoded metadata and frame counts. WebM is an alternative for web use, not a guarantee of compatibility with any social platform.

All exporters accept an intact generated bundle only. They verify the HTML, scene and manifest and reproduce the expected player before running Chromium. They are local, optional operations. Do not deploy a public rendering endpoint to use the skill.

## Examples and limits

Browse the [22 examples and downloadable MP4s](examples/README.md). From a clone, build the complete local gallery with `python3 tools/build_examples.py` and open `out/examples/index.html`. The three additional custom-style sources are in the installed skill's assets.

The grid renderer supports up to 12 panels, 2–12 nodes and 1–24 edges per flow panel. Freeform artboards support explicit dimensions, up to 256 objects and 128 tracks. Both use a 2–12-second scene duration. Grid and text-fit constraints can reduce practical capacity. Routing avoids unrelated node bounds but does not guarantee no edge crossings. It is not a general graph editor or an arbitrary SVG import/animation tool. External images, executable SVG/CSS/JavaScript inputs, narration and live-data fetching are not supported. The restricted static SVG importer converts supported geometry to typed JSON instead of executing markup. Motion illustrates the supplied meaning; it is not a simulation of real traffic.

[Scene reference](../.claude/skills/animated-svg-infographics/references/authoring.md) · [How it works](architecture.md) · [Visual guide](diagrams/README.md)
