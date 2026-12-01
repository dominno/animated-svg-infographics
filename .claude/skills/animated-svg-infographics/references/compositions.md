# Data-driven composition recipes

Use a typed local recipe when a standard diagram has numerical or relational structure. The composer generates the canonical freeform scene, not a separate renderer or runtime. The resulting JSON is editable and supports style packs, object tracks, local media export and existing inspection.

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" compose "$ASVG_SKILL_DIR/assets/compositions/sankey.json" --out scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

Recipe fields: type, title (max 48 chars), description (optional, max 110), theme/style (optional) and data. Each bundled example contains the complete data contract.

| Type | Input / meaning | Example |
| --- | --- | --- |
| sankey | 2–4 ordered stages, named nodes, positive links, unit. Intermediate flows must balance. Width represents quantity. | [sankey.json](../assets/compositions/sankey.json) |
| hierarchy | 2–15 nodes with id, label and parent (one null root). A rooted tree; at most 8 leaves and depth 4. | [hierarchy.json](../assets/compositions/hierarchy.json) |
| timeline | 2–7 milestones with date and label. Categorical spacing, not a time-proportional axis. | [timeline.json](../assets/compositions/timeline.json) |
| radial | 3–8 distinct steps forming a directed cycle. | [radial.json](../assets/compositions/radial.json) |
| funnel | 2–7 positive, non-increasing labeled stage values and optional unit. Width encodes quantity. | [funnel.json](../assets/compositions/funnel.json) |
| heatmap | 2–8 row and column labels, rectangular nonnegative matrix, unit. Opacity encodes magnitude; values stay visible. | [heatmap.json](../assets/compositions/heatmap.json) |
| treemap | 2–8 positive labeled values and optional unit. Cell area is proportional; tiny unreadable cells are rejected. | [treemap.json](../assets/compositions/treemap.json) |
| comparison | Two category labels, 2–6 metrics with two nonnegative values and a unit. Shared scale within each metric. | [comparison.json](../assets/compositions/comparison.json) |

All sample values are illustrative. No source fetching or automatic data verification occurs. Use real values only when supplied or separately verified. The output is a 1280×800 artboard, with a 12-second loop and bounded geometry. It scales on mobile by default; author a separate mobile layout for a publication where small-screen readability is critical. These are deterministic baseline compositions, not a universal graph optimizer. Review label collisions and contrast, adjust the source as needed and run browser inspection.

For geographical, anatomical, isometric or exploded illustrations, use freeform artboards with supplied geometry; do not invent boundaries or factual device internals.
