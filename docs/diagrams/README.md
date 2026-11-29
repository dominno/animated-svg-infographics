# Visual guide to the infographic skill

These six **editable, standalone SVG** diagrams explain the implementation. They are documentation illustrations and **not** assertions that the pictured pipeline has completed all checks. The model data lives in [models.json](models.json), and [the documentation generator](../../tools/render_doc_diagrams.cjs) creates each SVG:

```sh
node tools/render_doc_diagrams.cjs
node tools/render_doc_diagrams.cjs --check
```

The documentation generator is a small, isolated developer utility, **not** an alternative scene renderer or a new runtime dependency. The installed skill still generates its sample infographics with the Python SVG adapter. These diagrams have accessible titles, descriptions, labels, and a complete non-animated state.

| Diagram | Explains |
| --- | --- |
| [01 — How it works](01-how-it-works.svg) | Prompt, agent, editable scene, core, output and verification |
| [02 — Hexagonal architecture](02-hexagonal-architecture.svg) | Role map (no implied sequence); [precise dependency arrows](../architecture.md) |
| [03 — Output formats](03-output-formats.svg) | SVG, HTML, and evidence records as peers |
| [04 — Animation timeline](04-animation-timeline.svg) | Reveal, draw, flow, overview and seeking |
| [05 — Quality assurance](05-quality-assurance.svg) | Independent checks, repair loop and truthful statuses |
| [06 — First infographic](06-first-infographic.svg) | Install, author, validate, build, review, share |

**Reading notes:** The architecture diagram intentionally has no connecting arrows: it is a role map, not an execution sequence or a UML dependency diagram; use [architecture.md](../architecture.md) for precise dependency directions. The three delivery outputs are peers. In the QA diagram, the orange return line denotes an optional repair iteration. Browser and visual results remain `not_run` until performed. The underlying [build verification record](../verification.md) explains the current status.


## Mobile readability and source boundaries

The primary documentation SVGs use 390-unit portrait canvases; labels and
details wrap instead of being downscaled from an 800-unit desktop source.
They remain non-animated and include accessible titles and full text in `desc`.
Check each rendered image at its actual host width for font substitutions.

These six introductory illustrations are rendered by a small, isolated Node
**documentation presentation tool**, not by the Python scene renderer.
Their JSON model is a documentation-specific format, not a second version of
`scene.json`. This remains a known DRY trade-off: a full migration to the
production scene contract needs design work to preserve the role map and
long explanatory text without changing meaning. The runtime Core, layout,
timeline and SVG generator are not duplicated by this documentation adapter.
