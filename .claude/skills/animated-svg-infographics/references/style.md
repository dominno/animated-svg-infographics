# Style and motion

## Information first

Write one main takeaway, then select only the nodes and relationships needed to
explain it. Use the static overview to check understanding before evaluating motion.
Keep implementation details only when they help the intended audience decide or act.

Use short labels and brief details. Keep naming parallel: role names for an
architecture, actions for process stages, and matching dimensions for comparisons.
Preserve Polish diacritics; do not transliterate to work around font or layout bugs.

## Layouts

| Layout | Use | Avoid |
| --- | --- | --- |
| Process | Stages, labeled decisions, approval and rework loops. | Adding steps solely to make a symmetric picture. |
| Architecture | Components, service roles, and directed flows. | Inferring a connection the brief never specifies. |
| Comparison | Options with comparable descriptions. | Connecting independent alternatives with a false sequence. |

The runtime supports up to eight nodes. For denser subjects, split the explanation
into small scenes and preserve a brief describing how they relate. The runtime
does not provide multi-scene video composition.

## Themes

- `light`: a neutral default for documents and general explanations.
- `dark`: a dark surface with readable contrasting text and active marks.
- `blueprint`: a technical diagram treatment.

Use the supplied theme consistently. All outputs use the same factual labels and
relationships. Do not add external fonts, branded logos, or icon downloads to the
scene; they are outside the version-1 schema.

## Motion vocabulary

The timeline is derived from the validated composition. Supported beats introduce
nodes, draw connections, and show flow pulses. Each
beat has an explicit start and duration. The portable animation runs once in the
scene's 2–5 second duration and leaves a complete view.

Choose narrative order deliberately:

1. Introduce the relevant objects.
2. Reveal directed relationships.
3. Use movement to show activity along those relationships.
4. Leave the whole explanation visible.

Motion should communicate order, direction, or attention. The renderer is a small
general infographic runtime, not a simulation of real process timings. Do not imply
that an animation's duration measures latency, throughput, cost, or stage duration.

The order of `nodes` determines introduction order; `edges` determines connection
and pulse order. Every declared edge is shown. In the process example, `Accepted`
and `Changes` describe alternative outcomes. Their consecutive highlights explain
the available relationships, not a single case taking both branches. Describe this
in the accompanying explanation whenever a viewer might infer conditional execution.

Flow occupies approximately 26% of the timeline, shared across edges. At the
12-edge limit, a two-second scene gives each pulse about 43 ms; even five seconds
gives about 108 ms. These are scheduling facts, not validated perception thresholds.
Start with five seconds for a dense graph, inspect early/middle/late flow frames,
and use the seek control to inspect an individual edge. Split the explanation if
direction or branch meaning is still hard to follow. Do not assert that every
maximum-size scene is readable just because it validates.

The HTML player starts at the complete overview. Playback is opt-in; the user can
pause or seek. Previous/Next navigate up to four narrative chapters (elements,
connections, visible flow, complete overview), derived once in Core from the
existing beats. A comparison without edges has only two chapters. All visible timeline state is derived from absolute time, so a
backward seek must not leave stale elements from later stages.

## Review at the intended size

Inspect both the wide composition and compact HTML view. Check text boundaries,
wrapped lines, arrow direction, feedback paths, and whether the main message is
clear without motion. A structural pass does not establish visual quality.

For a fixed-size SVG embedded at a much smaller width, use the static fallback or
the compact HTML player when labels become too small. Do not declare all host
previews compatible without opening the actual target context.
