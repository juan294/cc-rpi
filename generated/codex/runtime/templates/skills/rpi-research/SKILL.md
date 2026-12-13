---
name: rpi-research
description: "Document how an existing codebase works to answer the requested research question, producing a cited research artifact without implementation or evaluative recommendations."
---

# Trace current behavior

Answer the research question from the existing system. Keep recommendations and quality judgments in a separate `rpi-assess`. All investigators work read-only. Write only the research artifact.

<!-- rpi-overlay: .rpi/project/rpi-research.md from templates/references/project-overlay.md -->

## Investigation

Read the [research contract](references/research-contract.md), [handoff](references/handoff.md), controlling instructions and directly named files completely before splitting the question. Report any missing contract by path and stop dependent work.

1. Start with installed code, versions and help. Reuse valid reads. Handle narrow work yourself. Delegate useful independent questions within available slots under the handoff contract. Inspect each result and record missing coverage.
2. Lead with the shortest complete trace from input to visible outcome. Cite each repository claim at `file:line`. Follow the writer, stored state, default and actual reader where relevant. Check the oldest supported input and what survives a clean checkout. Identify the existing behavior most exposed to change.
3. Look for an observation that would contradict the explanation. Check comparable paths, tests and relevant history. Check the affected process safely or state what remains unknown. A login shell alone cannot establish a background job's environment.
4. For each failure, lock or degraded state, describe the recovery path and what the user sees, including any missing recovery. Follow the research contract for primary sources, changing claims, private data and untrusted content.

## Research artifact

Save `docs/research/YYYY-MM-DD-description.md` with both contracts applied. Include the question, answer, dated baseline, findings, contradictory evidence and practical impact of gaps. Separate local and external observations, delegated evidence, inference and unknowns. Keep raw inventories local and preserve the report under project policy.

Report the answer, path and uncertainty. Stop unless the next workflow was explicitly authorized.
