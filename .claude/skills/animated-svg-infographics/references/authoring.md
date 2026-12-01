# Scene authoring reference

The installed skill has four complete editable templates in `assets/examples/`: [living-workflow](../assets/examples/living-workflow.json), [bento-showcase](../assets/examples/bento-showcase.json) , [trend](../assets/examples/trend.json) and [freeform](../assets/examples/freeform.json). Use `asvg.py init --template NAME --output scene.json` to copy one. The [JSON schema](../assets/scene.schema.json) assists editing; the Python CLI validator is authoritative. There is one scene format (`version: 1`), not separate engines.

## Freeform canvas layout

The same scene format additionally supports a single `artboard` panel on `layout.type: "canvas"`, without grid placement. Read [artboards.md](artboards.md) for the full object, geometry, animation and mobile-layout contract. The tables below describe Bento scenes unless stated otherwise.

## Scene-level fields

Optional `labels` `{lang, eyebrow, footer}` replace the generated chrome texts: `lang` is a language tag (for example `pl`) set on the SVG root and the player `<html>`; `eyebrow` (top-right, not drawn in the aurora theme) and `footer` are plain strings of up to 80 characters, and an empty string omits that element. Absent fields keep the English defaults (`ANIMATED INFOGRAPHIC`, `ILLUSTRATIVE · VECTOR · NO EXTERNAL ASSETS`), so a scene without `labels` renders exactly as before. A scene built from verified figures should set its own `footer`. An empty `description` still falls back to the default `<desc>`; a non-empty one is always used.

| Field | Contract |
| --- | --- |
| `version` | Integer 1 |
| `title`, `description` | Title required, max 90 characters; optional description, max 300; subject to text fit |
| `theme` | `editorial` (default), `dark`, `aurora` |
| `style` | Optional custom visual identity with dark/editorial base; see [custom SVG design](custom-svg.md) |
| `playback` | `once` by default, or `loop` for living diagrams |
| `duration` | 2–12 seconds; default 7 |
| `width` | 960–2400 pixels, integer; default 1440 |
| `layout` | `type: "bento"`; optional integer columns 4–12, gap 8–36, padding 12–72, row_height 150–360 |
| `panels` | 1–12 panels, with unique IDs, types, titles, grids and typed data |
| `animations` | 0–60 finite tracks; must be empty for `loop` |

Each panel has `id`, `type`, `title` (max 56 characters), `grid` and `data`. Panel grid fields are 1-based `col` and `row`, optional `col_span` and `row_span` (default 1). Rows 1–8, spans at most 4 rows, and columns within the scene grid. Cells must not overlap. IDs are lowercase ASCII slugs starting with a letter, up to 40 characters. Compact layouts stack panels; flow panels additionally use their own explicit two-column mobile grid.

## Panel type catalog

| Type | Required data | Optional data / limits |
| --- | --- | --- |
| `flow` | `columns`, `rows`, `mobile_rows`, `nodes`, `edges` | See the next section |
| `network` | `clusters: [{"label":"Group","count":20}]` | 1–8 clusters, max 240 total particles; optional `links` 0–400 and integer `seed` |
| `bars` | `items: [{"label":"A","value":12}]` | 1–8 items, labels up to 10 characters |
| `donut` | `segments: [{"label":"A","value":30}]` | 1–8 segments with positive total; optional `center` |
| `sparkline` | `points: [10,14,18]` | 3–32 nonnegative values; optional `caption` |
| `counter` | `value: 120` | Nonnegative integer up to 1 billion; optional `suffix`, `caption` |
| `progress` | `value: 72` | Optional `maximum` (default 100), optional `caption`; value <= maximum |
| `tiles` | `items: ["Research","Build"]` | 1–9 strings, max 48 characters each |
| `list` | `items: ["First step","Next step"]` | 1–9 strings, max 48 characters each |
| `text` | `body: "Short explanation"` | Max 360 characters, also subject to text fit |

Bar, donut, sparkline and progress numerical values are bounded by the validator; the general upper bound is 1 million. All text is subject to desktop and compact fit checks, which may be stricter than the field limits. Illustrative values must be clearly labeled. Network positions and links are seeded and conceptual; use flow nodes/edges for explicitly authored topology.

## Living flow panels

Use `playback: "loop"` with at least one moving flow node or edge. A `flow` panel is not valid in `once` mode. Set `animations: []`; non-flow panels remain static. All arrow geometry, labels and icons remain visible; only overlays and decorative node marks move.

### Node and edge data

- `columns`: 2–5 desktop columns; `rows`: 1–4 desktop rows; `mobile_rows`: 1–8 compact rows.
- `nodes`: 2–12 entries. Required fields: unique `id`, `label` (max 30 characters), 1-based `col`, `row`, `mobile_col` (1 or 2), `mobile_row`. Each occupied desktop/mobile cell must be unique.
- Optional node `shape`: `card` (default), `circle`, `diamond`. `accent`: palette index 0–5, default 0. `icon`: built-in enum, default `dot`. Alternatively specify a custom `motif` array instead of `icon` (not both).
- `edges`: 1–24 entries. Required fields: `from`, `to` referencing node IDs in the same flow panel. No self-links, duplicates or direct reverse pairs; use an explicit intermediate node for the return path when needed.
- Optional node and edge `motion`, `cycles`. Cycles are positive integers 1–12 (default 2), with period `duration / cycles` at least one second. Edge motion defaults to `flow`; node motion defaults to `none`.

**All 17 icons:** `dot`, `person`, `gear`, `chip`, `database`, `cloud`, `document`, `check`, `lock`, `box`, `bolt`, `sun`, `wind`, `eye`, `chart`, `arrow`, `target`.

| Motion | Applies to | Result |
| --- | --- | --- |
| `none` | Node, edge | No movement |
| `spin` | Node | Rotating decorative ring |
| `pulse` | Node, edge | Ring scales and dims; edge overlay changes opacity |
| `blink` | Node | Gentle cyclic brightness change |
| `float` | Node | Small vertical excursion of the decorative mark |
| `flow` | Edge | Repeating directional dashes |
| `packet` | Edge | A short impulse travelling the route |

These effects are concurrent and loop over the scene duration. The renderer offsets phases automatically; it does not expose arbitrary CSS, speed curves or object-level transforms.

### Complete minimal example

Save this as a source file such as `source.json`:

```json
{
  "version": 1,
  "title": "Request to response",
  "description": "Conceptual flow from a client to an API.",
  "theme": "dark",
  "playback": "loop",
  "duration": 12,
  "layout": {"type": "bento", "columns": 12, "row_height": 230},
  "panels": [
    {
      "id": "request",
      "type": "flow",
      "title": "Request flow",
      "grid": {"col": 1, "row": 1, "col_span": 12},
      "data": {
        "columns": 2,
        "rows": 1,
        "mobile_rows": 1,
        "nodes": [
          {
            "id": "client", "label": "Client", "icon": "person",
            "col": 1, "row": 1, "mobile_col": 1, "mobile_row": 1,
            "shape": "card", "motion": "pulse", "cycles": 3, "accent": 0
          },
          {
            "id": "api", "label": "API", "icon": "chip",
            "col": 2, "row": 1, "mobile_col": 2, "mobile_row": 1,
            "shape": "circle", "motion": "spin", "cycles": 4, "accent": 1
          }
        ],
        "edges": [
          {"from": "client", "to": "api", "motion": "packet", "cycles": 4}
        ]
      }
    }
  ],
  "animations": []
}
```

The renderer tries direct and orthogonal routes around unrelated node bounds. It rejects layouts when no clear route fits. Node shapes affect decoration; labels and routing use bounded grid geometry. Edge crossings are possible. Free positions outside the grid, arbitrary SVG imports and cross-panel links are not supported. Use fewer nodes or larger panels where needed.

## Layout export

`asvg.py layout scene.json --json` validates the scene and prints, as sorted-key JSON, the canvas size and panel boxes for the `wide` and `compact` layouts. For each `flow` panel it adds `nodes` (`id`, `label`, top-left `x`/`y`, `width`, `height`, centre `cx`/`cy`, `shape`, `accent`, `icon` or `motif: true`) and `edges` (`from`, `to`, routed `points` as `[x, y]`, `arrow_end`, `motion`). The numbers come from the same geometry functions the renderer uses; flow coordinates are panel-local, panel boxes are canvas coordinates. Output is deterministic; an invalid scene exits with code 2 and the validator message on stderr.

## Custom graphics and style

For original visual designs see [custom-svg.md](custom-svg.md). A scene-wide `style` controls custom palette, background pattern, frame and ring; individual flow nodes can define their own pictogram using typed SVG primitives in `motif`. The skill has three complete illustrative design sources in [assets/styles](../assets/styles/). Custom colors and motifs are validated before rendering. Do not embed raw SVG markup in the scene. The [restricted importer](svg-import.md) converts supported static SVG to canonical artboard objects. [Style packs](style-packs.md) and [composition recipes](compositions.md) are local authoring inputs.

## Finite tracks

Use `playback: "once"` with non-flow panels. Each track has `target` (panel ID), `effect`, `start` (seconds from scene start), `duration` (at least 0.1 seconds), and must end within the scene duration.

| Effect | Compatible panel types | What changes |
| --- | --- | --- |
| `fade` | Any non-flow panel | Opacity |
| `rise` | Any non-flow panel | Opacity and vertical entrance |
| `pulse` | Any non-flow panel | Finite panel opacity pulse |
| `stagger` | `network`, `tiles` | Staggered particle/card entrances |
| `draw` | `network`, `sparkline` | Line drawing |
| `grow` | `bars`, `donut`, `progress` | Chart geometry |
| `count-up` | `counter` | Displayed integer |

Multiple tracks may overlap when they animate different properties; duplicate target/effect pairs and competing fade/rise/pulse tracks on one panel are rejected. Preserve meaningful numbers and final state. Do not use count-up as a live measurement.

## Quality and delivery

The validator checks types, bounds, references, timing, routes and text fit. It rejects unknown keys; never pass arbitrary SVG, JavaScript, CSS or external resources as data. Verify factual claims against supplied or separately checked sources; the scene has no automatic source fetch.

Choose a composition that fits the message, not a default sequence of cards. For living diagrams, keep the static overview legible, set distinct but calm periods, and inspect motion and arrows on both screen sizes. For GIF previews, sample the actual generated HTML at about 16–20 FPS where budgets allow; for loop MP4 use 30 FPS and `--hold 0` (12 seconds = 360 frames). Use a final hold for finite presentation videos. Report unperformed checks honestly.
