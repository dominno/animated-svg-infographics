# Architecture

The 0.3.0 runtime turns a small declarative scene into portable SVG and an
interactive HTML document. Its hexagonal boundary keeps content rules, layout,
and timeline construction independent of the filesystem, browser, and
command-line interface.

## 0.6.0 Scene v2 hardening and sparkline

- Core retains the full authored description in compact layouts and
  increases header space instead of replacing context with generic text.
- The typed `sparkline` panel validates 3–32 numeric points in the pure
  core. The SVG adapter draws its path with existing `draw` keyframes.
- Network links share a single CSS animation selector, rather than one
  duplicate CSS declaration per edge. This changes presentation volume,
  not graph semantics.
- The core rejects concurrent panel-level `fade`, `rise` and `pulse`
  effects on one target because they compete for the same CSS opacity
  property; no authored motion is silently ignored.
- Accessible HTML transcripts now include entered data values. The
  HTML player still seeks the SVG/CSS timeline: no second JS keyframe
  interpolation engine was added.

## Scene v2 — typed bento infographics

Version 0.5.0 adds a second **pure domain contract** in
`core/v2_scene.py`: typed panels, collision-free bento layout, bounded
deterministic particle geometry and absolute animation declarations.
`application/v2_build.py` invokes the **same Renderer and ArtifactStore
ports** as v1; `adapters/v2_svg.py` provides portable script-free SVG
and a responsive HTML player which seeks CSS animations rather than
reimplementing interpolation. `adapters/browser_v2.py` provides
optional Chromium inspection. The CLI dispatches by explicit
`scene.version`, leaving the existing v1 schema and renderer behavior
unchanged.

See the [Scene v2 guide](bento-v2.md) and
[verification](verification-0.5.0.md). Scene version 2 does not imply
a new manifest format: generated bundles still use format version 1.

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

`core.contracts` holds the shared generator name and bundle format version used
by the application and filesystem adapter. The adapter does not import the build
use case to recognize a manifest. Browser observation rules live in the pure
`adapters.browser_checks` helper because their input is the browser adapter's
measurement format. These additions do not introduce another port, service
registry, or migration framework.

## Package map

The installable package lives under
[`../.claude/skills/animated-svg-infographics`](../.claude/skills/animated-svg-infographics).
The table's paths are relative to that package.

| Path | Responsibility |
| --- | --- |
| `SKILL.md` | Agent workflow, boundaries, and progressive links to supporting guidance. |
| `references/` | Scene format, style, compatibility, installation, and research adaptations. |
| `assets/examples/` | Editable process, architecture, comparison, and Polish scenes. |
| `assets/scene.schema.json` | Versioned Draft 2020-12 schema for editor assistance and development checks. |
| `assets/player.css`, `assets/player.js` | Assets embedded into the generated HTML document. |
| `assets/evaluations.json` | Manual task prompts and observable acceptance criteria. |
| `LICENSE` | License text copied into the HTML comment for the embedded player code. |
| `scripts/asvg.py` | Executable Python entry point. |
| `scripts/animated_svg/core/` | Immutable values and pure scene, layout, and timeline operations. |
| `scripts/animated_svg/core/contracts.py` | Shared generator identity and bundle format version constants. |
| `scripts/animated_svg/port/` | Small renderer and artifact-storage protocols. |
| `scripts/animated_svg/application/` | Bundle orchestration, output checks, manifest, and validation records. |
| `scripts/animated_svg/adapters/` | SVG, HTML, filesystem, browser, and presentation integrations. |
| `scripts/animated_svg/adapters/browser_checks.py` | Testable acceptance rules for measured inventories, states, movement, and geometry. |
| `scripts/animated_svg/cli/` | Arguments, input loading, adapter wiring, and diagnostics. |

The `.agents/skills/animated-svg-infographics` symlink is an alias to the canonical
package. Keep one implementation. Runtime assets are resolved from the package's
location, allowing the skill directory to be copied independently of the repository.
Repository tests and documentation remain outside that installed package.

## From scene to bundle

1. The CLI reads JSON with an input-size limit and rejects duplicate fields and
   nonfinite numeric constants. Unknown and duplicate field names are escaped in
   diagnostics. Supplied content is parsed as data.
2. `parse_scene` validates version, field names, bounds, text, IDs, graph endpoints,
   evidence markers, and source references. It checks that wide and compact
   compositions satisfy the layout constraints. Invalid XML characters, including
   U+FFFE and U+FFFF, are rejected with the input field path before rendering.
3. `layout_scene` creates immutable placed nodes and routed edges. It wraps labels,
   retains all words, and can increase height. It reserves connection lanes,
   separates parallel connections, and places estimated edge-label bounds clear
   of cards and previously placed labels. Compact layout uses one vertical column
   with the same graph semantics. An unsupported fit raises `SceneError`.
4. `build_timeline` assigns absolute start times and durations to node reveals,
   edge draws, and flow pulses. Animation completes within the scene's finite
   duration and leaves the full explanation visible.
5. The application invokes the supplied renderers and checks the two standalone
   SVG documents for their namespace, unique IDs, script and `foreignObject`
   elements, event attributes, and external `href` or `src` values. It records the
   serialized scene, structural status, and artifact hashes.
6. The artifact store receives the completed strings and writes the bundle.
   The build records browser and visual review as `not_run`; later inspection
   writes a separate report.

The layout owns card bounds, wrapped lines, connection polylines, and label
anchors. SVG rendering turns that geometry into drawing attributes, arrowheads,
and CSS. The HTML adapter asks the same core layout function for its compact
composition rather than implementing a second layout algorithm. Font-width
estimates are independent of installed fonts; real browser bounds and visual
review remain necessary when a host substitutes fonts or scales the output.

Validation does not fetch cited sources or establish their truth. The HTML
content-status section links each node to its actual `source_ids`, in their
declared order, and retains the global bibliography. The original scene and
source associations also remain in SVG metadata, scene JSON, and validation
records. The standalone SVG does not print the complete HTML provenance section.

## Editor schema and runtime validation

[`assets/scene.schema.json`](../.claude/skills/animated-svg-infographics/assets/scene.schema.json)
describes scene v1 with the identifier `urn:animated-svg-infographics:scene:v1`.
It supplies field types, required properties, defaults, limits, and choices for
editors. Associate it externally: a scene's own `$schema` field remains an unknown
property. Schema defaults are annotations; `parse_scene` applies runtime defaults.

Python is the authoring authority for complete validation. It additionally checks
the input byte limit and duplicate keys at the CLI boundary, reference integrity,
comparison semantics, the full Unicode policy, URL parsing, and both layouts.
JSON Schema also treats `1.0` as an integer, while the scene parser requires a
JSON integer `1` for `version`. Development tests exercise both the shared rules
and these documented differences. The build does not import a JSON Schema
library; `jsonschema` is optional development tooling.

## Ports and adapters

`Renderer.render(composition, beats) -> str` returns a complete document. The
application receives one renderer for each supported output name: `static.svg`,
`animated.svg`, and `index.html`. `SvgRenderer` uses the same composition for both
static and animated output. `HtmlRenderer` also creates a compact composition and
embeds static SVG variants, shared timeline data, and local player assets.
Both SVG roots carry the scene's `lang` and `xml:lang`. Path IDs and edge-label
IDs use separate role prefixes; timeline targets remain `edge-ID` so legal scene
IDs such as `x` and `label-x` do not collide in the rendered document.

The HTML adapter reads the installed package's `LICENSE` and includes its full
MIT notice in a comment for the embedded JavaScript and CSS. That notice does
not assign a license to user-supplied scene content or cited material. The early
UTF-8 declaration precedes the comment, and the standalone file carries the
notice without requiring an adjacent license file.

`ArtifactStore.write_bundle(destination, artifacts, overwrite=False)` owns
persistence. The application does not write generated files directly.
`FileArtifactStore` implements this port using local files, exclusive output
creation, a writer lock, staged content, and guarded replacement of managed files.

These are Python `Protocol` interfaces rather than a dependency-injection
framework. The CLI constructs concrete objects. The browser adapter is an
optional observation tool invoked directly by the CLI and imports Playwright only
when inspection is requested.

## Reader-facing navigation chapters

The core timeline also derives a bounded set of narrative chapters from
existing absolute-time beats. The HTML adapter serializes that same domain
value; its player handles only Previous/Next navigation and translated
announcements. The CSS-only SVG continues to use the original beat timing.
A dense graph with 12 edges still has at most four reader-facing stages,
not one navigation stop for every connection. Chapter selection does not
simulate conditional branch execution.

## One timeline, three delivery modes

| Mode | State and timing |
| --- | --- |
| Static SVG | All required nodes, edges, and labels appear in the complete overview. |
| Animated SVG | Embedded CSS translates timeline beats into one finite animation. No script is needed. |
| HTML player | JavaScript derives the complete visible state from an absolute time and the same beats. |

The HTML player starts in the complete state. Play starts at the beginning from
that state and otherwise resumes the current position. Pause stops the playback
clock. `renderAt` reconstructs the requested state, pauses playback, and updates
the control's accessible label for the new position. State owned by the player
is reset before beats are applied, including pulse position and visibility, so
backward seeking does not depend on prior playback history.

The browser-facing API is `window.infographic` with `durationSeconds`,
`renderAt(seconds)`, `showStatic()`, `play()`, `pause()`, `getTime()`, and
`isPlaying()`. Both wide and compact SVG variants receive the same logical time.
Reduced motion selects the overview and disables animated playback; the timeline
can still be used for deliberate inspection.

Shared beat times and scene data preserve semantics across outputs. CSS and
JavaScript use different rendering mechanisms, so cross-browser pixel identity is
not part of the contract. Check the actual export and embedding destination.
Pulses visit edges in input-array order, including alternative branches; the
timeline presents a complete overview rather than choosing a conditional path.

## SOLID, DRY, and KISS in this code

| Principle | Concrete design choice | Practical boundary |
| --- | --- | --- |
| Single responsibility | Parsing, geometry, timing, rendering, persistence, and command handling have separate modules. | Keep feature changes in the layer that owns their behavior. |
| Open/closed | A renderer or store can be replaced through a port without changing core scene rules. | Adding a fourth bundle format requires an explicit application-contract change. |
| Liskov substitution | Renderers return complete documents and stores honor explicit replacement semantics through the same signatures. | Verify observable adapter behavior; structural typing alone does not prove substitutability. |
| Interface segregation | Rendering and persistence each have a small protocol with one operation. | Consumers need only the capability they call. |
| Dependency inversion | The build use case receives renderers and storage from the CLI. | Core and application imports point toward core values and ports. |
| DRY | The scene, layout geometry, text wrapping, presentation helpers, timeline, and bundle identity constants are reused by their consumers. | Separate CSS and JavaScript presentation code is retained where the platforms differ; schema parity is tested. |
| KISS | Bounded JSON, dataclasses, pure functions, two ports, `argparse`, and standard-library generation. | New abstractions need a concrete consumer or a demonstrated failure to solve. |

Hexagonal architecture here describes dependency direction and replaceable I/O
boundaries. It does not require six components or a framework.

## Filesystem behavior

A new destination is created from staged output. Existing destinations require
`--force` and a manifest with the recognized generator, the expected generated
artifact set, and `format_version` exactly equal to the Python integer `1`.
Unknown or missing versions, strings, floats such as `1.0`, and booleans are
rejected before existing files are replaced. Generator package version `0.2.0`
and bundle format version `1` describe different contracts. There is no implicit
migration of an unrecognized bundle format.

Generated paths must be plain filenames; symbolic-link outputs and nonregular
artifacts are refused. Unrelated files in a managed directory remain in place.
Manifest recognition checks metadata and the artifact-name set; replacement does
not compare old file contents with their recorded hashes.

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
| Browser inspection | Scene-derived inventories, sampled states and token movement, measured title/card/edge-label bounds, seeking, reduced-motion overview, runtime errors, and attempted external requests. | Every playback instant, all browsers or fonts, reader comprehension, or factual support. |
| Visual review | Observed readability, arrow clarity, hierarchy, and narrative at selected frames. | Uninspected states or external factual claims. |
| Source review | Whether a specific source supports a specific displayed statement. | Layout or playback quality. |

The browser adapter gathers DOM and CSS measurements; `browser_checks` evaluates
those observations against expectations derived from `scene.json`. Inventory
checks reject missing or duplicate expected objects. Movement checks require each
flow token to be visible at two distinct measured positions within its beat;
repeatable seeking is a separate condition. Scenes without edges record token
movement as `not_applicable`.

Inspection captures the HTML, `animated.svg`, `scene.json`, and `manifest.json`
bytes and records their SHA-256 hashes. The browser navigates captured bytes via
data URLs, preventing a concurrent rebuild from silently changing the loaded
input. The report records inspector and package versions, copied build metadata,
frame hashes, and sampling times. It rereads the four inputs before saving and
invalidates a passing result if any changed. These identities support comparison
with the delivered bundle; the report does not authenticate its manifest or
validate every declared artifact hash.

The inspector measures the HTML at wide and compact viewports and standalone
animated SVG. It also checks SVG image loading in an `img` element and captures
wall-clock frames. The inner image DOM is unavailable there, so automatic
`img` animation measurement remains `not_run`; those frames require review.
`static.svg` is not independently browser-inspected by this command.

The separate browser report keeps `visual_review` at `not_run`; a reviewer must
inspect the captured frames and record that judgment separately. Missing
Playwright or an unavailable Chromium launch produces `not_run`, while failed
checks or inspection errors produce `failed`. Neither prevents ordinary
standard-library generation. See [verification](verification.md) for recorded
executions and their scope.

The [agentic research guide](../.claude/skills/animated-svg-infographics/references/agentic-principles.md)
explains why the workflow uses observable feedback, a bounded repair budget, and
separate evidence statuses. Those are local engineering adaptations of the cited
research, not a measured claim about this renderer's quality.

## Extending the runtime

Add a layout by updating supported scene values, implementing geometry in the
core, and checking semantic preservation and compact behavior with representative
scenes. Update the editor schema and its parity tests when authoring choices or
limits change. Add a theme in presentation helpers and inspect text and connectors
at the intended sizes. Replace an output renderer by implementing its port and
wiring it in the CLI.

Additional artifact types require explicit changes to bundle validation,
manifests, overwrite behavior, tests, and documentation. Keep external tools,
network services, and browser dependencies at adapter boundaries. Preserve the
offline standard-library path for existing SVG and HTML generation.

See [the implementation contract](implementation-contract.md),
[development instructions](../AGENTS.md), and [contributing](../CONTRIBUTING.md).
