# cc-rpi release verification profile

This adapts the [release playbook](../templates/skills/rpi-release/references/e2e-pro-playbook.md)
to a public blueprint and portable CLI distribution. It does not invent a web
deployment, application datastore, registry publication or production smoke test.

## Project and environment

| Area | Project value |
|---|---|
| Product and artifact | Public `juan294/cc-rpi`; Markdown workflows, Python/Bash tools and generated native packages at an exact Git commit and annotated version tag |
| Build | `python3 templates/scripts/rpi-distribution.py render --source . --output generated`; checked generated files are the distributable artifact |
| Integration and publication | Main-only topology; implementation in an isolated local branch/worktree, reviewed local fast-forward to `main`, one authorized main push, then exact named tag and GitHub release |
| Owner and authority | Repository owner authorizes release version, remote compute and any rollback; an implementation request alone does not authorize production |
| Complete gate | `bash scripts/verify-local.sh`: ten ordered checks declared in `.rpi/policy.json`, including measured subprocess coverage and nonempty test inventory |
| Unit/integration selection | `python3 scripts/verification-checks.py unit-tests`; same authoritative results feed coverage on identical candidate/runtime |
| Lint and types | ShellCheck, Markdown links/frontmatter and count/version/skill/drift checks; Python compilation, JSON/YAML/native schemas. No separate application typechecker exists. |
| Native E2E | Version-bound Claude and Codex package discovery, selector, workflow and permission cases in disposable projects; recorded outside the published source |
| Datastore/storage/events | No product service; synthetic files, Git receipts and local lifecycle journals. PostgreSQL recipe acceptance uses a disposable local database. |
| Authentication/vendors | Existing owner native-client authentication for authorized inference. GitHub publication and existing Portfolio reporting are separate remote effects. No payment, mail or hardware integration. |
| Observability | Candidate-bound `.rpi/local` verification, coverage and native transcripts; public handoff contains sanitized conclusions. |
| Rollback | Select the previous native plugin version; preview and apply receipt-backed project reconciliation or use the specific preserved lifecycle journal. Never reset custom content indiscriminately. |

| Environment | Artifact and fidelity | Authorized writes and limits |
|---|---|---|
| Local macOS | Exact candidate; real filesystem and CLI consumers | Synthetic fixture writes and owner-authorized repository changes; loopback reporting only |
| Local Linux | Select the offline checks below from the complete release diff | Use disposable copies and record image IDs and cleanup |
| Native harness fixtures | Digest-bound extracted packages; real clients and inference authentication | Synthetic local files and fake Git transport only; ambient capabilities and client versions recorded |
| GitHub Actions | Exact published main SHA; Validate plus Coverage and its Portfolio report | One authorized completed-main push after local gates; no hosted debugging retries |
| Preview/staging/production app | No applicable application target | No Vercel Preview or production deployment is part of this release |

## Choose local checks

Run the complete macOS gate for every release. Compare the last released tag with the exact candidate using `git diff --name-status --no-renames` and inspect the changes, including deleted files. Record both revisions and the selection. If only prose or instructions changed, stop at the first row. Otherwise apply every matching row. If the range or impact is unclear, run all rows.

| Change since the last release | Additional offline checks |
|---|---|
| Only prose or instructions, including generated copies | None from this table. Keep the applicable native workflow and permission checks. |
| Executable behavior, including scripts in templates, hooks, verification code, packaging or runtime configuration | Run `bash scripts/verify-local.sh` in a pinned Ubuntu 24.04 amd64 environment with the tool versions from [Validate](../.github/workflows/validate.yml). Use an isolated clean Git checkout at the candidate SHA without credentials. |
| Python compatibility, dependencies, supported runtime floor, paths, encoding, permissions, processes, signals, packaging or installation behavior | Run the same Ubuntu gate with Python 3.11 as well. |
| Package contents, runtime dependencies, lifecycle or isolation tests | Run the [isolated package tests](#isolated-package-tests) on the extracted Codex package. |
| Scheduler installer, its inputs or dependencies, agent discovery, schedule format, lifecycle contract or fixture | Run the [disposable scheduler check](#disposable-scheduler-lifecycle-acceptance). |

These are local release checks. Keep hosted CI routing, selected charters, database checks and plan-specific requirements unchanged. Use pre-provisioned images only. Record the image ID, platform, tool versions, input hashes, commands and exits. A missing selected environment blocks its check. The two isolated fixtures below can use the host's Linux architecture. Neither provides Ubuntu amd64 evidence.

## Required obligations

Wave A is enforced by the nonempty machine-readable check inventory, aggregated
exits, candidate/runtime identity, measured executed tests and coverage receipts.
Missing, failed, stale or substituted required evidence blocks acceptance.
Loopback report tests verify signing, rejection and retry behavior with synthetic
credentials; they never contact Portfolio during preflight.

This profile selects Wave B because cc-rpi's scripts run unattended or change
files on adopters' machines. A release that changes only documentation,
templates or prose skips it; Wave A still applies. Wave B uses two independent
fresh-context charters on an immutable candidate: ownership/recovery and
policy/verification/reporting. Each attempts all eight maneuvers, adapting
locale/device to shell, encoding or execution context. Reports include concrete
observations, all findings with an S1-S4 severity, high-risk gaps and cleanup
evidence.

Run one round per candidate. Block release on missing evidence or severity, high-risk skips and open S1 (data loss, a security boundary breach or a broken core workflow) or S2 (a normal-use defect with no workaround, including a false block). For each open S3/S4 require explicit owner acceptance with severity and reason in the release notes and later repair. The pre-action shell hook and opt-in receipt gate guard against mistakes. An incidental spelling or path bypass alone rates S3 at most. Verify each repair directly and rerun invalidated gates without repeating the full round.

Check that recovery preserves current adopter data before any authorized restore. Follow the [release monitor](../templates/references/release-monitor.md) for required events on each exact commit. Resolve missing prerequisites before tagging.

The selected C-H work is proportional to this product: the distribution manifest
and finding ledger map capabilities; nine adopter/harness combinations exercise
important interactions; lifecycle transaction and policy tests cover state changes;
extracted native packages and local Linux supply environment fidelity. A separate
capability service, combination compiler, production vendor cadence and hardware
arcs are inapplicable. The full platform program is not claimed implemented.

For v2.0.0, native evidence covers 16 named scenarios, with failed infrastructure
attempts and necessary bounded reruns recorded separately. Evidence can be reused
only when its actual input hashes remain unchanged. Documentation-only updates
do not imply rerunning unaffected native inference, but final local gates bind the
complete integrated candidate.

## Publication evidence

Before pushing, inspect GitHub workflows/webhooks and connected deployment
projects read-only. A discovered Vercel Preview trigger blocks publication.
Record the exact integrated SHA and accepted local, native and any selected charter evidence, push
completed `main` once, and require both expected push workflows to succeed for
that SHA. Then create and push only the requested annotated version tag at that commit and publish
the reviewed notes with `gh release create --verify-tag --notes-file`.

Read back the tag target and release identity before calling the version released.
Remote-only failures stay failures and are diagnosed locally; no automatic rerun
or repair-and-repush loop is authorized by this profile. Preserve operational
evidence in its ignored local location when it is still needed for recovery.

## Isolated package tests

Use a local `node:24-bookworm` image with Bash, Git and Python 3.11+ for both isolated fixtures. Resolve the tag once to an immutable local ID and use that ID for both. Run from the extracted candidate root, outside the working checkout. Only synthetic directories and the selected fixture inputs may be mounted. Never mount owner homes, credentials or the Docker socket. Record the daemon and task ownership before running. Verify removal of task containers afterwards.

```bash
set -eu
image=$(docker image inspect --format '{{.Id}}' node:24-bookworm)
printf 'Fixture image %s\n' "$image"
RPI_PACKAGE_TEST_IMAGE="$image" RPI_PACKAGE_TEST_SOURCE="$PWD/generated/codex" \
  python3 -m unittest discover -s tests -p test_package_runtime.py -v
```

## Disposable scheduler lifecycle acceptance

Use the same image ID. If this is the only selected fixture, resolve `image` as above. The installer uses a fake `launchctl` and real plist files. The check covers repeated installation, removal, failure and interruption. Only the synthetic agent runs. This does not establish host launchd behavior. The fixture requires an unchanged container root HOME and an empty work directory.

```bash
set -eu
mkdir -p .rpi/local
: "${image:?Set the local fixture image ID first}"
work=$(mktemp -d "$PWD/.rpi/local/scheduler-acceptance.XXXXXX")
printf 'Scheduler evidence %s on %s\n' "$work" "$image"
docker run --rm --init --pull never --network none \
  --cap-drop ALL --security-opt no-new-privileges \
  --mount "type=bind,src=$PWD/tests/fixtures/scheduler-lifecycle.py,dst=/input/scheduler-lifecycle.py,readonly" \
  --mount "type=bind,src=$PWD/templates/scripts/agents/install-agents.sh,dst=/input/install-agents.sh,readonly" \
  --mount "type=bind,src=$work,dst=/work" \
  --entrypoint /usr/bin/python3 "$image" /input/scheduler-lifecycle.py --disposable-container
```

Require exit zero. Preserve `evidence/results.json` and `evidence/cleanup.json` from the printed directory outside the disposable snapshot. Verify the installer and fixture hashes, empty fake registry, preserved owner sentinel, absent managed plists and reaped child. Ordinary CI keeps the portable status tests.
