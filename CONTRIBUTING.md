# Contributing

Start with [AGENTS.md](AGENTS.md), the [architecture guide](docs/architecture.md),
and the [implementation contract](docs/implementation-contract.md). Changes should
preserve readable outputs, truthful verification records, and the ability to run
the installed skill independently of the repository.

## Scene v2 development

Scene v2 is a separate pure domain model under `core/v2_scene.py`, composed
with the same existing renderer and storage ports. Add typed visual elements
and data validation to that domain, and output-only HTML/SVG behavior to
`adapters/v2_svg.py`. Do not add a second CLI, duplicate animation
interpolation in JavaScript, or make the standard-library build depend
on Chromium/Pillow. Use `assets/examples/bento.json` and `assets/examples/trend.json` fixtures
with `tests/test_v2.py` and `tests/test_enhancements.py` for regression
coverage. If adding another panel type, update the installed JSON Schema,
the typed core validator, the SVG adapter, both layout variants and a real
browser rendering test. Reject animation effects that would silently
overwrite one another. Optional browser integration:

```sh
ASVG_V2_BROWSER_TESTS=1 python -m unittest tests.test_v2.BentoBrowserTests -v
```

## Local setup

Use Python 3.10 or newer. The installed generation runtime has no third-party
Python dependencies. From the repository root:

```sh
ASVG_SKILL_DIR="$PWD/.claude/skills/animated-svg-infographics"
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 -m unittest discover -s tests -v
```

Some player contract checks use Node.js when available and report a skip when it
is unavailable. That harness tests interaction state, not browser paint. Real
browser measurements use the optional Playwright adapter.

For the complete developer suite, install the pinned optional dependencies in a
virtual environment with `python -m pip install -r requirements-dev.txt`.
JSON Schema parity checks report a skip without `jsonschema`; real browser
regressions are opt-in and additionally require the matching Chromium binary.
The generation CLI remains usable with the Python standard library alone.

## Put changes in the owning layer

| Change | Primary location |
| --- | --- |
| Agent instructions and task workflow | `.claude/skills/animated-svg-infographics/SKILL.md` |
| Authoring knowledge and compatibility | The skill's `references/` directory |
| Scene constraints, layout, and timeline | `scripts/animated_svg/core/` inside the skill |
| Replaceable capabilities | `scripts/animated_svg/port/` inside the skill |
| Bundle orchestration | `scripts/animated_svg/application/` inside the skill |
| Rendering, persistence, and inspection | `scripts/animated_svg/adapters/` inside the skill |
| Runtime wiring and arguments | `scripts/animated_svg/cli/` inside the skill |
| Player behavior and appearance | The skill's `assets/player.js` and `assets/player.css` |
| Regression cases | Repository `tests/` and the skill's illustrative examples |

Keep all installed resources under the canonical `.claude` skill directory. The
`.agents` path is an alias. Do not create a second implementation or make a script
depend on the caller's working directory.

Keep core operations deterministic and free of filesystem, network, browser, and
CLI dependencies. Application code depends on core values and ports. The CLI
wires adapters. Add a small abstraction when an actual boundary needs it; preserve
simple functions for local calculations.

## Make a focused change

Describe the concrete problem and the resulting behavior. For a bug, retain a
minimal scene or observation that reproduces it. For a new capability, update the
schema, implementation, examples, and documentation that define its contract.

Add a regression check when it protects a real behavior: an invalid input that
was accepted, a reversed edge, clipped text, stale state after seeking, lost
content, an unsafe overwrite, or an import crossing the architecture boundary.
Avoid tests that merely repeat implementation details.

Preserve required labels, relationships, numbers, units, and qualifications. Keep
fixture content illustrative unless it is explicitly supplied or sourced. A
source ID or URL must never cause a factual claim to be reported as automatically
verified.

## Verify the affected behavior

Before committing, run the required repository checks:

```sh
python3 -m unittest discover -s tests -v
git diff --check
```

For an authoring or renderer change, validate and build a representative example:

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate "$ASVG_SKILL_DIR/assets/examples/process.json" --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build "$ASVG_SKILL_DIR/assets/examples/process.json" --out out/contribution
```

Use a new destination or intentionally regenerate a managed bundle with `--force`.
Include the comparison and Polish fixtures when the changed behavior affects
peer layouts or text wrapping. Keep the affected checks proportional to the risk.

When browser inspection is available:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright==1.62.0
.venv/bin/python -m playwright install chromium
.venv/bin/python "$ASVG_SKILL_DIR/scripts/asvg.py" inspect out/contribution/index.html --out qa/contribution
```

Read `browser-report.json` and inspect the saved images. Check the static overview,
arrow directions, feedback routes, wide and compact text, transitions, final state,
and reduced motion. Exercise play/pause and seek backward and forward. State which
checks actually ran; a missing dependency or uninspected screenshot is not a pass.
Reports include the captured input hashes, inspector version, frame hashes, and a
final input-integrity check. Keep them with the exact bundle inspected.

Run the two real-browser negative regressions after installing Chromium:

```sh
ASVG_BROWSER_TESTS=1 .venv/bin/python -m unittest tests.test_browser_integration -v
```

These remove an expected node and freeze a visible pulse in generated HTML; the
inspector must reject both. They are skipped in the default stdlib-only suite.

The [manual evaluation cases](.claude/skills/animated-svg-infographics/assets/evaluations.json)
cover representative agent tasks and failure handling. They are a review checklist,
not an executable benchmark or a claim of model quality.

## Review and provenance

Follow the skill's default budget of up to two repair passes for infographic
authoring. Record the concrete defect, affected element, observed evidence,
correction, and follow-up check. Stop early when the required checks pass; report
unresolved failures when the budget or useful evidence is exhausted. Development
of a broader feature can have its own explicit scope and acceptance criteria.

Keep machine validation, browser observations, visual judgment, and source support
separate. Never weaken a requirement to manufacture success. When changing
research-based guidance, identify the primary source, supported finding, relevant
limitation, and local adaptation in the
[research guide](.claude/skills/animated-svg-infographics/references/agentic-principles.md).

## Prepare a pull request

Explain why the change is needed, what changes for the user, and how it was
verified. Include the smallest useful scene, report, or frame evidence. Describe
unavailable checks and known limitations plainly. Record development and actual
verification in `DOCS/log.md` as required by `AGENTS.md`.

Keep credentials, unrelated private project information, and transient local
outputs out of contributions. Generated documentation examples should have an
editable source and be regenerated from it. Preserve license notices when adding
third-party material and identify its origin.

The README GIF has a [documented rebuild command](docs/preview.md). For versions,
release gates, and rollback, see [releases](docs/releases.md). Use
[support](SUPPORT.md) for ordinary questions and [the security policy](SECURITY.md)
for sensitive reports. Contributions are distributed under this repository's MIT
license; retain required notices and do not submit material you cannot license.
