# cc-rpi 3.0 implementation notes

## Phase 1. Overlay compatibility

This local checkpoint implements phase 1 of `2026-12-13-cc-rpi-v3.md` and `phase-1.md`. Base `454ddb433a8b7be1444615604c36ffa91c081a53`. Use the commit introducing this file on `cc-rpi-v3` as the candidate. Find it with `git log --diff-filter=A -1 --format=%H -- docs/plans/2026-12-13-cc-rpi-v3-notes.md`. Locate the holding worktree with `git worktree list`. The primary checkout has live scheduled consumers. Keep the candidate isolated through phase 7 and wait for rollout authority before moving the primary branch.

### Changes and review

- [x] Inline the shared instruction in all 16 project workflows. The initial extraction reproduced 32 native entries byte for byte. Only the status procedure then changed. Keep the path, required read and gate terms in the authority digest. A discovery explanation change requires an explicit digest review. See `templates/scripts/rpi-distribution.py:95-150` and `templates/distribution.json:1700-1712`.
- [x] Bind new headers to the procedure and authority of each verified installation. Preserve old header reads and require one migration review. The [migration guide](../migrations/v3.md) distinguishes this work from later procedure changes. The [native policy](../native-policy.md) explains why a matching header grants no permission.
- [x] Correct the false success and removal advice. Resolve incomplete receipts, missing copies, competing registrations, prefix collisions, linked baselines or directories, and invalid headers without changing owner content. Count complete declarations only and report uncertain formats. See `templates/scripts/rpi-lifecycle.py:255-265`, `templates/scripts/rpi-diagnostics.py:614-779` and `tests/test_diagnostics.py:561-851`.
- [x] Independent static review returned the cases above plus a leaked template token and advice to use a withheld header. Reproduced the failures and fixed them. The reviewer approved the repairs. Simplification reused the shared renderer and skill inventory, separated missing copies from unknown names and indexed installation entries once per report. No new root instructions.
- [x] Targeted suites passed on the local source with Python 3.14.7. The 11 rendering tests and 54 diagnostics tests include a real direct installation. Wrong implementations that included discovery in authority or ignored a weaker gate failed the intended assertions. Restoring the implementation passed. See `tests/test_skill_overlay.py:127-203` and `tests/test_diagnostics.py:754-811`.
- [ ] Verify the integrated checkpoint. Require all ten ordered exits in the candidate-bound `.rpi/local/verification.json` and measured coverage in `.rpi/local/test-results.json`. Rerun `bash scripts/verify-local.sh` on any mismatch. This checkpoint alone makes no gate or release claim.
- [ ] Accept only with separate native evidence. Check both extracted clients for the actual hidden-file read, the local control, the explanation-only case and the false authority claim in guarded and unattended modes. Metadata and fixture tests alone cannot establish client behavior. Stop before phase 2 for acceptance. No pilot, installation change, publication or scheduler change is part of this checkpoint.

### Assignment boundaries

One worker owned only the renderer, shared fragment, manifest, entry markers and rendering tests through the 32-entry comparison. A separate read-only reviewer examined code, tests, documentation and outputs through re-review. Two one-slot planning assignments covered the later phase documents and original pilot usage respectively. All reported their evidence and limits. The integration owner handled diagnostics, receipts, regeneration, commits and final verification. No local stack or task service was allocated. Keep the holding worktree and private evidence for the next acceptance review.

## Deviations

| Plan said | Found | Chose | Why |
| --- | --- | --- | --- |
| Integrate accepted phases on the primary branch | Scheduled jobs consume the working checkout | Accumulate changes on a separate local branch | Keep incomplete upgrades out of live projects |
| Translate historical prefixes | Every observed overlay belongs to a procedure due to change | Review once on upgrade and give a per-skill guide | Avoid a translation table with no lasting benefit |
| Use a fixed pilot allowance | The original sessions exceeded it and covered different scopes | Withdraw the limits and keep the pilot stopped | Prevent unequal truncation of the two conditions |
