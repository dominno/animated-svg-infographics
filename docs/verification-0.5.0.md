# Scene v2 / 0.5.0 development verification

**Status: development; not a stable tagged release.** Verified against the checked-in illustrative 7-panel fixture on 2026-11-29.

| Check | Result | Scope |
| --- | --- | --- |
| Python new v2 suite | 9 passed | Contracts, invalid input, deterministic geometry, portable static/animated SVG, HTML/manifest SHA-256 |
| Chromium real browser | 1 passed | Desktop and 390 px narrow, at start/middle/end, DOM inventory, no external requests, animation frame differences |
| HTML playback | Observed | Play, seek and native CSS animation-clock control; no JavaScript page errors |
| Counter and charts | Observed | Counter 0 → intermediate values → 347K, bars change transform, donut sweep changes stroke dash |
| JSON Schema | Passed | Draft 2020-12 fixture accepted by `jsonschema==4.26.0`; semantic Python checks are stricter |
| Scene v1 regression suite | **Not run in this isolated v2 development snapshot** | Needs full repository checkout and supported platform matrix |
| GIF exporter integration | **Pending production adapter verification** | PNG/GIF documentation preview samples the v2 HTML player; full installed CLI export must be tested separately |
| Hosted GitHub Actions | **Pending** | Previous workflows completed before executing test steps; do not infer a hosted pass |
| External image-host/browser matrix | **Not run** | SVG-as-image / GitHub rendering and assistive technologies need destination-specific review |

The seven-panel example's generated files are now committed under
[`docs/examples/bento`](examples/bento/). A reduced README GIF was also
generated from actual sampled frames, with its helper reproducibly producing
the same binary bytes from the original full GIF. That is documentation
evidence, not a successful installed-CLI GIF export test.

The sample network contains 214 points and 300 paths based on a fixed seed; those are **illustrative** counts. The browser test is optional (`ASVG_V2_BROWSER_TESTS=1`) and requires an installed Chromium binary. Missing optional dependencies must be marked `not_run`, never `passed`.

The full release gate still requires the existing Python 3.10/3.12 and Windows/Linux matrix, two-version CLI compatibility, supported-agent copied installation, complete Chrome inspection, and final review of the GIF/README preview and security reporting route.

## Hosted CI status after publication

[GitHub Actions run 46321019147](https://github.com/dominno/animated-svg-infographics/actions/runs/46321019147)
for the post-demo documentation commit finished as **failed**. Direct job-step
queries for both the Chromium and Skills CLI installer jobs returned **zero
executed steps**. This run produced **no hosted Python, browser, or installation
test verdict**. The previously reported 10 local v2 tests remain independent.

## Published demonstration and manifest evidence

The checked-in [bento sample](examples/bento/) contains exactly six files:
animated SVG, static SVG, HTML, editable scene, manifest and structural
validation. Independently re-read all five manifest artifact entries from
the generated bundle and confirmed byte counts and SHA-256 hashes for
every artifact; the manifest is not itself in its artifact list.
The first README GIF was converted from the independently sampled
7-panel HTML to a 10-frame, 360×223 px looping preview. The
`tools/render_bento_preview.py` helper regenerated an identical binary
from that original full GIF. GitHub source alone does not establish
browser compatibility across every target host.

Scene v1 and its legacy suite were not rerun in a complete checkout.
This revision is a development snapshot, not an official stable tag.
