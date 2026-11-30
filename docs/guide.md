# User guide

Animated SVG Infographics turns an editable JSON **scene** into a responsive HTML player, a self-contained SVG animation and a complete static overview.

## Choose an example

Start with the [Aurora showcase](examples/bento-showcase/) for a colorful multi-panel infographic or the [trend dashboard](examples/trend/) for a compact chart-based composition. Or browse the [complete gallery](examples/README.md) with ten additional use cases. Build all examples using `python tools/build_examples.py` and open `out/examples/index.html`. All example values are fictional.

## Living diagrams / continuous motion

Use `init --template living-workflow` (the default) for process and architecture diagrams. Set `playback: "loop"`, panel type `flow`, and `animations: []`. All labels and arrows stay visible. Node shapes: card, circle, diamond. Node motion: spin, pulse, blink (gentle brightness change), float, none. Edge motion: flow (moving dashes), packet (moving impulse), pulse, none. Built-in vector pictograms use the icon enum. The `cycles` field sets the whole number of cycles per scene duration, with a minimum one-second period. `col` and `row` specify desktop positions; `mobile_col` and `mobile_row` specify a two-column compact diagram. Nodes and edges are typed data, never executable code. Finite reveal tracks remain available in the original templates; they cannot be mixed into a continuous loop.

The routing engine tries direct and orthogonal routes around unrelated node bounds; change the layout when no route fits. General edge-crossing elimination and arbitrary SVG imports are not supported. Review both layouts visually.

## Create your infographic

```bash
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py init --template living-workflow --output scene.json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py validate scene.json --json
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py build scene.json --out output
```

Edit `scene.json` to adjust the title, panels, layout, values, colors and animation times. The editor [JSON Schema](../.claude/skills/animated-svg-infographics/assets/scene.schema.json) helps with field completion; the CLI validator is authoritative. The internal `version` field identifies the input format — you do not need to choose between different scene engines.

The layout supports up to 12 bounded panels, with a separate mobile arrangement. Supported panels are `network`, `bars`, `donut`, `counter`, `progress`, `tiles`, `list`, `text` and `sparkline`. Motion effects include `fade`, `rise`, `pulse`, `stagger`, `draw`, `grow` and `count-up`. The timeline is finite (2–12 seconds); effects can overlap when they animate different properties.

Themes: `aurora` (high-contrast colorful), `editorial` and `dark`. Always preserve the meaning of labels and numbers. Generated graphics do not retrieve or verify their underlying facts.

## Preview and share

Open `output/index.html` for play/pause, seeking, accessible panel descriptions and the responsive layout. Use `output/animated.svg` where CSS SVG animations are supported, and `output/static.svg` as a complete motion-free fallback. Reduced-motion preferences preserve the overview.

Use a new output directory by default. To intentionally rebuild a recognized bundle, add `--force`.

## Inspect with Chromium (optional)

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py inspect output/index.html --out qa
```

The inspector samples desktop/mobile states, checks element inventories and captures frames. A build records browser and visual review as `not_run` until those checks actually happen. Open and inspect the captured frames; a successful browser run is not automatic human visual approval.

## Export GIF (optional)

```bash
python3 -m pip install playwright Pillow
python3 -m playwright install chromium
python3 .claude/skills/animated-svg-infographics/scripts/asvg.py export output/index.html --format gif --out infographic.gif --fps 12 --width 960
```

GIF conversion accepts a complete, unmodified generated bundle containing `index.html`, `scene.json` and `manifest.json`. It verifies their identities and regenerates the player before executing code in Chromium. The exported GIF is a sampled preview; inspect the finished result and choose a suitable width/FPS for the publishing destination.

## Export MP4 (optional)

Install Playwright, Chromium and FFmpeg (`ffmpeg` and `ffprobe` on PATH, for example `brew install ffmpeg` on macOS).

```bash
python -m pip install playwright
python -m playwright install chromium
python .claude/skills/animated-svg-infographics/scripts/asvg.py export output/index.html --format mp4 --out infographic.mp4
```

Defaults: H.264, 30 FPS, up to 1280 pixels wide, yuv420p, fast start, no audio, and a one-second final hold. Full-color frames are sampled from the trusted player directly, without conversion through GIF. The exporter checks the stream with ffprobe. Use `--fps`, `--width`, `--hold` and `--force` to customize. Inspect the result visually before publication.

## Limits

Infographics are locally rendered and self-contained. Arbitrary SVG code, downloaded fonts/logos, external script injection, and narration are not supported. Data validation does not independently confirm the truth of source material. For implementation details, see [how it works](architecture.md).

For looping MP4 use `--hold 0` with a whole number of frames per cycle (12 seconds at 30 FPS = 360 frames). MP4 repeat playback is controlled by the viewing application.
