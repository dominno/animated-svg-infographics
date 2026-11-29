# 0.6.0 development verification — Scene v2 enhancements

Date: 2026-11-30. This is a **development snapshot**, not a tagged stable
release. Local verification used Python 3.13, Playwright and system Chromium.
The new code retains the Python 3.10+ standard-library-only generation path.
That compatibility claim still requires the configured hosted matrix.

## Executed locally

| Check | Observed result | Boundary |
| --- | --- | --- |
| Scene v2 test discovery with browser opt-in | **16/16 passed** | Existing 10 v2 tests plus six focused regressions; includes one real Chromium integration test |
| Original bento example | **Browser inspect passed** | Wide (1520px) and compact (390px); six captured frames and original scene inventory |
| New trend example | **Browser inspect passed** | `sparkline`, animated bars, progress, counter; wide and compact; six frames |
| Mobile description preservation | **Passed in Chromium** | A 170+-character qualification stayed visible; its final rendered text baseline was above the first panel |
| Network CSS rule consolidation | **Passed by source and regression** | Retains 214 nodes / 300 links; one scoped CSS animation rule replaces 300 duplicate rules |
| Bar grow timing bound | **Regression passed** | Last staggered bar ends within the author's declared time window |
| Conflicting panel opacity effects | **Regression passed** | `fade`, `rise`, `pulse` on the same panel are rejected instead of silently overriding |
| HTML accessible transcript | **Regression passed** | Every typed panel's values are represented in escaped text, not titles alone |
| JSON Schema | **Passed** | Draft 2020-12 validates both bento and trend fixtures; Python semantic validation remains authoritative |
| Artifact identities | **Passed** | Regenerated bento/trend manifests' five artifact hashes and lengths match the actual bundled bytes |

### Measured source artifact size

The illustrative bento sample preserves all 214 points and 300 links.
Refactoring 300 identical per-link draw rules into one scoped selector yielded:

| Output | Prior implementation | New implementation | Reduction |
| --- | ---: | ---: | ---: |
| `animated.svg` | 118,324 bytes | 91,025 bytes | 23.1% |
| `index.html` | 247,649 bytes | 190,391 bytes | 23.1% |

These are local byte measurements, **not** benchmarks of browser frame rate,
peak RAM, battery consumption or streaming performance. Do not extrapolate
them to other scene sizes.

## New authoring capability

`sparkline` takes 3–32 validated numeric points and an optional caption.
The renderer emits a script-free SVG path and can animate it with the same
`draw` timeline as network links. The four-panel
[trend source](../.claude/skills/animated-svg-infographics/assets/examples/trend.json)
and [trend outputs](examples/trend/) preserve fictional-data qualifications.
A separate scene v2 example is preferable to silently changing the existing
seven-panel screenshot.

## Still open before a stable public release

- Full Python 3.10/3.12 Windows/Linux test matrix, including Scene v1
  regression and copied Skill installation, **not executed in this session**.
- Hosted GitHub Actions has historically failed before any test steps ran;
  inspect the latest actual job-step results, not just workflow configuration.
- Optional CLI `export --format gif` with the regenerated 0.6.0 HTML needs
  full end-to-end testing and decoded-GIF timing checks.
- No final human screen-reader/assistive-technology certification or
  browser-specific embedding matrix has been performed.
- The compact README bento GIF was generated with 0.5.0 and intentionally
  retained as a historic documentation preview until its updated frames
  are reviewed.
- A verified confidential vulnerability-reporting channel and explicit
  public repository visibility decision are still required for public launch.

Build-time `validation.json` truthfully records `browser: not_run`
and `visual_review: not_run`. Local browser observations are separate
hash-bound reports and do not rewrite deterministic source artifacts.


## Actual hosted Actions outcome — source commit 9d698ec

[GitHub Actions run 46322506077](https://github.com/dominno/animated-svg-infographics/actions/runs/46322506077)
completed with **failure**. Explicit GitHub job-step queries for Chromium,
Python 3.10 and Skills CLI installation each returned **0 executed steps**.
This run provided no hosted test evidence, success or Python traceback.
The 16 local tests and browser observations above are separate results.

The implementation source was pushed to `main` as
[`9d698ec557c74a36362346bdfacc6177f3b35e49`](https://github.com/dominno/animated-svg-infographics/commit/9d698ec557c74a36362346bdfacc6177f3b35e49).
No release tag was created. The repository visibility remains unchanged.
