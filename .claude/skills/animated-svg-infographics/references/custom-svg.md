# Design custom SVG motifs and visual themes

A graphic style is more than a palette: it includes the composition, geometry, iconography, spacing, background, line treatment and motion language. The skill can generate an original visual identity without modifying the renderer for every scene. Start from the meaning, not from a fixed dashboard.

## 1. Design the visual language

Decide the topic, audience and visual metaphor. Examples:

| Direction | Geometry and composition | Style treatment |
| --- | --- | --- |
| Technical blueprint | Schematics, squared modules, directional channels | Navy background, cyan lines, grid, segmented rings |
| Botanical / organic | Custom leaf curves, branching paths, open diagram | Cream and green, dot pattern, orbit rings |
| Space / orbital | Ellipses, satellite glyphs, hub and spoke | Midnight purple, diagonal texture, orbit rings |
| Industrial | Mechanical pictograms, process stations | Dark graphite, amber accents, square frames |
| Minimal editorial | Simple symbols, ample whitespace, clear order | Warm neutral palette, plain background, open frames |

These are design directions, not additional hard-coded themes. The agent can invent a new combination or original pictograms from typed geometry. Built-in styles do not force the layout.

## 2. Create your scene-wide style

Choose `theme: "dark"` or `theme: "editorial"` as a base. The optional `style` object overrides specific tokens. The preset `aurora` has its own fixed gradient treatment and cannot be combined with a custom style.

Example (merge these fields into a full scene):

```json
{
  "theme": "dark",
  "style": {
    "palette": {
      "background": "#0B2038",
      "card": "#102D49",
      "ink": "#E1F3FF",
      "subtle": "#9BB9D0",
      "stroke": "#315E82",
      "soft": "#1D4668",
      "colors": [
        "#51CAFF", "#8BE0FF", "#C1EAFF",
        "#7BC4DA", "#6B9CFF", "#D0F0FF"
      ]
    },
    "pattern": "grid",
    "frame": "square",
    "ring": "segmented"
  }
}
```

| Field | Options |
| --- | --- |
| `palette.background` | Canvas color |
| `palette.card` | Card and label background |
| `palette.ink`, `palette.subtle` | Main and secondary text |
| `palette.stroke`, `palette.soft` | Border and secondary line/pattern colors |
| `palette.colors` | Exactly six accent colors; nodes select index 0–5 |
| `pattern` | `plain`, `grid`, `dots`, `diagonal` |
| `frame` | `rounded`, `square`, `open` (no outer panel frame) |
| `ring` | `dashed`, `segmented`, `orbit` |

Palette overrides are optional and inherit omitted keys from the base. Colors must be six-digit hexadecimal strings. Use contrasting ink and accent colors; the renderer does not guarantee a contrast score. Prefer subtle patterns and open frames when a full diagram should read as one composition. Individual card nodes retain their backgrounds; the square frame also changes their corner treatment.

## 3. Draw your own SVG pictogram

A flow node normally chooses one of 17 built-in icons. For original artwork, replace `icon` with `motif`. Design in a **20 × 20 coordinate space centered at (0,0)**, with x and y between -10 and 10. The renderer positions and scales the design inside the node and applies the selected accent color. Do not paste raw SVG markup into the scene.

For example, sketch an original leaf as SVG:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 20 20">
  <g fill="none" stroke="#337A55" stroke-linecap="round">
    <path d="M-8 8 Q-9 -9 8 -8 Q9 9 -8 8 Z"/>
    <polyline points="-8,8 0,0 6,-6"/>
  </g>
</svg>
```

Translate the drawing into typed primitives:

```json
{
  "shape": "circle",
  "motion": "pulse",
  "cycles": 3,
  "accent": 0,
  "motif": [
    {
      "kind": "path",
      "commands": [
        ["M", -8, 8],
        ["Q", -9, -9, 8, -8],
        ["Q", 9, 9, -8, 8],
        ["Z"]
      ]
    },
    {
      "kind": "polyline",
      "points": [[-8, 8], [0, 0], [6, -6]]
    }
  ]
}
```

This is a node fragment; keep the node's required ID, label and grid positions. Omit `icon` when using `motif`.

### Supported SVG geometry

| Primitive | Required fields | SVG equivalent |
| --- | --- | --- |
| `circle` | `cx`, `cy`, `r` | Circle |
| `ellipse` | `cx`, `cy`, `rx`, `ry` | Ellipse |
| `rect` | `x`, `y`, `width`, `height`; optional `rx` | Rectangle / rounded rectangle |
| `polyline` | `points` (2–32 coordinate pairs) | Open chain of straight segments |
| `polygon` | `points` (3–32 pairs) | Closed shape |
| `path` | `commands` (2–32 arrays) | Lines and Bézier curves |

Each primitive accepts optional `fill: "none"` (default) or `"accent"`. Stroke color and width come from the renderer. A motif contains 1–16 primitives. All geometry must fit the bounded icon canvas.

Supported absolute path commands:

| Command | Array | Meaning |
| --- | --- | --- |
| M | `["M", x, y]` | Move to a point; start a subpath |
| L | `["L", x, y]` | Straight line |
| Q | `["Q", cx, cy, x, y]` | Quadratic Bézier |
| C | `["C", c1x, c1y, c2x, c2y, x, y]` | Cubic Bézier |
| Z | `["Z"]` | Close current subpath |

Start with M. Convert relative paths to absolute coordinates and normalize larger SVG viewBoxes into -10..10. Approximate arcs with Bézier curves, or use circle/ellipse primitives. The validator rejects invalid coordinates, unknown commands, arbitrary strings, event attributes and external references.

### Motion belongs to the diagram

The custom pictogram is static, as are labels and arrowheads. Animate a node's surrounding ring using `spin`, `pulse`, `blink` or `float`; animate edges using `flow`, `packet` or `pulse`. Choose different calm cycle counts; do not use motion to hide important information. This preserves static SVG and reduced-motion accessibility.

## 4. Build the examples or your own design

Three complete source examples ship with the installed skill:

- [Blueprint](../assets/styles/blueprint.json): grid and square cards with a custom waveform pictogram.
- [Botanical](../assets/styles/botanical.json): open frame, dots and a custom leaf path.
- [Orbital](../assets/styles/orbital.json): custom orbital geometry and purple palette.

From a repository clone:

```bash
SKILL=.claude/skills/animated-svg-infographics
cp "$SKILL/assets/styles/blueprint.json" my-style.json
python3 "$SKILL/scripts/asvg.py" validate my-style.json --json
python3 "$SKILL/scripts/asvg.py" build my-style.json --out my-infographic
```

Open `my-infographic/index.html`. Change colors, pattern, geometry or topology in `my-style.json`, validate again and rebuild with `--force` when intentionally replacing a recognized bundle. Use the local MP4 exporter with `--hold 0` if a video is required. The style sources are authoring examples, not additional pre-rendered MP4 gallery entries.

## 5. Advanced: extend the trusted SVG renderer

For a full illustrated composition, use the [freeform artboard](artboards.md) rather than a custom node pictogram. It supports free positions, nested groups and animated vector geometry. A custom node pictogram is not itself an unlimited SVG canvas. Entirely new panel geometries, free placement, new motion paths, custom filters, gradients, patterns, fills or independently animated custom glyphs require additional renderer support. Do not bypass validation by importing arbitrary SVG, embedding scripts or modifying generated HTML; those changes break reproducibility and trusted export.

For maintainers working in a reviewed local fork:

1. Sketch the new visual geometry in an SVG fragment using safe vector primitives.
2. Add a typed data contract and bounded validation in `scripts/animated_svg/core/style.py` or the appropriate core panel module; update `assets/scene.schema.json`.
3. Implement geometry in `scripts/animated_svg/adapters/style_svg.py` or `flow_svg.py`; keep data separate from markup, scope IDs to the renderer prefix and escape labels. Reuse the canonical SVG and HTML rendering path.
4. Keep static and animated output semantically equivalent. If adding CSS effects, integrate them with the shared timeline, seeking and reduced-motion rules.
5. Add a complete source example, validation and security tests, and checks for desktop/mobile geometry and motion. Rebuild and inspect. Keep hashes consistent and do not claim an unsupported new effect works until verified.

This is a renderer extension, not a supported raw-SVG field. Preserve offline generation and do not add a public render service or automatic video-export workflow.

## Prompt for a completely original visual identity

> Use the animated-svg-infographics skill to design a living infographic about urban water distribution. Invent an original blueprint-inspired vector style, including a custom reservoir icon, pump glyph and pipe-junction pictogram. Use typed SVG primitives and your own palette, not the default icons for every node. Create a clear branching topology. All labels and arrows must stay visible; animate directional packets and subtle rings concurrently in a 12-second loop. Validate, build and inspect both layouts. Deliver editable JSON, animated SVG, static SVG and HTML. Explain any geometry that would require extending the renderer.
