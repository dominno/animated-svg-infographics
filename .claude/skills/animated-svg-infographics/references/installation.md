# Installation and runtime

## Install the skill

Use the [Skills CLI](https://github.com/vercel-labs/skills) from the project where
the coding agent will work. The CLI has its own Node.js requirement; the infographic
runtime itself requires Python 3.10+ and no npm packages.

```sh
npx skills add dominno/animated-svg-infographics --list
npx skills add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor
```

Add `-g` to install across projects. For an unpublished local checkout, replace the
GitHub source with its absolute directory path. The installer copies or links the
skill package; it does not install optional browser dependencies.

The repository's canonical package is
`.claude/skills/animated-svg-infographics`. Its
`.agents/skills/animated-svg-infographics` alias points to the same files.
Installers may choose different destination paths. Always resolve resources from
the installed `SKILL.md` instead of assuming the repository root or current directory.

## Run directly

Set `ASVG_SKILL_DIR` to the absolute directory containing the installed `SKILL.md`:

```sh
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" doctor --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" init --template process --output scene.json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" validate scene.json --json
python3 "$ASVG_SKILL_DIR/scripts/asvg.py" build scene.json --out infographic
```

Use a new output directory for the initial build. For intentional regeneration,
`build ... --force` only accepts a recognized managed output and preserves unrelated
files. Keep the editable source scene outside the generated directory when managing
it independently.

Core generation and validation run offline with the Python standard library.
Sources are provenance records; the renderer does not retrieve them.

## Optional browser inspection

Use a project virtual environment when installing optional packages:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
.venv/bin/python "$ASVG_SKILL_DIR/scripts/asvg.py" inspect infographic/index.html --out qa
```

On Windows, the environment's interpreter is `.venv\Scripts\python.exe`; adapt
the invocation accordingly. Browser system dependencies may also be needed on
Linux; follow the [Playwright browser installation guide](https://playwright.dev/python/docs/browsers)
for that host. Do not claim browser QA succeeded when installation or launch failed.

The browser is optional for producing SVG/HTML, but required for the automated
browser inspection command. A visual review still requires opening the resulting
frames and assessing them.

## Invocation example

Ask the coding agent to use `animated-svg-infographics` for a concrete explanation:

> Create an animated SVG showing a request moving through implementation and
> review. Include a changes loop, a static overview, and the HTML player. Use a
> light theme and identify the content as illustrative.

The skill provides an authoring and validation workflow; it does not operate a
background service or require an API key.
