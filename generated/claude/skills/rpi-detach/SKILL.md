---
name: "rpi-detach"
description: "Remove unchanged managed components from a specified project. Explain every retention and preserve project knowledge and recovery."
argument-hint: "[request]"
disable-model-invocation: true
---
The request is supplied as literal arguments: $ARGUMENTS


# Detach a project

Read the [lifecycle contract](references/lifecycle-contract.md) completely. Verify the requested project, clients and local source from the direct user-scope receipt or native package (Claude root, Codex `runtime/`). For a status or version question run read-only `check` and `diagnose`, report the comparison and stop before planning.

## Inventory before removal

1. Run read-only `check` first. Wait for a live writer. Recover interrupted work through the contract and check again. Inspect `.rpi/manifest.json`, baselines, registrations and legacy evidence. An incomplete detach can leave owned entries even with an empty client list. Follow the reported detach repair. If `check` confirms `detached` or ownership is absent, preserve all files and stop. Never infer ownership from a name, heading or revision.
2. Save `plan --action detach --scope project` for only the requested clients. Preview the actual diff, recovery location and every retained item with its path, block or key and reason. Check surviving clients before removing shared components. If a retained skill depends on a resource marked for removal, show both paths and resolve the dependency with the owner before applying.
3. Remove only proven unchanged owned files, blocks and individual settings or hook entries. Keep owner settings files, permissions, environment, custom instructions, partial imports, skills, aliases, overlays and edits. Preserve AGENTS.md and CLAUDE.md content outside managed blocks and verify remaining imports.
4. Keep research, plans, decisions, handoffs, reports and logs. Preserve user-scope lifecycle skills, native plugin installations and caches. Schedules need separate authority. Never delete whole trees. Let the engine remove only eligible empty directories.

## Apply and confirm

Recheck roots and hashes. Use `apply --plan` only for the exact authorized `ready` plan. Preserve conflicts and later edits. After interruption run `check` and follow the contract's journal recovery before replanning.

Verify remaining content, settings, native registrations, surviving resources and the project's normal local check. Run `check` and confirm a second detach plan for the same selection needs no further removal. Expect `detached` only after the last client leaves. Report each removed or retained item, reason, conflicts, verification, plan, journal and any reviewed local commit. Never claim completion with unresolved conflicts. Ignore reinstall hints unless the owner explicitly requests `rpi-adopt`. Keep work local.
