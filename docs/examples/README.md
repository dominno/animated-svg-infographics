# Animated infographic gallery

Twenty-two reproducible gallery examples with downloadable MP4s: ten living flow diagrams and twelve finite chart/reveal scenes. All numerical values are fictional; network clusters are conceptual rather than measured topology.

## Freeform illustrations

[Living energy landscape](freeform-energy/): original SVG artwork with independent group rotation, pulsing battery cells, animated dashes and an object following a Bézier route. The source is editable; generate the SVG/HTML or optional media locally.

[Water in motion](freeform-reservoir/): compatible path morphing, gradient paint, clipped scanner, rotating impeller and ripples. Build from the editable source locally.

Eight data-driven source recipes are also available: [Sankey, hierarchy, timeline, radial, funnel, heatmap, treemap and comparison](../../.claude/skills/animated-svg-infographics/references/compositions.md). Compile them locally to editable artboards.

## Living diagrams

All elements are present from the first frame, with continuous directional streams and animated node accents.

| Example | Source | Animated SVG | MP4 |
| --- | --- | --- | --- |
| [AI agent control plane](living-agent-hub/) | [Scene](living-agent-hub/scene.json) | [SVG](living-agent-hub/animated.svg) | [MP4](living-agent-hub/animation.mp4) |
| [RAG / context retrieval](living-rag/) | [Scene](living-rag/scene.json) | [SVG](living-rag/animated.svg) | [MP4](living-rag/animation.mp4) |
| [Continuous delivery / quality gates](living-cicd/) | [Scene](living-cicd/scene.json) | [SVG](living-cicd/animated.svg) | [MP4](living-cicd/animation.mp4) |
| [Continuous improvement / PDCA](living-pdca/) | [Scene](living-pdca/scene.json) | [SVG](living-pdca/animated.svg) | [MP4](living-pdca/animation.mp4) |
| [Event streaming / fan-out](living-event-stream/) | [Scene](living-event-stream/scene.json) | [SVG](living-event-stream/animated.svg) | [MP4](living-event-stream/animation.mp4) |
| [Renewable energy / microgrid](living-energy-grid/) | [Scene](living-energy-grid/scene.json) | [SVG](living-energy-grid/animated.svg) | [MP4](living-energy-grid/animation.mp4) |
| [Order journey / fulfillment](living-order-journey/) | [Scene](living-order-journey/scene.json) | [SVG](living-order-journey/animated.svg) | [MP4](living-order-journey/animation.mp4) |
| [Incident response / feedback](living-incident-loop/) | [Scene](living-incident-loop/scene.json) | [SVG](living-incident-loop/animated.svg) | [MP4](living-incident-loop/animation.mp4) |
| [IoT telemetry / edge to cloud](living-iot/) | [Scene](living-iot/scene.json) | [SVG](living-iot/animated.svg) | [MP4](living-iot/animation.mp4) |
| [Learning system / feedback loop](living-learning-loop/) | [Scene](living-learning-loop/scene.json) | [SVG](living-learning-loop/animated.svg) | [MP4](living-learning-loop/animation.mp4) |

## Original finite reveal showcases

- [Aurora showcase](bento-showcase/): [animation](bento-showcase/animated.svg) · [HTML player](bento-showcase/index.html) · [MP4](bento-showcase/animation.mp4).
- [Animated trends](trend/): [animation](trend/animated.svg) · [HTML player](trend/index.html) · [MP4](trend/animation.mp4).

## Original chart and reveal examples

| Example | Use case | Theme | Panels | Video |
| --- | --- | --- | ---: | --- |
| [Agent collaboration / network](ai-agent-orchestration/) | Architecture and AI agent coordination | aurora | 6 | [MP4](ai-agent-orchestration/animation.mp4) |
| [RAG / from source to answer](rag-knowledge-pipeline/) | Retrieval-augmented generation | dark | 5 | [MP4](rag-knowledge-pipeline/animation.mp4) |
| [Software delivery / CI and CD](delivery-pipeline/) | Continuous delivery and quality gates | editorial | 6 | [MP4](delivery-pipeline/animation.mp4) |
| [SaaS growth / operating metrics](saas-growth/) | SaaS analytics dashboard | dark | 5 | [MP4](saas-growth/animation.mp4) |
| [Security operations / triage](cybersecurity-operations/) | Security monitoring and response | dark | 6 | [MP4](cybersecurity-operations/animation.mp4) |
| [E-commerce / conversion journey](ecommerce-funnel/) | Marketing and sales funnel | editorial | 5 | [MP4](ecommerce-funnel/animation.mp4) |
| [Clean energy / daily balance](renewable-energy/) | Renewable energy dashboard | aurora | 6 | [MP4](renewable-energy/animation.mp4) |
| [Supply chain / from order to delivery](supply-chain/) | Logistics and operations | editorial | 5 | [MP4](supply-chain/animation.mp4) |
| [Product roadmap / from idea to release](product-roadmap/) | Product strategy and project planning | aurora | 6 | [MP4](product-roadmap/animation.mp4) |
| [Blockchain / transaction lifecycle](blockchain-network/) | Blockchain network concepts | aurora | 6 | [MP4](blockchain-network/animation.mp4) |

## Custom style source examples

In addition to the video gallery, the installed skill includes three original design sources: [Blueprint](../../.claude/skills/animated-svg-infographics/assets/styles/blueprint.json), [Botanical](../../.claude/skills/animated-svg-infographics/assets/styles/botanical.json) and [Orbital](../../.claude/skills/animated-svg-infographics/assets/styles/orbital.json). These are editable JSON recipes for custom SVG geometry and style, not additional ready-made videos.

[Design your own SVG motif](../../.claude/skills/animated-svg-infographics/references/custom-svg.md).

## Build and preview all examples

From the repository root, with Python 3.10+:

```bash
python tools/build_examples.py
```

Open `out/examples/index.html`. Each example has its own responsive HTML player, animated SVG, static SVG, editable scene, manifest and structural validation report. Use `--force` to rebuild recognized output bundles, or `--out PATH` for a new destination. The source scenes stay untouched. Generation uses the skill's existing CLI, without network access or API keys. The source scenes and MP4s are tracked in Git; the local gallery builder creates SVG/HTML for every gallery scene.

## MP4 videos

Each of the 22 examples includes a ready-made `animation.mp4` in its directory. Download it directly using the links above; no GitHub Actions run or account is required. All videos use H.264 at 30 FPS. Living videos have 360 frames and no final hold for repeat playback; original reveal videos have a one-second final hold. They are illustrative, silent examples.

For local export, build the gallery first and follow the [MP4 instructions](../guide.md#export-mp4-optional).

## Optional browser inspection

```bash
python -m pip install playwright
python -m playwright install chromium
python .claude/skills/animated-svg-infographics/scripts/asvg.py inspect out/examples/ai-agent-orchestration/index.html --out qa/agent-orchestration
```

Structural validation is not human visual review. Inspect animation frames and mobile layout before publication. For a single example, follow the build command in its directory.
