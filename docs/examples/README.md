# Animated infographic gallery

Twelve reproducible examples for the same scene model and generator. The ten additional examples cover different use cases, themes, bento layouts, and paced 12-second timelines. All numerical values are fictional; network clusters are conceptual rather than measured topology.

## Ready-made showcases

- [Aurora showcase](bento-showcase/): [animation](bento-showcase/animated.svg) and [HTML player](bento-showcase/index.html).
- [Animated trends](trend/): [animation](trend/animated.svg) and [HTML player](trend/index.html).

## Ten additional editable examples

| Example | Use case | Theme | Panels |
| --- | --- | --- | ---: |
| [Agent collaboration / network](ai-agent-orchestration/) | Architecture and AI agent coordination | aurora | 6 |
| [RAG / from source to answer](rag-knowledge-pipeline/) | Retrieval-augmented generation | dark | 5 |
| [Software delivery / CI and CD](delivery-pipeline/) | Continuous delivery and quality gates | editorial | 6 |
| [SaaS growth / operating metrics](saas-growth/) | SaaS analytics dashboard | dark | 5 |
| [Security operations / triage](cybersecurity-operations/) | Security monitoring and response | dark | 6 |
| [E-commerce / conversion journey](ecommerce-funnel/) | Marketing and sales funnel | editorial | 5 |
| [Clean energy / daily balance](renewable-energy/) | Renewable energy dashboard | aurora | 6 |
| [Supply chain / from order to delivery](supply-chain/) | Logistics and operations | editorial | 5 |
| [Product roadmap / from idea to release](product-roadmap/) | Product strategy and project planning | aurora | 6 |
| [Blockchain / transaction lifecycle](blockchain-network/) | Blockchain network concepts | aurora | 6 |

## Build and preview all examples

From the repository root, with Python 3.10+:

```bash
python tools/build_examples.py
```

Open `out/examples/index.html`. Each example has its own responsive HTML player, animated SVG, static SVG, editable scene, manifest and structural validation report. Use `--force` to rebuild recognized output bundles, or `--out PATH` for a new destination. The source scenes stay untouched. Generation uses the skill's existing CLI, without network access or API keys. The new source scenes are tracked in Git; generated previews can be built locally or downloaded from the CI artifact when available.

## MP4 videos

[Download example videos from GitHub Actions](https://github.com/dominno/animated-svg-infographics/actions/workflows/export-mp4.yml). Open a successful run and select the desired `mp4-<example>` artifact. Each contains the MP4 and an encoding report. Artifacts expire after 90 days; videos are generated rather than committed to Git.

For local export, build the gallery first and follow the [MP4 instructions](../guide.md#export-mp4-optional).

## Optional browser inspection

```bash
python -m pip install playwright
python -m playwright install chromium
python .claude/skills/animated-svg-infographics/scripts/asvg.py inspect out/examples/ai-agent-orchestration/index.html --out qa/agent-orchestration
```

Structural validation is not human visual review. Inspect animation frames and mobile layout before publication. For a single example, follow the build command in its directory.
