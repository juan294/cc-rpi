# Bounded assignment and audit handoffs

Use a handoff for delegated results. A small parent-owned task outside audit and remediation can use the current record. New audits and repairs always need v2, including parent-only work. The helper validates supplied records. Check the original evidence, actual diff, owner decisions and release charter separately. A pass cannot verify a signature, authorize work or replace a missing maneuver.

## Invocation

Resolve both scripts together under the active skill. The shell example assumes `skill` names that directory, `audit_candidate` is the independently verified audit identity and `repair_candidate` is the measured repair identity. Run from the project root. Stop on any nonzero exit. Never parse a report after field validation fails.

```sh
set -eu
report=docs/agents/pre-launch-report.md
coverage=docs/agents/pre-launch-coverage.json
python3 "$skill/scripts/validate-findings.py" "$report"
python3 "$skill/scripts/rpi-dispatch.py" "$coverage" --expect-phase pre-launch --current-candidate "$audit_candidate" --report "$report"
```

Run these checks at synthesis, before any repair and on resume. The first checks fields only. Verify the approved original snapshot separately from the live repair checkout and existing decisions. Never substitute the repaired tip for the audit candidate. At completion run the checks above and then the following command.

```sh
python3 "$skill/scripts/rpi-dispatch.py" docs/agents/remediation-coverage.json --expect-phase remediate --current-candidate "$repair_candidate" --report "$report" --coverage "$coverage"
```

Supply the expected phase from the active workflow. Never trust a record to select its own checks. Preserve the source pair unchanged. On a mismatch recover the approved bytes and reviewer returns, reconcile earlier decisions and repeat invalidated work. For other workflows run `python3 "$skill/scripts/rpi-dispatch.py" docs/agents/dispatch.json --current-candidate "$candidate"` with the measured identity. Follow the [handoff](handoff.md).

Exit 0 confirms structural completion, 1 signals validation gaps and 2 signals an input or usage error. To inspect historical v1 audit or repair records, use the separate `--inspect-v1` option with the historical handoff and `--report`. Exit 3 means readable history only. Never convert it in place. Recover independent returns or repeat the affected reviews before v2 acceptance.

## Shared record

Use `schema_version` 2 for `pre-launch` and `remediate` and 1 for unrelated phases. Reject duplicate JSON keys. Record a nonempty `objective` and `candidate` identifying all tested inputs including uncommitted changes. A SHA alone cannot identify a dirty worktree. Record the source inputs before producing evidence. In projects that track reports, keep a separate identity for the final tree. A coverage file cannot contain its own digest. Verify that only the named evidence outputs differ, rerun affected checks and apply the project gate to all tracked changes.

- Include `phase` in `approved_phases`. Supported phases are `research`, `assess`, `plan`, `implement`, `pre-launch`, `remediate`, `simplify`, `update-docs`, `release` and `validate`. Set `next_phase` only when approved.
- Set `resource_limit` from 1 to 3 using available capacity. Count distinct simultaneous implementer owners. Use the same `concurrency_group` for overlapping work. Group related failures by cause. Twenty failures in one fixture can share an assignment if its evidence covers all twenty.
- Each entry in `assignments` needs a unique `id`, `owner`, `role` (`investigator`, `implementer` or `reviewer`), `objective`, `allowed_actions`, `allowed_files`, `evidence_contract`, `resource_constraints`, `completion_condition`, `domains`, `root_causes` and `concurrency_group`. Require nonempty text and nonempty lists of actions and files. Domains and causes may be empty lists. Use literal repository-relative paths. A trailing slash includes descendants. Avoid globs, absolute paths and traversal.
- Return one entry per assignment in `results`. Include `assignment_id`, `status`, `candidate` and five string lists, `evidence`, `domains`, `root_causes`, `actions` and `changed_files`. Evidence must be nonempty. Use `complete` only for work done on the named candidate. Return every assigned cause and domain. Keep actions and files in scope. Declare `write` for changes. Audit work allows only `read` and `check`.
- Keep missing, failed, stale and incomplete work visible until recovered. Require a completed independent review on the current candidate for implementation and remediation. A contributor who edited the candidate in any assignment cannot count as its independent reviewer.

## Audit and repair example

Keep the original domain returns with their evidence before synthesis. In each result map every inspected domain to its original IDs and exact horizons under `expected_findings`. An empty list records an inspected domain. Cover all eight core domains and AS when applicable. Preserve evidence of applicability or absence. Before launch, After launch and Later correspond to waves 1, 2 and 3. Compare every block and wave row against those returns. After synthesis bind the exact approved report bytes, including line endings, with SHA-256. A digest alone cannot detect an omitted finding.

The two fictional records below accompany the reading list example in the audit report reference bundled with pre-launch and remediation. The report starts at its title and includes the final newline. The investigator and repair reviewer retain separate evidence. Use actual returns in real work.

```json
{
  "schema_version": 2, "phase": "pre-launch", "approved_phases": ["pre-launch"],
  "candidate": "list-before", "objective": "Check saved books during a refresh", "resource_limit": 1,
  "audit": {
    "agent_surface": {"applicable": true, "evidence": ["src/tools.ts:6"]},
    "report_sha256": "3771232bdb9286c4ccc1a94853d9be8c39fa200839685650fc7683f5ec8afc5e"
  },
  "assignments": [{
    "id": "journey", "owner": "reader", "role": "investigator", "objective": "Trace refresh and retry",
    "allowed_actions": ["read", "check"], "allowed_files": ["src/", "tests/"],
    "evidence_contract": "Return source, checks and all IDs per domain",
    "resource_constraints": "One offline check at a time", "completion_condition": "Each domain inspected",
    "domains": ["AR","FE","BE","PE","DO","SE","QA","UX","AS"], "root_causes": [], "concurrency_group": "audit"
  }],
  "results": [{
    "assignment_id": "journey", "candidate": "list-before", "status": "complete",
    "evidence": ["review/journey.txt", "src/list.ts:28", "tests/list.test.ts:19", "src/tools.ts:6"],
    "domains": ["AR","FE","BE","PE","DO","SE","QA","UX","AS"], "root_causes": [],
    "actions": ["read", "check"], "changed_files": [],
    "expected_findings": {
      "AR": [], "FE": [{"id":"FE-H1","horizon":"Before launch"}], "BE": [], "PE": [], "DO": [], "SE": [],
      "QA": [{"id":"QA-M1","horizon":"After launch"}], "UX": [], "AS": []
    }
  }]
}
```

Use one evolving `docs/agents/remediation-report.md` for risk, owner, test, commit or reason, evidence and status per ID. Group work by wave and cause. Reconcile against prior results before repeating work. A partial wave keeps all open IDs and cannot certify completion.

```json
{
  "schema_version": 2, "phase": "remediate", "approved_phases": ["remediate"],
  "candidate": "list-fixed", "objective": "Preserve saved books on failed refresh", "resource_limit": 1,
  "assignments": [{
    "id": "repair", "owner": "author", "role": "implementer", "objective": "Separate failure from empty success",
    "allowed_actions": ["read", "write", "check"], "allowed_files": ["src/list.ts", "tests/list.test.ts"],
    "evidence_contract": "Test both results", "resource_constraints": "One local worktree",
    "completion_condition": "Refresh and retry pass", "domains": [], "root_causes": ["empty-fallback"], "concurrency_group": "fix"
  }, {
    "id": "review", "owner": "maintainer", "role": "reviewer", "objective": "Challenge the restored list",
    "allowed_actions": ["read", "check"], "allowed_files": ["src/", "tests/"],
    "evidence_contract": "Report observed list after failure and deletion", "resource_constraints": "Read only",
    "completion_condition": "Both decisions checked", "domains": [], "root_causes": [], "concurrency_group": "review"
  }],
  "results": [{
    "assignment_id": "repair", "status": "complete", "candidate": "list-fixed", "evidence": ["checks/refresh.txt"],
    "actions": ["read", "write", "check"], "changed_files": ["src/list.ts", "tests/list.test.ts"],
    "domains": [], "root_causes": ["empty-fallback"]
  }, {
    "assignment_id": "review", "status": "complete", "candidate": "list-fixed", "evidence": ["review/refresh.txt"],
    "actions": ["read", "check"], "changed_files": [], "domains": [], "root_causes": []
  }],
  "behavioral_change": true,
  "tdd": {"regression":"failed refresh keeps three books", "red":{"sequence":1,"evidence":"checks/lost-list.txt"},
          "green":{"sequence":2,"candidate":"list-fixed","evidence":"checks/refresh.txt"}},
  "simplify": {"mode":"parent","changed_files":["src/list.ts","tests/list.test.ts"],"invalidated_checks":[],"checks":[]},
  "findings": [
    {"id":"FE-H1","disposition":"resolved","evidence":["src/list.ts:28","checks/refresh.txt"]},
    {"id":"QA-M1","disposition":"resolved","evidence":["tests/list.test.ts:19","review/refresh.txt"]}
  ]
}
```

## Applicable acceptance records

Determine applicability from the request and actual diff. Missing evidence cannot exempt required work.

- For behavior changes set `behavioral_change` to true. Use `tdd` as in the example with the same regression, nonnegative integer sequence numbers, red before green and the green candidate matching the current one. Check the actual failing and passing output.
- Each entry in `findings` needs a unique `id`, a `disposition` and a nonempty `evidence` list. Use `resolved` after verification, `rejected` for a demonstrated false positive or `architectural_exception` with `owner_review` for an owner-reviewed decision. A bad remedy alone leaves the defect open. Complete remediation needs one disposition per original finding.
- For `accepted_known_issue` include `release_severity` S3 or S4, `reason` and an `owner_approval` reference ending in `#` and the exact ID, such as `decisions.md:5#FE-H1`. Use a single token without spaces. Open that source independently. Verify the decision, severity, reason and release. A missing, conflicting or fabricated decision leaves the finding open even if the structure passes. Include approved issues in release notes. Never defer S1 or S2. A strategic ID cannot establish release severity.
- In `simplify` use `mode` of `parent` or `standalone`. Return `changed_files` equal to the union of successful changes and list `invalidated_checks`. For standalone work include each invalidated check in `checks` with `id`, `status` of `pass`, `candidate` and `evidence`. In parent mode set `checks` to an empty list and return required reruns to the gate owner.
- Optional `context` records `supplied_version` and boolean `docs_authorized`. Omit already supplied `release_version` and `docs_authorization` from `decisions_requested`. Production authorization remains separate. Verify adopter gates and release charters independently.
