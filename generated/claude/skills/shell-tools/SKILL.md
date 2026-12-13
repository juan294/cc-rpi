---
name: "shell-tools"
description: "Check shell exits, literal jq and Python operators, regex support, per-call paths, CLI flags, file selection and HTTP or JSON failures."
---

# Shell and tools

## A green final command hides a failure

Run checks sequentially. In a script, stop when the next step requires the previous one to pass.

```bash
pnpm run typecheck || exit $?
pnpm run lint || exit $?
pnpm run test || exit $?
```

For a complete gate, collect each status and return the first failure.

```bash
result=0
for check in typecheck lint test; do
  check_exit=0
  pnpm run "$check" || check_exit=$?
  printf '%s exit %d\n' "$check" "$check_exit"
  if [ "$result" -eq 0 ]; then
    result=$check_exit
  fi
done
exit "$result"
```

A plain `first; second` returns the second status. Use `set -o pipefail` for Bash pipelines. An early reader such as `grep -q` can close the pipe before a large producer finishes. Give it a file instead. For independent tool calls, inspect every result, for example with `Promise.allSettled` where supported. Confirm cancellation from the harness.

## jq reports INVALID_CHARACTER or Python reports SyntaxError

Single quotes pass backslashes literally in Bash and zsh. Write the operator directly. These checks print `true` and `True`.

```bash
jq -n '1 != 2'
python3 -c 'print(1 != 2)'
```

Run these counterexamples separately. Both fail because the parser receives `\!=`.

```bash
jq -n '1 \!= 2'
python3 -c 'print(1 \!= 2)'
```

Pass values separately, as in `jq --arg name "$name" '.[] | select(.name != $name)' "$file"`. For a failing regex, check the installed executable and supported flags first. Changing shell quoting cannot add an unsupported flag. Parse JSON with a JSON parser.

## A tool cannot find a file or targets another checkout

Discover paths with `pwd`, a directory listing or the file tool. An unobserved path is unknown. Resolve `~` before using file APIs unless expansion is documented. Confirm the branch before mutations.

Codex `exec_command` defaults to the turn's working directory. Supply `workdir` per call. Check the actual Claude tool and agent context before relying on directory persistence. For cross-project work use a verified absolute path and quote it.

```bash
git -C "$worktree" status --short || exit $?
git -C "$worktree" branch --show-current
```

Before bulk work, inspect the current files again and confirm ownership. Remove only authorized task-owned disposable files. If a batch write fails, preserve completed files and isolate the failure with a legitimate minimal example. Record the observed failure. An earlier blocked write does not establish a general filename restriction.

## A CLI rejects arguments

Read the installed subcommand's `--help`. For example, `gh release create` takes `--notes-file` for a file of release notes. Prefer built-in search and read tools when available. Put loops or nested quoting in a task-owned script and syntax-check with `bash -n "$script"` before running it.

Run each configured linter on its own files. Check whether a warning is intentional. Use scoped fixes such as `ruff check --fix "$file"` for an authorized Python edit. Review the diff, preserve justified exceptions and rerun the check.

## HTTP 403 or unexpected JSON

For an authorized endpoint expected to return one JSON array, save the body privately. Check transport, HTTP status and JSON shape before indexing. Keep tracing off and credentials out of the URL.

```bash
response_file=$(mktemp) || exit 1
trap 'rm -f -- "$response_file" || exit 1' EXIT
http_code=$(curl -q -gs -w '%{http_code}' -o "$response_file" -- "$URL") || {
  rc=$?
  printf 'Transport failed with exit %d\n' "$rc" >&2
  exit "$rc"
}
case "$http_code" in
  2[0-9][0-9]) ;;
  403) printf 'HTTP 403. Verify identity and resource policy.\n' >&2; exit 1 ;;
  *) printf 'Unexpected HTTP status %s\n' "$http_code" >&2; exit 1 ;;
esac
jq -se 'length == 1 and (.[0] | type == "array")' "$response_file" >/dev/null 2>&1 || {
  printf 'Expected one JSON array\n' >&2
  exit 1
}
```

A [403](https://www.rfc-editor.org/rfc/rfc9110.html#name-403-forbidden) applies to that request. Check account, permissions, policy, rate limits and automation restrictions. Retry only after a relevant correction or use another authorized source. For other JSON contracts inspect types, required keys and array lengths without logging private values. The script removes its temporary body on exit.
