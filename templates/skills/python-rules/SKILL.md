---
name: "python-rules"
description: "Diagnose Python import failures, virtual environments, uv version selection and externally managed interpreters."
---

# Python development

## A required import fails

Probe the failing command's interpreter, working directory and imports together. Set `python` to that interpreter's absolute executable path. If a runner selects it, use the same runner and arguments instead. For a project requiring PyYAML, run this from its root.

```bash
"$python" -c 'import os, sys; print(sys.executable, sys.version.split()[0], os.getcwd(), flush=True); import yaml; print(yaml.__version__)'
```

- If `yaml` is missing, compare the observed interpreter with the project's pin and dependency declarations. Use the existing isolated environment. If dependencies are missing there, use the approved locked setup, such as `uv sync --locked`. Repeat the probe and the original command. Never install globally to make a check pass.
- If the import works but a project package is missing, check the package root and invocation. A script path can remove package context. Compare `uv run python scripts/etl/transform.py` with `uv run python -m scripts.etl.transform` from the package root when a safe reproduction is available. Use the module form for relative imports. Use `poetry run python`, `pipenv run python` or the explicit virtual environment interpreter when the project selects it.
- A macOS `externally-managed-environment` error protects the system interpreter. Keep libraries isolated. For a CLI verify provenance and use an approved Homebrew formula or pipx.

## uv selects an unexpected version

Compare `.python-version`, `requires-python`, the lockfile and supported CI versions. Check the actual selection with `uv python find --offline --no-python-downloads` and verify the runner's interpreter with the probe above. An unavailable local runtime leaves the check unverified.

When no pin exists, determine compatibility from dependencies and CI before selecting a version with `uv sync --python "$version"`. Use `uv python pin "$version"` only for an authorized pin change. Preserve existing pins and environments. See [uv interpreter selection](https://docs.astral.sh/uv/concepts/python-versions/).
