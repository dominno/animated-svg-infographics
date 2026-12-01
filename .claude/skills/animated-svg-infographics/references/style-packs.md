# Reusable style packs

A pack is a local JSON file with an ID, name, base theme and validated style. Applying it embeds the style in a new self-contained scene; no runtime pack dependency, network resource or executable plugin is introduced.

Five examples ship in `assets/packs/`: blueprint, cyberpunk, botanical, industrial and minimal. Each includes six accent colors, background, card, text, border and pattern colors; frame, ring and a generic font family. Frame/ring apply to grid diagrams; font family applies to artboards.

```bash
SKILL="$ASVG_SKILL_DIR"
python3 "$SKILL/scripts/asvg.py" apply-style "$SKILL/assets/pack-example.json" "$SKILL/assets/packs/blueprint.json" --out styled.json
python3 "$SKILL/scripts/asvg.py" build styled.json --out styled
```

Replace blueprint with another pack and use a new destination. Custom packs use the same validated fields. Literal hex colors remain unchanged; for reusable artwork use artboard paint tokens `@background`, `@card`, `@ink`, `@subtle`, `@stroke`, `@soft`, and `@accent-0` through `@accent-5`. Tokens work on fills, strokes, gradient stops and paint keyframes. This changes presentation without modifying object geometry, relationships or motion. Use explicit hex colors where the color carries fixed semantic meaning.

Create your own pack by copying a bundled pack, changing its ID/name and visual tokens, and applying it to the same scene. Review contrast and typography. Advanced reusable shape component libraries are not yet a pack feature; groups can be copied in JSON using unique IDs.
