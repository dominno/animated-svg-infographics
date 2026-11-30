# Development log

## 2026-11-28 — Initial implementation

### Goal and references

Build an original, installable skill for animated SVG infographics. Use
`dominno/claude-executor-queue` as the repository-structure reference and
`omkamal/animated-diagrams-skill` as the animation-workflow reference. Apply
hexagonal architecture, SOLID, DRY, and KISS to a small working implementation.
Reviewed `dominno/se-agent-papers` notes and linked primary agentic papers;
the research guide distinguishes those findings from local engineering choices.

### Implementation decisions

- Keep the complete package in `.claude/skills/animated-svg-infographics` and
  provide `.agents/skills/animated-svg-infographics` as an alias.
- Use Python 3.10+ and its standard library for scene validation and generation.
- Keep scene models, layout, and absolute-time beats in a pure core. Inject
  renderer and artifact-store protocols into the application. Compose them in
  the CLI; keep optional browser dependencies in an adapter.
- Bound version 1 to eight nodes, twelve edges, three layouts, three themes,
  and a finite two-to-five-second sequence. Preserve complete labels or reject
  input that cannot fit. Do not silently remove information.
- Deliver a static SVG, script-free CSS-animated SVG, and self-contained HTML
  player with responsive compositions and deterministic seeking.
- Keep structural validation, browser observations, human visual review, and
  factual support as separate evidence. A source URL is not a verification result.
- Refuse existing output by default. Explicit managed replacement preserves
  unrelated files and installs the manifest last; it is not a directory-wide
  transaction.

### Verification and corrections

- Ran the stdlib unit/integration suite, including architectural import guards,
  all shipped examples, deterministic bytes/hashes, invalid input, overwrite
  behavior, independent adapters, and copied-package execution with `-I -S`.
- Executed the actual production player in a Node DOM harness for state
  reconstruction, backward seeking, controls, and reduced-motion changes. This
  does not establish real browser paint or font geometry.
- The skill-creator validator reported `Skill is valid!`.
- Skills CLI 1.9.0 discovered exactly one skill and installed it into an isolated
  project for Claude Code, Codex, and Cursor. The installed entry point generated
  a comparison bundle outside this repository.
- An independent forward exercise generated a Polish editorial workflow with
  a return edge and correctly reported missing Chromium as `not_run`.
- That exercise found an Inkscape color-compatibility failure caused by SVG CSS
  custom properties. Portable SVG styles were changed to literal values from the
  shared theme palette; the HTML theme remains centralized.
- Source review found premature CSS flow tokens before their delay. The first
  keyframe now keeps tokens hidden; the optional browser inspector checks initial,
  moving, final, backward-seek, and reduced-motion SVG states.
- Explicit LF writes keep manifest hashes consistent with output bytes on Windows.
- Static visual review found unnecessarily long routes and overlapping edge
  labels in the process example. Equal row heights and wider column gaps now
  preserve direct adjacent connections and separate their captions. Added a
  regression check and reviewed the regenerated static examples in Inkscape.
- Local Chromium installation was unavailable because the browser download was
  blocked by the execution environment. GitHub CI is configured to run Chromium
  inspection separately and retain its actual reports and screenshots.
- Published the complete repository and verified the remote Git tree matches the
  locally staged tree. The final local suite passed 46 tests. GitHub triggered CI,
  but an account-level hosted-runner restriction prevented every job from starting.
  Browser inspection remains unperformed; see `docs/verification.md` for scope.

### Remaining scope

The renderer does not verify factual claims or implement video/GIF export,
narration, arbitrary SVG import, or multi-scene video composition. Browser checks
cannot certify visual communication quality. See the current GitHub Actions run
and its evidence artifact for the remote verification outcome.

## 2026-11-28 — Animated README preview

- Added `docs/images/process-animation.gif` as the first element in the README,
  above the title, with links to the complete static overview and animated SVG.
- Sampled the existing production player's states against the included process
  scene, rasterized those SVG states with Inkscape, and encoded a shared-palette
  GIF with Pillow. This is a documentation asset, not a new runtime export command
  or evidence of Chromium inspection.
- The preview shows node reveals, connector drawing, moving flow tokens, and the
  correction loop. It starts with a complete overview and includes a reading hold.
  Output: 1120 × 640, 85 encoded frames, 6.4 seconds per loop, 214119 bytes.
- Opened decoded overview, reveal, connection, and flow frames; verified the blue
  accent survives GIF quantization and the decoded durations sum to 6.4 seconds.
- All 46 existing tests passed; `git diff --check` passed. Runtime behavior and
  its existing browser-verification status remain unchanged.

## 2026-11-28 — README installation wording

- Simplified the installation section and removed repository access prerequisites
  from the README at the user's request.
- Kept the installation commands and animated preview intact.
- Verified the edited text, ran the existing test suite, and checked the diff
  before publishing this documentation-only change.

## 2026-11-29 — Implement the council findings (0.2.0)

- Kept the existing hexagonal dependency direction and two small ports. Added
  shared bundle constants in the pure core and browser-specific acceptance rules
  beside the browser adapter; no framework or installed runtime dependency added.
- Reserved connector lanes, separated parallel paths and arrowheads, prevented
  measured label/card collisions in the reviewed cases, and made width estimates
  conservative for wide letters and Unicode. Oversized unbreakable text fails
  explicitly. Dense scenes grow vertically within the existing height contract.
- Fixed edge/label SVG ID collisions, node-to-source HTML mapping, unsafe display
  of unknown/duplicate JSON keys, invalid XML text, strict manifest-version checks,
  SVG language attributes, and Play accessible-label synchronization. Generated
  HTML now retains the full license for its bundled player/style code.
- Strengthened the inspector with complete scene-derived inventories, measured
  movement at two active times, text/title/label bounds, collision checks, standalone
  SVG and img observations, input/frame hashes, and an input-change guard. Image
  embedding captures remain separate from automatic motion measurements.
- Added the installed JSON Schema and full field/limit/default documentation,
  source-visibility and alternative-branch guidance, dense-motion review guidance,
  version-pinned installation, PowerShell/copy mode, upgrade/rollback instructions,
  support/security policies, issue/PR templates, and a gated release process.
- Added reproducible developer GIF tooling using the production player. Rebuilt
  all four documentation bundles and the first README image. The final process
  GIF is 1120 × 770, 85 frames (83 distinct), 6400 ms, 219251 bytes. Opened decoded
  overview, reveal, drawing, and pulse frames. This is not Chromium execution.
- Actual verification: Python 3.12.14 suite collected 89 tests, with 87 passing
  and 2 explicitly skipped real-browser regressions; architecture, schema, CLI,
  storage, copied-package, production-player, and inspector-rule tests passed.
  Inkscape 1.4 produced 22 static renders with zero measured label collisions,
  node-text overflows, or clipped text across 11 accepted scenes. Three oversized
  text probes were rejected. Skill metadata validation and relative links passed.
- Skills CLI 1.9.0 installed the canonical package in a fresh consuming directory
  with --copy for Codex, Claude Code, and Cursor. The installed launcher completed
  doctor, Polish init, and build under python -I -S without site-packages.
- A fresh agent completed a Polish workflow authoring task using the skill; its
  static render was reviewed. A separate final code review found no blocking
  defect in the inspector, preview tooling, browser regressions, or CI wiring.
- Chromium inspection returned not_run/exit 3 because its executable is absent.
  The remote browser could not access the local preview. No browser pass is
  asserted. CI now includes schema tests, browser corruption regressions, and a
  pinned installer smoke test, but needs actual runner execution. A confidential
  reporting route must also be verified before a supported public release.
- Published evidence and per-finding status live in docs/verification.md and
  docs/audit-followup.md. No stable tag/release is implied by the source version.

## 2026-11-29 — Pin the implementation snapshot and record hosted status

- Synced the 0.2.0 implementation to main at
  54b92e1792e1894acaeecad7e8fcb4b55221fd1d and verified the remote tree matches the
  locally staged tree. Added an exact commit installation command to releases.md.
- Actions run 46266096010 completed with failure for all five jobs before any
  test step was recorded, with no step logs. No hosted test pass is inferred.
  The latest annotation endpoint was unavailable through the connector, so the
  current report distinguishes observed job status from the earlier known
  account-level runner restriction.
- This follow-up records documentation only; it does not change runtime code,
  generated examples, or the source snapshot's verification boundaries.

## 2026-11-29 — Second-review follow-up: visual guide and opt-in GIF (0.3.0 source)

- Added six source-controlled SVG documentation illustrations with editable
  JSON models and a reproducible Node development script.
- Added deterministic Next step navigation to the standalone HTML player using
  the existing absolute-time state function. No duplicate timeline engine.
- Added an optional Playwright/Pillow adapter for GIF export from trusted generated
  HTML. Core Python remains standard-library-only. The export reports input/output
  hashes and does not imply a visual-review pass.
- Added input-boundary and opt-in Chromium GIF regression checks and CI wiring.
- Local adapter smoke: a synthetic trusted HTML player yielded a decodable
  450x160 GIF with 17 frames, using system Chromium and Pillow.
- Full installed-package unit suite and GitHub hosted CI have not yet been
  executed for this revision; 0.2.0 verification remains historical.
- Deferred user-requested larger capabilities such as custom storyboard,
  sequence/swimlane and hosted demo to docs/feature-progress.md.

## 2026-11-29 — Confirm post-publication state

- Published feature and documentation changes together in commit
  b6dcc2dbf8eac64c5d7246820dff173d6fe98bab (main).
- Verified six documentation SVGs against their JSON models by executing the
  committed source generator in a controlled filesystem harness.
- Executed the new production player JavaScript against a simulated DOM: step
  sequence 1 → 2 → 3 → 1 and repeatable backward seek passed.
- Hosted Actions run 46276311217 stopped before all five jobs executed steps.
  Full production example browser review and end-to-end repository testing are
  not claimed as passed. The release remains a development snapshot.

- Reconfirmed that all six documentation SVGs match their committed models
  byte-for-byte after correcting the architecture role map and the claim
  in the first graphic's subtitle. The architecture figure contains no
  misleading sequential dependency paths.

- Published the 0.3.1 implementation on main at 54a379a279258e283519df42c0fc64b9ad557d64.
  Verified the remote main ref and commit tree; GitHub Actions run 46280559817
  showed zero executed steps across five failing jobs.
  Added the source-pinned installation command and CI observation to docs.

## 2026-11-29 — Fourth council implementation (0.4.0 development)

- GIF export now catches deeply nested manifest/scene parsing errors at its
  adapter boundary and returns controlled SceneError diagnostics.
- Cumulative GIF centisecond frame-delay calculation replaces constant delay
  rounding; isolated tests cover fps 7/12/24/27/30.
- Core now generates up to four semantic chapters from absolute-time beats;
  HTML consumes them to drive Previous/Next and accessible stage announcements.
  Reduced-motion keeps the complete overview and disables chapter controls.
- Six documentation SVGs were regenerated in readable 390-unit portrait format,
  with word wrapping and complete alt descriptions. The separate docs renderer
  is explicitly documented as a remaining consolidation opportunity.
- Added regression tests for deep JSON, GIF drift, chapter count, bilingual
  controls and mobile SVG dimensions. Real hosted CI and browser layout tests
  remain unverified in this environment.

## 2026-11-29 — Fifth council post-implementation review

- Reviewed export robustness, animation interaction, hexagonal DRY,
  documentation accessibility and QA/open-source release readiness after
  the new 0.4.0 commit.
- Reproduced a real mutation bug: `getChapters().slice()` exposed the
  same chapter objects used internally. Returned objects now have
  independent key/time values; the isolated player regression passed.
- Updated the production player and four checked-in HTML examples with
  their generated-file manifest identities.
- Recorded further open release gates and evidence boundaries in
  `docs/council-round-5.md`. This was a review by five perspectives,
  not a claim that five separate remote agent processes executed.
- Full Python suite, actual rendered screenshots and hosted GitHub CI
  remain unverified; no stable tag or public visibility change.

- Follow-up implementation commit a3018356fa60627c37071f30c52e4b72cc367439 verified on main.
  GitHub Actions run 46286409052 completed with failure; selected jobs had
  zero executed steps and provided no verification evidence. Exact source
  pin added to releases.md.

## 2026-11-29 — Scene v2 bento implementation (0.5.0 development)

- Added pure typed Scene v2 model, deterministic bento geometry and animation
  schedules with no network/browser/filesystem dependencies in the core.
- Added independent SVG and HTML adapters composing through the existing
  renderer/storage ports; retained Scene v1 CLI and bundle interfaces.
- Wrote the bounded 7-panel fixture (214 particles / 300 links / 14 effects),
  validation/schema rules and 9 unit plus 1 real Chromium integration tests.
- Real local Chromium rendered desktop and compact frames, actual counter,
  ring and bar changes. Font/host variations remain unverified.
- Checked in all six generated demo files with exact local byte identities,
  plus the compressed looping bento GIF as the new first README image.
- Tested the developer Pillow GIF preview helper regenerated identical bytes
  from the actual full demo GIF. The optional CLI GIF export and full v1
  regression suite still require end-to-end verification.
- Existing docs process GIF remains available; this remains a development
  snapshot until hosted CI and external security/reporting gates are closed.

- Final hosted Actions observation: run 46321019147 finished with failure
  before any steps in checked Chromium and installer jobs (both step counts 0).
  No hosted matrix pass is claimed; local 10-test v2 verification is separate.


## 2026-11-30 — Scene v2 reliability, size and sparkline (0.6.0 development)

- Kept the entire author-written description visible on mobile by
  growing the compact header; removed the former substitute wording.
  Playwright confirmed the visible text ends before the first panel.
- Replaced up to 400 identical network draw-animation CSS rules with
  one scoped rule. The original 214-point/300-link fixture reduced
  animated SVG from ~118 KB to ~91 KB and HTML from ~248 KB to ~190 KB.
  Source data and point counts remain unchanged.
- Fixed staggered bar grow timing so each bar finishes within the
  declared animation interval.
- Added pure, data-validated sparkline with optional path-draw animation,
  a four-panel illustrative trend fixture, schema/editor updates and
  targeted regression tests.
- Rejects incompatible panel-level opacity animations before rendering.
  Expanded accessible HTML transcript to enumerate values and labels
  rather than only card titles.
- Local Scene v2 suite: 16/16 passed including a real Chromium test.
  Both bento and trend render/inspect in Chromium with six captured
  frames each. Full legacy v1 test matrix and hosted CI were not run
  locally due to missing private repository checkout and remain gates.


- Published Scene v2 0.6.0 implementation, regression tests, CI wiring and
  regenerated bento/trend six-file examples in commit
  `9d698ec557c74a36362346bdfacc6177f3b35e49` on `main`.
- Hosted GitHub Actions run 46322506077 failed without executing any steps
  in checked Chromium, Python 3.10 or installer jobs; no full-matrix pass.
  Pinned the immutable source commit in the release guide.


## 2026-11-30 — Calm 0.6.1 README showcase

- Replaced the previous ten-frame first README preview with a **separate**
  version-2 illustrative `bento-showcase` scene and deterministic
  source-linked browser sampling. The original bento fixture is retained.
- Twelve seconds of deliberately paced overlapping animation, with 36
  count-up states and longer per-particle reveal durations; the existing
  Core/Renderer/ArtifactStore architecture is unchanged.
- 720×446 GIF sampled at 18 target FPS from real HTML/CSS animation states.
  217 sampled positions, 200 encoded frames, 14,870ms loop including a
  400ms opening hold, 1800ms poster hold and short crossfade. Actual
  file: 1,347,012 bytes, optimized shared 96-color palette and GIF disposal=1.
- Added exact SHA-256 preview report, checked-in static/animated SVG,
  interactive HTML and editable Scene v2 source with integrity manifest.
  The preview tool delegates its input trust check to the existing GIF
  adapter; it does not duplicate animation interpolation.
- Focused local v2: 20/20 tests passed with optional real Chromium enabled.
  Separate Scene v2 inspector passed wide 1520px and compact 390px.
  Full v1/v2 hosted CI and external-host/assistive-technology checks are
  release gates and are not claimed as passed.

- Published the 0.6.1 smooth showcase implementation as 47ef0ca9b7d1a670c8db5f99572c530c1fb117c8
  on main. The 720px GIF has 200 decoded frames, 14.87s loop and ~1.35 MB size.
  GitHub Actions run 46325516891 ended with failure before any steps in checked
  Chromium and Python 3.10 jobs. Source pin added to releases.md; full
  hosted verification and public-release gates remain open.

## 2026-11-30 — Aurora visual redesign (0.7.0 development)

- Responded to review that the advanced README infographic lacked visual appeal.
- Added opt-in `aurora` theme to the pure v2 validator and versioned JSON Schema; prior editorial/dark scenes remain unchanged.
- Redesigned the seven-panel showcase using self-contained gradients, subtle glows, numbered header chips and color-coded data without user-supplied scripts or external image/font assets.
- Preserved the exact seven panels, 214 generated points, 300 links, and 12-second animation; removed misleading hardcoded header metrics by deriving them from source data.
- Inspected wide and compact frames with Chromium, fixed subtitle/branding overlaps, and recorded a passing Scene v2 inspector result with six frames and no reported JavaScript errors or blocked requests.
- Kept 18 FPS and 200 decoded GIF frames. Improved GIF color fidelity with a single reserved-accent palette rather than desaturating the animation to save bytes; final preview 720×446, 14.87 seconds, 2,726,435 bytes.
- Local focused tests collected 25 cases: 24 passed, 1 skipped browser opt-in. Complete hosted CI matrix remains a release gate. Kept first README image as GIF and main README focused on usage rather than change history.

- Aurora implementation commit a37e38dc82f1afed11ec7e7b6628946c1484a222 verified on main. README
  points to the exact new 2,726,435-byte GIF and updated SVG/HTML artifacts.
  Hosted workflow 46327790491 failed before any executable steps in checked
  Chromium and installer jobs; no hosted verification pass claimed.
