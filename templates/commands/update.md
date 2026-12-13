---
disable-model-invocation: true
---

# Legacy command renamed

This legacy command is a rename notice only. Its workflow is now `rpi-update`.

- Claude direct installation: invoke `/rpi-update`.
- Claude plugin installation: invoke `/cc-rpi:rpi-update`.
- Codex direct installation: invoke `$rpi-update` or select the skill.
- Codex plugin installation: use the actual selector recorded by package diagnostics.

Report this rename and stop. This notice performs no update. Do not forward the request, bypass invocation controls or execute an old workflow. New installations add no legacy aliases. Preserve custom commands.
