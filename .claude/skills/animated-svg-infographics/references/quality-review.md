# Visual and factual quality review

Use this review sequence after authoring. Structural validation, browser behavior and human or multimodal review are separate outcomes.

| Review | What to check |
| --- | --- |
| Information architecture | Every claim, relationship, numerical value, unit and legend is accurate. Synthetic data is explicitly marked. |
| Visual design | Appropriate composition, hierarchy, spacing and typography. Not every topic belongs in a bento grid. |
| Static state | All essential elements and labels are present and readable. |
| Motion | Movement communicates flow, change or activity without hiding essential information. Independent motions do not conflict. |
| Desktop / compact | Read actual frames; verify arrow direction, text bounds, overlap and contrast. Reflow important layouts, not just shrink them. |
| Loop | Examine start/end and the transition between them. Decorative phase offsets should not cause abrupt resets. |
| Reduced motion | The complete overview remains meaningful with animation disabled. |
| Delivery | Use intended aspect ratio and check actual export dimensions, frame count and target compatibility. |

```bash
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" inspect infographic/index.html --out qa
```

Browser inspection requires the intact generated player. It checks inventory, motion, loop continuation, network requests and reduced-motion behavior; for artboards it also checks off-canvas text. Warnings include likely text overlap and small labels. With Pillow installed it can estimate pixel differences between loop endpoints. These are bounded diagnostics: intentional overlap may be valid, and matching endpoint screenshots do not prove motion is smooth. Review the captured images and actual playback.

An agent with visual capabilities should inspect the frames, list concrete defects, fix the source, regenerate and re-check. Do not claim a visual or accessibility audit passed merely because a structural or browser check succeeded. Do not send user content to an external visual service unless explicitly authorized.

No general contrast-compliance checker, cross-browser certification or automatic fact checker is provided. Report unavailable checks honestly.
