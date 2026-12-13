---
name: "rpi-adopt"
description: "Reconcile an existing project with RPI while preserving owner policy. Compare the same project check before and after migration."
argument-hint: "[request]"
disable-model-invocation: true
---
The request is supplied as literal arguments: $ARGUMENTS


# Adopt RPI in an existing project

Read the [lifecycle contract](references/lifecycle-contract.md) completely. Verify the requested project root and local source. Use the direct user-scope receipt or the installed Claude package root or Codex `runtime/`. Change only the authorized project. For a version or status question run read-only `check` and `diagnose`, report the comparison and stop before writing anything.

## Establish the baseline

1. Read the instruction chain, settings, hooks, skills, commands, rules, local extensions, schedules, sync metadata, ownership manifest and baseline bytes. Inspect the stack, README, CI, branch and deployment policy, local services, agent-facing tools and project knowledge. Reuse verified information. Divide independent reads only when useful and reconcile all results.
2. Run the project's ordinary safe local check before edits. Record the command, directory, nonsecret prerequisites, candidate, exit and failures. If unavailable, explain the gap and its effect on acceptance.
3. Read the source manifest, instruction template and relevant rules. Save `docs/plans/YYYY-MM-DD-rpi-adoption.md` with preserved items, proposed migrations, optional features, blocked items and reasons. Include selected clients, routes, domains, native names, recovery and verification. Keep one route per client. Direct projects own project skills and resources. The four lifecycle entries stay at user scope. Native managers own plugins and their caches.

## Reconcile ownership

- Generate `plan --action install --scope project` for the selected setup. Inspect each file, block and key, instruction budgets, conflicts, hashes and recovery paths. Use `--allow-capabilities` only for individually authorized native changes.
- A legacy sync record, revision label or familiar heading cannot prove ownership. Use `--legacy-base` only with a verified full immutable commit and known rendering inputs. Retire only exact managed copies with recovery. Preserve partial imports, custom aliases, changed files and files without proven baselines. Keep native `/plan` and `/status`. A legacy update notice reports the rename and stops.
- Keep shared facts and universal policy in AGENTS.md. For Claude, CLAUDE.md imports it with Claude-only additions. Migrate proven rule blocks only when actual task and path mappings preserve their behavior in both clients. Keep custom policy, permissions, environment, hooks, overlays, project skills, Drawio and curated knowledge. Follow Rule #70 for reports. Keep raw evidence local.
- Use the contract's `apply --plan` command only for the exact authorized `ready` plan. Preserve conflicts and newer edits. After interruption use `check` and the contract's journal recovery before replanning.

## Verify the result

Adapt the [release playbook](references/e2e-pro-playbook.md). Require Wave A. Select Wave B for unattended or destructive behavior or other documented risk. The stock profile exempts documentation-, template- and prose-only releases. When selected, run one `rpi-explore-release` round per authorized immutable candidate. Select Waves C-H by risk and explain exclusions. Keep stricter gates. Never create Vercel Previews.

Repeat the baseline check in the same conditions. Report existing failures and regressions separately. Run all applicable local gates, `check` and `diagnose`. Verify actual native invocation, resource reads, unique registrations, rule reachability, settings and recovery. Record unavailable proof.

Save the adoption handoff with preserved, migrated, skipped and blocked items, evidence, journal and next action. Commit only reviewed local changes within scope. Stop before publication or any unrequested audit.
