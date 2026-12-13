# Ownership-Aware Lifecycle Execution

Resolve an actual local RPI source from the selected native package metadata or
recorded installation source receipt. The Codex package carries its runnable
source under `runtime/`; the Claude package and a source checkout use their
package/checkout root. Direct installations resolve the recorded user-local
source receipt. Verify `templates/distribution.json` and the engine beneath the
resolved source. Resolve the target project from the request and verify it before
mutations. If source metadata is unavailable, request its actual local path;
never substitute a personal checkout or edit a plugin cache.

For a plugin invocation, first obtain this skill's actual installed directory
from the native invocation metadata or the file being read, and bind it to
`RPI_SKILL_DIR` with safe quoting. Resolve relative to that verified directory,
never relative to the shell's current working directory. Use only the matching
package layout below.

Codex: the installed `skills/rpi-update/` directory resolves its source as:

```bash
RPI_SOURCE=$(cd -- "$RPI_SKILL_DIR/../../runtime" && pwd -P)
```

Claude: the installed `generated/claude/skills/rpi-update/` directory resolves
the package root as:

```bash
RPI_SOURCE=$(cd -- "$RPI_SKILL_DIR/../../../.." && pwd -P)
```

The same relative layouts apply to the other lifecycle skill directories.
Direct installations use the explicit user-local source receipt instead of
either cache layout. Verify the resolved files before invoking anything:

```bash
test -f "$RPI_SOURCE/templates/distribution.json" &&
  test -f "$RPI_SOURCE/templates/scripts/rpi-distribution.py"
```

Set `RPI_SOURCE` and `PROJECT` to verified absolute paths. For installation, select the clients and one route per client. The example uses both clients with the same `RPI_ROUTE` (`plugin` or `direct`). Claude plugins expose the whole package. Use direct for selective Claude installs. Check actual enabled Codex modules. Read engine help for selection arguments.

Set `RPI_PLAN` to a fresh absolute filename in the target's ignored `.rpi/local/plans/` directory. Keep paths and request text as data. For `--action update` omit selection overrides to keep recorded routes, clients and domains. For `--action detach` select only the clients in scope.

```bash
python3 "$RPI_SOURCE/templates/scripts/rpi-distribution.py" plan \
  --source "$RPI_SOURCE" --target "$PROJECT" --harness both \
  --route "$RPI_ROUTE" --action install --output "$RPI_PLAN"
```

Stop on a nonzero exit, an interrupted transaction or a live writer. Never use a pre-existing file after planning fails. Match the saved request to the intended project, source, action and selection. Check the actual operations, preimages, conflicts, recovery location and budgets. For a `ready` plan, report the returned `apply_command` and use that exact path. Apply only after review and authorization.

```bash
python3 "$RPI_SOURCE/templates/scripts/rpi-distribution.py" apply --plan "$RPI_PLAN"
```

Verify the remaining installation without overriding its recorded selection. This also covers partial detach. Inspect registrations and actual native access separately. Preserve local changes if any resource or engine input is unavailable.

```bash
python3 "$RPI_SOURCE/templates/scripts/rpi-distribution.py" check \
  --source "$RPI_SOURCE" --target "$PROJECT"
```

The project manifest owns selected components and nonsecret content-addressed
baseline bytes. Shared user lifecycle state is separately owned under the user's
configuration directory. Native package managers own plugin caches; the engine
never three-way merges those caches or claims package update/rollback ownership.

Preserve unknown data. A filename or heading cannot establish ownership. Verify root and nested rule access and check for duplicate user, project or plugin registrations.

For v1 migration, a sync metadata file is only a hint. Supply `--legacy-base`
only with a verified immutable commit available in the local source history and
known rendering parameters. Without that evidence, retain custom/unknown legacy
files and review the concrete reconciliation rather than asserting ownership.

Read the plan's status before applying: `ready` is a reviewable change, `noop`
needs no mutation, and `conflict` blocks the selected operation set. Exit 0 means
healthy/success/no-op, exit 2 reports action-needed drift or conflicts, and exit 1
reports invalid input or dependencies. Preserve the diagnostic and recovery path;
do not turn a nonzero result into an apparently successful setup.

Recheck hashes before applying. A later owner edit invalidates the plan. Preserve the edit and replan on the same target. A same-version check still detects damaged files.

If a writer is active, wait for it. Inspect eligible recovery journals newest first. Show the exact `rollback --journal` command for the affected transaction. Reconcile later edits and replan after recovery. The engine has no resume command. Never delete state to clear a conflict.

For recovery, read the recorded transaction's journal and bind its verified
path to `RPI_JOURNAL`. Rollback rechecks current hashes and must preserve
concurrent user edits:

```bash
python3 "$RPI_SOURCE/templates/scripts/rpi-distribution.py" rollback \
  --journal "$RPI_JOURNAL"
```

If rollback reports a conflict, retain the journal and affected files for
reconciliation; do not force restoration or delete recovery state.

A valid plan is reviewable evidence. Apply only within the user's actual scope;
preexisting authorization persists. Production, remote publication, destructive
user-data removal and remote settings changes retain their separate boundaries.
No working-branch publication, hosted debugging loop, Vercel Preview creation or
automatic fleet rollout is part of any lifecycle workflow.
