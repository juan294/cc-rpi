# Add a login attempt limit

This example uses direct Claude skills. For Codex and plugins, use the [selector table](../../GUIDE.md#direct-and-plugin-routes). The example paths and observations belong to a sample Express project.

## Trace the request

```text
You: /rpi-research Which handlers receive a login attempt, and what does the client show on failure?
Agent: The login route at src/routes/auth.ts:12 calls src/auth/login.ts:8. The form reads error.message at src/ui/login.ts:41. Sessions already use Redis. No other request uses the proposed counter.
```

## Decide the behavior

```text
You: /rpi-plan Limit login to five attempts per address in each fixed 15-minute window.
Agent: If Redis fails, should login stay available? The service already alerts on lost session storage. I recommend keeping the same availability policy and recording the failed check.
You: Yes. Keep the existing response body for errors.
```

The plan fits in one file. It names the login handler, the existing Redis client and the form. It defines what counts as an address behind the project's trusted proxy. It checks the fifth and sixth requests, the first request in the next window, an independent address and the unavailable store. It leaves password reset alone and exercises that route to prove it.

## Implement and challenge the result

```text
You: /rpi-implement docs/plans/2026-02-22-login-limit.md
Agent: The sixth request reached the handler. With the counter in place it returns 429 and Retry-After. The reviewer found that our test accepted a response the form could not display. I added a form check and kept the existing error object.
You: /rpi-validate docs/plans/2026-02-22-login-limit.md
Agent: Changing the response key on a copy failed the form assertion. After restoration, both the form and request checks passed. The password reset request still reaches its handler after six login attempts. See the plan notes for the commands, candidate and local gate results.
You: /rpi-describe-pr
Agent: Saved a local draft. Start review at the window boundary and the response read by the form. No publication requested.
```

A second endpoint with a different counting policy could justify a shared abstraction. This request only needs one.
