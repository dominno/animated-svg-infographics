# Advanced README animation — 0.6.1 development verification

**Status: development snapshot, not an official release.** Source: [slow 12-second bento scene](../.claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json).

| Check | Observed result | Boundary |
| --- | --- | --- |
| Scene v2 unit/integration suite | **20/20 passed**, including the opt-in real Chromium integration, in the final local run (Python 3.13) | Focused local workspace, not the complete repository v1/v2 matrix |
| Scene v2 Chromium inspector | **Passed**, real Chromium wide 1520 px and mobile 390 px, six captured frames; separate opt-in browser unit test passed | A different browser or GitHub image embedding is not automatically certified |
| Smooth README preview | **720 × 446 px**, **18 target fps**, **217 sampled positions**, **200 encoded GIF frames** | Real absolute-time states from the production HTML player |
| Timing and speed | **12 seconds** of one-shot animation; **14,870 ms** total preview loop including 400 ms intro, 1,800 ms final reading hold and 11 crossfade frames | GIF centisecond frame durations, not a real-time simulation of operational latency |
| File size | **1,347,012 bytes** | Shared palette (96 colors), optimized delta frames (GIF disposal=1); not guaranteed identical on other renderers |
| Source / artifact identities | SHA-256 of HTML, GIF and five generated text files verified | Hashes prove local byte identity, not cryptographic authorship |
| Color, motion, readability | Captured and inspected representative desktop/mobile states and decoded preview frames | Full assistive-technology and target-host verification remains open |
| Legacy Scene v1 suite | **Not run** in this isolated workspace | Existing full repository matrix still required |
| Hosted GitHub Actions | **Pending actual execution** | Previously encountered runner failures before steps; inspect the latest run rather than inferring a pass |

## Why this feels smoother

The former README bento preview contained 10 encoded frames. This one samples the true 12-second timeline at 18 fps, slows individual particle reveals to approximately 0.5 seconds, and renders 36 stages of count-up instead of 10. The loop retains a fully visible poster briefly, then crossfades smoothly to its initial state. The original source scene remains editable and has no script injection, external assets or automatic data retrieval.

## Still required before a stable release

1. Run the entire supported Python 3.10/3.12 and Windows/Linux suite, not just v2.
2. Rebuild and inspect all shipped demos, with expected version, manifest and browser-report hashes.
3. Confirm actual GIF output in the intended GitHub README rendering context, reduced motion and keyboard/screen-reader experience.
4. Verify the confidential vulnerability reporting channel and explicitly decide whether to make the repository public.

## Published source and actual hosted check

The implementation was pushed to main as
[`47ef0ca9b7d1a670c8db5f99572c530c1fb117c8`](https://github.com/dominno/animated-svg-infographics/commit/47ef0ca9b7d1a670c8db5f99572c530c1fb117c8).
Its [Actions run 46325516891](https://github.com/dominno/animated-svg-infographics/actions/runs/46325516891)
completed with failure. Direct GitHub job-step queries for Chromium and Python
3.10 reported **zero executed steps** for both jobs. That is not a test failure
trace from this implementation, and supplies no hosted verification. The local
20/20 focused Scene v2 result remains separate; no stable release tag was made.
