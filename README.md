![Animated bento infographic: seven independently animated panels with a network of particles, charts, counters, progress, and tiles](docs/images/bento-animation.gif)

# Animated SVG Infographics

**New Scene v2 demo:** seven independently animated bento panels with
214 illustrative network points, 300 connections, charts, counters and progress.
The looping GIF above is a compressed documentation preview, not a claim that
the data represents real GitHub or Anthropic statistics.
[Full animated SVG](docs/examples/bento/animated.svg) ·
[Static SVG](docs/examples/bento/static.svg) ·
[HTML player](docs/examples/bento/index.html) ·
[Earlier process GIF](docs/images/process-animation.gif)

An installable agent skill for creating SVG infographics with an offline
Python renderer. Describe a process, architecture, comparison, or a complex
bento dashboard. The agent turns the brief into editable scene data and
generates static SVG, animated SVG, and a controlled HTML player with
explicit verification results.

To use playback controls, clone the repository and open
[the bento HTML player](docs/examples/bento/index.html) locally in your browser.
The original [process player](docs/examples/process/index.html) remains supported.
GitHub's file view displays the source; this repository does not require a hosted
demo service.

## Scene v2 — Rich animated bento dashboards

The complete [generated bento example](docs/examples/bento/) is checked in:
all six artifacts are available without first running the CLI.

**New in the 0.5.0 development snapshot:** combine independently animated
network particles, links, charts, counters, ring segments, progress bars,
tiles and text into multi-panel editorial layouts. The included
[seven-panel bento scene](.claude/skills/animated-svg-infographics/assets/examples/bento.json)
contains **214 illustrative points and 300 illustrative connections**.
The [Scene v2 guide](docs/bento-v2.md) describes the validated, script-free SVG
animations and the optional HTML/GIF playback routes.

```sh
ASVG_SKILL_DIR="$PWD/.claude/skills/animated-svg-infographics"
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template bento --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out out/bento
```

Scene v1 remains supported unchanged. Both versions use the same CLI and
existing small renderer/storage ports. The v2 panel animation duration may be
2–12 seconds; real-browser validation is separate from build-time structural
validation. All demo statistics are fictional.

## Visual explanation: how the skill works

![Flow from a user brief to a validated scene, rendering, quality checks, and delivery](docs/diagrams/01-how-it-works.svg)

Start with the [visual guide](docs/diagrams/README.md), which includes six editable SVG
infographics: [how it works](docs/diagrams/01-how-it-works.svg),
[hexagonal architecture](docs/diagrams/02-hexagonal-architecture.svg),
[output formats](docs/diagrams/03-output-formats.svg),
[animation timeline](docs/diagrams/04-animation-timeline.svg),
[quality assurance](docs/diagrams/05-quality-assurance.svg), and
[first infographic](docs/diagrams/06-first-infographic.svg).
The six documentation SVGs now use **390-unit portrait canvases** with readable
wrapped labels instead of scaling 800-unit diagrams down on phones. Rebuild them
with `node tools/render_doc_diagrams.cjs`. They illustrate the system rather than
substituting for runtime QA. The documentation-only renderer is still separate
from the production scene renderer; see [known trade-offs](docs/feature-progress.md).

## What you get

| Output | Purpose |
| --- | --- |
| `static.svg` | A complete vector overview, suitable when motion is unavailable or unwanted. |
| `animated.svg` | A self-contained, script-free SVG with a finite CSS animation. |
| `index.html` | A self-contained SVG player with play/pause, timeline seeking, up to four named stages (Previous/Next), an overview control, and a compact layout. |
| `scene.json` | The editable input, including declared relationships and source records. |
| `manifest.json` | Generator details, canvas dimensions, and hashes for generated artifacts. |
| `validation.json` | Structural results and explicit browser, visual-review, and factual-support statuses. |

Scene v1 animations last 2–5 seconds; Scene v2 supports 2–12 seconds. Portable SVG animations run once. The HTML player begins with the complete
overview and plays only when requested. Reduced-motion preferences retain a
readable overview. Browser and embedding behavior still need to be checked in the
intended destination; see the [compatibility guide](.claude/skills/animated-svg-infographics/references/compatibility.md).

## Install the skill

From the project where your coding agent will work:

```sh
npx skills@1.9.0 add dominno/animated-svg-infographics --list
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor
```

Choose the agents you use; add `-g` for installation across projects. The installer
requires Node.js 22.20+ and network access. The installed infographic runtime
requires Python 3.10+ and uses the standard library for generation and validation.
Use `--copy` if your platform does not support symlinks. See
[installation and rollback](.claude/skills/animated-svg-infographics/references/installation.md)
for PowerShell commands and [source snapshots](docs/releases.md) for a pinned commit.

The canonical package is
[`.claude/skills/animated-svg-infographics`](.claude/skills/animated-svg-infographics).
The `.agents/skills/animated-svg-infographics` symlink points to the same package.
All scripts, references, example scenes, and player assets needed by the skill are
inside that directory. Installed paths can differ, so resources are resolved from
the installed `SKILL.md`.

### Ask the agent

> Use animated-svg-infographics to explain a request moving through planning,
> implementation, and review. Show accepted work moving to ready and requested
> changes returning to implementation. Use a light theme, identify the content as
> illustrative, and provide the SVGs, editable scene, and HTML player.

The [skill instructions](.claude/skills/animated-svg-infographics/SKILL.md) guide the
agent through a brief, storyboard, scene validation, generation, observation, and
up to two repair passes. Source verification and visual review remain explicit
work; the renderer does not call an LLM or retrieve factual sources.

## Run directly

You can use the renderer without an agent. From a local checkout:

```sh
git clone https://github.com/dominno/animated-svg-infographics.git
cd animated-svg-infographics
ASVG_SKILL_DIR="$PWD/.claude/skills/animated-svg-infographics"

python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template process --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out out/process
```

Open `out/process/index.html` locally to use the player. Open `static.svg` to inspect
the complete composition and `animated.svg` to inspect the portable animation.
No web server, CDN, API key, npm dependency, or network request is required by the
build commands or generated player.

Edit `scene.json`, validate again, then rebuild intentionally:

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out out/process --force
```

The writer refuses an existing destination by default. `--force` accepts a
recognized managed bundle, replaces its generated files, and preserves unrelated
files. Keep independently maintained source scenes outside the output directory.

## Author a scene

The version-1 format deliberately bounds the problem: 1–8 nodes, at most 12 edges,
three layouts (`process`, `architecture`, `comparison`), three themes (`light`,
`dark`, `blueprint`), and English or Polish player controls and status. A comparison has no
edges. Dimensions default to 1120 × 640; layout can grow vertically to preserve
content.

```json
{
  "version": 1,
  "title": "Review before delivery",
  "description": "An illustrative two-stage workflow.",
  "layout": "process",
  "theme": "light",
  "duration": 4,
  "nodes": [
    {"id": "review", "label": "Review", "evidence": "illustrative"},
    {"id": "deliver", "label": "Deliver", "evidence": "illustrative"}
  ],
  "edges": [
    {"id": "accepted", "from": "review", "to": "deliver", "label": "Accepted"}
  ]
}
```

Unknown fields, duplicate IDs, missing endpoints, unsupported values, invalid
text, and content that cannot fit the supported layout are rejected. Labels wrap
without silent truncation. Input is data, so scene fields cannot supply executable
scripts or arbitrary SVG. Read the [scene schema](.claude/skills/animated-svg-infographics/references/scene-schema.md)
for the complete authoring contract and
[JSON Schema](.claude/skills/animated-svg-infographics/assets/scene.schema.json)
for editor completion. The CLI remains authoritative for references, Unicode,
file size, and whether both wide and compact compositions fit.

### Record the evidence status

| Node marker | Meaning |
| --- | --- |
| `illustrative` | Demonstration content or a possible arrangement. |
| `user-provided` | Content supplied by the user, without an assertion of independent verification. |
| `sourced` | One or more `source_ids` refer to source records containing a title and HTTP(S) URL. |

The HTML player's content-status section exposes these markers and source links
for each node; SVG metadata and the JSON records preserve them. Descriptions,
evidence markers, and source records are not a visible SVG citation footer.
Put essential qualifications in visible node details or an accompanying caption.
Source URLs are never fetched during generation.
A resolved source ID establishes a reference, not the truth of its associated
claim. Verify numbers, units, dates, and source support separately.

### Included examples

| Template | Scene | What it exercises |
| --- | --- | --- |
| `process` | [Review workflow](.claude/skills/animated-svg-infographics/assets/examples/process.json) | Forward progression and a labeled changes loop. |
| `architecture` | [Application architecture](.claude/skills/animated-svg-infographics/assets/examples/architecture.json) | Browser, API, cache, database, and worker relationships. |
| `comparison` | [Delivery formats](.claude/skills/animated-svg-infographics/assets/examples/comparison.json) | Peer options without implied sequence. |
| `polish` | [Polish workflow](.claude/skills/animated-svg-infographics/assets/examples/polish.json) | Diacritics, longer labels, wrapping, and feedback. |

Use the template name with `init --template`. All included scenes are illustrative.
Built overviews: [process](docs/examples/process/static.svg),
[architecture](docs/examples/architecture/static.svg),
[comparison](docs/examples/comparison/static.svg), and
[Polish workflow](docs/examples/polish/static.svg). Each example directory also
contains the animated SVG, HTML player, scene, and build records.

## Inspect the rendered output

Browser inspection is optional and uses Playwright with Chromium. It is separate
from the standard-library runtime:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright==1.62.0
.venv/bin/python -m playwright install chromium
.venv/bin/python "$ASVG_SKILL_DIR/scripts/asvg.py" inspect out/process/index.html --out qa/process
```

The inspector checks expected elements, text bounds, label collisions, horizontal
overflow, backward seeking, reduced motion, and actual movement between sampled
positions. It exercises standalone SVG and image embedding, records JavaScript
errors and attempted external requests, and captures wide/compact frames. Reports
identify their exact input files by SHA-256. Read
`qa/process/browser-report.json` and open the captured images. Image embedding
frames still require visual review; loading an image alone does not prove motion.
Use a fresh inspection destination for each run.

A successful structural check does not prove visual clarity. A captured image is
not a visual review until someone inspects it. Missing Playwright or Chromium is
reported as `not_run`. The browser report is a separate artifact; inspection does
not rewrite the build's `validation.json`. See [installation](.claude/skills/animated-svg-infographics/references/installation.md)
for platform details.

## Optional GIF export

The generation runtime is still Python-standard-library-only. To convert a **trusted,
generated** HTML player to a looping GIF, install optional dependencies (Pillow
and Playwright + Chromium), then run:

```sh
python3 -m pip install Pillow==13.0.0 playwright==1.62.0
python3 -m playwright install chromium
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export out/process/index.html --format gif --out out/process.gif --fps 12 --hold 0.8
```

This export samples the production player's time positions and adds a final
reading hold. GIF frame delays use cumulative 10-ms ticks to avoid timing drift
at 7, 12, 24, 27 or 30 FPS. It requires the **original generated bundle**: `index.html`,
`scene.json`, and `manifest.json` must be together and match the current
installed renderer. Arbitrary or manually edited HTML is rejected **before
Chromium launches**; rebuild using `asvg.py build` after updating the skill.
Maximum animation and aggregate frame sizes are bounded to prevent excessive
memory consumption. The report includes actual decoded GIF timing, size,
encoded and sampled frame counts, and SHA-256 identities. Use `--force` for
intentional replacement and `ASVG_CHROMIUM_EXECUTABLE` for system Chromium.
A GIF export is not browser/visual certification; inspect the result.

## Architecture and research

The runtime uses a hexagonal structure: a pure core defines scenes, validation,
layout, and timeline beats; application code calls small renderer and storage
ports; adapters produce SVG/HTML or write files; the CLI connects them. The
[architecture guide](docs/architecture.md) explains the dependency direction and
the concrete SOLID, DRY, and KISS choices.

The workflow draws on reviewed notes from
[dominno/se-agent-papers](https://github.com/dominno/se-agent-papers) and primary
papers including ReAct, Self-Refine, Reflexion, and ALCE. The
[research guide](.claude/skills/animated-svg-infographics/references/agentic-principles.md)
maps those sources to observable feedback, bounded repair, project-local issue
records, and evidence status. These adaptations do not establish a measured
quality improvement for animated infographics.

The standard runtime produces SVG and HTML; optional GIF export is available. Video, narration, arbitrary
SVG import, external icon retrieval, and multi-scene video composition are outside
its implemented scope. The GIF above is a separately rendered documentation
preview; its [rebuild command and method](docs/preview.md) are included.

## Development

```sh
python3 -m unittest discover -s tests -v
git diff --check
```

Check that documentation SVGs match their editable models:

```sh
node tools/render_doc_diagrams.cjs --check
```

Some player checks use Node.js when available; browser paint and font measurements
require the separate inspector. Tests, browser observations, and manual evaluation
serve different purposes. See [CONTRIBUTING.md](CONTRIBUTING.md),
[AGENTS.md](AGENTS.md), and the
[task evaluation cases](.claude/skills/animated-svg-infographics/assets/evaluations.json).

The [verification record](docs/verification.md) separates executed checks from
unavailable browser or CI checks. Development dependencies are pinned in
`requirements-dev.txt`; generation itself has no third-party runtime dependency.
The [audit follow-up](docs/audit-followup.md) maps the reviewed gaps to changes,
evidence, and remaining release gates.

## Support and maintenance

Use [Issues](https://github.com/dominno/animated-svg-infographics/issues) for
questions, reproducible bugs, and focused feature requests. Read
[SUPPORT.md](SUPPORT.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before contributing.
For security-sensitive reports, follow [SECURITY.md](SECURITY.md).
Maintenance is best effort, with no response-time or long-term-support guarantee.
The [release policy](docs/releases.md) describes versioning, source pinning,
verification gates, updates, and rollback.

## References and license

This is an original implementation inspired by the animation workflow in
[omkamal/animated-diagrams-skill](https://github.com/omkamal/animated-diagrams-skill)
and the skill repository organization of
[dominno/claude-executor-queue](https://github.com/dominno/claude-executor-queue).
Those projects retain their own licenses and capabilities.

This repository's code is available under the [MIT license](LICENSE). Generated
HTML retains the bundled player/style license notice. Your input content and its
sources retain their own rights; the generator does not relicense them.
