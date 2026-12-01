![Living AI agent diagram: data packets travel along arrows while node accents move independently](docs/examples/living-agent-hub/preview.gif)

# Animated SVG Infographics

Create **living infographics, animated diagrams and data dashboards** with Claude Code, Codex or Cursor. Describe your subject and the desired visual identity in natural language. The skill creates editable scene data and renders SVG and HTML locally, with optional PNG, GIF, MP4 and WebM export.

[Animated SVG](docs/examples/living-agent-hub/animated.svg) · [HTML player](docs/examples/living-agent-hub/index.html) · [Static SVG](docs/examples/living-agent-hub/static.svg) · [MP4 video](docs/examples/living-agent-hub/animation.mp4)

## What can I create?

| Composition | Best for | Motion |
| --- | --- | --- |
| **Freeform illustration** | Original artwork, layered systems, machinery, custom visual metaphors | Animate any authored vector object or group with keyframes and motion paths. |
| **Living diagram** (default) | Architecture, workflows, data flows, feedback loops | Everything stays visible; arrows, packets and node accents move continuously. |
| **Animated dashboard** | KPIs, comparisons, several related charts | Charts and panels animate on a finite timeline. |
| **Animated trend** | A focused data-driven explanation | Lines draw, bars grow and numbers count up. |

Living diagrams use `loop` playback; dashboards and trends use `once`. Living diagrams can include static supporting panels. Every scene has a motion-free SVG.

**Ten grid building blocks:** `flow`, `network`, `bars`, `donut`, `sparkline`, `counter`, `progress`, `tiles`, `list`, `text`.

**Living motion:** `flow` (moving dashes), `packet` (travelling impulses), `pulse`, `spin`, `blink`, `float`. Choose semantic vector icons, shapes and motion independently.

[Complete catalog of types and effects](docs/guide.md#types-and-animation-modes)

## Freeform SVG artboards

The `freeform` template is not constrained by a Bento grid. Use `layout.type: "canvas"` and an `artboard` panel for original illustrated scenes, nested vector groups, independently moving shapes, Bézier paths and authored portrait/mobile layouts. Artwork remains editable JSON and uses the same SVG/HTML pipeline.

[Energy landscape example](docs/examples/freeform-energy/) · [Freeform artboard reference](.claude/skills/animated-svg-infographics/references/artboards.md)

## Design your own graphic style

Do not limit your infographic to the three preset themes (`aurora`, `dark`, `editorial`). Ask the agent to create a visual identity: blueprint, circuit board, retro technical drawing, botanical illustration, orbital diagram or something of your own.

The scene supports custom hex palettes, SVG background patterns, panel frames, decorative rings and **your own vector pictograms**, composed of SVG circles, ellipses, rectangles, polygons, polylines and Bézier paths. Custom styles use the dark or editorial base. The renderer keeps custom geometry bounded and does not execute arbitrary SVG markup.

[Create custom SVG motifs step by step](.claude/skills/animated-svg-infographics/references/custom-svg.md) · [Blueprint source](.claude/skills/animated-svg-infographics/assets/styles/blueprint.json) · [Botanical source](.claude/skills/animated-svg-infographics/assets/styles/botanical.json) · [Orbital source](.claude/skills/animated-svg-infographics/assets/styles/orbital.json)

## Reuse a visual identity or import existing artwork

Use the local `apply-style` command with a reusable palette pack and semantic paint tokens. Five packs ship with the skill. Convert a supported static SVG into editable objects with `import-svg`, then assign motion tracks.

[Style packs](.claude/skills/animated-svg-infographics/references/style-packs.md) · [Safe SVG import](.claude/skills/animated-svg-infographics/references/svg-import.md)

## Data-driven compositions

Compile a local JSON recipe into a freeform artboard with `compose`: Sankey (balanced proportional flows), hierarchy, timeline, radial cycle, funnel, heatmap, treemap and comparison. Data geometry is generated deterministically and remains editable. [Composition recipes and examples](.claude/skills/animated-svg-infographics/references/compositions.md).

## Install

In the project where you use your coding agent:

```bash
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor --copy
```

Requirements: Node.js 22.20+ for installation; Python 3.10+ for generation. The core renderer uses only Python's standard library. No rendering API key or hosted render service is required.

## Use it

Open your coding agent in the project and ask:

> Use the animated-svg-infographics skill. Create a living infographic showing how a user request travels through an AI orchestrator to specialist agents, a reviewer and shared memory. Keep all components visible from the first frame. Animate directional packets and spinning or pulsing node accents concurrently. Use a 12-second loop. Deliver editable JSON, animated SVG, static SVG and HTML.

For a custom design:

> Create a living diagram of a satellite communications system in a bespoke orbital SVG style. Design original vector icons using circles, ellipses and paths; use a midnight-purple palette, an orbital ring and a subtle dotted background. Animate packets along the communication routes. Do not use the default dashboard composition.

For a data story:

> Create a finite animated dashboard using a trend, bar chart, donut and KPI counter. Label fictional values as examples.

[More ready-to-copy prompts](.claude/skills/animated-svg-infographics/references/prompts.md) · [Agent instructions](.claude/skills/animated-svg-infographics/SKILL.md)

## Run without an AI agent

```bash
git clone https://github.com/dominno/animated-svg-infographics.git
cd animated-svg-infographics
ASVG=.claude/skills/animated-svg-infographics/scripts/asvg.py
python3 "$ASVG" init --template living-workflow --output scene.json
python3 "$ASVG" validate scene.json --json
python3 "$ASVG" build scene.json --out infographic
```

Open `infographic/index.html`. Edit the source and rebuild to change the scene. Other starting templates: `freeform`, `bento-showcase`, `trend`.

| Output | Purpose |
| --- | --- |
| `animated.svg` | Portable, script-free CSS animation |
| `static.svg` | Complete motion-free overview |
| `index.html` | Responsive HTML player with pause, seeking and reduced-motion support |
| `scene.json` | Editable scene |
| `manifest.json`, `validation.json` | Artifact hashes and separate verification statuses |
| PNG / GIF / MP4 / WebM | Optional local static/frame raster and video export, with additional dependencies |

## Local publishing

```bash
python3 "$ASVG" export infographic/index.html --format png --out overview.png
python3 "$ASVG" export infographic/index.html --format webm --out preview.webm --fps 30 --hold 0
```

PNG supports a static overview or `--time` for an exact animation frame. PNG, MP4 and WebM support `--variant wide|compact`. Choose explicit canvas dimensions for square, portrait and landscape artwork; a scaled compact layout is not automatic content reflow. See the [publishing guide](docs/guide.md#export-png-and-webm-optional) for dependencies and limitations.

## Explore examples

There are **22 example scenes with ready-to-download MP4 videos**, plus two editable source illustrations: [energy landscape](docs/examples/freeform-energy/) and [water in motion](docs/examples/freeform-reservoir/). No workflow run is needed to download them.

| Example | Preview |
| --- | --- |
| [AI agent control plane](docs/examples/living-agent-hub/) | [SVG](docs/examples/living-agent-hub/animated.svg) · [MP4](docs/examples/living-agent-hub/animation.mp4) |
| [RAG pipeline](docs/examples/living-rag/) | [SVG](docs/examples/living-rag/animated.svg) · [MP4](docs/examples/living-rag/animation.mp4) |
| [PDCA feedback loop](docs/examples/living-pdca/) | [SVG](docs/examples/living-pdca/animated.svg) · [MP4](docs/examples/living-pdca/animation.mp4) |
| [Energy microgrid](docs/examples/living-energy-grid/) | [SVG](docs/examples/living-energy-grid/animated.svg) · [MP4](docs/examples/living-energy-grid/animation.mp4) |
| [Bento dashboard](docs/examples/bento-showcase/) | [SVG](docs/examples/bento-showcase/animated.svg) · [MP4](docs/examples/bento-showcase/animation.mp4) |

[**Browse the complete gallery →**](docs/examples/README.md)

## Documentation

[User guide](docs/guide.md) · [Scene reference](.claude/skills/animated-svg-infographics/references/authoring.md) · [Custom SVG design](.claude/skills/animated-svg-infographics/references/custom-svg.md) · [Prompt cookbook](.claude/skills/animated-svg-infographics/references/prompts.md) · [Installation](.claude/skills/animated-svg-infographics/references/installation.md) · [Output compatibility](.claude/skills/animated-svg-infographics/references/compatibility.md)

[How it works](docs/architecture.md) · [Visual guide](docs/diagrams/README.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Support](SUPPORT.md) · [MIT license](LICENSE)

The renderer uses a bounded scene model, not an arbitrary SVG editor. Validation does not certify source accuracy or visual quality. Inspect the finished scene before publishing.
