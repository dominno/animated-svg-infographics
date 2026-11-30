# Contributing

Thanks for helping improve Animated SVG Infographics.

The installable skill lives in `.claude/skills/animated-svg-infographics`. The domain is pure Python; the application composes rendering/storage ports; browser and GIF tools are optional adapters. Keep changes small, reproducible and self-contained. No automatic network requests should be introduced into generated files.

## Test locally

```bash
python3 -m unittest discover -s tests -v
node tools/render_doc_diagrams.cjs --check
git diff --check
```

Optional browser testing requires Playwright and Chromium:

```bash
ASVG_SCENE_BROWSER_TESTS=1 python3 -m unittest tests.test_scene.BentoBrowserTests -v
```

Before opening a pull request, validate an example with the CLI, regenerate any affected example outputs, check both desktop and narrow layouts, and describe exactly which tests ran. A successful structural build is not a browser or visual review.

## Documentation and releases

`docs/` contains **only user-facing** guides, illustrations and example output. Keep internal reviews, task logs and historical audit artifacts out of the repository. Source changes are tracked by Git itself; do not add a parallel `DOCS/` directory.

Open pull requests with a clear rationale, relevant regression tests and an explanation of how you preserved visual clarity and accessibility. Security reports belong in the [security policy](SECURITY.md), not a public issue.
