![Living AI agent diagram with moving directional streams and animated node accents](docs/examples/living-agent-hub/preview.gif)

# Animated SVG Infographics

Create polished, **animated vector infographics** with Claude Code, Codex or Cursor. Describe what you want to explain; the skill builds editable scene data, a portable SVG animation and an interactive HTML player. Generation runs offline, with no API key.

[**Living SVG demo**](docs/examples/living-agent-hub/animated.svg) · [**Interactive player**](docs/examples/living-agent-hub/index.html) · [Static preview](docs/examples/living-agent-hub/static.svg) · [MP4 video](docs/examples/living-agent-hub/animation.mp4)

*The showcase contains illustrative values. Its 12-second loop keeps every node visible while arrows and decorative accents move continuously.*

## Living diagrams (new default)

All nodes and arrows are visible immediately. Moving dashes and packets show directional flow; independent spinning, pulsing and floating accents run together in a loop. Labels remain fixed. The responsive HTML player starts the loop, supports pause/seek and respects reduced-motion preferences.

[Explore ten living diagrams](docs/examples/README.md#living-diagrams) · [Living agent hub SVG](docs/examples/living-agent-hub/animated.svg) · [Download MP4](docs/examples/living-agent-hub/animation.mp4)

## What you can build

- **Bento dashboards:** animated networks, charts, sparklines, counters, progress, cards and lists.
- **Visual explanations:** stages, relationships and workflows arranged in a flexible grid.
- **Self-contained output:** static SVG, CSS-animated SVG and interactive HTML with mobile layout.
- **Reproducible scenes:** declarative JSON input, validation, explicit source hashes and optional GIF / MP4 export.

## Install

From the project in which you use your coding agent:

```bash
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor --copy
```

The installer requires Node.js 22.20+. Generation requires Python 3.10+ and its standard library. See [installation](.claude/skills/animated-svg-infographics/references/installation.md) for other options.

## Ask your agent

> Create a polished, slowly animated infographic showing a software delivery workflow. Use a bento layout with a network, a chart, a progress indicator and a counter. Use fictional demonstration values, preserve a complete static overview and deliver the editable scene, animated SVG and interactive HTML player.

The skill guides the agent through authoring, validation, generation and honest verification of the outputs.

## Try it directly

```bash
git clone https://github.com/dominno/animated-svg-infographics.git
cd animated-svg-infographics

python3 .claude/skills/animated-svg-infographics/scripts/asvg.py init --template living-workflow --output scene.json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py validate scene.json --json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py build scene.json --out infographic
```

Open `infographic/index.html`. Its output directory contains:

| File | Purpose |
| --- | --- |
| `animated.svg` | Standalone, script-free SVG animation |
| `static.svg` | Complete motion-free overview |
| `index.html` | Responsive HTML player with play/pause and seeking |
| `scene.json` | Editable infographic source |
| `manifest.json`, `validation.json` | Artifact hashes and structural-check status |

## Explore examples

| Example | Preview | Demonstrates |
| --- | --- | --- |
| **Aurora showcase** | [Animation](docs/examples/bento-showcase/animated.svg) · [Player](docs/examples/bento-showcase/index.html) | Particle network and seven independently moving panels |
| **Animated trends** | [Animation](docs/examples/trend/animated.svg) · [Player](docs/examples/trend/index.html) | Sparkline, bars, progress and counter |

[**Explore all 22 examples →**](docs/examples/README.md) — AI agent orchestration, RAG, CI/CD, SaaS growth, cybersecurity, e-commerce, energy, supply chain, product roadmaps and blockchain.

Build the complete offline gallery with `python tools/build_examples.py`, then open `out/examples/index.html`.

**Ready-to-use MP4 videos:** all 22 examples include a downloadable `animation.mp4` directly in the repository. No account, workflow run or installation required. See the [video gallery](docs/examples/README.md).

For more about creating scenes, animations, output formats and optional GIF / MP4 export, read the [user guide](docs/guide.md). The [visual guide](docs/diagrams/README.md) explains the workflow.

## Project information

- [How it works](docs/architecture.md) · [Contributing](CONTRIBUTING.md)
- [Support](SUPPORT.md) · [Security](SECURITY.md) · [MIT license](LICENSE)

This is an actively developed project. Structural validation does not establish factual accuracy or visual quality in every browser; inspect the resulting graphics before publishing them.
