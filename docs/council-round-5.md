# Fifth council: post-0.4.0 critical review

Date: 2026-11-29. Starting snapshot:
[`ea426db774ed3bfe2061498642e7985ec947d17d`](https://github.com/dominno/animated-svg-infographics/commit/ea426db774ed3bfe2061498642e7985ec947d17d).

Five **independent review perspectives** were applied to the newly implemented
code: export/security, animation/interaction, architecture/DRY,
documentation/accessibility, and QA/open-source release. This is a review
organised by perspectives, not a claim that five independently running
agents or a completed hosted browser test existed.

## 1. Export reliability and security reviewer

**C5-01 · P2 · No newly confirmed security bypass:** the GIF exporter
now turns deeply nested JSON into `SceneError`, and its manifest-verified HTML
executes only the installed trusted player. Review of this specific path
found no new reproducible code-execution bypass. This does not certify
the exporter as a general-purpose sandbox.

**C5-02 · P2 · Open verification:** the 80-million aggregate-frame-pixel
limit is not a measured peak-RSS memory budget. At high resolutions, PNG,
RGB and palette copies coexist. Benchmark peak RSS and runtime with
representative 5-second examples before advertising high-resolution GIF
guarantees. Do not equate bounds with an OOM proof.

## 2. Motion and interaction reviewer

**C5-03 · P1 · Confirmed and fixed:** `window.infographic.getChapters()`
returned `chapters.slice()`, a shallow array copy. A caller could mutate
`getChapters()[0].time`; setting it to `-5` changed the next stage from
0.5 seconds to 0 seconds. A direct JavaScript regression demonstrated the
original behavior and passed after returning new objects containing
`{key, time}`. The actual player harness now checks this boundary.

**C5-04 · P2 · Pending browser evidence:** narrative chapter times
remain derived from the Core, and the isolated JS contract passed for
Next/Previous, seeking and reduced motion. This does **not** prove
that a flow marker is visually legible at the selected middle timestamp
in dense diagrams, nor that controls fit a 360-pixel viewport.
Capture and review actual Chromium frames.

**C5-05 · P2 · Pending GIF evidence:** isolated arithmetic tests show
cumulative 10-ms rounding is within 5 ms of the intended schedule at
7, 12, 24, 27 and 30 FPS. Test decoded GIFs at several FPS and check
that Pillow frame coalescing preserves total timing and salient content
in real generated scenes; pure timing checks are not a browser pass.

## 3. Hexagonal architecture and DRY reviewer

**C5-06 · P2 · Open, documented trade-off:** `tools/render_doc_diagrams.cjs`
remains a separate documentation-only SVG presentation algorithm with a
`models.json` contract, while the actual installed renderer consumes
`scene.json`. This is not a core dependency-direction violation,
but it remains extra maintenance. A future migration must preserve
the difference between a role map and a process graph and keep complete
visible explanatory text. Do not silently flatten the model to fit
the production scene schema.

The Python domain still owns scenes, geometry and timeline; ports and
application do not import concrete adapters. No extra DI framework,
global registry or duplicate runtime engine is recommended.

## 4. Documentation and accessibility reviewer

**C5-07 · P2 · Partial:** six static documentation SVGs now have
390-unit canvases and wrapped details, and the repository generator
reproduced them byte-for-byte in an isolated file harness. Actual
renderer/font measurements and visual readability at mobile size
have not been performed. Capture screenshots or Inkscape images,
compare labels, and include a textual list of relationships beyond
the SVG title and desc for screen-reader users.

**C5-08 · P2 · Documentation versioning:** the README GIF is an earlier
documentation demonstration; it has not been newly captured and
visually reviewed from the 0.4.0 player. The existing preview hash
report must not be re-labeled as evidence of this revision. Rebuild
it with `tools/render_demo.py --force` when the required development
tools and a verifiable renderer are available.

## 5. QA, open-source and release reviewer

**C5-09 · P0 release gate · Still open:** GitHub Actions run
[46286113253](https://github.com/dominno/animated-svg-infographics/actions/runs/46286113253)
failed without executing any steps in checked jobs. The follow-up
[46286409052](https://github.com/dominno/animated-svg-infographics/actions/runs/46286409052)
also failed; selected job-step lookups returned zero steps. The 0.4.0 Python
suite and full Chromium matrix have not been completed in this session.
Four checked-in HTML examples were updated, and a new test compares
them with the current renderer, but the test itself must be executed
before a stable release or a claim of exact parity.

**C5-10 · P0 public-release decision · Still open:** GitHub reports the
repository as `private`; the project includes MIT licensing and
contribution/support documentation, but external users cannot install
it unauthenticated until visibility is deliberately changed. A
confidential security reporting route is not yet verified, and no
stable release tag is justified. Do not change visibility without an
explicit publishing decision.

## Executed evidence

- Verified the actual GitHub head for 0.4.0 after publication.
- Isolated Python reference checks covered GIF timing and four domain
  chapters. These are not the complete installed-package suite.
- Executed the actual updated player JS in a simulated DOM and
  reproduced the exposed-chapter mutation, then checked that a defensive
  copy makes the mutation ineffective.
- Source-driven reproduction confirmed all six committed 390-unit SVG
  diagrams match the documentation model renderer; no browser paint
  was inferred.
- Hosted Actions job-step calls returned zero executed steps; no
  hosted test or image evidence was obtained.

## Next implementation order

1. **Before stable release:** restore hosted execution or use a
   properly controlled alternative runner; run all Python tests and
   Chromium quality checks. Fix failures before tagging.
2. Run the checked-in-example parity test and regenerate the README
   GIF with hash-bound provenance.
3. Review mobile documentation SVGs and player at 360/390/1280 px,
   including screen-reader descriptions and dark theme.
4. Benchmark GIF peak RSS / palette quality at larger scenes.
5. Plan a semantics-preserving consolidation of the documentation
   renderer with the production scene model, without breaking the
   small stdlib-only hexagonal core.

The confirmed public-API defect was fixed within this review.
The remaining items are **explicit open gates**, not fabricated passes.
