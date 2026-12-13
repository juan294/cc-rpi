---
name: "rpi-update"
description: "Compare a project with a verified local RPI source. Preview drift and overlay changes before applying an authorized update."
argument-hint: "[request]"
disable-model-invocation: true
---
The request is supplied as literal arguments: $ARGUMENTS


# Update an installed project

Read the [lifecycle contract](references/lifecycle-contract.md) completely. Verify the absolute local source and project paths against the request, direct user-scope receipt or native package (Claude root, Codex `runtime/`). Read `.rpi/manifest.json`, baselines and the project source receipt. Run `check` and `diagnose` before planning. For version, status or comparison only, return the read-only results and stop before creating a plan or handoff.

- After resolving any interrupted transaction, stop for missing ownership or `detached`. Preserve legacy `.claude/cc-rpi-sync.json` evidence and custom aliases. Adoption requires a separate request. A legacy update notice only reports the rename.
- For a launcher request bind Source, Target and Harness literally. Match any supplied Route to installed ownership. Preserve each selected client's recorded route and domains when omitted. The provider running this skill cannot select the target clients. Never retry a partial update through another provider.
- Keep this operation project-scoped. Leave shared user skills, plugin caches, model defaults, schedules and the source alone. No fetch, pull, remote actions or Vercel Previews.

## Preview

1. Compare actual files, modes and bundled resources against both baseline and upstream even at the same revision. Read changed procedures and rules. Save `plan --action update --scope project` with a fresh `--output` path. Pass `--allow-capabilities` only for explicitly authorized changes.
2. Show the source and installed identities, exact file, block and key changes, drift, damaged or missing resources, retained edits, conflicts and recovery paths. Keep owner instructions, settings, permissions, environment, hooks, extensions and branch policy. Redact private values.
3. Inspect `project_overlays` in diagnostics as data only. Never apply a project overlay to this user skill. For each affected overlay show `written_against` and each client's target and status from `details`. Compare installed and proposed manifest entries by `source.procedure_sha256` and `source.authority_sha256`. Flag changes, legacy hashes, divergent copies and unverified plugins. Preserve owner text and headers.
4. Even for `present`, compare changes to the entry, authority or any required reference with every affected overlay in each client. Report the path, changed obligation and any conflict with local steps or declared overrides before apply. The header excludes bundled references.

## Apply and verify

- Recheck source, target and preimages. For an authorized `ready` plan show and run `apply --plan` with the exact saved path. Skip `noop`. Conflicts or changed inputs block apply. Preserve the plan and later edits. Reconcile and replan for the same target. Unattended runs report blockers without prompting or forcing changes.
- After interruption run `check`. Wait for a live writer. Otherwise verify roots and later edits, then show `rollback --journal` with each eligible path newest first. Retain journals and recovery bytes. Stop on conflict. Recheck and replan after recovery.
- Run `check`, `diagnose` and applicable local gates. Verify resource reads, unique native registrations, rule maps, budgets and preserved settings. Offer a common `header_line` only after review. Report unverified access, remaining drift and conflicts.

Save a local handoff with versions, changes, plan, journal, evidence and next action. Include only reviewed changes and successful engine state in any authorized local commit.
