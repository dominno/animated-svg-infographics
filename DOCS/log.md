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
