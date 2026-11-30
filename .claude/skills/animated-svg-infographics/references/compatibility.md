# Output compatibility

- **`static.svg`:** complete overview for documentation or destinations that cannot animate.
- **`animated.svg`:** self-contained CSS SVG animation (no scripts or external requests). Check the actual embedding destination because support and playback policies differ.
- **`index.html`:** standalone responsive player with controls, seeking and accessible text descriptions. Open locally; it does not need a web server.
- **`scene.json`:** editable source; keep it with the manifest for later changes or GIF export.
- **`manifest.json`:** artifact identities (SHA-256 hashes and sizes).
- **`validation.json`:** structural validation and explicit statuses for browser, visual and factual checks. Unperformed checks are `not_run` / `not_verified`.

Optional browser inspection captures frames and behavior, but it does not automatically certify readability or source accuracy. GIF requires the original, unmodified generated player, scene and manifest; arbitrary HTML is rejected before Chromium starts.
