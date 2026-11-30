# Engineering guidelines

Use Hexagonal Architecture, SOLID where applicable, DRY and KISS. The domain owns validation, geometry and timelines. The application orchestrates the renderer and artifact-store ports. Adapters handle SVG, HTML, the browser and optional GIF conversion. The CLI is the composition root.

This repository is greenfield and supports **one** scene format and one generation pipeline. Do not reintroduce a legacy scene renderer, compatibility dispatch, duplicate animation engines, databases or an additional dependency-injection framework.

Tests must verify observable behavior; distinguish structural, browser and visual review results. Keep public `docs/` limited to user-facing guides, diagrams and examples. Avoid storing internal notes, client data, secrets, telemetry and private project references in the repository. Never claim a check passed if it was not run.
