# Verification record

## 0.6.1 smooth README showcase (2026-11-30)

The current advanced first-README GIF is generated from a dedicated
12-second [Scene v2 showcase](examples/bento-showcase/). It contains
200 decoded GIF frames at an 18 FPS sampling target and a 14.87-second
loop; the output is about 1.35 MB. The fully editable scene, script-free
SVG, HTML player, static fallback and SHA-256 preview report are committed.
See [focused verification](verification-0.6.1.md) for precise evidence,
including 20 local v2 tests with real Chromium enabled. This does
**not** establish completion of the full hosted release matrix.


## Fifth council follow-up — 2026-11-29

The post-review implementation snapshot is
[`a3018356fa60627c37071f30c52e4b72cc367439`](https://github.com/dominno/animated-svg-infographics/commit/a3018356fa60627c37071f30c52e4b72cc367439).
[GitHub Actions run 46286409052](https://github.com/dominno/animated-svg-infographics/actions/runs/46286409052)
completed with failure. Explicit job-step lookups for the installer and Python
3.10 job showed **zero executed steps**; this is not a Python test result.
A real-browser QA or full suite pass remains unverified.


The [fifth council report](council-round-5.md) recorded five review
perspectives after the 0.4.0 implementation. A direct JavaScript reproduction
confirmed `getChapters()` exposed mutable chapter objects; changing the
returned first chapter's time broke future navigation. After changing the API
to return independent `{key,time}` objects, the isolated production-player
harness retained the original 0.5-second first chapter. A regression was
added to the Node fixture. The four checked-in player HTML files and
their manifests were updated to match the changed script.

This focused result is **not** a passed full Python suite, hosted CI run,
or visual Chromium inspection. The README GIF's prior preview report
remains historical and has not been re-labeled as newly captured evidence.

## 0.4.0 focused verification — 2026-11-29

These are *focused* checks of the fourth council fixes, not a full release pass.

- **Cumulative timing:** an isolated Python check covered 7, 12, 24, 27 and
  30 FPS for a five-second scene plus 0.8-second final hold. Deviation from
  ideal quantized duration was under 5 ms for these samples; rounded delays
  alternate correctly between permitted 10-ms ticks.
- **Narrative stages:** a representative 8-node/12-edge beat list produced
  four ordered chapter markers. A JavaScript simulated-DOM run of the
  actual updated player covered Next, Previous, seeking and reduced-motion.
- **Documentation:** SVG output was built with the source-controlled static
  documentation generator on 390-unit canvases. This does not certify paint
  or font measurements in a real browser.
- **Not completed:** full Python repository test suite, real Chromium
  inspection of all generated examples, hosted CI and reviewed screenshots.
  Previous 0.3.1 / 0.2.0 verification remains historical.


## Third-round hardening (0.3.1) — 2026-11-29

Five critical review perspectives examined export safety, decoded animation
evidence, the architecture explanation, regression coverage, and open-source
release readiness. The complete repository suite is **not** claimed as passed.

- **Local isolated Chromium/Pillow smoke:** a verified synthetic 480×160 player
  produced a nine-frame GIF. The decoded GIF was checked for dimensions, timing,
  and loop output.
- **Negative export cases:** a forged manifest updated to match a modified
  JavaScript body, an incorrect manifest hash, and a missing manifest were each
  rejected before browser execution. No GIF was produced for these cases.
- **Source verification:** the new exporter code was syntax-checked with Python.
  All six SVG documentation diagrams were reproduced from their models; the
  architecture diagram has no fake dependency arrows.
- **Not completed:** full repo unit suite, actual generated-example Chromium
  inspection, hosted GitHub Actions, and manual frame review. The isolated
  harness is not evidence that these ran.

The implementation commit is [`54a379a279258e283519df42c0fc64b9ad557d64`](https://github.com/dominno/animated-svg-infographics/commit/54a379a279258e283519df42c0fc64b9ad557d64).
Its [GitHub Actions run 46280559817](https://github.com/dominno/animated-svg-infographics/actions/runs/46280559817)
completed with five failed jobs, each with **zero executed steps**.
It supplies no hosted test pass, failure trace from Python, or Chromium QA evidence.


## 0.3.0 development changes — 2026-11-29

This iteration adds six editable documentation SVG explainers,
manual Next step navigation in HTML, and optional GIF export.
It does **not** add an arbitrary storyboard format, new graph layouts,
or a hosted demo. See [feature progress](feature-progress.md) and
[visual guide](diagrams/README.md).

The GIF adapter was exercised against a small generated-style HTML fixture:
a decodable 450×160 looping GIF with 17 frames was produced using local Chromium.
This does not validate the whole installed package or its complex example
animation. Documentation diagrams were generated from their editable JSON
models; the automated reproducibility check is in the test suite.

**Pending for this revision:** full installed-package unit/integration run,
real Chromium inspection of all production examples, hosted CI results, and
visual review of all new documentation diagrams. Previous 0.2.0 results
below must not be reinterpreted as a 0.3.0 pass.


### Post-publication observations for 0.3.0

- Checked that the documentation SVG generator reproduces the six committed
  SVG files byte-for-byte from `models.json` using an isolated filesystem
  harness (six matches, zero mismatches). This is not a user-visible browser
  image review.
- Executed the actual new player JavaScript in a simulated DOM with two reveal
  beats: Next step visited times 1, 2, 3, 1, and backward/forward seeking
  recreated identical style state. This is not Chromium painting.
- The optional GIF adapter exported a 450×160 synthetic generated-style HTML
  player through local Chromium using `page.set_content`. The output decoded
  as a GIF containing 17 frames. This does **not** validate the full production
  player or the real example scenes.
- Published implementation commit
  [`b6dcc2d`](https://github.com/dominno/animated-svg-infographics/commit/b6dcc2dbf8eac64c5d7246820dff173d6fe98bab).
  Its [GitHub Actions run 46276311217](https://github.com/dominno/animated-svg-infographics/actions/runs/46276311217)
  finished with five failing jobs and **zero test steps**. It supplied no
  hosted test result. Existing account-level runner restrictions remain a
  likely infrastructure blocker; inspect actual GitHub annotations to confirm.
- The new repository test suite was committed but could not be run end to end
  in this environment because the complete GitHub checkout was unavailable.
  Do not treat the documentation regression scripts or individual smoke tests
  as a substitute for that full run.

## 0.2.0 implementation — 2026-11-29

The audit follow-up preserves the pure core, the two existing ports, and the
SVG/HTML/filesystem/browser adapters. The scene and bundle remain format 1;
browser reports now use format 2. These are development-snapshot results, not
a claim that every release gate passed.

| Check | Observed result |
| --- | --- |
| Python 3.12.14 suite | **89 collected: 87 passed, 2 skipped.** The two opt-in tests require real Chromium; they were not run locally. |
| Architecture | Import-direction, import-cycle, pure-core, thin-entry-point, and independent-port-substitution checks passed. |
| Contracts and schema | New ID, per-node source, escaping, XML/Unicode, manifest version, SVG language, license, schema/default/limit regressions passed. Optional `jsonschema` checks ran with 4.26.0. |
| Inspector rules | Negative observations for missing/empty/duplicate inventories, missing or frozen tokens, bounds, and collisions passed against production predicates. Input hash/change regressions passed. These are not browser measurements. |
| Player | Actual `player.js` ran in Node DOM harnesses; seek/control/reduced-motion and Play accessible-label regressions passed. No browser paint was inferred. |
| Static SVG measurements | Inkscape 1.4 rendered **11 accepted scenes × 2 layouts = 22 images**. Measured zero label–label or label–card overlaps, node-text overflows, and clipped text. Three oversized-word/label probes were explicitly rejected. See [layout evidence](verification/0.2.0-layout.json). |
| Visual review | Opened architecture wide/compact, parallel and feedback cases, long PL/EN labels, and selected final GIF frames. Long routes still require following their endpoints; dense layouts intentionally grow taller. |
| README GIF | `python3 tools/render_demo.py --force` completed. Decoded result: **1120 × 770, 85 encoded frames, 83 distinct frames, 6400 ms**, 219251 bytes. Overview, reveal, drawing, and visible flow-token frames were opened. The [preview report](images/process-preview.json) records input/output hashes and tool versions. |
| Skill metadata | Skill-creator's `quick_validate.py` passed. Relative documentation links were checked for existing targets. |
| Skills CLI | **1.9.0** installed the canonical package in an isolated consuming directory with `--copy` for Codex, Claude Code, and Cursor. Installed directories were real directories, not symlinks. |
| Copied runtime | Installed launcher `doctor`, Polish `init`, and `build` succeeded under `python3 -I -S`, with site-packages disabled. All six artifacts were produced. |
| Fresh agent exercise | A new agent used the skill without implementation context to build the requested Polish product workflow. Validation/build and the actual Inkscape static review succeeded; no blocking authoring-instruction gap was found. |
| Final independent code review | A separate reviewer checked the changed inspector, negative browser tests, preview tool, installation contract, and CI wiring. Both corruption mutations matched the real generated HTML. No blocking defect was identified; Chromium execution was not claimed. |
| Chromium | **Not run.** Playwright 1.62.0 could import, but its Chromium executable was absent. `inspect` returned exit 3 with input hashes, no measured checks/frames, and unchanged input integrity; see [actual report](verification/0.2.0-browser-not-run.json). A remote browser could not access the local preview. |
| CI | Configuration now includes schema parity, Linux/Windows Python checks, four real Chromium example inspections, missing-node/frozen-token regressions, and a pinned Skills CLI copy-install smoke test. Configuration is not an execution result; see the recorded run status below or in Actions. |

The runtime supports Python 3.10+; this local host ran 3.12.14. Other matrix
environments still require a completed CI run. The developer GIF tool used Node
24.22.3, Inkscape 1.4, and Pillow 13.0.0 (Python 3.11+); it samples production-player
states and does not prove Chromium animation behavior.

### Remaining release gates

The implementation was published as
[`54b92e1792e1894acaeecad7e8fcb4b55221fd1d`](https://github.com/dominno/animated-svg-infographics/commit/54b92e1792e1894acaeecad7e8fcb4b55221fd1d).
Its [Actions run 46266096010](https://github.com/dominno/animated-svg-infographics/actions/runs/46266096010)
finished with failure for all five jobs before any test step was recorded. The
jobs exposed no step logs. This produced no hosted unit, installer, or browser
verification result and is consistent with the previously observed account-level
runner restriction; the latest annotation text was not available through the
connector. Local results above remain separate.

Run the configured Chromium suite and inspect its actual frames, including the
SVG-as-image captures. Restore hosted runner availability if account restrictions
still prevent jobs from starting. Verify a functioning confidential security-report
channel. No tag or GitHub Release is implied by the source version `0.2.0`.
The [release policy](releases.md) and [audit follow-up](audit-followup.md) identify
these boundaries explicitly.

Build-time `validation.json` deliberately remains deterministic with browser and
visual status `not_run`. External observations are recorded here and in separate
hash-bound reports, not backfilled into those build files. Static Inkscape results
do not establish browser, assistive-technology, image-host, or factual correctness.

## Initial implementation — 2026-11-28

Verification date: **2026-11-28**. These results describe the initial implementation;
later changes should repeat the relevant checks.

| Check | Observed result |
| --- | --- |
| Python 3.12 unit/integration suite | **46 tests passed.** Includes core rules, dependency direction, port substitution, CLI behavior, deterministic files and hashes, safe replacement, copied installation, and player tests. |
| Production JavaScript | Syntax and state behavior passed in a Node DOM harness, including seeking backward and forward, playback controls, reduced motion, and localized messages. |
| Skill metadata | Skill-creator validation passed. |
| Skills CLI 1.9.0 | Discovered one skill and installed it into an isolated project for Claude Code, Codex, and Cursor. The installed launcher generated a bundle. |
| Four included scenes | All validated and produced the six expected artifacts. |
| Static rendering | Inkscape 1.4 exported process, architecture, comparison, and Polish examples. The resulting images were opened and reviewed. |
| Independent forward exercise | Created a Polish editorial workflow with a directed correction loop outside the repository. Its compatibility feedback informed fixes. |
| Chromium inspection | **Not run.** The local browser binary was unavailable. |
| GitHub CI | The workflow was triggered, but hosted jobs could not start because of an account-level runner restriction. No remote test or browser result was produced. |

The initial [GitHub Actions run](https://github.com/dominno/animated-svg-infographics/actions/runs/46181065134)
contains the infrastructure diagnostic. The workflow remains configured for
Python 3.10/3.12 on Linux, Python 3.12 on Windows, and real Chromium checks with
captured frames. Rerun it when runners are available.

## Fixes driven by observations

1. Inkscape originally rendered SVG colors as black because of CSS custom
   properties. SVG output now resolves literal colors from the shared palette.
2. Unequal card heights and narrow gaps caused long process routes and overlapping
   captions. Equal row heights and wider gaps preserve short adjacent connections.
3. CSS backwards fill exposed flow tokens before their start time. Initial token
   keyframes now keep them hidden. Actual Chromium states still need confirmation.
4. Platform newline translation could invalidate manifest byte counts and hashes.
   The file adapter now writes explicit LF newlines.

## What these checks establish

The local suite establishes the implemented data, layout, packaging, storage, and
player-state contracts. The Inkscape review establishes the appearance of the
examined static examples in that renderer. Neither establishes Chromium painting,
font measurements, animation timing in an image host, universal SVG compatibility,
or factual correctness. The example scenes are illustrative.

The generated build reports intentionally retain `browser: not_run` and
`visual_review: not_run`: external review is documented here, not backfilled into
otherwise deterministic build artifacts.
