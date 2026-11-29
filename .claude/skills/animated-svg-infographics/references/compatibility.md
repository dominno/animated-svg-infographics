# Output compatibility and verification

## Choose the correct artifact

| Artifact | Capability | Verification boundary |
| --- | --- | --- |
| `static.svg` | Complete vector overview; no timeline. | Check the intended viewer's SVG/font behavior. |
| `animated.svg` | Standalone SVG with embedded CSS, no JavaScript, finite animation. | Check the actual image embedding or preview destination. |
| `index.html` | Inline SVG, controls, seeking, compact layout, reduced-motion handling. | Requires a browser document context with JavaScript enabled. |
| `scene.json` | Editable source data. | Validate before rebuilding. |
| `manifest.json`, `validation.json` | Build records and structural validation. | These do not imply that visual inspection occurred. |

The standard-library runtime does not export MP4, narration, or transparent video.
An optional `export --format gif` adapter uses Playwright/Chromium and Pillow
to sample a trusted generated HTML player. It is not a browser QA or visual
approval substitute. It does not
import arbitrary SVG or fetch external icon packs. Do not offer those as completed
features.

## SVG image contexts

SVG shown through `<img>` or CSS image properties has restrictions: JavaScript is
disabled and external resources are restricted. A self-contained CSS animation
avoids a dependency on a scripting context, but support in a particular preview,
converter, or browser embedding must still be checked. See
[MDN: SVG as an image](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image).

Do not embed the HTML player's script in a README and expect it to execute.
GitHub sanitizes rendered Markdown HTML, including scripts. A reliable documentation
pattern is a static SVG linked to the HTML player. Referenced SVG images use a
different processing context, so test their animation separately. See
[GitHub markup processing](https://github.com/github/markup#github-markup).

## Motion and accessibility

Retain a readable complete state when `prefers-reduced-motion: reduce` is active.
The portable animation is finite and at most five seconds; the HTML player starts
with an overview and supplies user controls. Reduced-motion support is distinct
from general keyboard and label accessibility.

Check the actual output rather than inferring compliance from a CSS rule. Background
tabs, embedded previews, and host policies can alter playback. These artifacts
are not accompanied by a claim of complete WCAG conformance.

Sources: [MDN reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion),
[W3C understanding Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide).

## Three distinct review statuses

1. **Structural validation:** JSON fields, IDs, references, and supported content
   satisfy the runtime's rules.
2. **Browser inspection:** the browser loaded and measured the output and exercised
   supported interactions. Read its report to know which checks actually ran.
3. **Visual review:** a person or image-capable agent opened the rendered frames and
   assessed clarity, labels, arrows, and the narrative.

Keep these statuses separate in delivery notes. A missing browser means browser
checks were unavailable; a saved screenshot that nobody inspected is not visual
approval. Source-provenance validation is not independent factual verification.

## Focused verification procedure

Open the static overview and selected transition/final frames. Verify the same
labels and relationships exist across outputs. Exercise HTML play and pause, seek
3 → 1 → 3 seconds, and compare the repeated 3-second state. Inspect compact width
and reduced motion. Record concrete errors with an element ID or evidence path.

Use the optional `inspect` CLI for supported browser checks. If dependencies are
missing, retain the generated bundle and report which checks remain unperformed.

## Inspection report identity and limits

The browser report (format 2) records SHA-256 and byte counts for the captured
HTML, animated SVG, scene, and manifest, plus the inspector/package versions.
Chromium receives those captured bytes; an input change during inspection is
recorded and prevents a passed result. Each saved frame has its own hash and time
or clock description. Keep reports with the exact inspected bundle and rerun
inspection after edits. The deterministic build-time `validation.json` is not
rewritten by inspection.

Expected node, edge, label, and motion-target inventories come from scene data.
Empty or missing DOM collections fail; comparison scenes legitimately have no
edges. Motion checks compare two actual token positions inside every flow beat.
Text/title bounds and label/card collisions are measured, but those checks do not
judge whether the explanation is easy to follow or whether every crossing is clear.

The standalone SVG is measured independently of the HTML player. An additional
`<img>` check verifies loading and captures frames at elapsed times. Because an
image does not expose its internal SVG DOM, `img_animation_measurement` remains
`not_run`: inspect those frames yourself. Screenshot time can drift; a successful
load is not a motion or readability pass. A local Chromium result also does not
establish behavior in every GitHub preview, browser, converter, or assistive tool.

Check the visible title, labels, detail text, and captions for necessary caveats.
Descriptions, evidence statuses, and source records in SVG metadata are not a
visible citation footer. The HTML content-status section exposes per-node links;
standalone SVG sharing requires an accompanying caption or visible qualification.
