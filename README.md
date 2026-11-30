![Advanced animated SVG infographic with a particle network, charts, counters, and seven independently animated panels](docs/images/advanced-bento-smooth.gif)

# Animated SVG Infographics

**Create polished, animated SVG infographics with an AI coding agent.** Turn a prompt into an editable scene, a portable SVG animation, and an interactive HTML player. Build everything locally with Python; no API key or hosted service is required.

[Watch the full animated SVG](docs/examples/bento-showcase/animated.svg) · [Open the HTML player](docs/examples/bento-showcase/index.html) · [View the static SVG](docs/examples/bento-showcase/static.svg)

*The demo uses fictional values and the **Aurora** design theme: luminous network clusters, color-coded charts, layered dark cards, and calm, independently timed motion. The complete overview remains readable without animation.*

## What it can create

- **Rich bento infographics** with animated charts, sparklines, counters, progress bars, cards, particle networks, and editorial, dark, or Aurora styling.
- **Process and architecture diagrams** with animated connections, flow indicators, and review loops.
- **Editable, repeatable output** from declarative JSON scenes rather than hand-written SVG animation code.
- **Responsive HTML playback** with play/pause, seeking, and a compact layout.
- **Static SVG fallbacks** and optional GIF export.

Animations use bounded, validated effects, and important content stays visible without motion. Scene v1 supports small diagrams; Scene v2 supports independently animated multi-panel infographics.

## Install

Install the skill into a project for Claude Code, Codex, or Cursor:

```bash
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor --copy
```

Requires **Node.js 22.20+** for the installer and **Python 3.10+** for the generator. See the [installation guide](.claude/skills/animated-svg-infographics/references/installation.md) for other installation options.

### Ask your agent

> Use animated-svg-infographics to create a polished, slowly animated bento infographic explaining an AI software workflow. Include a particle network, a chart, a counter, and a progress indicator. Deliver the animated SVG, static SVG, editable scene, and HTML player.

The skill helps the agent structure the scene, validate it, generate the outputs, and report which checks were actually performed.

## Try it without an agent

Clone the repository and generate the advanced showcase:

```bash
git clone https://github.com/dominno/animated-svg-infographics.git
cd animated-svg-infographics

python3 .claude/skills/animated-svg-infographics/scripts/asvg.py init --template bento-showcase --output showcase.json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py validate showcase.json --json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py build showcase.json --out out/showcase
```

Open `out/showcase/index.html` in your browser. The generated bundle includes:

| File | Purpose |
| --- | --- |
| `animated.svg` | Portable, script-free SVG animation |
| `static.svg` | Complete, motion-free overview |
| `index.html` | Self-contained HTML player with playback controls |
| `scene.json` | Editable source for future changes |
| `manifest.json`, `validation.json` | Artifact hashes and structural verification status |

Building SVG and HTML uses only the Python standard library. Browser inspection and GIF conversion are **optional** and require separate dependencies; see the [usage and compatibility guide](.claude/skills/animated-svg-infographics/references/compatibility.md).

## Examples

| Example | Preview | Best for |
| --- | --- | --- |
| **Advanced bento showcase** | [Animated SVG](docs/examples/bento-showcase/animated.svg) · [HTML](docs/examples/bento-showcase/index.html) | Multi-panel dashboards and independent motion |
| **Trend dashboard** | [Animated SVG](docs/examples/trend/animated.svg) · [HTML](docs/examples/trend/index.html) | Sparklines, charts, progress, counters |
| **Review workflow** | [Animated SVG](docs/examples/process/animated.svg) · [HTML](docs/examples/process/index.html) | Step-by-step processes and feedback loops |
| **Application architecture** | [Animated SVG](docs/examples/architecture/animated.svg) · [HTML](docs/examples/architecture/index.html) | Components and directed relationships |
| **Comparison** | [Static SVG](docs/examples/comparison/static.svg) · [HTML](docs/examples/comparison/index.html) | Side-by-side options |

Every example has an editable scene. See the [visual guide](docs/diagrams/README.md) for diagrams explaining how the skill works.

## Under the hood

The Python implementation follows **Hexagonal Architecture, SOLID, DRY, and KISS**:

`Scene JSON → validation → layout + timeline → SVG / HTML adapters → verification`

The core keeps scene rules and animation timing separate from files, browsers, and rendering adapters. Inputs are validated as data, and the renderer does not execute user-supplied scripts.

For technical details, use the dedicated guides:

- [Scene v2 and bento authoring](docs/bento-v2.md) · [Scene v1 schema](.claude/skills/animated-svg-infographics/references/scene-schema.md)
- [Architecture](docs/architecture.md) · [Preview generation](docs/preview.md)
- [Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md) · [Security](SECURITY.md)
- [Versions and release notes](docs/releases.md) · [Verification status](docs/verification-0.6.1.md)

**Project status:** Development release. A valid generated scene does not automatically mean visual, factual, or cross-browser verification passed; the verification reports record those checks separately.

## License

[MIT](LICENSE). Generated content remains subject to its own input and source rights.
