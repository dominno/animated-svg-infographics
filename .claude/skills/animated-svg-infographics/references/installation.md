# Installation

From a project where you use a coding agent, with **Node.js 22.20+**:

```bash
npx skills@1.9.0 add dominno/animated-svg-infographics --skill animated-svg-infographics -a claude-code -a codex -a cursor --copy
```

The installed directory contains SKILL.md, scripts/asvg.py, reference docs, four starting templates, three custom-style scene examples, five reusable style packs and eight composition recipes. Use **Python 3.10+** for generation; the SVG/HTML path needs only its standard library. Set ASVG_SKILL_DIR to the actual installed skill directory when running the CLI directly. You may instead clone the repository.

Open your coding agent in the project and ask it to use the skill with a description of the infographic. See [prompt examples](prompts.md) and [custom SVG design](custom-svg.md).

## Optional local dependencies

```bash
python3 -m pip install playwright Pillow
python3 -m playwright install chromium
```

Playwright and Chromium enable browser inspection and media exports; Pillow is required for GIF. For MP4 and WebM additionally install FFmpeg with ffmpeg and ffprobe on PATH. No rendering API key or public GitHub Actions run is required. Missing optional dependencies must be reported honestly.

Use new destinations by default. `build --force` intentionally replaces only recognized generated bundles. Keep authoring sources separate. For export recipes see [compatibility.md](compatibility.md).
