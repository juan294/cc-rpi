# Consolidate authentication without changing callers

In this example, a middleware function and three handlers each decide who may continue. One route also accepts an expired refresh token. Keep a behavior repair distinct from moving the existing checks.

## Set boundaries

```text
You: /rpi-research Trace authentication through the protected routes and the refresh endpoint.
Agent: The middleware at src/auth.ts:14 returns 401 on a missing token. Three handlers check roles and return 403. The refresh route at src/refresh.ts:31 only checks the signature. The expiry check is missing there.
You: /rpi-plan Consolidate role checks. Include a separate repair for expired refresh tokens.
Agent: The master links two phase files. The first preserves the three handlers' responses. The second changes expiry handling and keeps valid refresh tokens usable. Each phase has its own acceptance point.
```

The caller inventory includes the routes and their clients. A passing unit test of a new policy function says nothing about a route that forgot to call it.

## Verify the move before the repair

```text
You: /rpi-implement docs/plans/2026-02-22-auth.md phase 1 only
Agent: The original route checks pass after consolidation. An independent reviewer removed the check on one route in a copy. The wrong-role request returned 200 instead of 403. After restoration all three routes passed. The local gate passed. The refresh defect remains open for phase 2.
You: Continue with phase 2.
Agent: The expired token reproduced the defect on the inherited refresh route. After the repair it failed at the expiry boundary. A valid token still refreshed. Review, simplification and the combined local checks are complete.
You: /rpi-validate docs/plans/2026-02-22-auth.md
Agent: The complete diff removes the three duplicate decisions. Each route distinguishes missing credentials from the wrong role. Only the expired refresh case changes behavior. The notes identify the test commands and verified candidate.
You: /rpi-describe-pr
Agent: Saved a local draft. Review the route substitutions first and the expiry change separately. Reverting the repair alone would restore the defect.
```
