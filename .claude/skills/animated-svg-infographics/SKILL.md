---
name: animated-svg-infographics
description: >-
  Create living animated SVG infographics, architecture and workflow diagrams,
  data flows, feedback loops, particle networks, bento dashboards and charts.
  Use when asked to explain a process visually, animate arrows or data packets,
  make elements pulse or rotate continuously, or create a staged data story.
  Design custom palettes, SVG motifs and vector pictograms. Render editable
  scene JSON to animated/static SVG and responsive HTML; optionally export PNG, GIF, MP4 or WebM.
---

# Animated SVG Infographics

Create a coherent visual explanation from editable scene data using the bundled Python generator. Prefer **living diagrams** for systems and processes: all labels, icons and arrowheads are visible from the first frame, while flows and accents move concurrently. Do not default to panel-by-panel reveal when the user asks for an animated infographic.

## 1. Choose the appropriate format

| User intent | Template | Playback |
| --- | --- | --- |
| Original illustration, machinery, isometric or freeform artwork, custom animated objects | `freeform` | `loop` or `once` |
| Process, architecture, relationships, feedback loop, data or energy flow | `living-workflow` | `loop` |
| Several KPIs or charts; a staged quantitative story | `bento-showcase` | `once` |
| Focused comparison or numerical trend | `trend` | `once` |
| Static image or reduced motion | Appropriate template | Deliver `static.svg` |

Templates are starting scenes, not fixed compositions. Choose the panel types, layout, iconography, motion and style to fit the explanation.

For freeform artwork use the **[artboard reference](references/artboards.md)**. For standard data-driven layouts (Sankey, hierarchy, timeline, radial, funnel, heatmap, treemap, comparison) use [composition recipes](references/compositions.md) instead of manually approximating data geometry. For existing vector files use [safe SVG import](references/svg-import.md). For reusable visual identities use [style packs](references/style-packs.md) and semantic palette tokens. The agent chooses explicit canvas dimensions and authors a hierarchy of SVG objects with original geometry, labels and local tracks. Use the same source format, validator, renderer and player. Do not force arbitrary artwork into a flow grid.

Available panel types: `flow`, `network`, `bars`, `donut`, `sparkline`, `counter`, `progress`, `tiles`, `list`, `text`, and `artboard` (canvas layout only).

## 2. Design a visual identity

- Choose a topology that conveys meaning: chain, branching pipeline, hub, cycle, fan-out or another supported grid composition. Avoid making every infographic look like the same dashboard.
- Preset themes are `aurora`, `dark`, `editorial`. For a distinctive custom identity, choose a dark or editorial base and define `style.palette`, `pattern`, `frame` and `ring`. Use the source brief to choose colors and composition, not arbitrary decoration.
- Design semantic SVG pictograms using a built-in `icon` or a custom node `motif` built from bounded vector primitives. Read [custom-svg.md](references/custom-svg.md) for a step-by-step workflow and complete source examples of blueprint, botanical and orbital designs. Invent new vector motifs when the user requests them. The examples are not a closed list of themes.
- Keep the data and presentation separate. Do not insert raw markup or arbitrary CSS/JS into JSON, or hand-edit generated files. More advanced geometry requires a reviewed renderer extension; explain the limitation if the requested design cannot be expressed in the current contract.

## 3. Author the scene

Understand the audience, visual objective, factual content, destination and desired format. Ask a focused question only if an essential relationship or required data is missing. Otherwise proceed using disclosed illustrative assumptions.

Read [authoring.md](references/authoring.md) for the exact data contract and compatible effects. Use [the prompt cookbook](references/prompts.md) for composition patterns; bundled assets provide complete JSON templates.

- Use explicit `flow` nodes and edges for exact relationships; use `network` only for illustrative particle clusters. Do not infer measured connections from generated links.
- Freeform: choose `layout.type: "canvas"`, a single `artboard` without grid and local object `tracks`. Use group transforms, property keyframes and numeric motion paths; keep essential labels static. Author explicit mobile positions where needed. Read the artboard reference before authoring.
- Living flow: set `playback: "loop"`, include at least one moving flow panel and set `animations: []`. Other panels can be static. Use `flow`, `packet`, `pulse` on edges, and `spin`, `pulse`, `blink`, `float` on node accents; use `none` for still elements. Set restrained periods via `cycles`. Keep labels visible.
- Finite: set `playback: "once"`; use only compatible `fade`, `rise`, `pulse`, `stagger`, `draw`, `grow`, `count-up` tracks. Do not mix finite tracks with loop mode.
- Keep claims and labels accurate. Mark illustrative data; never invent metrics or sources. Preserve all important qualifications and provide a readable mobile grid.
- Do not bypass the renderer by writing separate animations or executable scene content.

## 4. Validate, build, inspect

Resolve `ASVG_SKILL_DIR` to the actual installed directory containing this SKILL.md, not the user's current working directory.

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template living-workflow --output scene.json
# Edit the initialized JSON (or use bento-showcase / trend).
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" layout scene.json --json   # optional: node, edge and panel geometry as JSON
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

Use new paths, or intentionally rebuild a recognized bundle with `--force`. Resolve layout, routing and text-fit errors without weakening validation or dropping required information. Keep the authoring source separate from generated output.

Inspect `static.svg` and the player. When Playwright and Chromium are available:

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" inspect infographic/index.html --out qa
```

Review actual frames and narrow-screen layout if possible. Check that the diagram is complete at the beginning, flow directions are correct, moving accents do not obscure text, the custom motifs are meaningful, and the loop does not stop. Repair observed defects and re-check. Keep structural, browser, visual and factual verification separate. Never claim an unperformed check passed.

## 5. Deliver and optionally export

Always keep `scene.json`, `static.svg`, `animated.svg`, `index.html`, `manifest.json` and `validation.json` together. Explain how to open the player and provide requested files.

Living GIF (requires Playwright, Chromium and Pillow):

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format gif --out preview.gif --fps 16 --width 720 --hold 0
```

Living MP4 (requires Playwright, Chromium and FFmpeg/ffprobe):

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format mp4 --out preview.mp4 --fps 30 --width 1280 --hold 0
```

Static PNG or a chosen frame; WebM for local VP9 video:

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format png --out overview.png
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format png --out frame.png --time 2 --variant compact
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" export infographic/index.html --format webm --out preview.webm --fps 30 --width 1280 --hold 0
```

Read [quality review](references/quality-review.md) and inspect real frames. Treat overlap, small-text and loop seam diagnostics as prompts to improve the composition, not a certificate of visual quality. Use the actual target aspect ratio, with authored compact placement if needed.

For finite animation, a final hold can be useful; use the exporter defaults. MP4 repetition is controlled by the viewing application. Export only an intact generated bundle, locally. If optional dependencies are missing, report that limitation and retain SVG/HTML; do not imply export succeeded or create a hosted render workflow.

Read [installation.md](references/installation.md) for dependencies, [compatibility.md](references/compatibility.md) for delivery formats, [authoring.md](references/authoring.md) for the scene contract and [custom-svg.md](references/custom-svg.md) for custom SVG designs. Use the installed skill's [JSON schema](assets/scene.schema.json), `assets/examples/` templates and `assets/styles/` examples.
