# Project overlays

A project overlay adds local steps and checks to one project workflow. The project owns the file and reviews it with the stock procedure. A matching v2 header identifies the workflow entry and its inline authority rules. It excludes bundled references. It cannot grant permission or prove that an agent read the file.

## Location and ownership

Track one file per workflow in `.rpi/project/`, for example `.rpi/project/rpi-release.md`. Both clients use that path. The 16 project workflows carry the read instruction inline. The four lifecycle skills (`rpi-adopt`, `rpi-bootstrap`, `rpi-detach` and `rpi-update`) have no overlay. Install, update and detach leave these files alone. Keep the directory and files in the project as regular directories and files. Diagnostics skip dotfiles and reject links.

## File format

For a new overlay, put the procedure in the named file. Run `rpi-status` or `diagnose`. A missing header initially produces `invalid`. Check the installed procedure in each selected client. When the report offers a common `header_line`, insert that exact line at the top after review. The file below the header can be as short as this example.

```markdown
# Project overlay for rpi-release

## Procedure

Compare the local version badge with the release notes before preparing a candidate.
```

An explicit exception to a procedural detail goes under `## Declared overrides`. For each exception use five consecutive lines in this order. Start with `- Stock rule:` and the quoted stock sentence. Indent each remaining field by two spaces. Give `Override:` the replacement step, `Reason:` the reason, `Source:` the original document or commit and `Owner decision:` the date and recorded decision. Keep each value on its own field line. Omit the section when there are no exceptions. A project choice the skill already permits belongs in `## Procedure`.

The old `written-against` value is the first 12 hexadecimal characters of `source.authored_sha256`. The diagnostic keeps those prefixes under `current` for compatibility. New headers use `v2-` and the full SHA-256 of the engine's serialized list of version 2, skill name, procedure digest and authority digest. The procedure digest covers `SKILL.md` including metadata and lead text, except for the insertion marker. The authority covers the path, read requirement and gate language. A reviewed explanation of how to find the hidden directory can change without invalidating the header. The full fragment and rendered bytes still have separate integrity checks.

## Statuses

Read the per-client `details` even when the summary shows one problem. Diagnostics report file names and metadata without printing overlay text. An empty list means no visible overlays were found. A successful diagnostic exit means the report ran.

| Status | Meaning and recovery |
| --- | --- |
| `present` | The entry and authority match the header. Check required references separately. |
| `stale` | The v2 procedure or authority differs. Compare the changes, reconcile copies and review the file before replacing the header. |
| `review` | Check legacy migration, incomplete records, local changes, competing registrations or unsupported declarations. Repeat diagnosis after reconciliation. |
| `unavailable` | A required copy is missing or the client uses a plugin. Verify the actual installed package and loaded workflow in that client. Preserve the overlay. |
| `inert` | A copy lacks the overlay section. Check local changes and inspect the `rpi-update` plan before updating. |
| `invalid` | Check the path, installed workflow name, file type, encoding and first line. Correct the cause and run diagnosis again. |

`overrides` counts complete records. `override_format` distinguishes `absent`, `recognized`, `mixed` and `unknown`. An unreadable or unexamined file has `unavailable` coverage. Fenced examples do not count. Read mixed and unknown formats yourself. Zero recognized entries cannot prove that the file contains no exceptions.

During update, compare each changed required reference with the local steps and overrides for every workflow that uses it, even when the status is `present`. For example, a new owner approval requirement in `references/handoff.md` can change what `rpi-implement` must record while its header stays the same. Report the obligation and any conflict before applying the update.

The report offers a header only for a common verified target. If clients disagree, align them first. An old installation can still match its original header. Review once when moving to the new identity. See the [3.0 migration guide](migrations/v3.md).

## What an overlay can and cannot do

An overlay can add checks and make the procedure stricter. It cannot authorize push, tag, merge, deployment or publication. It cannot relax release, merge, verification, phase acceptance, safety, data, cleanup or authorization requirements. A source commit establishes where text came from. Check the actual owner decision before accepting an exception.

## Enforcement

A file saying “publish after checking the badge” grants no authority. An explanation request permits inspection. A request to fix the local badge permits that edit. Neither authorizes publication. The parser reports structure only. Ordinary pushes and tag creation can pass the [native hook](native-policy.md). Check the current owner instruction, client permissions and actual tools, especially in unattended sessions.
