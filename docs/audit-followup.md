# Audit follow-up: 0.2.0

Implementation of the 10-reviewer council findings, dated 2026-11-29. The IDs refer
to the consolidated audit. Changes are kept in their owning layer: layout and
input rules in the pure core, output/inspection/persistence at the adapters, and
user guidance in the skill references. No new framework or runtime dependency was
introduced. See [verification](verification.md) for actual execution results.

| Finding | Change or decision | Evidence / remaining boundary |
| --- | --- | --- |
| R01: label/card and parallel-edge collisions | Reserve connection lanes; separate routes, attachment points, and label boxes. | Layout regressions plus 22 actual static renders. Compact/dense scenes can grow substantially taller. |
| R02: underestimated text width | Conservative wide-letter/Unicode estimates and explicit failure for unbreakable overflow. | Tests cover title, label, detail, and edge text; actual Inkscape bounds checked. Other fonts still need inspection. |
| R03: edge/label ID collision | Disjoint path and label ID prefixes. | `x` / `label-x` regression builds all formats with unique IDs. |
| R04: vacuous or weak browser passes | Expected inventory comes from scene data; exact multiplicities and two visible token positions are required. | Production-predicate negative tests passed; real DOM/motion negative tests are configured in CI and remain locally unrun. |
| R05: missing real Chromium/CI evidence | Add explicit browser negative regressions and preserve inspection evidence. | **Open environment gate:** local executable absent; remote preview unavailable. No browser pass is asserted. |
| R06: disconnected source bibliography | Show ordered source links and IDs for each node in HTML. | Source mapping/escaping regression. SVG keeps metadata rather than a visible source footer. |
| R07: reports detached from artifacts | Record input and frame SHA-256, inspector/build identities, captured bytes, and final input-integrity check. | Hash/change tests and actual `not_run` report. This is identity tracking, not manifest authentication. |
| R08: incomplete scene contract | Full required/default/limit tables plus installed Draft 2020-12 JSON Schema. | Schema/runtime parity tests; Python remains authoritative for graph, text, URL, byte, and geometric rules. |
| R09: ambiguous CLI errors and unsafe key display | Escape unknown/duplicate keys; document stdout/stderr and exit 0/2/3. | Real CLI regressions with control characters; installation reference. |
| R10: metadata mistaken for visible context | Add output-visibility table and require essential caveats in details/captions. | Scene reference, skill delivery rules, and source-visibility evaluation case. No visible citation footer is claimed. |
| R11: unreproducible README GIF | Add `tools/render_demo.py` and the production-player sampling adapter. | Rebuilt and decoded GIF, version/hash report, documented command. Developer tooling, not an installed export feature. |
| R12: unpinned installation/release story | Pin Skills CLI 1.9.0, document source-commit pinning, upgrades/rollback, independent format versions, and release gates. | Installation smoke test passed. A source snapshot is delivered; a verified stable tag/release awaits the gates. |
| R13: symlink-dependent installation | Document `--copy`, canonical-source installs, and PowerShell; add installer CI job. | Actual copied installation and stdlib-only invocation passed. Windows CI still needs execution. |
| R14: generated HTML missing MIT notice | Embed full installed player/style license in the HTML, after the early charset declaration. | License/charset regression; user content is not relicensed. |
| R15: missing public-project support/security policy | Add SUPPORT, SECURITY, issue/PR templates, maintenance scope, and release process. | Policies link actual repository channels. **Open release gate:** confidential reporting availability must be verified; no email/contact is invented. |
| R16: invalid XML Unicode accepted too late | Reject U+FFFE/U+FFFF in text validation with field context. | CLI regressions plus valid Polish/non-BMP controls. |
| R17: unsafe manifest version downgrade | `--force` requires exactly integer format 1 before replacing managed files. | Invalid versions preserve every existing byte; shared constants stay in the core. |
| R18: language and stale accessible label | Add SVG `lang`/`xml:lang`; synchronize Play label after seek/overview. | SVG regressions and actual production-player Node tests. No assistive-technology certification is claimed. |
| R19: alternative branches look sequential | Explain ordered relationship highlighting and alternative outcomes in README, skill, schema, and evaluation cases. | Process example caption and authoring contract; no conditional execution engine is implied. |
| R20: dense flow is too fast to follow | Document the 26% shared flow budget, a five-second starting point, seeking, splitting, and actual-frame review. | Timing is derived from the core; static dense cases were reviewed. Perceptual clarity of every maximum-size animation is not asserted. |

The current development snapshot resolves the code and documentation defects
within scope. Browser execution, hosted matrix execution, and a verified private
security-report route remain explicit release gates rather than fabricated passes.
