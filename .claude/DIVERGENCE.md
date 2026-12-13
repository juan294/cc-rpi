# Divergence Manifest

`templates/` is the canonical product. `generated/` contains deterministic native
Claude/Codex output from `templates/distribution.json` and the two adapters.
Never hand-edit generated files. The renderer checks exact source coverage,
resources, metadata, instruction blocks and self-application.

## Generated self-application

The manifest selects direct self-application for both harnesses, project-scope
workflows, the Codex-only helper and this repository's domain modules. Individual
`.claude/skills/` and `.agents/skills/` links point into the matching generated
skill directories. The four user lifecycle skills are not duplicated at project
scope. Native plugin registration must not duplicate these direct registrations.

Shared universal RPI and push policies render once into marked root AGENTS blocks;
CLAUDE imports AGENTS. The old local `rules/rpi-details.md` divergence is removed:
project facts in AGENTS specify main, so a second always-loaded workflow body is
unnecessary. The remote-budget rule is consolidated into push accountability.
Seven rule bodies remain available under `.rpi/rules/`; only five conditional rules
are native Claude registrations. Codex uses the explicit root task/path map.

`rpi-distribution.py check-generated` compares a fresh render, and `check-self`
checks the selected full native directories, root blocks and rule mappings.
Copies are valid where native symlink support is unavailable, provided bytes
match; native Windows execution is not claimed without testing.

## Linked

The following compatibility/infrastructure files remain linked directly to
`templates/`. The other generated registrations are enumerated by the distribution
manifest, avoiding a second hand-maintained inventory here.

| File |
| --- |
| `hooks/guard-bash.sh` |
| `hooks/verify-edit.sh` |
| `scripts/contract-metrics.py` |
| `scripts/validate-findings.py` |
| `scripts/verify-counts.sh` |
| `scripts/verify-skills.sh` |
| `scripts/verify-version.sh` |

## Policy behavior change
There are no divergent policy wrappers. The canonical `guard-bash.sh` is a
destructive-operation denylist: it blocks only the forms listed in
`docs/native-policy.md` and passes everything else, including its own missing
prerequisites, to native permissions. Passage emits no native allow decision;
trusted native permissions retain approval authority. Registration is not proof
of trust or observed enforcement; actual client acceptance is tracked separately.

## Compatibility and local ownership

The [3.0 migration guide](../docs/migrations/v3.md) maps all former names. Only native collision documentation for `plan` and `status` and the explicit `update` notice remain in `templates/commands/`. Exact historical ownership and recovery bytes are required to remove managed registrations. A filename alone cannot establish ownership.

Draw.io stays local in `.claude/skills/drawio/` and `.agents/skills/drawio/`. It has no exported
`templates/skills/` counterpart and is not one of the 12 domain skills. Preserve
its editable sources and specialized desktop exporter instructions during
self-application, update and detach. Local contributing/git recipes and project
facts likewise remain repository-owned extensions.
