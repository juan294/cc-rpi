# Push Accountability

> Every push that triggers shared CI requires verification. No
> exceptions. No matter how small the change.

## The Problem

Without push accountability, the most common failure mode is "push and forget" — the agent pushes code, moves on to the next task, and never checks whether CI passed. By the time someone notices, multiple commits may have piled on top of a broken build.

## The Protocol

Keep working branches and worktrees local. Finish applicable tests, coverage,
typechecks, lint, build and deployment preflight locally, resolve failures,
and integrate completed work locally into the documented integration branch.
Inspect workflow and deployment triggers before the single authorized push of
that completed branch. Never create Vercel Preview deployments or publish
working branches/PRs for experimentation. If an integration push would create a
Preview, stop before pushing and use only a documented, non-destructive bypass.
Production publication remains separately and explicitly authorized. Read-only
inspection of existing runs and deployments is allowed.

### Sequence

1. Complete, review, simplify and verify the authorized local work.
2. Integrate completed local branches and verify the integrated candidate.
3. Inspect remote workflow/deployment triggers; publish only the authorized
   completed integration branch once. Production remains separately authorized.
4. Inspect every expected run for the exact pushed commit. A missing or pending
   run is not a pass. Read-only background monitoring may keep the main session
   available without granting the monitor publication rights.
5. On failure, read existing logs, reproduce and repair locally, and report the
   failed remote result. Do not rerun hosted jobs or push iterative fixes.
   Any follow-up publication requires authorization after full local gates.

### Background Agent Pattern

```text
Monitor expected workflows for <published-sha> on <integration-branch>.
Read existing statuses/logs only. Report pending, missing, failed and passed
runs accurately. Diagnose failures locally; do not push, rerun jobs, deploy,
create PRs or modify remote settings.
```

## Rules

1. **Monitor the commit, not just the latest run.** Concurrent remote work can
   make branch-only `--limit 1` queries report the wrong candidate.
2. **Local debugging only.** Existing remote logs are evidence; new hosted
   runs are not an experimentation mechanism.
3. **Preserve task scope and ownership.** Coordinate repairs that overlap other
   local work. Never clean up a worktree before preserving all its artifacts.
4. **Report failures honestly.** A local repair does not retroactively turn
   the already-failed remote run green.

## What CI Failure Looks Like

Common CI failure categories and how to investigate:

| Category | Investigation | Fix Pattern |
|----------|--------------|-------------|
| **Type errors** | Read the typecheck output line by line | Fix types in the reported files |
| **Lint errors** | Read the lint output | Apply autofix or manual corrections |
| **Test failures** | Run the specific failing test locally | Debug and fix the test or implementation |
| **Build failures** | Read the build log for the first error | Fix import/export issues, missing deps |
| **Dependency issues** | Check lockfile, run install | Regenerate lockfile, fix version conflicts |

## Monitor and repair

Follow the [release monitor](../templates/references/release-monitor.md) for all required events and checks. Trace missing producers immediately. Keep earlier attempts, logs and exits. Send coordination failures to the routing owner with the repository, source commit, expected event, run URL if present and failure.

Use [rpi-fix-ci](../templates/skills/rpi-fix-ci/SKILL.md) to reproduce the first failure locally. Compare source, environment and coordination explanations. Group related failures by cause and file ownership. A broken fixture can explain twenty failures. Inspect the fixture and its callers once and recheck all twenty. Preserve test strength. Verify the combined repair locally. Report the failed remote outcome and any remaining blockers. A rerun or new push needs separate authorization.

## Integration with RPI

Push accountability sits between the Implement and Validate phases:

1. **Implement** — Write code, review, simplify, verify, commit and integrate locally
2. **Validate** — Review the implementation and complete local gate evidence
3. **Authorized publication** — Inspect triggers, push once, monitor exact-commit runs

Remote status is reported independently from local acceptance evidence.
