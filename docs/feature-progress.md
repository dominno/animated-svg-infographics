# Feature progress after the second review

## Implemented in 0.3.0 source

- Six standalone, accessible SVG explainers with editable documentation models and a reproducible Node development script.
- A guided `Next step` button in the self-contained HTML player. It jumps between deterministic timeline beat boundaries; the same absolute-time renderer owns the state.
- Optional `asvg.py export ... --format gif` with Playwright/Chromium and Pillow. It runs only on trusted, generated HTML, does not alter the Python-stdlib core, and reports output identity and `visual_review: not_run`.
- Tests for documentation model parity and regeneration, bad GIF inputs, translated step controls and an opt-in real-browser GIF smoke.

## Still proposed — not implemented

| Capability | Reason for deferral |
| --- | --- |
| Declarative custom storyboard, focus/hold beats | Changes input schema, timeline semantics and both output adapters; needs a separate design and migration. |
| New sequence and swimlane layouts | Require domain-level layout semantics, routing tests, examples and responsive rules. |
| Visible source footnotes inside standalone SVG | Needs a designed layout treatment that does not confuse provenance with factual verification. |
| Live hosted demo / gallery | Requires an actual deployment and review of security/hosting configuration; the current HTML is a local example. |
| MP4 and multi-scene composition | Larger optional-export design, not suitable as a hidden dependency of the small offline generator. |
| Mermaid import | Requires mapping decisions for unsupported shapes and graph semantics; silent loss of content would be unacceptable. |

Release gates remain: real Chromium inspection of all delivered outputs, real hosted CI results, visual review of frames, a working confidential security reporting route, and a reviewed immutable tag. Never report a development version as a stable release without those gates.

## Architecture invariant

Any new storyboard belongs to the domain. New format exports live in optional adapters, not the core or the application. Keep one canonical SVG and HTML rendering pipeline, a thin CLI, existing small ports, and testable pure layout and timeline functions. Do not duplicate the installed skill under `.agents`.


## Third-round hardening (2026-11-29)

Implemented: pre-execution HTML re-render trust check for GIF, bounded frame
memory, browser script-error handling, validation of decoded GIF timing and
frame count, a truthful architecture role map, and regression tests against
forged manifest hashes. No changes were made to domain models, ports,
layout, or timeline in this iteration.

Still open: full Chromium inspection of shipped examples, complete CI execution,
visual inspection of SVG documentation images, a confidential vulnerability
reporting channel, and a public release. The current SVG documentation
illustrations are built by a **separate documentation generator** (not the
installed skill). Migrating them to a canonical scene-based pipeline is
future work requiring evidence-preserving layout decisions.


## Fourth review implementation (0.4.0 development snapshot)

- Fixed deep JSON recursion escaping the GIF export adapter as an unhandled
  Python traceback. Error is now a controlled `SceneError`.
- Fixed GIF timing drift with cumulative centisecond frame delays, tested for
  fps 7/12/24/27/30 rather than fixed per-frame rounding.
- Added domain-owned chapters (Elements, Connections, Flow, Overview), with
  Previous/Next navigation and accessible step announcements. Comparison has
  only Elements/Overview. Reduced-motion mode disables chapter navigation and
  keeps the complete diagram readable.
- Redesigned all six documentation SVG files as 390-unit portrait graphics
  with text wrapping. Their special-purpose static docs renderer is still
  separate from the installed production scene renderer, intentionally
  documented as technical debt until a semantics-preserving migration exists.
- Included focused regression tests and an isolated browser-independent
  player harness. Hosted CI and real-browser rendering remain pending gates.

## Fifth council follow-up

Fixed a public player API leak: `getChapters()` now returns independent
objects, so consumers cannot mutate the internal reader-facing timeline.
New adversarial Node regression included. See
[fifth council](council-round-5.md) for additional open findings,
including real browser QA, GIF RSS benchmarking, documentation renderer
consolidation and accessible graph transcripts.


## Scene v2 0.6.0 extension

Implemented: a typed sparkline panel, an additional four-panel trend sample,
mobile-description preservation, CSS reuse for network links, fixed bar animation
window and data-complete accessible HTML transcripts. Both generated example
bundles are checked in with updated hash manifests.

Still required before stable release: full Scene v1 regression suite across
the supported Python/Windows/Linux matrix, hosted CI actually executing jobs,
GIF adapter validation against the latest bundled HTML, and destination-specific
visual/accessibility review. The README preview GIF remains a previous
documentation snapshot until rebuilt and reviewed.
