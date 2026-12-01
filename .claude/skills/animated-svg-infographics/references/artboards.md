# Freeform SVG artboards

Use this layout for original illustration, layered infrastructure, machines, cycles, maps drawn from supplied geometry, and any visual metaphor that needs free positioning. This is one scene format, not a second renderer application.

## Quick start

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template freeform --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

Open [the complete energy example](../assets/examples/freeform.json) for authored geometry and mobile positions. Use the palette or explicit hex colors. Unlike a grid scene, the artboard owns all visible titles, legends and labels; the scene title and description are still accessible metadata.

## Minimal scene

```json
{
  "version": 1,
  "title": "Rotating machinery",
  "description": "Conceptual illustration",
  "theme": "dark",
  "playback": "loop",
  "duration": 12,
  "width": 1080,
  "layout": {"type": "canvas", "height": 1080},
  "panels": [{
    "id": "art",
    "type": "artboard",
    "title": "Motor",
    "data": {"objects": [{
      "id": "rotor",
      "kind": "group",
      "x": 540, "y": 540,
      "tracks": [{
        "property": "rotate",
        "cycles": 3,
        "keyframes": [{"at": 0, "value": 0}, {"at": 1, "value": 360}]
      }],
      "children": [
        {"id": "blade", "kind": "rect", "x": -160, "y": -14, "width": 320, "height": 28, "rx": 12, "fill": "#52D7F0"},
        {"id": "hub", "kind": "circle", "r": 35, "fill": "#E6F4FF"}
      ]
    }]}
  }],
  "animations": []
}
```

This produces a rotating illustrated object, not a rotating ring surrounding a static icon.

## Layout and object hierarchy

- Canvas width: integer 320–2400; height: 240–3840. Select the intended aspect ratio explicitly (for example 1280×720, 1080×1080, 1080×1350, 1080×1920). No automatic crop or reflow is implied.
- Exactly one panel of type `artboard`, no `grid`; its `data.objects` array is the paint order, back to front. Groups contain `children` and establish local coordinate systems.
- Each object has a unique lowercase `id`, a `kind`, optional accessible `label`, `x`, `y`, `rotation` (degrees), `scale: [sx,sy]`, `opacity`, `visible`, `mobile`, and `tracks`. Defaults: origin, zero rotation, unit scale, full opacity, visible. Geometry is relative to the object origin; design rotating parts around their desired pivot.
- Optional `layout.mobile: {"width": 640, "height": 1020}` sets a separate compact artboard. Each object may override `x`, `y`, `rotation`, `scale` and `visible` through its `mobile` object. A hidden group hides all descendants. Use alternate connection geometry in explicitly visible variants; do not move objects off-screen. Without a mobile layout the same drawing is scaled by the player. Keep equivalent meaningful text in both.
- At most 256 objects, eight nested levels and 128 tracks. Intentional overlap is allowed; the author must review composition and text fit.

| Kind | Geometry |
| --- | --- |
| `group` | `children` array |
| `rect` | width, height, optional rx; local top-left (0,0) |
| `circle` | r; local center (0,0) |
| `ellipse` | rx, ry; local center (0,0) |
| `line` | x2, y2; starts at local origin; optional arrow |
| `polyline`, `polygon` | points as coordinate pairs; polyline supports arrow |
| `path` | numeric absolute commands M, L, Q, C, Z; optional arrow |
| `text` | text, optional font_size (8–160), weight (100–900), anchor (start/middle/end) |

Non-group shapes accept `fill` and `stroke` as six-digit hex or "none", `stroke_width`, and optional positive `dash` array. Labels are XML-escaped. Arrowheads are renderer-owned, local markers. External images, raw SVG, CSS, JS and arbitrary XML are not accepted.

## Independent object tracks

Each object may animate a property once. Transform properties use separate nested groups so simultaneous translation, rotation, scaling and opacity do not overwrite each other. Static transforms are applied outside these groups; the track pivot is the local origin.

| Property | Keyframe value |
| --- | --- |
| translate | [x,y] displacement |
| rotate | degrees |
| scale | [sx,sy] |
| opacity | 0–1 (multiplied by base object opacity) |
| fill, stroke | hex color (not none; shape only) |
| dash-offset | numerical offset; requires shape dash pattern |
| stroke-width | positive stroke width |
| morph | compatible path command arrays; path objects only |
| motion-path | no keyframes; numeric path commands and optional orient |

Use ordered keyframes with `at` from 0 to 1 (strictly increasing, both endpoints required). Easing: linear, ease, ease-in, ease-out, ease-in-out. Direction: normal, reverse, alternate (loop only).

Loop playback: use integer `cycles` (1–12, minimum one second per cycle) and optional phase (0–1). Endpoints must match for seamless repeats, except rotation by whole turns or dash movement by whole dash patterns. Alternate needs an even cycle count. For a path, use a closed path or alternate; tangent orientation on closed paths needs a matching end tangent. Timing is sampled deterministically from the shared SVG player.

Finite playback: use `start` and `duration` within the scene duration. No cycles or phase. Use `animations: []` in both canvas modes. A static export contains the authored base artwork, not an arbitrary animation phase.

Example movement along a curved path, returning along it:

```json
{
  "property": "motion-path",
  "path": [["M",0,0],["C",80,-90,220,90,300,0]],
  "cycles": 4,
  "direction": "alternate",
  "orient": false
}
```

Paths are sampled at approximately equal arc-length intervals (96 steps). This is an approximation, not an exact analytic animation or physics simulation. Use simple smooth curves and linear easing for constant-looking speed. All motion is CSS-based and script-free in standalone SVG; HTML uses the shared seek API.

## Gradients, clipping and morphing

Declare local gradients in the artboard's `data.gradients` array. Use unique IDs, `kind: "linear"` with normalized `from` and `to` pairs, or `kind: "radial"` with normalized `center` and positive `radius`. Each has 2–12 ordered `stops` containing `at` (0–1), hex `color` and optional opacity. Refer to a definition using `fill_gradient` or `stroke_gradient` instead of solid paint. IDs are scoped to each output SVG.

An object or group can have a local `clip` with kind rect, circle, ellipse, polygon or path and the corresponding numeric geometry. The clip stays fixed in the object's local coordinate system while child content moves. Use this for liquid levels, scanning beams and masked reveals. A hard clip is not a soft-alpha SVG mask.

For morphing, animate `property: "morph"` on a path. Each keyframe's value is a complete array of path commands; all command sequences must match the base path exactly. A living morph must return to the same geometry or alternate an even number of times. Interpolation uses the CSS SVG `d` property; verify support in your target browser. Use transforms/opacity for simpler and more portable effects.

The [reservoir example](../../../../docs/examples/freeform-reservoir/scene.json) demonstrates these capabilities. For orbit use a closed Bézier motion path. For ripple use scale and opacity tracks on decorative circles; stagger phases for multiple waves. For particles, create a bounded number of individually animated dots or groups. No unbounded simulation is needed.

## Quality, output and limitations

Run structural validation, build, and inspect both layouts in Chromium when available. Review all labels, movement and clipped content; intentional graphic overlaps are not automatically errors. A reduced-motion preference and HTML Overview restore static artwork. Use the [restricted SVG importer](svg-import.md) for existing vector artwork and [style packs](style-packs.md) to reuse palettes. The renderer does not yet support soft-alpha masks, arbitrary SVG filter graphs or a general physics engine. Additional capabilities must extend the typed contract and the shared renderer.

Use the existing local GIF/MP4 export on an intact bundle; for a living MP4 choose `--hold 0`. Do not publish a hosted render workflow.
