# Architecture

The runtime turns a small declarative scene into portable SVG and an interactive
HTML document. Its hexagonal boundary keeps content rules, layout, and timeline
construction independent of the filesystem, browser, and command-line interface.

## Dependency direction

Arrows below mean a code dependency or an implemented interface. The CLI is the
composition root: it selects concrete adapters and supplies them to the build
use case.

```mermaid
flowchart TB
  CLI["CLI composition root"] --> APP["Application build"]
  CLI --> ADAPTERS["SVG, HTML, and file adapters"]
  CLI --> BROWSER["Optional browser inspector"]
  APP --> PORTS["Renderer and ArtifactStore ports"]
  APP --> CORE["Core models, validation, layout, timeline"]
  ADAPTERS -->|implement| PORTS
  ADAPTERS --> CORE
  PORTS --> CORE
  BROWSER --> CORE
```

The core and application do not import adapters or the CLI. Renderer adapters can
reuse presentation helpers and core geometry. Browser inspection is a separate
CLI operation that observes generated output; it is not required to build a bundle.

## Package map

The installable package lives under
[`../.claude/skills/animated-svg-infographics`](../.claude/skills/animated-svg-infographics).
The table's paths are relative to that package.

| Path | Responsibility |
| --- | --- |
| `SKILL.md` | Agent workflow, boundaries, and progressive links to supporting guidance. |
| `references/` | Scene format, style, compatibility, installation, and research adaptations. |
| `assets/examples/` | Editable process, architecture, comparison, and Polish scenes. |
| `assets/player.css`, `assets/player.js` | Assets embedded into the generated HTML document. |
| `assets/evaluations.json` | Manual task prompts and observable acceptance criteria. |
| `scripts/asvg.py` | Executable Python entry point. |
| `scripts/animated_svg/core/` | Immutable values and pure scene, layout, and timeline operations. |
| `scripts/animated_svg/port/` | Small renderer and artifact-storage protocols. |
| `scripts/animated_svg/application/` | Bundle orchestration, output checks, manifest, and validation records. |
| `scripts/animated_svg/adapters/` | SVG, HTML, filesystem, browser, and presentation integrations. |
| `scripts/animated_svg/cli/` | Arguments, input loading, adapter wiring, and diagnostics. |

The `.agents/skills/animated-svg-infographics` symlink is an alias to the canonical
package. Keep one implementation. Runtime assets are resolved from the package's
location, allowing the skill directory to be copied independently of the repository.
Repository tests and documentation remain outside that installed package.

## From scene to bundle

1. The CLI reads JSON with an input-size limit and rejects duplicate fields and
   nonfinite numeric constants. It never evaluates supplied content as code.
2. `parse_scene` validates version, field names, bounds, text, IDs, graph endpoints,
   evidence markers, and source references. It checks that wide and compact
   compositions can be laid out without dropping content.
3. `layout_scene` creates immutable placed nodes and routed edges. It wraps labels,
   preserves their text, and can increase height. Compact layout uses one vertical
   column with the same graph semantics.
4. `build_timeline` assigns absolute start times and durations to node reveals,
   edge draws, and flow pulses. Animation completes within the scene's finite
   duration and leaves the full explanation visible.
5. The application invokes the supplied renderers and checks portable SVG XML,
   unique IDs, and disallowed executable or external-resource content. It records
   the source scene, structural status, and artifact hashes.
6. The artifact store receives the completed strings and writes the bundle.
   Browser and visual checks are recorded separately when those activities occur.

Validation does not fetch cited sources or establish their truth. Source links
and evidence markers remain available in SVG metadata, scene JSON, validation
records, and the HTML player's content-status section.

## Ports and adapters

`Renderer.render(composition, beats) -> str` returns a complete document. The
application receives one renderer for each supported output name: `static.svg`,
`animated.svg`, and `index.html`. `SvgRenderer` uses the same composition for both
static and animated output. `HtmlRenderer` also creates a compact composition and
embeds static SVG variants, shared timeline data, and local player assets.

`ArtifactStore.write_bundle(destination, artifacts, overwrite=False)` owns
persistence. The application does not write generated files directly.
`FileArtifactStore` implements this port using local files, exclusive output
creation, a writer lock, staged content, and guarded replacement of managed files.

These are Python `Protocol` interfaces rather than a dependency-injection
framework. The CLI constructs concrete objects. The browser adapter is an
optional observation tool invoked directly by the CLI and imports Playwright only
when inspection is requested.

## One timeline, three delivery modes

| Mode | State and timing |
| --- | --- |
| Static SVG | All required nodes, edges, and labels appear in the complete overview. |
| Animated SVG | Embedded CSS translates timeline beats into one finite animation. No script is needed. |
| HTML player | JavaScript derives the complete visible state from an absolute time and the same beats. |

The HTML player starts in the complete state. Play begins the sequence; pause
stops the playback clock; a seek reconstructs state at the requested time. State
owned by the player is reset before beats are applied, including pulse position
and visibility, so backward seeking does not depend on prior playback history.

The browser-facing API is `window.infographic` with `durationSeconds`,
`renderAt(seconds)`, `showStatic()`, `play()`, `pause()`, `getTime()`, and
`isPlaying()`. Both wide and compact SVG variants receive the same logical time.
Reduced motion selects the overview and disables animated playback; the timeline
can still be used for deliberate inspection.

Shared beat times and scene data preserve semantics across outputs. CSS and
JavaScript use different rendering mechanisms, so cross-browser pixel identity is
not part of the contract. Check the actual export and embedding destination.

## SOLID, DRY, and KISS in this code

| Principle | Concrete design choice | Practical boundary |
| --- | --- | --- |
| Single responsibility | Parsing, geometry, timing, rendering, persistence, and command handling have separate modules. | Keep feature changes in the layer that owns their behavior. |
| Open/closed | A renderer or store can be replaced through a port without changing core scene rules. | Adding a fourth bundle format requires an explicit application-contract change. |
| Liskov substitution | Renderers return complete documents and stores honor explicit replacement semantics through the same signatures. | Verify observable adapter behavior; structural typing alone does not prove substitutability. |
| Interface segregation | Rendering and persistence each have a small protocol with one operation. | Consumers need only the capability they call. |
| Dependency inversion | The build use case receives renderers and storage from the CLI. | Core and application imports point toward core values and ports. |
| DRY | The scene, layout geometry, text wrapping, theme helpers, and timeline are reused across delivery modes. | Separate CSS and JavaScript presentation code is retained where the platforms differ. |
| KISS | Bounded JSON, dataclasses, pure functions, two ports, `argparse`, and standard-library generation. | New abstractions need a concrete consumer or a demonstrated failure to solve. |

Hexagonal architecture here describes dependency direction and replaceable I/O
boundaries. It does not require six components or a framework.

## Filesystem behavior

A new destination is created from staged output. Existing destinations require
`--force` and a recognized manifest with the expected generated artifact set.
Generated paths must be plain filenames; symbolic-link outputs and nonregular
artifacts are refused. Unrelated files in a managed directory remain in place.

During regeneration, individual files are replaced atomically and the manifest
is installed last. The set of replacements is not a single filesystem transaction;
an interruption can leave a mixture of generations. Hashes in the manifest help
identify the recorded generation. Choose a fresh output directory when keeping
both old and new bundles matters.

## Verification boundaries

| Evidence | What it can establish | What it cannot establish alone |
| --- | --- | --- |
| Structural validation | Supported scene, references, layout constraints, and portable SVG structure. | Factual source support or visual clarity. |
| Unit and contract tests | Behavior of exercised inputs and component boundaries. | Every browser's painting or embedding policy. |
| Browser inspection | Measured text bounds, viewport overflow, seeking state, reduced-motion overview, runtime errors, and attempted external requests. | Whether the explanation is persuasive or factually correct. |
| Visual review | Observed readability, arrow clarity, hierarchy, and narrative at selected frames. | Uninspected states or external factual claims. |
| Source review | Whether a specific source supports a specific displayed statement. | Layout or playback quality. |

The inspector writes a separate report and frame captures. It leaves visual review
unperformed until a reviewer opens those frames. Missing browser infrastructure
is reported honestly; it does not prevent standard-library generation.

The [agentic research guide](../.claude/skills/animated-svg-infographics/references/agentic-principles.md)
explains why the workflow uses observable feedback, a bounded repair budget, and
separate evidence statuses. Those are local engineering adaptations of the cited
research, not a measured claim about this renderer's quality.

## Extending the runtime

Add a layout by updating supported scene values, implementing geometry in the
core, and checking semantic preservation and compact behavior with representative
scenes. Add a theme in presentation helpers and inspect text and connectors at the
intended sizes. Replace an output renderer by implementing its port and wiring it
in the CLI.

Additional artifact types require explicit changes to bundle validation,
manifests, overwrite behavior, tests, and documentation. Keep external tools,
network services, and browser dependencies at adapter boundaries. Preserve the
offline standard-library path for existing SVG and HTML generation.

See [the implementation contract](implementation-contract.md),
[development instructions](../AGENTS.md), and [contributing](../CONTRIBUTING.md).
