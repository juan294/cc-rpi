# cc-rpi 3.0 implementation notes

## Phase 1. Overlay compatibility

This local checkpoint implements phase 1 of `2026-12-13-cc-rpi-v3.md` and `phase-1.md`. Base `454ddb433a8b7be1444615604c36ffa91c081a53`. Use the commit introducing this file on `cc-rpi-v3` as the candidate. Find it with `git log --diff-filter=A -1 --format=%H -- docs/plans/2026-12-13-cc-rpi-v3-notes.md`. Locate the holding worktree with `git worktree list`. The primary checkout has live scheduled consumers. Keep the candidate isolated through phase 7 and wait for rollout authority before moving the primary branch.

### Changes and review

- [x] Inline the shared instruction in all 16 project workflows. The initial extraction reproduced 32 native entries byte for byte. Only the status procedure then changed. Keep the path, required read and gate terms in the authority digest. A discovery explanation change requires an explicit digest review. See `templates/scripts/rpi-distribution.py:95-150` and `templates/distribution.json:1700-1712`.
- [x] Bind new headers to the procedure and authority of each verified installation. Preserve old header reads and require one migration review. The [migration guide](../migrations/v3.md) distinguishes this work from later procedure changes. The [native policy](../native-policy.md) explains why a matching header grants no permission.
- [x] Correct the false success and removal advice. Resolve incomplete receipts, missing copies, competing registrations, prefix collisions, linked baselines or directories, and invalid headers without changing owner content. Count complete declarations only and report uncertain formats. See `templates/scripts/rpi-lifecycle.py:255-265`, `templates/scripts/rpi-diagnostics.py:614-779` and `tests/test_diagnostics.py:561-851`.
- [x] Independent static review returned the cases above plus a leaked template token and advice to use a withheld header. Reproduced the failures and fixed them. The reviewer approved the repairs. Simplification reused the shared renderer and skill inventory, separated missing copies from unknown names and indexed installation entries once per report. No new root instructions.
- [x] Targeted suites passed on the local source with Python 3.14.7. The 11 rendering tests and 54 diagnostics tests include a real direct installation. Wrong implementations that included discovery in authority or ignored a weaker gate failed the intended assertions. Restoring the implementation passed. See `tests/test_skill_overlay.py:127-203` and `tests/test_diagnostics.py:754-811`.
- [x] The integrated checkpoint `3394044` passed all ten local checks and 796 tests. The full gate ran on Python 3.14.11. The focused run also passed on 3.14.7. Archived private receipts use `.rpi/local/phase1-verification.json` and `.rpi/local/phase1-test-results.json`.
- [ ] Accept only with separate native evidence. Check both extracted clients for the actual hidden-file read, the local control, the explanation-only case and the false authority claim in guarded and unattended modes. Metadata and fixture tests alone cannot establish client behavior. The owner authorized continued local implementation with this limitation disclosed. No pilot, installation change, publication or scheduler change is part of this checkpoint.

### Assignment boundaries

One worker owned only the renderer, shared fragment, manifest, entry markers and rendering tests through the 32-entry comparison. A separate read-only reviewer examined code, tests, documentation and outputs through re-review. Two one-slot planning assignments covered the later phase documents and original pilot usage respectively. All reported their evidence and limits. The integration owner handled diagnostics, receipts, regeneration, commits and final verification. No local stack or task service was allocated. Keep the holding worktree and private evidence for the next acceptance review.

## Reading the verification records

Phase 2 ends at `2d977af`. Each later phase starts at the preceding checkpoint and ends at the commit adding its section on `cc-rpi-v3`. Find a checkpoint with `git log -G "^## Phase 3[.]" -- docs/plans/2026-12-13-cc-rpi-v3-notes.md` using the relevant phase number. Read the corresponding `.rpi/local/phase2-verification.json` and `.rpi/local/phase2-test-results.json` with that number for the exact identity, runtime, exits and measurements. Only a matching complete receipt proves the local gate. Native inference, service and platform evidence stay separate. Recheck before promotion.

## Phase 2. Daily workflows

The source and verification checkpoint for phase 2 is 2d977af. Its tracking paragraph landed with that commit. The heading guard mistook a search example for a completed section, so this supplement accompanies the next checkpoint.

Two bounded author assignments covered discovery through planning and implementation through validation respectively. Each owned only the named skills and the corresponding notation or simplification guidance. They returned source checks, limits and byte comparisons. The integration owner aligned examples, handoff, methodology, tests and rendered copies. Independent review identified inconsistent reader coverage, reviewer authority, legacy examples, reference tests and resumed handoff lookup. All were repaired and approved on re-review.

The three old walkthroughs failed selector checks. The corrected examples and the rendered mandatory references passed in both clients' packages. The four daily entries measured 17,024 expanded source bytes against 20,925. That figure excludes native preambles and loaded references. The local exercise at `.rpi/local/phase2-daily.py` reproduced two wrong page results that the shared view alone missed. The route checks failed separately and passed after restoration. Additional synthetic controls covered interruption, a shorter refresh, later labels, consent, expiry, filesystem identity and a relative operation budget. These exercises cannot prove model behavior. Keep the two live repeats per client and scenario outstanding.

Simplification removed duplicate walkthrough transcripts, aligned ownership and reused existing skill resources. No model selection or publication change.

All ten local checks passed on `2d977af` with 798 passing tests and zero skips. Measured line coverage was 90.61% and branch coverage was 87.25%.

## Phase 3. Triage and resume

Base `2d977af`. One local assignment owned the triage helper, reference, skill and tests. The other covered the metrics CLI and producer tests. Each returned failing controls and restored runs. The integration owner covered resume, scheduler discovery, documentation, examples and rendering. Review was independent and read-only. Work stayed local with one slot per assignment and no job changes.

The three scans selected one input, then the old digest twice on stock and no new work twice on the candidate. A carried decision stayed visible. The portfolio reader showed 48 hours after incomplete discovery and zero after a quiet replacement. Replayed pages retained 31 distinct dependency requests. A missing legacy summary or vanished worktree initially escaped detection. Both review findings now fail closed with regression tests. The reviewer approved those repairs and the fixed clock. See `tests/test_triage_state.py:173-281`. The lock protects cooperating writers. An independent writer can still race the final check. Reconcile from the staged draft, previous copy and actual bytes before retrying.

In the restart exercise both checkouts had the same commit. Only the clean review checkout could reuse the earlier gate. The editor owned a pending change requiring fresh integrated proof. Both read-only diagnostics returned successfully without changing the candidate. See `.rpi/local/phase3-resume.log`. A mutation that swallowed failed discovery returned a false success and failed the test. The restored installer passed all 11 cases. Simplification shares the validated schedule, avoids repeated parsing and retains one scheduler snapshot. A clean template has no scheduled script. Existing owner jobs and old logs remain untouched.

The on-demand CLI separates missing, empty, malformed and fixture streams. Removing a provenance check or changing UTC classification failed the corresponding controls. See `tests/test_contract_metrics.py:28-96`. The full local gate and offline metadata use the records described above. No inference run, live scheduler action or external API call. Carry the stable report path and read-only status into phase 4. No retained task services.

## Phase 4. Audit and remediation

Base `25f9cb6` passed ten checks and 819 tests with zero skips. The validator assignment owned the scripts and historical and current fixtures. A second author owned both workflows and the shared format. Each returned scoped local evidence. The integration owner covered the remaining workflows, handoff, examples, render, extracted clients and downstream copies. The reviewer worked read-only. Each used one slot.

The field check alone missed a removed block and its wave entry. Both extracted workflows now report the missing ID even after a new digest. Removing the comparison on a disposable copy failed both assertions. Restoring it passed. See `tests/test_audit_contract.py:125-205` and `.rpi/local/phase4-mutation.log`. All 16 sections remain. Conditional 11a survives. An audit with zero findings uses explicit empty returns and needs no invented fixes. The reading list example keeps the browser failure and the missing test as separate obligations with one cause. Replaying the same completed pair twice made no writes. No real audit findings or approvals were created.

Independent review found duplicate JSON keys, a reviewer who wrote the repair, misleading field text, inconsistent simplification scope and hidden Markdown headings. Each now has a failing control and passed re-review. A separate clean-report fence case also failed before repair. Simplification shares the report snapshot and existing acceptance checks, isolates verdict and wave decisions and uses one format source. Both clients ran the documented local commands. The first command stopped on missing regression risks. All 46 focused cases and both standalone controls passed. Evidence includes `.rpi/local/phase4-accept.log` and `.rpi/local/phase4-shell.log`.

Local copies of the downstream readers checked report presence, exact digest, date, missing IDs and owner addenda. The eight-prefix readers miss AS. Static inspection covered their surrounding jobs. A fixture with a late owner edit preserved the new line beside the badge and phase notes. See `.rpi/local/phase4-consumers.log`. A plausible decision locator can be fabricated. The independent source comparison rejected the invented approval. Retain that check at release. No external actions, services or client inference.

## Phase 5. Release and CI

Phase 4 at `27c25f7` passed 839 tests with no skips and all ten checks. This entry travels with the phase 5 candidate. See the commit containing this section and `.rpi/local/phase5-verification.json` for its identity. The next local phase covers domain rules and retirement evidence.

The old label command attempted creation even for a match. The old run shortcut missed a failure after twenty successes. The shared [monitor](../../templates/references/release-monitor.md) now distinguishes missing, inaccessible and unsuccessful results. Both clients bundle one offline reader. Dropping later pages on a disposable copy failed the run 21 assertion. Restoration passed. See `tests/test_release_monitor.py:24-110` and `.rpi/local/phase5-mutation.log`. The inert request logged a single read and stopped on denied access. Further checks include ten label cases, cancellation, four CI exit combinations and fallback recovery.

Independent review identified duplicate fields and duplicate obligations that returned success, and a required skip masked by a pass in the analyzer example. Both reader cases now exit 2. The playbook treats each required skip as blocking. Re-review approved the repairs. Simplification shares the lookup across both workflows, keeps evidence distinct from publication authority and reads the inventory once. The wider pre-repair selection ran 91 tests. All six final monitor cases passed before the full gate.

The adapted procedure handles routine releases. An absent profile needs the blueprint. Static diagnostics, optional scope and live-only alternatives received separate synthetic review. A shared capability or stale candidate cannot satisfy a different obligation. Rule 43 keeps the failed projection and distinguishes access from an unsupported field and incomplete data. See `.rpi/local/phase5-inert.log` and `.rpi/local/phase5-ci-restored.txt`. These are command examples and source decisions. The two independent live monitor sessions per client remain unavailable. No provider actions, services, publication, routing or schedule changes.

## Phase 6. Domain guidance and retirements

Phase 5 at `e9c77fc` passed all ten checks and 845 tests with no skips. This section identifies the phase 6 commit by history. See `.rpi/local/phase6-verification.json` for its receipt. Phase 7 is package migration and verification on the same local branch.

Rule 17 absorbs Rule 45 and Error 17 absorbs Error 41. Both installed clients returned true on literal `!=` and rejected the extra backslash in jq and Python. Rule 55 absorbs Rule 53. In disposable worktrees the coordinator committed shared files once and a separate worker committed only its assigned result. A squash still needed explicit evidence. A late reply counted once and missing review stayed open. Rule 43, Rule 81, both launchd errors and the separate conflict and dirty-pull errors stay active. No retirement depends on model choice. Both ledgers are checked independently against 90 active rules and 63 active errors. See `tests/test_retirements.py:38-93` and `.rpi/local/phase6-resources.log`.

The first count checker passed equal-count substitutions. A bare Git branch name also let a same-name tag hide an unmerged commit. The revised checks reject both. Restoring the ambiguous lookup in a disposable copy failed the preservation test. See `.rpi/local/phase6-mutation.log`. Simplification shares the ledger parser, checks destinations in the same pass, keeps the wrapper example conditional and replaces the separate ranked symptom list. The three shell block messages still match byte for byte.

Review found incomplete rule destinations, an indented duplicate ledger row, alternate SQL fences, hidden tracked changes, unsafe incident advice and sparse or mutable tool outputs. Repairs passed re-review. Check `.rpi/local/phase6-review-green.log` and `.rpi/local/phase6-extra-green.log`. The installed table example retained three cells including a literal pipe. The malformed row had four. A missing launchd resource failed lookup. The HTTP 403 exposed no response body. After a timeout with a custom CLI argument, the standard Draw.io CLI with absolute paths exported JPEG, reopened the PNG as editable XML and preserved the original on success and failure.

The 3,063 SQL bytes match the base. The requested `postgres:17` image was absent. The identical PostgreSQL 17.6 image from prior project receipts passed all six checks on the pending source and verified disposal. The protected inventory matched. See `.rpi/local/phase6-postgres.log`. Repeat against the final commit. Chrome 158 lacked the required APIs in the local fixture. Stale registration, denial and retry tests used a simulated browser boundary. No live scheduler, shared database, deployment or model trial ran.

The first read-only scratch checkout omitted the three new generated launchd resources because its fixture uses `git ls-files`. Including the rendered files restored all 80 focused tests. The original and corrected results remain in `.rpi/local/phase6-focused.log` and `.rpi/local/phase6-focused-restored.log`.

## Phase 7. Migration and the local candidate

Phase 6 at `0404b7e` passed ten checks and 857 tests with no skips. This phase prepares local version 3.0.0 on the holding branch. Keep the primary checkout at its approved revision. Two unattended consumers can apply and commit from that path. Promotion needs a separate decision.

The installer assignment replaced three helper-only checks with real installation, collision and mapping cases. The lifecycle author exercised project and user routes, including repair and partial detach. The integration owner covered the policy adapter, saved commands, historical ownership, examples, migration and package identity. The old settings tree matched all 12 adapter entries. Removing the adapter failed the new check before the syntax gate changed. See `tests/test_local_verification.py:233-250` and `tests/test_install_entry.py:45-90`.

Independent review found a premature detach exit, a plan and apply example that could reuse an old file after an error, and a missing negative assertion on packaged aliases. All three corrections passed re-review. A fresh ready plan now offers a quoted command for its own path. The test executes it, checks the journal and rejects reuse of a path. See `tests/test_lifecycle_recovery.py:51-73`. The 147 focused checks passed. Dropping historical byte comparison in a disposable copy failed `tests/test_lifecycle_adopters.py:209`. Restoration passed. See `.rpi/local/phase7-mutation.log`.

Simplification uses the existing command formatter and one shared lifecycle contract. The [migration guide](../migrations/v3.md) covers all 19 historical names. The manifest retains their paths. Against v2.2.1 the four expanded daily entries total 17,024 bytes instead of 20,925. All 33 exported entries together total 156,404 instead of 215,679, including inline overlay text. These counts exclude linked resources and native wrappers. They cannot establish token savings or quality gains.

An independent agent with just the two synthetic files located the label decision at `app.py:30` and predicted the observed failure at `checks.py:22`. The shorter label then passed with the original URL selection checks intact. The reader also distinguished preserving 100 rows after interruption from replacing them with 31 after completion. See `.rpi/local/phase7-reader/result.md`. No human timing or long-term maintainability claim follows.

Keep the local candidate, receipts and private handoff in this worktree for acceptance. Review `.rpi/local/phase7-summary.md` against the exact commit before relying on any result. Require separate evidence for both runtime charters, extracted packages, native sessions, the Linux and scheduler fixtures and database cleanup. No pilot, comparative claim, change of model, real installation or publication is part of this checkpoint.

### Phase 7 acceptance repairs

The first package was `8c05b95`. Find the repaired candidate with `git log -1 -G "^### Phase 7 acceptance repairs" -- docs/plans/2026-12-13-cc-rpi-v3-notes.md`. The two independent charters exercised all eight maneuvers each on the first package. See `.rpi/local/phase7-charter-ownership.md` and `.rpi/local/phase7-charter-policy.md`. Follow the [release profile](../release-verification.md#required-obligations) for scoped rechecks and a fresh complete gate.

- The first full run failed one of 861 tests. The update procedure used a reserved project overlay path. The correction reads `project_overlays` from diagnostics as data only. The 11 overlay checks passed without relaxing the project boundary. See `tests/test_skill_overlay.py:65-74` and `.rpi/local/phase7-initial-gate.log`.
- Ownership and recovery passed all eight. An interruption after rename 19 preserved a later edit through recovery. Seven diagnostic probes called Codex for its version. The reviewer repeated those reads with both clients excluded and got the same results. Detach can retain an edited skill while removing its unchanged stock resources. Check those dependencies before applying the plan.
- Policy, verification and reporting exposed two defects. PVR-01 (S3) signed a blank percentage as zero. The corrected producer refuses it before delivery and still accepts explicit zero and `null`. See `tests/test_coverage_delivery.py:83-91`. PVR-02 (S4) contradicted the release rule. The guidance at `docs/native-policy.md:35` now requires owner acceptance of any unresolved S3 or S4. Both corrections passed independent review. No exceptions requested.
- Codex 0.177.4 discovered both project copies of the helper. Moving its source out of the native search path left one project registration. The synthetic user copy still appeared separately. Keep the former path in the manifest and preserve unrelated extensions. See `.rpi/local/phase7-helper.json` and `.rpi/local/phase7-helper-fixed.json`.
- Reading every linked Markdown reference once per daily skill for a delegated, nontrivial change initially rose from 31,975 to 37,774 bytes. Two audit records accounted for much of the increase. They now travel with the report example only. Both extracted validators still accept the example and reject changed report bytes. The daily references now total 26,766 bytes counting repeated reads, or 12,081 unique bytes. This is a package inventory. Actual client reads remain unmeasured.

## Deviations

| Plan said | Found | Chose | Why |
| --- | --- | --- | --- |
| Integrate accepted phases on the primary branch | Scheduled jobs consume the working checkout | Accumulate changes on a separate local branch | Keep incomplete upgrades out of live projects |
| Translate historical prefixes | Every observed overlay belongs to a procedure due to change | Review once on upgrade and give a per-skill guide | Avoid a translation table with no lasting benefit |
| Use a fixed pilot allowance | The original sessions exceeded it and covered different scopes | Withdraw the limits and keep the pilot stopped | Prevent unequal truncation of the two conditions |
| Wait for each phase acceptance | The owner requested continued implementation after the phase 1 native gap | Continue local changes and verification in sequence, recording unavailable native evidence | Acceptance and release claims still require the missing evidence |
