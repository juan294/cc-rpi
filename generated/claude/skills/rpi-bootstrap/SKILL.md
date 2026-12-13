---
name: "rpi-bootstrap"
description: "Set up an empty project from observed needs. Use rpi-adopt for existing code or owner configuration."
argument-hint: "[request]"
disable-model-invocation: true
---
The request is supplied as literal arguments: $ARGUMENTS


# Set up a new project

Read the [lifecycle contract](references/lifecycle-contract.md) completely. Verify the absolute project root and local source from the request and native metadata. Direct lifecycle skills live at user scope and use the user source receipt. For plugins use the Claude package root or Codex `runtime/`. Work on the project only. Leave user installations and plugin caches alone.

For a version or status question, use read-only `check` and `diagnose`, report the comparison and stop before planning. Inspect existing files first. Route existing code, owner configuration or a previous detach to `rpi-adopt` only with adoption authority.

## Select the smallest setup

1. Confirm purpose, users, stack, package manager, checks, Git topology, deployment constraints and any local services. Record agent-facing tools (MCP or WebMCP) as present, planned or absent. Ask only for a material missing decision.
2. Read the source manifest, instruction template and relevant rules. Select only requested clients, one route per client. Direct projects own project skills and resources. Claude plugins expose the whole package. Use direct for selective Claude installs. Check enabled Codex modules.
3. Start with the eight default domains. Add `python-rules`, `macos-rules`, `supabase` or `webmcp` only for observed needs. Repeated `--domain` flags specify the entire set. Map actual tasks and paths to Claude rules and the Codex root map with full resources. Keep universal RPI and remote budgets in shared instructions.
4. Use `plan --action install --scope project`. For different routes or domains, finish one client before planning the next. Inspect file, block and key changes, budgets, conflicts, hashes and recovery paths. Use `--allow-capabilities` only for individually authorized native changes. Keep model defaults, teams and schedules unchanged.

## Apply and verify

- Use the contract's `apply --plan` command only for the exact authorized `ready` plan. Preserve conflicts and newer edits. After interruption use `check` and the contract's journal recovery before replanning.
- Record project facts outside managed blocks in AGENTS.md. For Claude, CLAUDE.md imports it and adds only Claude guidance. Prepare README, checks, service ownership and applicable hooks. Version curated research, plans, decisions and handoffs under project conventions. Keep raw evidence local and follow Rule #70 for reports.
- Adapt the [release playbook](references/e2e-pro-playbook.md). Require Wave A. Select Wave B for unattended or destructive behavior or other documented risk. The stock profile exempts documentation-, template- and prose-only releases. When selected, run one `rpi-explore-release` round per authorized immutable candidate. Select Waves C-H by risk and explain exclusions. Keep stricter gates. Never create Vercel Previews.
- Run `check`, `diagnose` and applicable local gates. Verify imports, settings, extensions and unique registration. In each selected client invoke the installed status skill once. Use Claude `/rpi-status` (direct) or `/cc-rpi:rpi-status` (plugin). Use Codex `$rpi-status` (direct) or its `cc-rpi:rpi-status` plugin selector. Request “Report installation health. Read the installed rpi-research references/research-contract.md and the project .rpi/rules/testing.md. Give their resolved paths and one requirement from each. Make no changes.” Check actual reads. Report missing access or unavailable native proof.

Save the setup handoff with selected and skipped components, constraints, evidence, conflicts, journal and next step. Keep work local. Stop before planning features or publishing.
