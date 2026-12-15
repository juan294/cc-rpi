# The cc-rpi Guide

cc-rpi provides one shared Research-Plan-Implement methodology through native
Claude Code and Codex skills. Canonical workflows and resources are authored once;
adapters generate complete packages for each client. Both clients can bootstrap,
adopt, update and detach projects through the same ownership-aware engine.

## The workflow

Research describes what exists. Planning defines the intended change and its
success criteria. Implementation follows TDD, independent review, repair,
simplify and local verification. Validation compares the result with the approved
scope and the actual tested candidate. Use `rpi-assess` separately when you want
an evaluation or recommendations.

Review research and plans carefully: mistaken assumptions propagate into later
work. Separate phase conversations and durable handoffs keep scope, decisions
and evidence retrievable. Within a long phase, use native compaction as needed;
there is no universal instruction-slot or context-utilization target.

Phase acceptance remains explicit. If your request authorizes all phases, the
agent continues after completing each phase's checks without asking the same
permission again. A new architectural decision, destructive scope or publication
requirement still needs its actual authorization. A supplied release version or
already-authorized documentation update should not trigger a duplicate question.

### Give the agent the decision it needs

- “Trace the request through the saved and public pages. Which source sets the score on each page?” Ask for an assessment separately if you want alternatives.
- “Keep the stored score on both pages. Show a test that catches recalculation on either route. Stop after the plan.” A single bounded change can use an inline phase. See the [walkthroughs](examples/README.md).
- “Finish the approved phases, verify each and merge locally. Prune only this task’s clean, integrated worktree after preserving its records. No push.” Ownership, data and recovery checks still apply.
- “Restore the badge width only.” Comparing against the live file keeps unrelated edits intact. Asking why another badge disappeared does not authorize restoring it.

## Installation

For Docker, Supabase and other local task services, follow [resource lifecycle](methodology/resource-lifecycle.md). Project setup records actual lifecycle commands and protected data; the common rule is maintained once in the blueprint and distributed to both harnesses.

Installation requires Git and Python 3.11 or newer, plus the native clients you
choose to use. See [compatibility evidence](docs/compatibility.md) for tested
versions and limitations. The engine itself uses the Python standard library;
contributor verification has additional pinned dependencies in
[CONTRIBUTING.md](CONTRIBUTING.md).

Keep a verified local source checkout or supported native package. From a source
checkout, inspect the source and available installation options:

```bash
bash scripts/install.sh --check
bash scripts/install.sh --help
```

For a direct user installation of both clients, save each plan in a fresh directory. Run both steps in the same shell from the verified checkout.

```bash
plan_dir=$(mkdir -p "$PWD/.rpi/local" && mktemp -d "$PWD/.rpi/local/install.XXXXXXXX") &&
  bash scripts/install.sh --scope user --harness both --route direct \
    --output "$plan_dir/user-install.json"
```

Stop on error or conflict. For `noop` there is nothing to apply. Continue only if this run reports `ready` and supplies an `apply_command`. Inspect the saved plan, including the destination roots and proposed changes. Apply only that exact file within the approved scope, then check the installation.

```bash
bash scripts/install.sh --apply "${plan_dir:?}/user-install.json" &&
  bash scripts/install.sh --check --scope user --harness both --route direct
```

Use `--harness claude` or `--harness codex` for one client. Direct user scope
installs the four lifecycle skills in `~/.claude/skills/` and `~/.agents/skills/`,
with separate state under `~/.config/cc-rpi/installations/user`. Explicit root
options are available. Project operations never silently update these roots.
`--check` without an installation destination checks only the source package.

### Direct and plugin routes

Direct installation supports a selected set of domain modules. Project scope owns
its remaining workflows, domain skills and managed project configuration. Install
whole selected skill directories, including scripts and references; never copy
only SKILL.md or invent resource paths.

Native plugins provide another route. Claude's package root is the repository;
Codex's self-contained package is `generated/codex/`, including its `runtime/`
source closure. Native managers own plugin caches, installation, update, removal
and trust. The project lifecycle engine never merges or edits those caches.

Use one registration route per harness and scope. The tested Claude plugin manager
controls the whole package, so choose direct installation when conditional domain
selection is required. Codex supports native module selection on the tested
client. Inspect actual native discovery and enabled modules; file presence alone
is not proof that a skill or hook is active.

| Route | Claude research invocation | Codex research selection |
| --- | --- | --- |
| Direct | `/rpi-research` | `$rpi-research` |
| Plugin | `/cc-rpi:rpi-research` | `cc-rpi:rpi-research` in the native skill selector |

The corresponding names apply to the other `rpi-*` workflows. Claude retains
native `/simplify`; Codex receives `codex-simplify` through its selected route.
Native `/plan` and `/status` are different from `rpi-plan` and `rpi-status`.
See the [3.0 migration guide](docs/migrations/v3.md) for all 19 former names. The old update notice stops without running the workflow. Preserve custom aliases and partial imports.

### Bootstrap or adopt a project

Invoke `rpi-bootstrap` for an empty project or `rpi-adopt` for existing code and
configuration, using the selected client's native syntax. Either client can run
these workflows. They resolve the source and target, inventory ownership, select
harnesses/domains and generate an explicit project installation plan.

Inspect planned file, instruction-block and settings-key changes, source/target
identity, conflicts, budgets and recovery paths. Apply safe reviewed work within
existing authorization. Native permissions and hooks require explicit capability
setup selection; copying configuration is not native trust or user consent.

Shared project intelligence belongs in AGENTS.md. CLAUDE.md imports it and adds
Claude-specific guidance without a reverse import. Universal policy is managed
once; conditional rules remain reachable through native Claude path rules and
Codex's explicit root task/path map. Preserve project-specific rules, generated
vendor blocks, local skills and stricter release charters.

See the [setup checklist](templates/setup-checklist.md) and
[lifecycle contract](templates/skills/rpi-bootstrap/references/lifecycle-contract.md)
for exact source resolution and engine commands.

## Workflow reference

| Workflow | Purpose |
| --- | --- |
| `rpi-bootstrap` | Plan and apply a new project setup with explicit ownership and selected native components. |
| `rpi-adopt` | Audit existing configuration and reconcile authorized gaps while preserving custom content. |
| `rpi-update` | Compare recorded baselines, local bytes and an explicitly selected local source; apply safe owned updates and report conflicts. |
| `rpi-detach` | Remove proven-owned unchanged components while retaining edited/unknown content and project work products. |
| `rpi-research` | Describe the code as written, with source references and evidence. |
| `rpi-assess` | Evaluate requested concerns and alternatives separately from descriptive research. |
| `rpi-plan` | Create a phased implementation specification with success criteria and tests. |
| `rpi-implement` | Complete authorized phases through TDD, independent review, repair, simplify and local verification. |
| `rpi-validate` | Give separate behavior and standards verdicts. Withhold plan compliance if there is no approved plan. |
| `rpi-brainstorm` | Clarify a vague or greenfield goal into a design brief. |
| `rpi-tool-design` | Design an agent-facing tool contract and seed evals from concrete role-play. |
| `rpi-describe-pr` | Prepare a reviewable PR description without implicitly publishing it. |
| `rpi-pre-launch` | Covers 8 core audit domains plus applicable agent surfaces. Checks the report against the original findings and preserves the report and coverage record. |
| `rpi-remediate` | Resolve confirmed actionable findings and document evidence-backed rejections or architectural decisions. |
| `rpi-triage` | Refresh the summary on complete scans, disclose [scanning gaps](templates/references/triage-state.md#scanning-gaps), retry failures and carry unresolved decisions. |
| `rpi-status` | Resume from requested worktrees, owners and matching proof. Diagnose installation drift, native discovery and trust without starting work. |
| `rpi-fix-ci` | Reproduce a failed CI selection locally, repair it and run the complete applicable gate. |
| `rpi-update-docs` | Complete authorized documentation, diagram, version and inline documentation updates. |
| `rpi-explore-release` | Run one round of exploratory charters on an existing authorized immutable candidate when the release profile selects Wave B; never tags. |
| `rpi-release` | Prepare the supplied or selected version, notes and release evidence, then perform only the authorized publication actions. |

An empty project can begin with brainstorming or planning because there is no code
to investigate yet. For existing code, research the relevant behavior before
planning changes. Preserve curated research, approved plans, phase files,
decisions and handoffs in version control. Raw machine inventories and transient
recovery evidence remain local; operational report tracking follows visibility.

## Implementation and audit discipline

A narrow task may stay with the parent. Delegate useful independent questions or
owned file sets with an objective, allowed actions/files, evidence contract,
resource constraints and completion condition. Group failing tests by likely
root cause rather than assigning one agent per test. At most three implementers
may work simultaneously, with fewer when slots or resources require it.

Await every required result. Missing, failed or stale results are gaps, including
an absent independent review. For coordinated work,
[structured dispatch validation](templates/references/dispatch.md) checks the
handoff's declared scope and completion; it does not authenticate evidence or
create permission. Revalidate actual repository state when resuming.

Standalone simplify reruns checks invalidated by its changes. A parent-owned pass
returns exact changed files and invalidated checks for the parent's final gate.
Use native Claude `/simplify` or Codex `codex-simplify` without silently changing
models. Native batch/team mechanics vary; use them only when they can preserve
local work, ownership and the current approved phase. Otherwise use bounded
ordinary assignments. Agent Teams is opt-in, not an installation default.

Before release, `rpi-pre-launch` covers 8 core audit domains: architecture (AR), frontend (FE), backend
(BE), performance (PE), operations (DO), security (SE), QA and UX. Agent surfaces
(AS) additionally apply when implemented tools are exposed to agents. One
investigator can cover several compatible domains; eight domains do not require
eight model instances. Absence of a frontend or service is an inspected fact,
not permission to silently omit a core domain.

Capture each reviewer's IDs and horizons before writing the [16-section report](templates/references/audit-report.md). Check each block and wave entry against that inventory. Preserve the original report bytes and coverage. New audits and repairs require [v2 dispatch](templates/references/dispatch.md) even with one investigator. Old v1 records support historical inspection only.

Verify each disposition against its evidence and the repair candidate. A rejected remedy can leave a real defect open. Architectural exceptions require owner review. Only explicit owner approval for a specific S3 or S4 issue with evidence and reason allows deferral. Carry it into the release notes. Do not infer publication authority from the verdict.

## Verification, diagnostics and release

Declare the project's actual complete CI selection in `.rpi/policy.json` and run
its installed `.rpi/scripts/rpi-verify.py` or documented wrapper. This repository
uses `bash scripts/verify-local.sh`. Checks run sequentially, retain every exit,
and bind results to candidate bytes and runtime identity. Required failures or
skips block acceptance; changed inputs cannot reuse an old passing receipt.

`diagnose` and `rpi-status` inspect the installation without repairing it. For each client missing a valid version in the supplied evidence, the engine tries the available client’s `--version` command. The client can create temporary files.

Keep configuration, discovery, trust and observed execution separate. Missing native observations stay unavailable. A hook
can exist yet be skipped or untrusted. Native permissions retain approval
authority for pushes, pull requests and workflow dispatch; the pre-action hook
only blocks clearly destructive operations and passes everything else through.
It is a best-effort guardrail, not a security boundary, and it never blocks a
command because it failed.
Opt in to the exact-candidate push gate with `require_verification_receipt` and
enable its Git pre-push hook, `.rpi/scripts/rpi-prepush.py`, once per clone. See
[native policy](docs/native-policy.md), [compatibility](docs/compatibility.md) and
[3.0 migration](docs/migrations/v3.md).

The pre-release sequence is `rpi-pre-launch`, `rpi-remediate`, `rpi-update-docs`, then `rpi-release`. Adapt the [release playbook](templates/e2e-pro-playbook-template.md) at setup. Verify the project procedure and record stricter local gates. Require Wave A every time. Select Wave B for unattended or destructive behavior or another documented profile risk. The stock profile exempts documentation-, template- and prose-only releases. When selected, run one `rpi-explore-release` round on an existing authorized immutable candidate. Select Waves C-H by risk and explain exclusions.

Require all eight maneuver rows and cleanup proof. Missing evidence, high-risk skips, missing severity and unresolved S1/S2 block release. Open S3/S4 require explicit owner acceptance with severity and reason in the release notes. Recheck repairs and rerun invalidated gates. Verify recovery against current data. A tag cannot supply its own prerequisite. Use the [release monitor](templates/references/release-monitor.md) for each required transition.

Keep working branches/worktrees local, finish all applicable local checks and
integrate completed work locally. Inspect hosted triggers before one authorized
completed integration push. Never use hosted CI as a debugging loop. Production,
publication and new hosted schedules retain their separate authorization scopes.
Observe the exact published SHA and required workflow/event/check set.

## Model selection

Workflows inherit the owner's active pane model and effort. Optional
[native profiles](docs/model-profiles.md) are explicit session choices. The
installer does not rewrite global defaults, start a model resolver or silently
switch a parent to an economy model. Record requested role, requested model/effort
and source, resolved values where exposed, and evidence source/client version.
An alias or configuration value is a request, not an observed model identity.

For an explicitly selected Claude research/planning launch, the documented
`claude --model best --effort high` uses native controls. Keep the owner's chosen
implementation pane selection. Mechanical economy tasks use a separate selected
session/profile; native overrides can persist or outrank other settings, so no
automatic parent restoration is promised.

## Updates, detach and optional schedules

An update compares current installed bytes even when the source revision has not
changed, so missing resources are still detected. `ready`, `noop` and `conflict`
plans are distinct. Preserve `.rpi/manifest.json`, nonsecret baselines and durable
journals; use the recorded rollback path for interrupted transactions and retain
concurrent user edits. A rollback that a newer edit blocks prints one command line
that saves the edit under `.rpi/local/saved-edits/`, restores the recorded content
and re-runs it; a rollback that was cut off partway is named by `check` with the
`rollback --journal` command that finishes it. Installed files are 0644 or 0755 and a
changed mode is drift that an update repairs. `scripts/install.sh` may be run through a symbolic link.

Detach removes only unchanged components with proven ownership. It preserves project work, owner settings and separate user and plugin installations. Before applying, check shared resources for surviving clients and resolve any retained skill’s dependency on a file marked for removal. Verify the remaining clients afterward.

Expect `check` to report `detached` with exit 0 only after the last client leaves and no owned entries or interrupted transactions remain. Follow reported recovery steps for `action-needed`. A reinstall hint requires a separate decision.

Keep project-specific workflow behavior in a [project overlay](docs/project-overlay.md),
`.rpi/project/<skill>.md`. Each project workflow reads it when present; install, update
and detach never touch it. An overlay adds steps and checks; it cannot grant push, tag,
merge, deployment or publication authority or relax a gate. Editing a managed skill
instead can make later updates conflict.

Schedules require explicit setup and resource authorization. The optional
`templates/scripts/cc-rpi-update-agent.sh` launcher requires `RPI_UPDATE_ENABLED=1`,
absolute `CC_RPI_PATH` and `RPI_PROJECT_ROOT`, and selected `RPI_HARNESS` and
`RPI_ROUTE`. Direct mode also requires `RPI_UPDATE_SKILL_DIR` from actual user
skill discovery. It validates source/resources, uses the matching native workflow
without adding a duplicate plugin in direct mode, and keeps native permissions.
Required unavailable permissions are denied rather than bypassed.

The launcher checks installation state after the native attempt and preserves
both exit statuses in unique ignored `.rpi/local/update-runs/` reports. It refuses
unignored output paths and report paths that contain a symbolic link. It allows one
run per project at a time: a kernel `flock` on the ignored
`.rpi/local/update-runs/launcher.lock` is held by the launcher and by a supervisor
process that runs every provider call (probe, update and Codex fallback) in its own
process group. The provider and any helper it starts do not inherit the lock
descriptor, so a helper that leaves the provider's process group (its own session)
neither holds the lock nor is stopped. When the provider exits, the supervisor stops
whatever it left in the provider's own process group (SIGTERM, then SIGKILL after
10 seconds) before it releases the lock, so no straggler runs on without the lock.
An overlapping run exits with `BLOCKED` before it calls a provider; `lsof` on the
lock file names the holder (the launcher or its supervisor). When the launcher
receives SIGINT, SIGTERM or SIGHUP, or is killed, the supervisor stops the
provider's process group the same way, keeps the lock until that group is gone, and
`status.txt` and `report.md` say what happened: `aborted by SIGTERM` (or
`aborted: the launcher ended` after a kill), worded by phase. During the probe
nothing was changed and no update had started. During the update or the Codex
fallback an update can be half applied: inspect `.rpi/local/transactions`, run the
printed `check` command and use the `rollback --journal` command for an unfinished
journal. During the final check the update had ended and only the check did not
finish. When the supervisor itself is killed, the launcher notices that its end
record is missing, stops the provider's process group from the recorded pid and ends
the run as an abort (`aborted by the loss of its supervisor`) without running
`check`. A signal the caller ignored (`nohup` ignores SIGHUP, a background start
ignores SIGINT) stays ignored by the launcher, the supervisor and the provider, so
the run carries on. Only SIGKILL of the launcher and the supervisor together, or a
machine failure, leaves a provider running; a run directory without `status.txt`
then means the run was cut off. Before every provider call the run checks that the
lock path still names the file it holds and stops otherwise, because deleting or
renaming it lets a new run lock a new file; only the call already in flight can
overlap. The run also starts with a read-only Claude probe (no tools, no file
changes) before any update
starts. A quota or authentication signal from the
probe selects the installed Codex subscription when the `SKILL.md` and lifecycle
contract of its user-scope `rpi-update` skill match the selected source byte for
byte; any other probe failure is reported (as `native_exit=not-run probe_exit=N`,
because no update ran) and blocks the update. An update that
has started never retries through another provider and is not blindly retried
after a partial result. It neither pulls source nor updates global user
skills, native caches, models or schedules. Plugin manager updates remain separate.
Verify the actual scheduler environment/authentication and keep local recovery
records; do not assume a universal launchd file-descriptor requirement.

The update provider is always Claude unless the probe reports a quota or
authentication limit, and then it is Codex; `RPI_HARNESS` only scopes which
installation (Claude, Codex or both) is updated. The Codex prompt names the
installed user-scope skill and the project and carries no Claude slash command.
The Codex fallback runs with `sandbox_workspace_write.network_access=false`: the
update reads and writes local files and runs local Git and engine commands, and its
prompt forbids fetching or pulling, so sandboxed commands need no network. The
probe stops after `RPI_UPDATE_PROBE_TIMEOUT_SECONDS` (default 300; `0` disables
it): its whole process group is killed and the run ends with a `BLOCKED` message. The
update itself has no timeout, because stopping a half-applied update is the owner's
decision. If an update hangs, run `lsof` on `.rpi/local/update-runs/launcher.lock`
and send SIGTERM to the launcher it names (the launcher then stops the provider as
described above), inspect `.rpi/local/transactions`, roll back an unfinished journal
with the printed `rollback --journal` command, and run the launcher again; the lock is
released when the launcher and its supervisor have exited.

Where a block is recorded depends on how far the launcher got. A block before the
run directory exists (opt-in, source and target validation, missing Git or Python,
the ignore and symbolic-link checks, a refused or unopenable lock) goes to standard
error only and creates no run directory, because no run has started; look in the
scheduler's own log. Every `BLOCKED` after the run directory exists is also written
to that directory's `report.md` and `status.txt`, and an abort is recorded as a
failure (never exit 0).

## Further reading

The index contains 90 operational rules with permanent IDs. The distribution
manifest owns native component counts.

| Topic | Reference |
| --- | --- |
| Methodology and reading order | [methodology/README.md](methodology/README.md) |
| Context and durable handoffs | [context engineering](methodology/context-engineering.md) |
| Assignment design | [agent design](methodology/agent-design.md) |
| Testing and release evidence | [testing](methodology/testing.md) |
| Publication policy | [push accountability](methodology/push-accountability.md) |
| Model choices and costs | [cost monitoring](methodology/cost-monitoring.md) |
| 63 documented errors | [error catalog](patterns/agent-errors.md) |
| Index of 90 rules | [quick reference](patterns/quick-reference.md) |
| Current component inventory | [distribution manifest](templates/distribution.json) |
| Project adaptation | [setup checklist](templates/setup-checklist.md) |
| Worked examples | [examples](examples/README.md) |

The methodology draws on HumanLayer's opencode-rpi and ACE-FCA framework, adapted
to native Claude Code and Codex workflows through shared authored sources.
