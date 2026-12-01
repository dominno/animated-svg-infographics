# Output compatibility

| Output | Use it for | Notes |
| --- | --- | --- |
| `static.svg` | Documentation, diagrams, print, motion-free fallback | Complete vector overview |
| `animated.svg` | Embedding an SVG animation | Self-contained CSS, no scripts or external requests. Loop scenes repeat; finite tracks finish. Actual embedding support varies. |
| `index.html` | Local browser playback and review | Responsive desktop/mobile views, play/pause, seek, accessible descriptions. Loop scenes autoplay unless reduced motion is enabled. No server required. |
| `scene.json` | Editing and rebuilding | Declarative source including custom style/motifs |
| `manifest.json` | Bundle identity | SHA-256 hashes and sizes |
| `validation.json` | Verification | Structural outcome and independent browser, visual, factual statuses |
| GIF | Animated preview in image-oriented destinations | Requires Playwright, Chromium and Pillow; limited palette |
| MP4 | Video platforms and presentations | Requires Playwright, Chromium and FFmpeg/ffprobe; H.264, no audio |
| WebM | Web video | Same optional tools; VP9, no audio |
| PNG | Static image or sampled animation frame | Playwright and Chromium; wide/compact variant, optional --time |

The generated bundle contains the first six files. PNG, GIF, MP4 and WebM are optional separate exports. PNG and video exports support wide/compact; GIF supports wide. The export path requires the original, unmodified player, scene and manifest; arbitrary HTML is rejected before Chromium starts. Keep the editable source and generated bundle together.

For loop MP4 use `--hold 0` and a frame count that covers a whole cycle (12 seconds at 30 FPS = 360 frames). MP4 does not itself enforce repeat playback. For a GIF or finite video, choose a suitable final hold. Check support on your publication destination; do not promise autoplay or looping on a third-party platform.

Browser inspection samples actual frames and behavior, but it does not automatically certify readability or source accuracy. Unperformed checks are `not_run` / `not_verified`. No hosted render service or public GitHub Actions export is required.
