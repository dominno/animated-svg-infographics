# How the skill works

![From the brief to validation, rendering and delivery](diagrams/01-how-it-works.svg)

The agent translates your description into a structured scene. The **pure Python core** validates the scene and computes deterministic panel geometry, particle positions and animation timing. Renderers then produce static SVG, CSS-animated SVG and a responsive HTML player using that same scene.

```text
Prompt → Editable scene → Validation → Layout & timeline → SVG / HTML → Inspection
```

The generator is built around a small **hexagonal architecture**: the domain is independent of files and browsers; a build use case receives renderer and storage ports; output adapters implement those ports. The CLI connects the pieces. This keeps the generator offline and straightforward to test.

[Architecture illustration](diagrams/02-hexagonal-architecture.svg) · [Output formats](diagrams/03-output-formats.svg) · [Quality checks](diagrams/05-quality-assurance.svg)

### Verification boundaries

- **Structural checks** validate scene data, layout, animation bounds and SVG syntax.
- **Optional browser checks** inspect actual rendering, seeking and responsiveness.
- **Human review** determines whether the visual explanation is legible and factually appropriate.

These are separate outcomes: unperformed browser or human checks are never represented as passed.
