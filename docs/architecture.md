# How the skill works

![From the brief to validation, rendering and delivery](diagrams/01-how-it-works.svg)

One scene model carries the semantic content, playback, layout and visual design. The agent authors the data; the pure Python core validates it and computes deterministic panel geometry, particle positions, directed routes and animation timing. Renderers generate static SVG, CSS-animated SVG and responsive HTML from the same scene. Optional local browser and media adapters inspect and export the bundle.

```text
Brief → Editable scene (content + style + motion) → Validation
      → Layout / routed edges → SVG + HTML → Inspection
      → Optional PNG / GIF / MP4 / WebM
```

The generator uses a small hexagonal architecture: the domain is independent of files and browsers; a build use case receives renderer and storage ports; output adapters implement those ports. The CLI composes them.

| Responsibility | Code |
| --- | --- |
| Scene, finite timing, grid and data validation | `core/scene.py` |
| Directed flow topology and bounded route selection | `core/flow.py` |
| Freeform hierarchy, property tracks and path sampling | `core/artboard.py` |
| Custom palette/style and numeric vector validation | `core/style.py` |
| Shared SVG/HTML rendering and timeline | `adapters/svg.py` |
| Flow geometry drawing and continuous CSS accents | `adapters/flow_svg.py` |
| Freeform artwork rendering and CSS property animation | `adapters/artboard_svg.py` |
| Custom SVG patterns and primitives | `adapters/style_svg.py` |
| Build, structural checks and artifact identities | `application/build.py` |
| Composition recipes | `core/compositions.py` |
| Static SVG import | `adapters/svg_import.py` |
| Optional browser and media adapters | `adapters/browser.py`, `gif_export.py`, `mp4_export.py`, `png_export.py` |

Paths are relative to the installed skill's `scripts/animated_svg/` directory. Custom visual designs use validated geometry, not raw SVG injection. See [the custom SVG design tutorial](../.claude/skills/animated-svg-infographics/references/custom-svg.md) for authoring and maintainers' extension instructions.

### Verification boundaries

Structural checks validate scene data, layout, animation bounds and SVG syntax. Browser checks inspect actual rendering, seeking and responsiveness. Human review determines whether the visual explanation is legible and factually appropriate. These are separate outcomes: unperformed browser or human checks are never represented as passed.

[Architecture illustration](diagrams/02-hexagonal-architecture.svg) · [Output formats](diagrams/03-output-formats.svg) · [Quality checks](diagrams/05-quality-assurance.svg)
