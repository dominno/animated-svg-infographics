# Authoring a scene

Use the editable JSON returned by `asvg.py init`, or start with `assets/examples/bento-showcase.json` or `assets/examples/trend.json`. A scene defines title, optional description, theme, bounded bento grid, typed panels and optional animation schedules. The `version` integer is an internal format marker, **not** a choice between different engines.

Supported panels: `network`, `bars`, `donut`, `counter`, `progress`, `tiles`, `list`, `text`, `sparkline`.

Supported effects: `fade`, `rise`, `pulse`, `stagger`, `draw`, `grow`, `count-up`. Effects only apply to compatible panels; overlapping effects must not compete for the same property. Scenes last 2–12 seconds. For a premium showcase, the `aurora` theme and a 12-second narrative create a calm, colorful presentation; other themes are `editorial` and `dark`.

The validator rejects unknown fields, overlapping grid cells, invalid text, unsupported effects and animation timings that exceed the scene duration. Network geometry is deterministic from the input seed (up to 240 points / 400 connections); illustrative layouts do not imply observed network statistics. Preserve full descriptions, qualifications and values in mobile layouts.

The bundled [JSON Schema](../assets/scene.schema.json) can assist an editor; `asvg.py validate` remains authoritative. Never supply executable JavaScript, arbitrary SVG/CSS markup or external assets in the scene. The generator does not fetch sources. Verify facts separately.

For documentation GIFs, sample the actual generated HTML player at approximately 16–20 frames/second, allow a readable final hold and review the decoded output. Do not stretch a ten-frame animation to pretend it is smooth.


## Living diagrams / continuous motion

Use `init --template living-workflow` (the default) for process and architecture diagrams. Set `playback: "loop"`, panel type `flow`, and `animations: []`. All labels and arrows stay visible. Node shapes: card, circle, diamond. Node motion: spin, pulse, blink (gentle brightness change), float, none. Edge motion: flow (moving dashes), packet (moving impulse), pulse, none. Built-in vector pictograms use the icon enum. The `cycles` field sets the whole number of cycles per scene duration, with a minimum one-second period. `col` and `row` specify desktop positions; `mobile_col` and `mobile_row` specify a two-column compact diagram. Nodes and edges are typed data, never executable code. Finite reveal tracks remain available in the original templates; they cannot be mixed into a continuous loop.

The routing engine tries direct and orthogonal routes around unrelated node bounds; change the layout when no route fits. General edge-crossing elimination and arbitrary SVG imports are not supported. Review both layouts visually.

See `assets/examples/living-workflow.json` for a complete scene. Use 2–5 desktop columns, 1–4 desktop rows, and 1–8 mobile rows. Define 2–12 nodes with unique lowercase IDs and distinct cells. Define 1–24 edges with `from` and `to` referencing IDs. `accent` chooses palette index 0–5. See the JSON schema and CLI validator for limits.

For looping MP4 use `--hold 0` with a whole number of frames per cycle (12 seconds at 30 FPS = 360 frames). MP4 repeat playback is controlled by the viewing application.
