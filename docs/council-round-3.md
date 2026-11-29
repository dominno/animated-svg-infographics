# Third critical review — 2026-11-29

Review scope: implementation after 0.3.0, examined from **five critical
perspectives** using the current source, not a claim that five separate remote
agent processes executed. The purpose was to find reproducible defects before
adding larger features. Implementation changes remain inside their owning
hexagonal layers; no new domain framework or service registry was introduced.

| Reviewer perspective | Finding | Severity | Resolution / proof |
| --- | --- | --- | --- |
| 1 — Export security | A document with the two player marker IDs could execute arbitrary modified JavaScript during GIF export. No manifest or player identity was checked. | **P0** | **Fixed.** Check regular files, bounded input, format/generator, exact artifact hashes, validated scene, and byte-for-byte regeneration of trusted HTML *before* Chromium. Regression for a forged manifest and injected script. |
| 2 — GIF fidelity and resource budget | The exporter reported requested, not decoded, timing; it did not cap accumulated frame memory or check page errors. | **P1** | **Fixed.** Bound aggregate pixels and scene time; block external requests; reject page errors; decode staged GIF, check frame count, dimensions and actual duration before replacing destination. Isolated local Chromium test produced a valid nine-frame 480×160 preview. |
| 3 — Documentation truthfulness | The Hexagonal Architecture SVG showed CLI, core and adapters as an execution chain; its arrows contradicted the precise dependency diagram. | **P1** | **Fixed.** It is now explicitly a non-sequential responsibility map with no fake dependency arrows; [Mermaid dependency graph](architecture.md#dependency-direction) remains authoritative. Regeneration model and SVG updated together. |
| 4 — QA and regressions | The previous tests rejected a marker-less HTML document, but did not check a plausible tampered generated player with forged hashes. | **P1** | **Expanded.** New negative unit tests use an actual generated bundle and modify its player and manifest; optional browser test asserts decoded GIF metadata. Full repo execution is still required. |
| 5 — Open-source readiness | Hosted CI jobs completed before running any test steps; there is still no actual full-example Chromium evidence or verified supported release. | **P0 release gate** | **Open.** Do not label the development snapshot stable; [verification](verification.md) records exact limitations and the [release policy](releases.md) specifies how to close them. |

## Other observed limitations (not silently implemented)

- The six documentation SVGs use a small **separate Node documentation renderer**.
  Their source is reproducible, but this is not equivalent to generating every
  diagram with the installed Python skill. Replacing it requires preserving
  the meaning and layout quality, especially for hexagonal dependencies.
- The HTML `Next step` button seeks to beat boundaries rather than a narrated,
  conditional or user-configurable storyboard. Declarative storyboard semantics
  remain a separate feature.
- SVG descriptions and HTML source links are not an automatic factual check.
- GIF is an *optional* Chromium/Pillow conversion, not the core SVG renderer and
  not a substitute for browser QA.

## Acceptance checks for the next release

1. Execute the full Python suite on supported versions and platforms.
2. Run the new forged-player rejection test before any optional dependency import.
3. Build real `process`, `architecture`, `comparison`, and `polish` bundles, then
   run Chromium inspection and GIF conversion on at least one.
4. Decode the GIF and confirm report dimensions, encoded frames and timing.
5. Regenerate the six documentation SVGs and inspect visible content and role map.
6. Verify a functioning confidential security-reporting path and a full CI run.
7. Only then create a versioned immutable tag/release; preserve failure evidence.

The local synthetic export smoke and the changed static source do **not** substitute
for these release gates.
