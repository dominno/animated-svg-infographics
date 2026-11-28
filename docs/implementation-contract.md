# Implementation contract

This document records the first implementation boundary, not a promise of future features.

Canonical installable package: `.claude/skills/animated-svg-infographics`.
Runtime: Python 3.10+ standard library; optional Playwright for browser inspection.
Alias: `.agents/skills/animated-svg-infographics` points to the canonical package.

## Modules and interfaces

- `core.models`: immutable Scene, Node, Edge, Source, Composition, PlacedNode, PlacedEdge, Beat, SceneError (provided).
- `core.validation.parse_scene(data: dict) -> Scene`: strict version-1 JSON parsing, defaults, complete validation. No I/O.
- `core.layout.layout_scene(scene: Scene, compact: bool = False) -> Composition`: deterministic process/architecture/comparison placement, line wrapping, routed edges. No truncating labels. The composition may grow vertically when necessary. Compact uses width 360 and one vertical column; comparison remains semantically parallel without synthetic edges.
- `core.timeline.build_timeline(composition: Composition) -> tuple[Beat, ...]`: finite reveal/draw/flow beats, absolute seconds from scene.duration; static final state complete. Node reveal target `node-ID`; edge target `edge-ID`; pulse target `pulse-ID`.
- `port.renderer.Renderer`: `render(composition: Composition, beats: tuple[Beat, ...]) -> str`.
- `port.artifact_store.ArtifactStore`: `write_bundle(destination: Path, artifacts: Mapping[str,str], overwrite: bool=False) -> tuple[Path,...]`.
- `adapters.svg.SvgRenderer(animated: bool=False)`: script-free portable SVG, full default/final state, CSS animation and reduced motion, all IDs namespaced, escaped input.
- `adapters.html.HtmlRenderer`: self-contained responsive HTML with embedded desktop/compact SVG scenes and one deterministic `window.infographic` API: `durationSeconds`, `renderAt(seconds)`, `showStatic()`, `play()`, `pause()`. Initial complete overview; play is opt-in. No CDN, GSAP, or arbitrary scene-supplied scripts.
- `application.build`: orchestration via injected renderers/store, report and manifest; imports core+port only.
- `adapters.filesystem`: non-overwriting, path-contained filesystem writes.
- `cli.main`: composition root, argparse, JSON input, diagnostics and optional browser QA.

## Scene JSON v1

Allowed root fields: `version` (1), `title`, `description`, `layout` (process|architecture|comparison), `theme` (light|dark|blueprint), `width` (default 1120), `height` (default 640), `duration` (default 4; finite 2–5 seconds), `language` (en|pl), `nodes`, `edges`, `sources`.
Node fields: `id`, `label`, `detail`, `evidence` (illustrative|user-provided|sourced), `source_ids`.
Edge fields: `id`, `from`, `to`, `label`. IDs match `[a-z][a-z0-9-]{0,39}`.
Source fields: `id`, `title`, `url` (http/https; provenance only, never fetched by the renderer).
Require 1–8 nodes, at most 12 edges, unique IDs, resolvable endpoints/source IDs, no self edges. Reject unknown keys, nonfinite/nonnumeric dimensions or duration, booleans where numbers are required, invalid text/control characters, overlong unbreakable labels that cannot fit. Comparison accepts no edges. Sourced nodes require source IDs; links do not establish truth.

## Planned CLI

`asvg.py init --template process|architecture|comparison --output scene.json`

`asvg.py validate scene.json [--json]`

`asvg.py build scene.json --out output-directory [--force]`

`asvg.py inspect output-directory/index.html --out qa-directory` (optional Playwright)

`asvg.py doctor [--json]`

`build` creates static.svg, animated.svg, index.html, scene.json, manifest.json, validation.json. Structural validation is separate from browser/visual review. No network calls. Refuse existing output unless --force and a recognized managed directory; preserve unrelated files.

## Tests

Use stdlib unittest. Test real invalid inputs, graph semantics, long Polish text, SVG escaping and reduced motion, static/animated equality of information, arbitrary seeking, package-copy isolation, symlink entry points, dependency direction and no side effects in core.
