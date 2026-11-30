# Authoring a scene

Use the editable JSON returned by `asvg.py init`, or start with `assets/examples/bento-showcase.json` or `assets/examples/trend.json`. A scene defines title, optional description, theme, bounded bento grid, typed panels and optional animation schedules. The `version` integer is an internal format marker, **not** a choice between different engines.

Supported panels: `network`, `bars`, `donut`, `counter`, `progress`, `tiles`, `list`, `text`, `sparkline`.

Supported effects: `fade`, `rise`, `pulse`, `stagger`, `draw`, `grow`, `count-up`. Effects only apply to compatible panels; overlapping effects must not compete for the same property. Scenes last 2–12 seconds. For a premium showcase, the `aurora` theme and a 12-second narrative create a calm, colorful presentation; other themes are `editorial` and `dark`.

The validator rejects unknown fields, overlapping grid cells, invalid text, unsupported effects and animation timings that exceed the scene duration. Network geometry is deterministic from the input seed (up to 240 points / 400 connections); illustrative layouts do not imply observed network statistics. Preserve full descriptions, qualifications and values in mobile layouts.

The bundled [JSON Schema](../assets/scene.schema.json) can assist an editor; `asvg.py validate` remains authoritative. Never supply executable JavaScript, arbitrary SVG/CSS markup or external assets in the scene. The generator does not fetch sources. Verify facts separately.

For documentation GIFs, sample the actual generated HTML player at approximately 16–20 frames/second, allow a readable final hold and review the decoded output. Do not stretch a ten-frame animation to pretend it is smooth.
