---
name: animated-svg-infographics
description: >-
  Create polished animated SVG infographics, bento dashboards, diagrams,
  charts and animated visual explanations from editable scene JSON.
  Generate static and animated SVG plus an interactive HTML player.
---

# Animated SVG Infographics

Prefer **living diagrams** for process, architecture and data flow: show the whole explanation from the first frame and animate directed streams and independent node accents continuously. Do not make a series of reveal panels unless requested.

Create **one coherent explanation** with clear labels, a readable static overview and smooth, deliberately paced motion. The skill uses a single scene model and one Python generator; do not implement animation by writing ad hoc JavaScript or SVG snippets.

## Workflow

1. Understand the audience, visual goal, destination, required facts and sources. Treat illustrative data as fictional; never invent metrics or claim a reference proves a fact without checking it.
2. Choose a template: `living-workflow` (default) for directed diagrams, `bento-showcase` for a multi-panel graphic or `trend` for charts. Edit the JSON data, not generated SVG markup. See [authoring guidance](references/authoring.md).
3. Run `validate` and resolve all structural/content-fit errors without dropping required information.
4. Run `build`, inspect the complete static composition and examine animated frames and mobile layout. Use the optional Chromium inspector when available; distinguish actual browser checks from human judgment.
5. Repair a concrete defect, rebuild and re-check. Keep the final editable scene, static SVG, animated SVG, HTML player and manifests together.

## Commands

Resolve `ASVG_SKILL_DIR` to the directory containing this file, regardless of the user's project directory:

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template living-workflow --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

The standard builder uses only Python 3.10+ standard library. Optional inspection:

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" inspect infographic/index.html --out qa
```

Optional looping GIF export (requires Playwright, Chromium and Pillow):

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format gif --out preview.gif --fps 12 --width 960
```

Optional full-color MP4 export (requires Playwright, Chromium and FFmpeg/ffprobe):

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format mp4 --out preview.mp4 --fps 30 --width 1280
```

A trusted complete bundle is required for conversion. Generated SVGs are self-contained and script-free. A source URL or valid JSON does not establish factual truth or visual clarity; never mark an unperformed verification step as passed. For installation, see [installation](references/installation.md); for renderer limits and allowed data, see [authoring](references/authoring.md).
