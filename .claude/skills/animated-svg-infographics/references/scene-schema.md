# Scene JSON version 1

The scene is editable data. The renderer never fetches sources, executes supplied
code, or infers missing connections. The complete input file must be UTF-8 JSON
and at most **1,000,000 bytes**. Unknown fields and duplicate JSON keys are errors.
Validate every edit before building:

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
```

## Root fields

| Field | Required | Default | Accepted value |
| --- | --- | --- | --- |
| `version` | Yes | — | Literal JSON integer `1`; `1.0`, `true`, and strings are rejected. |
| `title` | Yes | — | Nonblank, single-line string; at most 180 characters. |
| `description` | No | `""` | String up to 1600 characters; line feeds allowed. Context and accessibility metadata, not visible SVG body text. |
| `layout` | No | `"process"` | `process`, `architecture`, or `comparison`. |
| `theme` | No | `"light"` | `light`, `dark`, or `blueprint`. |
| `width` | No | `1120` | Integral number from 360 to 3840, inclusive. |
| `height` | No | `640` | Integral number from 240 to 4096, inclusive; requested minimum height, not a hard output ceiling. |
| `duration` | No | `4` | Finite number from 2 to 5 seconds, inclusive. |
| `language` | No | `"en"` | `en` or `pl`; controls/status and document/SVG language. Does not translate supplied text. |
| `nodes` | Yes | — | Array of 1–8 node objects, in reading/reveal order. |
| `edges` | No | `[]` | Array of 0–12 edges, in connection/flow reveal order. Must be empty for `comparison`. |
| `sources` | No | `[]` | Array of source objects; bounded by the input byte limit. |

Numeric fields reject booleans, NaN, and infinities. Dimensions allow integral
numbers such as `1120.0`; the scene version deliberately requires the integer
literal. Limits are inclusive. String lengths count Unicode code points, not
rendered glyph width; a string under its character limit can still fail layout.

## Node fields

| Field | Required | Default | Accepted value |
| --- | --- | --- | --- |
| `id` | Yes | — | `[a-z][a-z0-9-]{0,39}`, unique among nodes. |
| `label` | Yes | — | Nonblank single-line string, at most 120 characters. |
| `detail` | No | `""` | String up to 360 characters; line feeds allowed. |
| `evidence` | No | `"illustrative"` | `illustrative`, `user-provided`, or `sourced`. |
| `source_ids` | No, except for `sourced` | `[]` | Unique source identifiers, each resolving to `sources[].id`; nonempty for a sourced node. |

```json
{
  "id": "review",
  "label": "Review",
  "detail": "Check the agreed criteria.",
  "evidence": "illustrative",
  "source_ids": []
}
```

Use `illustrative` for demonstrations, `user-provided` for supplied content without
independent verification, and `sourced` when attaching a reference. A source ID
records an association; it does not certify the claim. Other evidence states may
also retain source IDs. Preserve numbers, units, dates, denominators, and caveats.

## Edge fields

| Field | Required | Default | Accepted value |
| --- | --- | --- | --- |
| `id` | Yes | — | The same identifier pattern, unique among edges. |
| `from` | Yes | — | An existing node ID. |
| `to` | Yes | — | An existing node ID, different from `from`. |
| `label` | No | `""` | Single-line string up to 40 characters. |

```json
{"id": "review-build", "from": "review", "to": "build", "label": "Changes"}
```

Parallel edges and return paths are supported when their labels and routes fit.
Node, edge, and source IDs have separate uniqueness scopes. Self edges are
unsupported. Comparison scenes have no edges. The ordered edge list reveals all
declared relationships; it does not select mutually exclusive outcomes or model
conditional execution. See [style and motion](style.md).

## Source fields

| Field | Required | Default | Accepted value |
| --- | --- | --- | --- |
| `id` | Yes | — | The same identifier pattern, unique among sources. |
| `title` | Yes | — | Nonblank single-line string, at most 200 characters. |
| `url` | Yes | — | Nonblank string up to 2048 characters; absolute HTTP(S) URL with a hostname, no credentials or whitespace, and a valid port if supplied. |

```json
{"id": "method", "title": "Supporting source", "url": "https://arxiv.org/abs/2210.03629"}
```

The runtime validates and escapes source records but never visits their URLs.
Record exact sections, quotations, calculations, and uncertainties in accompanying
work notes when needed. The HTML content-status section lists source links per
node, including the source IDs; the SVG keeps this information in metadata.

## Text and layout constraints

All text rejects Unicode control, format, and surrogate characters (categories
`Cc`, `Cf`, `Cs`) and the invalid XML characters U+FFFE and U+FFFF. Only `detail`
and `description` allow LF (`\n`); CR and tabs are rejected everywhere. Polish
diacritics are supported. Invisible formatting characters, including zero-width
joiners, are not supported. This is plain text, not Markdown, HTML, or SVG markup.

Visible text is word-wrapped using a conservative width estimate. Wrapping
collapses whitespace, including line feeds in details; explicit newlines do not
define fixed graphic rows. A long unbreakable word fails instead of being silently
truncated. Shorten wording without changing meaning or split the explanation.

Both the requested wide composition and a **360-unit compact composition** must
fit, even when building only for a wide destination. Height grows to retain text
and connector lanes; inspect the actual canvas in the manifest. The input height
limit does not cap generated height. Character count, node count, and edge count
are ceilings, not a guarantee that every combination is readable. Inspect the
rendered output at its intended size and with its actual fonts.
Edge labels also have an estimated-width ceiling of 210 units at 13 px, including
when they remain under the 40-character limit; move longer explanations to nodes.

## Machine-readable schema

[`assets/scene.schema.json`](../assets/scene.schema.json) uses JSON Schema Draft
2020-12 for editor completion and basic validation. Associate it **outside** the
scene; `$schema` is an unknown scene field and is rejected. For example, a
repository checkout can use this VS Code setting:

```json
{
  "json.schemas": [{
    "fileMatch": ["/scenes/*.json"],
    "url": "./.claude/skills/animated-svg-infographics/assets/scene.schema.json"
  }]
}
```

Adjust the URL to the installed package location. The schema's `default` values
document defaults; schema validation does not insert them. JSON Schema treats
`1.0` as an integer, whereas the Python validator requires literal `1`. Duplicate
JSON keys, the full Unicode/URL policy, unique IDs across objects, resolvable
references, distinct endpoints, the byte limit, and geometric fit are enforced
by the CLI. **The Python validator is the final authoring authority.**

## Where information appears

| Information | Static/animated SVG | HTML player | Scene JSON |
| --- | --- | --- | --- |
| Title, node labels/details, edge labels | Visible | Visible | Preserved |
| Description | Accessibility description | Page context and accessibility description | Preserved |
| Node evidence and source mapping | SVG metadata | Visible content-status section with per-node links | Preserved |
| Language | `lang` and `xml:lang` | Document language and localized controls/status | Preserved |

A necessary caveat must be in visible label/detail text or in a caption delivered
with the graphic. Metadata and alt descriptions are not a visible citation footer.
If the SVG will circulate alone, include the required qualification in its visible
content before delivery.
