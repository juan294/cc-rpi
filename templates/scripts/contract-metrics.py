#!/usr/bin/env python3
"""Read one hook event stream and print Markdown or schema v2 JSON.

Count valid records, including repeats. The policy producer records blocks only.
No comparable exposure denominator or verified repair outcome is available.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import sys


DEFAULT_LOG = ".claude/metrics/contract-events.jsonl"
FIELDS = ("ts", "session_id", "hook", "decision", "rule", "file")
FIXTURE_SESSIONS = {"policy-test", "fixture-session"}


def parse_event(line):
    event = json.loads(line.decode("utf-8"))
    if not isinstance(event, dict):
        raise ValueError("expected an event object")
    for key in FIELDS:
        if not isinstance(event.get(key), str):
            raise ValueError("expected six string fields")
        event[key].encode("utf-8")  # Reject escaped lone surrogates before either output format.
    if not all(event[key].strip() for key in ("hook", "decision", "rule")):
        raise ValueError("empty hook, decision or rule")
    timestamp = datetime.fromisoformat(event["ts"])
    if timestamp.tzinfo is None:
        raise ValueError("missing UTC offset")
    return event, timestamp.astimezone(timezone.utc)


def counts():
    return {
        "total": 0,
        "by_hook": defaultdict(Counter),
        "by_rule_block": Counter(),
        "files_block": Counter(),
        "weekly": defaultdict(lambda: {"events": 0, "blocks": 0}),
        "first_ts": None,
        "last_ts": None,
    }


def summarize(lines, source):
    groups = {"fixture": counts(), "unknown": counts()}
    invalid = 0
    for line in lines:
        if not line.strip():
            continue
        try:
            event, timestamp = parse_event(line)
        except (ValueError, OverflowError, RecursionError):
            invalid += 1
            continue

        group = groups["fixture" if event["session_id"] in FIXTURE_SESSIONS else "unknown"]
        hook, decision = event["hook"], event["decision"]
        group["total"] += 1
        group["by_hook"][hook][decision] += 1
        group["first_ts"] = min(group["first_ts"] or timestamp, timestamp)
        group["last_ts"] = max(group["last_ts"] or timestamp, timestamp)
        year, week, _ = timestamp.isocalendar()
        bucket = group["weekly"][f"{year:04d}-W{week:02d}"]
        bucket["events"] += 1
        if decision == "block":
            bucket["blocks"] += 1
            group["by_rule_block"][f"{hook}:{event['rule']}"] += 1
            if hook == "verify-edit" and event["file"]:
                group["files_block"][event["file"]] += 1

    for group in groups.values():
        for key in ("first_ts", "last_ts"):
            if group[key]:
                group[key] = group[key].isoformat().replace("+00:00", "Z")
    total = sum(group["total"] for group in groups.values())
    if invalid:
        status = "partial" if total else "invalid"
    else:
        status = "observed" if total else "empty"
    return {"schema_version": 2, "source": source, "status": status, "total": total,
            "invalid_rows": invalid, "by_provenance": groups}


def label(text):
    return " ".join(text.splitlines()).replace("|", "\\|")


def render(report):
    out = ["# Contract Layer Metrics", "", f"Source `{label(report['source'])}` ({report['status']})"]
    if report["status"] == "unobserved":
        out.append("The event file is missing. Check the selected path and hook configuration.")
        return "\n".join(out)

    out.append(f"{report['total']} valid rows, {report['invalid_rows']} invalid rows.")
    if not report["total"]:
        return "\n".join(out)

    out.extend(["", "| Provenance | Hook | Decision | Count |", "|---|---|---|---:|"])
    for origin, group in report["by_provenance"].items():
        for hook, decisions in sorted(group["by_hook"].items()):
            for decision, n in sorted(decisions.items()):
                out.append(f"| {origin} | {label(hook)} | {label(decision)} | {n} |")

    for origin, group in report["by_provenance"].items():
        if not group["total"]:
            continue
        out.extend(["", f"## {origin} ({group['total']} rows)", "",
                    f"UTC range {group['first_ts']} to {group['last_ts']}", "",
                    "| UTC week | Events | Blocks |", "|---|---:|---:|"])
        for week, bucket in sorted(group["weekly"].items()):
            out.append(f"| {week} | {bucket['events']} | {bucket['blocks']} |")
        for heading, rows in (("Blocks by rule", group["by_rule_block"].most_common()),
                              ("Top files by verify-edit blocks", group["files_block"].most_common(10))):
            if rows:
                out.extend(["", f"### {heading}", ""])
                out.extend(f"- {label(name)} ({count})" for name, count in rows)
    return "\n".join(out)


def self_test():
    event = {"ts": "2026-06-08T01:00:00+02:00", "session_id": "policy-test",
             "hook": "rpi-policy-codex", "decision": "block", "rule": "protected-branch", "file": ""}
    report = summarize([json.dumps(event).encode(), b"{}"], "fixture")
    group = report["by_provenance"]["fixture"]
    if (report["invalid_rows"] != 1 or group["weekly"] != {"2026-W23": {"events": 1, "blocks": 1}}
            or "| fixture | rpi-policy-codex | block | 1 |" not in render(report)):
        print("SELF-TEST FAIL", json.dumps(report))
        return 1
    print("SELF-TEST PASS: fixture counts, invalid rows and UTC week")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Count recorded hook decisions by provenance.")
    parser.add_argument("path", nargs="?", default=DEFAULT_LOG, help=f"JSONL event log (default {DEFAULT_LOG})")
    parser.add_argument("--json", action="store_true", help="emit schema v2 JSON instead of Markdown")
    parser.add_argument("--self-test", action="store_true", help="run the built-in fixture test")
    args = parser.parse_args()
    if args.self_test:
        return self_test()

    try:
        with open(args.path, "rb") as stream:
            report = summarize(stream, args.path)
    except FileNotFoundError:
        report = {"schema_version": 2, "source": args.path, "status": "unobserved",
                  "total": None, "invalid_rows": None, "by_provenance": {}}
    except OSError as error:
        print(f"Cannot read {args.path}: {error.strerror}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
