# Aurora redesign — focused verification

**Status: development snapshot, not an official release.** This report describes the visual redesign of the advanced bento showcase and the new optional `aurora` theme. It does not replace the complete release gate in [verification.md](verification.md).

## Observed locally

- Scene v2 parsing accepts `aurora`; existing `editorial` and `dark` remain valid. The Draft 2020-12 scene schema recognizes the new theme.
- Seven panels, 214 source-defined points and 300 source-defined edges are preserved across the static SVG, animated SVG and responsive HTML.
- Renderer output is deterministic; regenerated HTML/SVG bytes match the checked-in sample and its SHA-256 manifest entries.
- Real Chromium produced desktop (1520px) and compact (390px) frame captures at 0, 5.5 and 12 seconds without horizontal overflow, unexpected external requests or JavaScript page errors.
- Visual review of the captured desktop and compact final frames corrected a decorative line crossing the compact subtitle and a top-right label collision.
- The README GIF is generated from the same trusted player at 18 FPS with a 12-second composition, a final hold and a crossfade loop. Quantization explicitly reserves the theme's saturated accent colors. GIF size, decoded duration and frame count are recorded in the adjacent preview JSON.
- Focused scene/theme regressions cover gradient IDs for both embedded SVG variants, scope, count preservation, compatibility of old themes, data disclosure and bundle consistency.
- **25 focused tests collected: 24 passed, 1 skipped**, under Python 3.13; the skipped case is a separately opt-in browser test from the legacy v2 suite.
- The dedicated Scene v2 Chromium inspector was also executed on the regenerated Aurora HTML and **passed** with 6 captured frames, panel inventories, motion changes and no reported blocked external requests or JavaScript errors.
- The decoded README GIF is **720 × 446 px, 200 encoded frames, 14.87 seconds, 2,726,435 bytes**. Its SHA-256 is `a66ef2431a0101984c00ca9f2e3e42d7f4049d46133b2cf60b86f398fe149a11`; this value also appears in the adjacent machine-readable preview report. Direct visual comparison of a mid-sequence GIF frame with its Chromium capture confirmed the new accent colors are retained.

## Still not established

- A complete hosted Python 3.10/3.12 and Windows/Linux CI matrix has not been demonstrated by this work.
- Performance benchmarks for very large scenes, all SVG image hosts, all browsers and assistive technologies are not implied by the focused Chromium checks.
- Scene statistics and depicted performance are illustrative. No live GitHub/Anthropic statistics are claimed.
- The repo remains under its existing visibility setting until explicitly changed.

## GitHub Actions after the Aurora redesign

Implementation commit [`a37e38dc82f1afed11ec7e7b6628946c1484a222`](https://github.com/dominno/animated-svg-infographics/commit/a37e38dc82f1afed11ec7e7b6628946c1484a222)
triggered [Actions run 46327790491](https://github.com/dominno/animated-svg-infographics/actions/runs/46327790491).
The run completed with failure, but explicit step inspections for both Chromium and
Skills CLI installer jobs returned **zero executed steps**. It supplied no hosted
test result, so the local 24-pass / 1-skip result and Chromium observations above
remain independent and the stable-release gate stays open.
