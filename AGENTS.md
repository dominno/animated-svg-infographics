# Development instructions

Use Python 3.10+ standard library for the installed runtime. Optional Playwright belongs at the browser adapter boundary. Keep all installed resources under `.claude/skills/animated-svg-infographics`; `.agents/skills/animated-svg-infographics` is an alias, not a second implementation.

Keep domain models, scene validation, layout, and timeline logic pure. Ports depend only on domain values; application use cases depend on core and ports; adapters implement ports; CLI composes concrete adapters. Do not import the CLI or adapters into the core or application.

Use SOLID where it improves these boundaries, reuse scene geometry across outputs, and prefer small functions over speculative frameworks. Test observable behavior and regression risks. Run `python3 -m unittest discover -s tests -v` and `git diff --check` before committing. Run optional browser checks when Chromium is available and report unavailable checks honestly.

Preserve factual sources and distinguish structural validation, browser checks, and visual review. Do not weaken a test, fabricate observations, or infer citation support from a URL being present. Keep research claims separate from local engineering adaptations.

Document development and actual verification in `DOCS/log.md`. Do not add unrelated private project names, user data, credentials, external telemetry, or automatic network calls to generated files.
