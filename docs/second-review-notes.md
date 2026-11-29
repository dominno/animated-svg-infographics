## Second review follow-up — 2026-11-29

- Added six standalone documentation SVG illustrations describing the system, with
  editable models and a deterministic Node developer generator. They do not replace
  Python production rendering or the Mermaid dependency graph.
- Implemented Next step in HTML using the existing absolute-time state function.
  This is guided timeline navigation, **not** conditional execution or a custom storyboard.
- Added an opt-in GIF export adapter using Chromium/Playwright and Pillow. The core
  generator remains standard-library-only. The export accepts trusted generated HTML.
- Added source-level and opt-in browser tests for the new features; full CI and actual
  browser inspection remain separate verification gates.
- Full roadmap and deferred features: [feature-progress](feature-progress.md).
