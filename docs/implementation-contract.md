# Implementation contract

This document records the implemented contracts in version **0.4.0**. The
canonical installable package is `.claude/skills/animated-svg-infographics`;
`.agents/skills/animated-svg-infographics` is its repository alias. Generation
uses Python 3.10+ and the standard library. Playwright and Chromium are optional
requirements for browser inspection.

## Versions and shared constants

| Contract | Current value | Meaning |
| --- | --- | --- |
| Generator package | `0.4.0` | `animated_svg.__version__`, written into the bundle manifest and inspector metadata. |
| Scene input | `version: 1` | The parser requires the JSON integer `1`; `true`, `1.0`, and `"1"` are rejected. |
| Bundle manifest and build validation record | `format_version: 1` | Shared `core.contracts.FORMAT_VERSION`; the store requires exactly an integer `1` before managed replacement. |
| Generator identity | `animated-svg-infographics` | Shared `core.contracts.GENERATOR`, used by the application and store. |
| Browser report | `format_version: 2` | Observation/report format, separate from the bundle format. Its inspector identity also records inspector version `2` and the package version. |

`core.contracts` contains constants only. Sharing them does not make the
filesystem adapter depend on `application.build`, and there is no automatic
migration framework for unrecognized bundle formats.

## Modules and interfaces

| Module | Responsibility and callable boundary |
| --- | --- |
| `core.models` | Frozen `Scene`, `Node`, `Edge`, `Source`, `Composition`, `PlacedNode`, `PlacedEdge`, and `Beat` values; `SceneError` for a rejected input or composition. |
| `core.contracts` | Shared generator and bundle-format constants, without I/O. |
| `core.validation` | `parse_scene(data) -> Scene`: validates the parsed object, applies defaults, checks graph/source references and both layouts, and leaves input data unchanged. |
| `core.layout` | `layout_scene(scene, compact=False) -> Composition`: deterministic placement, word wrapping, connection routes, and label positions. |
| `core.timeline` | `build_timeline(composition) -> tuple[Beat, ...]`: finite reveals, draws, and flows at absolute times derived from scene duration. |
| `port.renderer` | `Renderer.render(composition, beats) -> str`: one complete output document. |
| `port.artifact_store` | `ArtifactStore.write_bundle(destination, artifacts, overwrite=False) -> tuple[Path, ...]`: persist a mapping of filenames to text. |
| `application.build` | `build_bundle(data, destination, renderers, store, overwrite=False)`: validates, renders, checks standalone SVGs, constructs records, and calls the supplied store. |
| `adapters.svg` | `SvgRenderer(animated=False, prefix="asvg")`: emits SVG attributes, text, arrowheads, metadata, and optional CSS animation from a composition. |
| `adapters.html` | `HtmlRenderer`: combines wide and compact SVGs, timeline data, provenance, and installed player assets into one offline HTML file. |
| `adapters.filesystem` | `FileArtifactStore`: exclusive creation, writer lock, staged text, and guarded replacement. |
| `adapters.browser` | `inspect_document(html, output) -> dict`: captures inputs, uses optional Chromium to measure them, and writes a separate report and PNGs. |
| `adapters.browser_checks` | Pure acceptance functions for browser observations: inventory, state, repeated seek, movement, finite animation, and geometry. |
| `cli.main` | Composition root: arguments, bounded JSON loading, adapter wiring, result formatting, and diagnostics. |

Core operations have no filesystem or browser dependency. Ports depend on core
values. The application depends on core and ports, with package-version metadata
from the package root; it does not import adapters or the CLI. Adapters implement
ports or provide boundary-specific helpers. The CLI selects concrete adapters.
The two ports are small Python protocols; no dependency-injection framework is
required. See [architecture](architecture.md) for the dependency diagram.

## Scene JSON v1

The required root fields are `version`, `title`, and `nodes`. Optional fields are
`description`, `layout`, `theme`, `width`, `height`, `duration`, `language`, `edges`,
and `sources`. Unknown properties are rejected at every object level.

| Area | Core constraints |
| --- | --- |
| Defaults | `layout="process"`, `theme="light"`, `width=1120`, `height=640`, `duration=4`, `language="en"`, empty description, edges, and sources. |
| Choices | Layout: `process`, `architecture`, `comparison`; theme: `light`, `dark`, `blueprint`; language: `en`, `pl`. |
| Dimensions and time | Integral width 360–3840, integral minimum height 240–4096, and finite duration 2–5 seconds. Booleans are rejected as numbers. Integral floats are accepted for dimensions, unlike the strict `version` field. |
| Collections | 1–8 nodes and at most 12 edges. Node, edge, and source IDs must each be unique within their own collection. |
| Identifiers | `[a-z][a-z0-9-]{0,39}`; edge endpoints and node `source_ids` must resolve. No self-connections. |
| Node records | Required `id`, `label`; optional `detail`, `evidence`, `source_ids`. Evidence defaults to `illustrative`; other choices are `user-provided` and `sourced`. A sourced node requires at least one reference. |
| Edge records | Required `id`, `from`, `to`; optional `label`, defaulting to empty. Comparison accepts no edges. |
| Source records | Required `id`, `title`, `url`. URLs must parse as absolute HTTP(S) URLs without whitespace or credentials; references are not fetched. |
| Text | Character limits and the Unicode policy apply before layout. Control, format, and surrogate characters, U+FFFE, and U+FFFF are rejected; LF is allowed in description and node detail. Errors identify the affected field. |

The CLI additionally caps input at 1,000,000 bytes and rejects duplicate JSON
keys and nonfinite numeric constants. Unknown or duplicate key names are escaped
in diagnostics, including CR, LF, ESC, and Unicode directional controls. The
[scene reference](../.claude/skills/animated-svg-infographics/references/scene-schema.md)
contains the complete field/default/limit tables.

### Editor schema

The installed
[`assets/scene.schema.json`](../.claude/skills/animated-svg-infographics/assets/scene.schema.json)
uses Draft 2020-12 and `$id: urn:animated-svg-infographics:scene:v1`. It describes
types, defaults, required fields, bounds, choices, and basic local constraints.
Associate it with scene files through editor configuration. Adding `$schema` to
the scene itself remains invalid.

Python remains authoritative for the complete input and layout contract. Schema
validation alone does not check unique IDs across records, reference resolution,
comparison semantics, full URL parsing, the complete Unicode policy, or text fit.
JSON Schema considers `1.0` an integer, while Python rejects it for scene version.
Schema defaults do not mutate a document. Optional development tests use
`jsonschema` to check shared rules, shipped examples, and documented differences;
the installed runtime does not import that dependency.

## Geometry, rendering, and playback

`layout_scene` owns card rectangles, wrapped word sequences, connection polylines,
and label anchors. It reserves lanes and distinct attachment points for routed
connections and parallel edges. Edge-label candidates use estimated bounds and
must avoid cards and previously placed labels; a label that cannot fit raises
`SceneError`. Text is not shortened with ellipses. Whitespace may be normalized
when words are wrapped, while source text remains in scene data and metadata.

The wide composition uses the requested width. The compact composition always
uses width 360 and one column, and both are required to pass validation.
Composition height may grow beyond the requested minimum to retain content.
Conservative width estimates do not measure a host's actual fonts, so successful
layout still requires rendered checks and visual review for delivery.

Renderers consume the composition. SVG derives arrowheads and drawing attributes
from routed points; HTML requests its second composition from the same core
layout function. The application requires exactly three document renderers:
`static.svg`, `animated.svg`, and `index.html`.

SVG has a complete base state, namespaced IDs, escaped text, and `lang` plus
`xml:lang` from the scene. Edge paths use `{prefix}-path-ID`; labels use
`{prefix}-edge-label-ID`. The semantic timeline targets remain `node-ID`,
`edge-ID`, and `pulse-ID` in `data-*` attributes. Thus `x` and `label-x` remain
legal scene IDs without producing an ID collision. Animated SVG adds finite CSS
animation and a reduced-motion overview without scripts.

The HTML player embeds wide and compact SVGs, CSS, JavaScript, and timeline data
without a CDN or external runtime assets. It starts with the complete overview.
`window.infographic` exposes `durationSeconds`, `renderAt(seconds)`, `showStatic()`,
`play()`, `pause()`, `getTime()`, and `isPlaying()`. A seek derives the state at an
absolute time and pauses playback; the Play control's accessible label is then
synchronized to that position. Play restarts from the end and otherwise resumes.
Reduced motion selects the overview and disables Play; deliberate seeking remains
available. CSS and JavaScript share beats and semantics, without a promise of
identical pixels across hosts.

Edges are narrated in array order. Every edge receives a flow beat, including
alternative branches. The timeline does not choose a conditional execution path.

### Provenance and embedded-code license

Each node's HTML provenance entry displays its declared evidence status and links
to exactly its `source_ids`, in order. A global source list is also included.
`sourced` means references were supplied; factual support remains `not_verified`
until separately reviewed. Standalone SVG retains the scene and source
associations in metadata and uses its title and description as accessibility
text, but does not print the full HTML provenance UI.

HTML includes the complete MIT notice read from the installed package's `LICENSE`
in a comment for the embedded player JavaScript and CSS. The comment explicitly
does not license user-supplied scene content, data, or cited material. Its position
preserves an early UTF-8 declaration.

## CLI

The following commands are implemented:

```text
asvg.py --version
asvg.py init [--template process|architecture|comparison|polish] --output scene.json
asvg.py validate scene.json [--json]
asvg.py build scene.json --out output-directory [--force]
asvg.py inspect output-directory/index.html --out qa-directory
asvg.py doctor [--json]
```

`init` defaults to the process template and exclusively creates its output file.
`doctor` reports the core environment and whether Playwright is importable; it
does not launch Chromium. Commands do not install dependencies automatically.

| Exit code | Meaning |
| --- | --- |
| `0` | Successful command, or an inspection with status `passed`. |
| `2` | Invalid arguments, input, filesystem operation, or an inspection with status `failed`. |
| `3` | Inspection status `not_run`, such as unavailable Playwright or Chromium. |

`validate --json` and `doctor --json` select successful JSON output on stdout.
Input errors still produce text on stderr and exit `2`. Build and completed
inspection operations print JSON reports. An inspection that fails a precondition
before it can create a report, such as an invalid input path or existing output
directory, reports a CLI error on stderr. Normal inspection results and their
status are also written to `browser-report.json`.

## Bundle and replacement contract

`build` produces `static.svg`, `animated.svg`, `index.html`, `scene.json`,
`manifest.json`, and `validation.json`. It validates and renders all content before
calling the store. The standalone SVG checks cover XML, the SVG namespace,
duplicate IDs, script and `foreignObject` elements, event attributes, and external
`href` or `src` values. Arbitrary SVG import is outside the scene format.

`manifest.json` records generator identity and version, format version, composition
metadata, and SHA-256 plus byte counts for the other five artifacts. Its
`scene_sha256` identifies the emitted `scene.json`, which is a stable serialization
of parsed input rather than the original source-file bytes. The build validation
record sets structural checks to `passed`, browser and visual review to `not_run`,
and factual support to `not_verified` with node/source associations.

An existing output directory requires `--force`, a readable manifest that is not
a symbolic link, a matching generator and artifact-name set, and `format_version`
of exactly integer `1`.
Unknown or absent versions, booleans, floats, and strings are refused before
existing artifact bytes change. The store checks manifest recognition, not old
artifact hash equality. It preserves unrelated files and rejects symbolic-link
outputs or nonregular artifact targets.

New output is staged and renamed into place. Regeneration replaces individual
files atomically and installs the manifest last; the complete bundle replacement
is not one filesystem transaction. Use a new directory to retain an earlier
generation independently.

## Browser inspection and evidence

The optional inspector captures the selected HTML and sibling `animated.svg`,
`scene.json`, and `manifest.json`, recording hashes and byte counts. It derives
expected nodes, edge labels, motion targets, and beats from the scene and loads
captured HTML/SVG bytes through data URLs. External requests are blocked and
recorded. Build metadata copied from the manifest is distinct from the measured
input hashes; the inspector does not authenticate the manifest or compare all of
its declared artifact hashes.

`browser_checks` evaluates observations independently of DOM access. Checks
require complete inventories, the expected initial/final states, repeatable
seeking, and visible tokens at two different positions within each flow beat.
Geometry checks cover visible title text, node text within cards, cards within
the canvas, edge-label text and bounds, and label/card and label/label overlap.
Scenes without flow beats report movement as `not_applicable`.

HTML is sampled at 1280 and 360 px viewports. Standalone animated SVG receives
finite-CSS-animation, state, seeking, movement, geometry, and reduced-motion
checks. The `img` case checks successful loading and dimensions and records
wall-clock screenshots; access to the inner SVG DOM is unavailable, so its
automatic animation measurement remains `not_run`. This command does not
independently browser-inspect `static.svg`.

Reports record inspector/package versions, input identities, frame hashes and
sampling times, and a final input-integrity comparison. An input change detected
before saving invalidates an otherwise passing result. Frame review remains
`not_run` in the automated report and requires a separate reviewer record.
Inspection leaves the build's `validation.json` unchanged. Actual executed
environments and review results belong in [verification](verification.md).

## Tests

Run `python3 -m unittest discover -s tests -v` and `git diff --check` from the
repository. Tests exercise real CLI inputs, graph and layout regressions,
Unicode/XML, source mapping, ID/CSS targeting, manifest-version rejection,
artifact preservation, optional schema parity, dependency direction, and isolated
package copies. Player tests execute JavaScript when Node is available. Pure
inspector tests include missing objects and stationary tokens. Obtain real
browser evidence separately with `asvg.py inspect` and available
Playwright/Chromium. Missing optional tooling is reported as skipped or `not_run`,
as appropriate, and must not be presented as executed browser or visual evidence.


## Narrative chapters (0.4.0)

`core.timeline.build_chapters(beats, scene.duration)` derives a bounded,
ordered tuple of domain `Chapter(key, time)` values. It groups individual
reveal, draw and flow beats into Elements, Connections, a visible mid-flow
sample and the complete Overview. A comparison without edges has only two
chapters. The HTML renderer serializes the chapters; the JavaScript player
performs only Previous/Next navigation and localized announcements. All
rendering still uses the original deterministic beat/timeline state. Reduced
motion disables stepping and retains the complete overview. This is
narrative navigation, not a configurable or conditional storyboard.
