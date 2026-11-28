# Initial verification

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
