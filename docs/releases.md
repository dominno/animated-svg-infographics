# Versions, source snapshots, and releases

The current implementation identifies itself as **0.7.0**. **Input scene formats
1 and 2** are supported; the generated **bundle manifest format remains 1**.
These contracts are versioned separately from the generator version.
A version string in source is not evidence that a GitHub Release, tag, or successful
CI run exists. Consult the actual [releases](https://github.com/dominno/animated-svg-infographics/releases)
and [verification record](verification.md).

## 0.7.0 — Aurora visual showcase (development snapshot)

- Adds an opt-in `aurora` theme for rich Scene v2 infographics. No changes to the Scene v1 contract or the two runtime ports.
- Redesigns the advanced showcase with layered dark cards, branded gradient accents, vivid charts, a network legend, and mobile-readable typography.
- Rebuilds the 12-second animated SVG, static SVG, responsive HTML, and the 200-frame looping README GIF from the editable showcase scene.
- GIF quality now preserves saturated accent colors using a shared palette with reserved brand swatches; the 720×446 GIF is about 2.73 MB.
- Includes focused regression tests and real Chromium desktop/mobile inspection. Full hosted release gates remain pending; this is not a tagged stable release. See [visual verification](verification-0.7.0.md).

## 0.6.1 — slower, smoother advanced README preview (development snapshot)

- Adds a 12-second seven-panel `bento-showcase` authoring template,
  keeping the original bento and trend examples available.
- Network particles now reveal over longer individual intervals;
  count-up uses 36 discrete intermediate states instead of 10.
- New first README GIF: 720 × 446 px, 18 target FPS, 200 encoded frames,
  14.87 s loop including deliberate reading holds and a gentle crossfade;
  only 1.35 MB due to optimized delta frames.
- Provides source-matched HTML, SVG, static fallback and GIF metadata with
  regression checks. Scene v1 and v2 formats remain unchanged.
- Development only: full hosted CI/legacy matrix and external-host visual
  checks remain release gates. See [0.6.1 verification](verification-0.6.1.md).

## 0.6.0 — Sparkline and scene-data fidelity (development snapshot)

- Adds a data-only `sparkline` panel with CSS path-draw animation and a
  four-panel illustrative trend fixture.
- Retains full authored descriptions on narrow SVG canvases; improves HTML
  accessible transcripts with values for each panel type.
- Reduces repeated CSS rules for network links; fixes staggered bar grow
  animation end times; rejects conflicting panel-level opacity animations.
- Tested the v2 and trend examples locally in Chromium; full v1 matrix and
  hosted CI remain release gates. The 0.5.0 GIF/HTML examples are historical
  artifacts until regenerated and reviewed.

## 0.5.0 — Scene v2 rich bento infographics (development snapshot)

- New version-2 scene contract: bounded multicolumn panels, typed chart and
  network elements, explicit overlapping CSS animation schedules.
- Portable animated SVG, static SVG and responsive HTML with shared
  deterministic timeline, plus browser inspection and optional GIF conversion.
- New seven-panel illustrative sample, Schema Draft 2020-12 and regression
  cases. Scene v1 and its bundle format remain supported.
- This is source development, not a tagged public/stable release. See
  [verification-0.5.0.md](verification-0.5.0.md) before publishing.

## 0.4.0 — narrative navigation and mobile documentation (development snapshot)

- Core-owned narrative chapters replace per-beat microsteps in HTML controls.
- Reader can navigate Previous/Next with localized stage announcement.
- Six documentation SVGs now use 390-unit portrait canvases and wrapped text.
- GIF frame delays use cumulative centisecond rounding rather than fixed
  per-frame delays; deeply nested JSON becomes a controlled error.
- This is not a tagged stable release. Full Python/Chromium/hosted CI and
  visual reviews are still required.

## 0.3.1 — development security and documentation hardening

- GIF export now requires the original generated `index.html`, `scene.json`,
  and `manifest.json`, with valid content hashes and byte-for-byte regeneration
  by the installed renderer **before** running Chromium.
- Export checks actual decoded GIF timing/frame counts, blocks external
  requests, detects JavaScript errors, and limits aggregate frame pixels.
- The SVG architecture overview no longer suggests an incorrect execution
  chain; precise dependency arrows remain in the Mermaid graph.
- Added regressions for a modified player with a forged matching manifest hash,
  a missing manifest, malformed export paths, and role-map semantics.
- These are development changes, not a signed release or proof of full CI.
  See [third critical review](council-round-3.md) and
  [verification](verification.md).

## 0.3.0 — development source, not a tagged release

- Visual documentation now includes six standalone SVG explainers and editable
  JSON models under [docs/diagrams](diagrams/README.md).
- HTML adds `Next step` navigation over absolute-time beat endpoints.
- Optional `asvg.py export ... --format gif` uses Chromium/Playwright and Pillow.
  It is independent of the installed standard-library generation path.
- See the [verification record](verification.md); no stable tag or claim of
  completed hosted CI is implied.

## Source snapshots

The Scene v2 implementation was introduced in
[`66994e07c73390025c5fbff993fc9f2758b85ee0`](https://github.com/dominno/animated-svg-infographics/commit/66994e07c73390025c5fbff993fc9f2758b85ee0).
The checked-in SVG/HTML example and current README preview are subsequent
documentation commits. These source commits remain development snapshots,
not tagged/stable releases.



| Generator | Immutable source commit | Verification status |
| --- | --- | --- |
| `0.7.0` | [`a37e38dc82f1afed11ec7e7b6628946c1484a222`](https://github.com/dominno/animated-svg-infographics/commit/a37e38dc82f1afed11ec7e7b6628946c1484a222) | New Aurora visual sample and 200-frame 720×446 GIF; 24 local focused tests passed, 1 skipped, 6 Chromium inspection frames passed. Hosted CI unverified. |
| `0.6.1` | [`47ef0ca9b7d1a670c8db5f99572c530c1fb117c8`](https://github.com/dominno/animated-svg-infographics/commit/47ef0ca9b7d1a670c8db5f99572c530c1fb117c8) | New 720×446 GIF: 200 encoded frames and 14.87 s loop. Focused 20/20 Scene v2 tests passed locally with Chromium. Complete hosted v1/v2 matrix remains open. |
| `0.6.0` | [`9d698ec557c74a36362346bdfacc6177f3b35e49`](https://github.com/dominno/animated-svg-infographics/commit/9d698ec557c74a36362346bdfacc6177f3b35e49) | 16/16 local v2 tests passed, including Chromium; bento and trend inspect passed. Full v1/hosted CI and GIF adapter release gates remain open. |
| `0.5.0` | [`82a854933b448928b66db897edf6c00389281be6`](https://github.com/dominno/animated-svg-infographics/commit/82a854933b448928b66db897edf6c00389281be6) | Scene v2: 9 Python checks and 1 real Chromium integration passed locally. Full legacy suite and hosted CI still pending; sample SVG/HTML and GIF are included. |
| `0.4.0` | [`a3018356fa60627c37071f30c52e4b72cc367439`](https://github.com/dominno/animated-svg-infographics/commit/a3018356fa60627c37071f30c52e4b72cc367439) | Cumulative GIF timing and four-stage player checks passed in isolation; defensive chapter snapshots checked. Full Python/browser/CI release gates remain open. |
| `0.3.1` | [`54a379a279258e283519df42c0fc64b9ad557d64`](https://github.com/dominno/animated-svg-infographics/commit/54a379a279258e283519df42c0fc64b9ad557d64) | Isolated GIF smoke and negative trust checks passed; six SVG docs reproduce from models. Complete repository test suite and hosted Chromium/CI matrix remain open. |
| `0.3.0` | [`b6dcc2dbf8eac64c5d7246820dff173d6fe98bab`](https://github.com/dominno/animated-svg-infographics/commit/b6dcc2dbf8eac64c5d7246820dff173d6fe98bab) | Documentation SVG model reproduction and isolated player-step simulation passed. GIF adapter successfully exported a synthetic HTML example locally. Complete package and Chromium example matrix remain unverified. |
| `0.2.0` | [`54b92e1792e1894acaeecad7e8fcb4b55221fd1d`](https://github.com/dominno/animated-svg-infographics/commit/54b92e1792e1894acaeecad7e8fcb4b55221fd1d) | 87 local tests passed, 2 browser tests skipped; static rendering and copied installation passed. Chromium and hosted matrix execution remain release gates. |

Install the current implementation snapshot:

```sh
npx skills@1.9.0 add dominno/animated-svg-infographics@a37e38dc82f1afed11ec7e7b6628946c1484a222 --skill animated-svg-infographics -a codex -a claude-code --copy
```

The previous `0.3.1` source revision remains available for rollback.

For the older 0.2.0 snapshot, the command below remains available; see the table for the 0.3.0 commit:


```sh
npx skills@1.9.0 add dominno/animated-svg-infographics@54b92e1792e1894acaeecad7e8fcb4b55221fd1d --skill animated-svg-infographics -a codex -a claude-code --copy
```

This pins both installer and source. The snapshot is not a stable release tag.
Later documentation-only commits can record verification without changing the
implementation installed by this command.

Use the full commit recorded with a verification report when reproducing a build.
The documentation install command follows the repository's default branch; the
installer version is pinned independently. To pin the source too:

```sh
npx skills@1.9.0 add dominno/animated-svg-infographics@FULL_COMMIT_SHA --skill animated-svg-infographics -a codex
```

Replace the placeholder with the reviewed full commit. A follow-up documentation
entry can identify an implementation commit without requiring a self-referential
commit hash inside that commit. Preserve the generated manifest and the inspector
report to identify the resulting artifact bytes.

## Version policy

Use `0.x.y` while the interface is evolving. A patch fixes defects or documentation
without deliberately changing accepted scene semantics. A minor version introduces
features or deliberate compatibility changes, documented with migration notes.
Do not promise stable geometry or byte-identical output across generator versions.
Scene and manifest format changes need explicit migration/compatibility decisions;
never make `--force` silently rewrite an unknown bundle format.

Source revision, Python/font environment, and dependency versions matter for
rendered appearance. Core generation has no third-party runtime dependency.
Optional developer dependencies are pinned in `requirements-dev.txt`; the
[GIF method](preview.md) records renderer/tool versions and input hashes.

## Release procedure

1. Review the diff for hexagonal dependency direction, SOLID, DRY, and KISS.
   Keep core logic pure and optional browser/export tooling at the boundaries.
2. Update the generator version, release notes, and affected authoring references.
   Explain compatibility changes and migrations.
3. Run the unit/contract/schema suite and copied-package checks on the supported
   Python/OS matrix. Run `git diff --check`.
4. Build and inspect all four examples in Chromium. Review wide/compact, static,
   intermediate, final, reduced-motion, and image-embedding frames. Exercise
   backward seek, controls, missing targets, and a frozen flow token.
5. Rebuild the README GIF and verify its decoded frames. Record the source commit,
   tools, exact outcomes, and any unavailable checks in `verification.md` and
   `DOCS/log.md`. Do not mark an unavailable check passed.
6. Smoke-test installation with the pinned Skills CLI in an empty project,
   including copy mode. Verify a working confidential security reporting route.
7. Only after these gates pass, create the matching immutable `vX.Y.Z` tag and
   GitHub Release on the reviewed commit. Publish concise changes, migration
   notes, verification evidence, and known limitations. Never move a published tag.

When a required gate is unavailable, deliver a documented development snapshot;
do not label it a fully verified stable release. GitHub Actions jobs that never
start do not validate code. Fix the runner/account restriction separately from
code defects, then rerun the exact commit.

## Update and rollback

See [installation](../.claude/skills/animated-svg-infographics/references/installation.md)
for exact commands. Save the old full commit, review changes, install the new
revision, and build into a fresh directory. Roll back by reinstalling the prior
commit with the same agents/scope and rebuilding the scene. Input files remain
under user control; restore them from their own version history if required.
