# Scene JSON version 1

The scene is the editable source of truth. The renderer does not fetch sources,
execute supplied code, or infer missing connections. Validate before building:

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
```

## Root fields

| Field | Meaning |
| --- | --- |
| `version` | The integer `1`. |
| `title` | The main heading. Keep it concise. |
| `description` | A plain-text explanation for context and accessibility. |
| `layout` | `process`, `architecture`, or `comparison`. |
| `theme` | `light`, `dark`, or `blueprint`. |
| `width` / `height` | Canvas dimensions; defaults are 1120 × 640. The layout may grow vertically to preserve content. |
| `duration` | Finite duration from 2 to 5 seconds; default 4. |
| `language` | `en` or `pl`. |
| `nodes` | 1–8 node objects in reading/reveal order. |
| `edges` | At most 12 directed connections; empty for a comparison. |
| `sources` | Optional source records for provenance. |

Only these fields are supported. Unknown keys are errors, so an unused option
cannot silently appear to work. Boolean values do not count as numeric dimensions
or durations. Nonfinite numbers and invalid text/control characters are rejected.
Use the validator's exact diagnostics for field bounds and text constraints.

## Nodes

```json
{
  "id": "review",
  "label": "Review",
  "detail": "Check the work against the agreed criteria.",
  "evidence": "illustrative",
  "source_ids": []
}
```

- `id`: stable identifier matching `[a-z][a-z0-9-]{0,39}`; unique among nodes.
- `label`: short visible name; words can wrap.
- `detail`: optional supporting text.
- `evidence`: `illustrative`, `user-provided`, or `sourced`.
- `source_ids`: identifiers of source records; required and nonempty for a sourced node.

Use `illustrative` for a demonstration of a possible workflow. Use `user-provided`
when the content comes from the user's brief and has not been independently
verified. Use `sourced` when a source is attached, then separately assess whether
that source supports the statement. The classification records provenance; it is
not a truth score or automatic fact-check.

Preserve supplied numbers and units in the label/detail. Do not invent a metric
to fill space. Very long unbreakable words may fail validation instead of being
silently truncated. Shorten wording without changing meaning or split the scene.

## Edges

```json
{"id": "review-build", "from": "review", "to": "build", "label": "Changes"}
```

Edge IDs follow the same identifier pattern and must be unique among edges.
Both endpoint IDs must exist. Self edges are unsupported. Forward connections
and return paths have explicit direction; the renderer does not add implied links.
Comparison scenes accept no edges because the options are semantically parallel.

## Sources

```json
{
  "id": "method-paper",
  "title": "Title identifying the supporting source",
  "url": "https://arxiv.org/abs/2210.03629"
}
```

Source IDs follow the identifier pattern and must be unique among sources. Every
referenced ID must resolve. URLs use HTTP or HTTPS. The application validates
structure and escapes displayed content; it never visits a source URL.

Keep the exact section, page, supplied quotation, calculation, or uncertainty in
the accompanying brief when the claim requires it. A reference alone does not
establish support.

## Layout selection

- **Process:** an ordered workflow; use return edges for rework or feedback.
- **Architecture:** connected components; describe roles and flows explicitly.
- **Comparison:** peer options with comparable label/detail structure and no edges.

The interactive player also contains a compact composition. Its ordering retains
the node list and relationship semantics; it does not merely shrink the wide SVG.
See [style](style.md) and [compatibility](compatibility.md).
