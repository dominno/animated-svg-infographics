# Installation, CLI, and upgrades


Optional GIF export is a separate capability: use Python 3.11+ with Pillow,
Playwright, and Chromium, and run `asvg.py export <generated-index.html>
--format gif --out preview.gif`. The basic skill requires only Python 3.10+.
The GIF exporter accepts trusted generated HTML, not arbitrary websites.

## Install the skill

The documented installer is [Skills CLI 1.9.0](https://github.com/vercel-labs/skills/tree/v1.9.0),
which requires **Node.js 22.20+**. The infographic runtime requires **Python 3.10+**.
Generation and validation use Python's standard library; Node is for installation
and selected developer checks, not for generating an infographic.

From the project where the coding agent will work:

```sh
npx skills@1.9.0 add dominno/animated-svg-infographics --list
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor
```

Select only the agents you use; add `-g` for user-wide installation. The installer
has its own network requirements. It does not install Python or browser packages.
Its options and source formats are documented in the
[versioned CLI reference](https://github.com/vercel-labs/skills/blob/v1.9.0/docs/commands.md).

The canonical package is `.claude/skills/animated-svg-infographics`. In this
repository, `.agents/skills/animated-svg-infographics` is an alias to that package.
Resolve resources relative to the installed `SKILL.md`, not the current directory.

### Windows and environments without symlinks

Use the installer's copy mode:

```powershell
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a codex -a claude-code --copy
```

A Git checkout made with `core.symlinks=false` can contain a plain text alias file
instead of the `.agents` directory. Opening that checkout alone does not establish
Codex discovery. Install from the canonical directory into the consuming project:

```powershell
$SkillSource = (Resolve-Path "C:\src\animated-svg-infographics\.claude\skills\animated-svg-infographics").Path
npx skills@1.9.0 add $SkillSource --skill animated-svg-infographics -a codex --copy
```

Replace the example source path with your checkout. Do not duplicate source code
inside the repository to repair an installation alias.

## Pin a source revision, update, or roll back

Pinning the installer does not pin the skill source. See the repository's
`docs/releases.md` for recorded source snapshots and their verification status.
Skills CLI 1.9.0 accepts a tag or full commit in the source:

```sh
npx skills@1.9.0 add dominno/animated-svg-infographics@FULL_COMMIT_SHA --skill animated-svg-infographics -a codex
```

Replace `FULL_COMMIT_SHA` with the full reviewed commit, rather than using this
placeholder literally. Commit the project's `skills-lock.json` if your workflow
tracks installed skills. Keep locally edited scene files outside the installed
package. Before upgrading, save the installed revision and any deliberate edits.

For an intentional moving-source update:

```sh
npx skills@1.9.0 check
npx skills@1.9.0 update animated-svg-infographics -p
```

Check the diff and rebuild into a fresh output directory. To roll back, repeat
`add` with the prior full commit and the same agents/scope/copy choice. Run
`doctor`, validate a saved scene, and inspect its rebuilt output. A source rollback
does not undo changes made to independently maintained scenes or generated bundles.

## Run directly

For a repository checkout on a POSIX shell:

```sh
ASVG_SKILL_DIR="$PWD/.claude/skills/animated-svg-infographics"
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" --version
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template process --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

For PowerShell from the repository root:

```powershell
$AsvgSkillDir = (Resolve-Path ".claude/skills/animated-svg-infographics").Path
py -3 "$AsvgSkillDir/scripts/asvg.py" doctor --json
py -3 "$AsvgSkillDir/scripts/asvg.py" init --template process --output scene.json
py -3 "$AsvgSkillDir/scripts/asvg.py" validate scene.json --json
py -3 "$AsvgSkillDir/scripts/asvg.py" build scene.json --out infographic
```

For an installed package, substitute its actual absolute directory. The templates
are `process`, `architecture`, `comparison`, and `polish`. `init` refuses an
existing scene file. `build` refuses an existing destination by default.

Intentional regeneration uses `build ... --force`. It requires a recognized
managed manifest with integer `format_version: 1`, preserves unrelated files,
and refuses an incompatible/unknown format. Keep your independently maintained
input scene outside the output directory. Replacing an existing bundle is
per-file atomic with the manifest written last, not a transactional directory
swap; do not read it concurrently while regenerating.

### CLI results and exit codes

| Result | Exit code | Output |
| --- | --- | --- |
| Successful command / inspection passed | `0` | Command result on stdout. |
| Invalid input/arguments, unsafe output, I/O error, or inspection failed | `2` | Command errors on stderr; completed inspector failures also have a JSON report. |
| Browser inspection unavailable | `3` | JSON report with `status: "not_run"` and reason. |

`validate --json` and `doctor --json` produce JSON **on success**; parse/validation
errors remain diagnostic text on stderr and leave stdout empty. `build` and a
completed `inspect` print JSON. Check the exit code before parsing stdout. An
argument error can include argparse usage text. Paths may contain spaces; quote
them as shown.

`doctor` checks whether the Playwright Python package is importable; it does not
launch Chromium or prove a browser is installed. `inspect` performs that check.
No command installs packages or downloads browsers automatically.

## Optional browser inspection

Use a project virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright==1.62.0
.venv/bin/python -m playwright install chromium
.venv/bin/python "$ASVG_SKILL_DIR/scripts/asvg.py" inspect infographic/index.html --out qa
```

PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install playwright==1.62.0
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe "$AsvgSkillDir/scripts/asvg.py" inspect infographic/index.html --out qa
```

Keep the Playwright package and its downloaded browser matched. Linux may also
need browser system dependencies; follow the
[official browser installation guide](https://playwright.dev/python/docs/browsers).
Do not claim browser QA passed when installation or launch failed.

Inspect the complete generated bundle: `index.html`, `animated.svg`, `scene.json`,
and `manifest.json` identify the inputs. Use a fresh QA directory for every run.
Keep `browser-report.json` with the bundle whose SHA-256 hashes it records. Changes
require a new inspection. Build-time `validation.json` remains a separate,
deterministic structural record.

The inspector checks browser behavior and records evidence; a visual review
requires opening the frames. See [compatibility](compatibility.md). Core generation
works offline, source URLs are never fetched, and no API key is needed.


### Exported GIF trust boundary

Use `asvg.py export OUT/index.html --format gif --out preview.gif` only with
a **complete generated bundle**, including its `scene.json` and
`manifest.json`. The current renderer re-creates the HTML from the scene
and verifies byte equality; this intentionally rejects old or edited player
HTML. Rebuild the scene after upgrading the skill. The exporter does not
accept arbitrary HTML pages and does not provide a secure sandbox for them.
GIF conversion is an optional dependency; ordinary SVG generation requires
only the standard library.
