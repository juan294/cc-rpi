---
name: rpi-brainstorm
description: "Refine a vague or greenfield idea into a validated design brief through focused questions and explicit trade-offs."
---

# Clarify the goal

Use this when the goal is too vague to write success criteria. If the task is already clear, recommend `rpi-plan`. Use `rpi-research` first if the uncertainty is how existing code works.

<!-- rpi-overlay: .rpi/project/rpi-brainstorm.md from templates/references/project-overlay.md -->

## Resolve the decisions

1. State the goal and the main uncertainty in one sentence. Check the request, existing decisions and repository for answers. Skip questions the evidence resolves.
2. Group independent questions in one round. Ask only what changes the design. Recommend an answer to each and explain the trade-off. For example, ask about audience and retention together if neither constrains the other. Defer storage until retention is settled.
3. After each answer, check what it settles or changes. Drop obsolete questions. If a disputed term changes the outcome, use an example to agree on its meaning. Compare only real alternatives.
4. Stop and name any unresolved decision that blocks the brief. Do not invent requirements, write code or plan implementation phases.

## Design brief

Save `docs/research/YYYY-MM-DD-[description]-brief.md` with the actual name and date. Record the problem, who faces it, what they do today and why it matters now. Give the goal, agreed terms, scope and exclusions, constraints, chosen approach and reasons, rejected options if any, observable success criteria and remaining risks.

Check the brief against the answers, repair gaps and preserve it before cleanup. Report its path and the next step, `rpi-plan`. Continue only into explicitly authorized work. The brief grants no production, publication or destructive authority.
