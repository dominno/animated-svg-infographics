# Installation

Use a local project with **Node.js 22.20+** for `npx skills` and **Python 3.10+** for infographic generation.

```bash
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor --copy
```

The installed skill directory contains `SKILL.md`, `scripts/asvg.py`, reference docs and example scenes. Set `ASVG_SKILL_DIR` to that directory when running the CLI directly. You can also clone the repository and run the same CLI without an AI agent. The SVG/HTML generation path uses Python's standard library only.

For optional browser inspection and GIF output, install Playwright + Chromium; GIF output also needs Pillow:

```bash
python3 -m pip install playwright Pillow
python3 -m playwright install chromium
```

Missing browser dependencies must be reported as `not_run`, not `passed`. `build` refuses to overwrite an existing destination; add `--force` only to intentionally replace a managed generated bundle. Keep source scene files outside the generated output folder.
