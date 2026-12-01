# Safe SVG import

Convert a local static SVG into an editable artboard without executing the original markup:

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" import-svg drawing.svg --out drawing.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate drawing.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build drawing.json --out drawing
```

Open the static and HTML outputs and compare them visually with the source. The imported scene uses finite playback with no tracks. To make it living, set playback to loop and add valid object tracks; see [artboards.md](artboards.md). Object IDs are sanitized to unique lowercase slugs, with hierarchy and paint order preserved.

## Supported subset

UTF-8 SVG, viewBox (or numeric width/height), groups, rectangles, circles, ellipses, lines, polygons, polylines, paths and simple single-line text. Supports absolute/relative M L H V Q T C S Z (normalized to M L Q C Z), simple solid colors, inherited presentation attributes, allowlisted inline styles, opacity, dash patterns, generic local fonts and translate/rotate/positive scale. Non-sheared, non-reflected matrices are decomposed into transform groups. The viewBox is normalized to bounded output dimensions. A white background is added; transparent background fidelity is not guaranteed.

## Unsupported input

Arcs (convert to Bézier curves first), CSS stylesheets/classes, filters, images, use/symbol, arbitrary markup, gradients or clip definitions in imported SVG, external references, nested SVG, tspan and non-generic font families. The native artboard can express typed local gradients and clips after import. Unsupported features are rejected, not silently dropped. This is not a general Figma/Inkscape/Illustrator importer or a pixel-perfect SVG round-trip.

The parser accepts at most 1 MB of UTF-8 XML, rejects DTDs/entities, scripts and unsupported attributes, and applies the canonical scene limits before writing a new source. No network or browser access occurs during import. Never bypass these checks by executing imported HTML or SVG.
