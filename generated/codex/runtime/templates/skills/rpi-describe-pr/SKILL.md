---
name: rpi-describe-pr
description: "Draft a local PR description from the complete change and verification evidence. Update an existing PR only with explicit authorization."
---

# Draft a PR description

<!-- rpi-overlay: .rpi/project/rpi-describe-pr.md from templates/references/project-overlay.md -->

## Establish the change

Identify the requested existing PR or local change. Read controlling instructions, the review template and [handoff](references/handoff.md). Verify base, tip and working tree. Inspect the complete in-scope diff, commit history and metadata. Separate pending local edits from the published diff. Reuse evidence only for unchanged inputs and check selection. Run missing applicable checks within authority.

## Help the reviewer reproduce the result

- Lead with the problem and observable before and after results. Give the shortest reproduction and point to the file and line where review should start.
- Name affected readers, internal changes, compatibility breaks, risk, reversal steps and recovery cost. Disclose authorship and actual AI assistance.
- Link the relevant check or existing screenshot. Distinguish passed, failed and untested behavior. Give candidate identity and material limits. Keep private evidence private.

Save the draft locally and report its path. Preserve the handoff in existing review or plan records. Stop here unless explicitly authorized to update that existing PR. Use structured text or a body file for multiline updates. Never create a PR or push as part of drafting.
