# Research-informed operating principles

These rules are engineering adaptations, informed by primary papers and the
reviewed notes in [dominno/se-agent-papers](https://github.com/dominno/se-agent-papers).
The papers do not establish performance gains for this infographic skill. Repair
budgets, evidence formats, and acceptance checks are local design choices that
require evaluation on infographic tasks.

## Evidence map

| Research | Supported idea | Adaptation in this skill | Limit |
| --- | --- | --- | --- |
| ReAct | Alternate planning/actions with observations returned by tools or an environment. | Render, read diagnostics, inspect frames, then decide what needs correction. | The paper evaluates language and interactive tasks, not SVG communication. |
| Self-Refine | Use specific feedback to revise an initial output, with a stopping condition. | Name a concrete defect and verification check; allow at most two repair passes by default. | Two passes is our budget choice, not a paper-derived optimum. |
| Reflexion | Retain written feedback from prior trials without updating model weights. | Keep short project-local issue records between repair passes. | Reflections can misdiagnose failures and need verification. |
| Self-correction limitations | Intrinsic correction can fail without reliable external feedback in the evaluated reasoning settings. | Separate actual validator/browser observations from reviewer opinions. | This does not imply that all stylistic critique is ineffective. |
| ALCE | Evaluate answer correctness separately from citation quality and completeness. | Preserve source mappings and factual uncertainty separately from visual quality. | A URL and valid source ID do not establish that the displayed claim is true. |

## 1. Observe before revising

Use actual tool results and image inspection as evidence. A successful command
proves only what that command checked. A confident reviewer statement is not a
replacement for a browser result or source verification. Record concise decisions
and observations, not private chain-of-thought logs.

Source: Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*,
ICLR 2023, [version 3, method](https://arxiv.org/pdf/2210.03629v3#page=3).
[Reviewed knowledge card](https://github.com/dominno/se-agent-papers/blob/main/.claude/skills/se-agent-papers/wiki/sources/arxiv-2210.03629.md).

## 2. Bound repair and make feedback actionable

For each repair specify: defect, affected element, observed evidence, intended
correction, and follow-up check. Allow two passes by default; stop earlier when
required checks pass. Stop and report if the same issue recurs without new evidence
or the budget is exhausted. Never remove a required check to turn a failure into
success. Do not keep iterating only to obtain another favorable opinion.

Source: Madaan et al., *Self-Refine: Iterative Refinement with Self-Feedback*,
[version 2, specific feedback and stopping conditions](https://arxiv.org/pdf/2303.17651v2#page=4).
[Reviewed knowledge card](https://github.com/dominno/se-agent-papers/blob/main/.claude/skills/se-agent-papers/wiki/sources/arxiv-2303.17651.md).
The original task metrics do not translate into a claimed improvement percentage
for animated infographics.

## 3. Preserve useful observations

Keep a compact issue list in the user's project work notes, for example:

```json
{
  "issue": "label-clipped",
  "element": "node-review",
  "evidence": "qa/frame-2.png",
  "observation": "The second line extends beyond the node.",
  "correction": "Wrap the label and increase available height.",
  "verification": "Inspect text bounds after fonts load.",
  "status": "resolved"
}
```

This is a suggested work-note format, not an extra accepted scene field. Keep
records task-local. Do not promote one project's content or unverified diagnosis
into global instructions. No model training or autonomous memory service is involved.

Source: Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning*,
[version 4, feedback and episodic memory](https://arxiv.org/pdf/2303.11366v4#page=2).
[Reviewed knowledge card](https://github.com/dominno/se-agent-papers/blob/main/.claude/skills/se-agent-papers/wiki/sources/arxiv-2303.11366.md).

## 4. Separate evidence from confidence

Machine validation, browser measurements, visual interpretation, and factual
verification answer different questions. Preserve their individual statuses.
Mark unperformed checks as unperformed, even if the code appears correct. An
independent reviewer can identify useful issues, but agreement is not a proof.

Source: Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*,
ICLR 2024, [version 2, external feedback and comparable evaluation costs](https://arxiv.org/pdf/2310.01798v2#page=8),
[scope limitations](https://arxiv.org/pdf/2310.01798v2#page=9).
This additional source concerns the studied reasoning settings; it is not a claim
that current models can never self-correct.

## 5. Preserve factual provenance

For each factual node retain its source or user-provided origin. Keep units,
dates, denominators, qualifications, and uncertainty intact. Separately check
whether the source supports the exact statement. Label made-up demonstration
content as illustrative. Structural provenance validation never asserts truth.

Source: Gao et al., *Enabling Large Language Models to Generate Text with Citations*,
EMNLP 2023, [version 2, evaluation dimensions](https://arxiv.org/abs/2305.14627v2).
[Reviewed knowledge card with page-specific findings](https://github.com/dominno/se-agent-papers/blob/main/.claude/skills/se-agent-papers/wiki/sources/arxiv-2305.14627.md).
The knowledge wiki labels its own
[evidence-linked generation pattern](https://github.com/dominno/se-agent-papers/blob/main/.claude/skills/se-agent-papers/wiki/concepts/pattern-evidence-linked-generation.md)
as a candidate requiring local evaluation; preserve that distinction.

## Local evaluation

Use `assets/evaluations.json` for representative task prompts and acceptance
observations. Include incorrect edges, unknown source IDs, long Polish labels,
backward seeking, reduced motion, unavailable browser checks, and an exhausted
repair budget. Separate raw pass/fail outcomes from subjective clarity judgments.
When comparing workflows, keep prompts and evaluation budgets comparable.
