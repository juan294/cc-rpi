"""Read the blueprint's permanent rule and error numbers for both shell gates."""
from collections import Counter
from pathlib import Path
import re
import sys

# Increase on allocation only. A retirement keeps the ID in its ledger.
LAST_ID = {'rules': 95, 'errors': 64}


def distinct(label, values):
    counts = Counter(map(int, values))
    duplicates = sorted(key for key, n in counts.items() if n > 1)
    if not counts or duplicates or min(counts) < 1:
        raise ValueError(f'{label} must have unique positive IDs, duplicates {duplicates}')
    return set(counts)


def read_ledger(text, heading):
    sections = re.split(r'^' + re.escape(heading) + r' *$', text, flags=re.M)
    if len(sections) != 2:
        raise ValueError(f'expected one ledger headed {heading}')
    section = re.split(r'^#+ ', sections[1], maxsplit=1, flags=re.M)[0]
    ids, versions = [], set()
    for raw in section.splitlines():
        line = raw.strip()
        if not re.match(r'\|\s*\d', line):
            continue
        row = re.fullmatch(r'\| *([1-9]\d*) *\| *v(\d+\.\d+\.\d+) *\| *([^|]+)\| *([^|]+)\|', line)
        if not row or not row[3].strip() or not row[4].strip():
            raise ValueError(f'malformed ledger row {line}')
        ids.append(row[1])
        versions.add(row[2])
    return distinct(heading, ids), versions


def reconcile(label, active, retired):
    allocated = set(range(1, LAST_ID[label] + 1))
    recorded = active | retired
    if recorded != allocated or active & retired:
        raise ValueError(f'{label} catalog missing IDs {sorted(allocated - recorded)}, '
                         f'unallocated IDs {sorted(recorded - allocated)}, reused IDs {sorted(active & retired)}')


def check_destinations(rules):
    for line in rules.splitlines():
        if not re.match(r'^\d+\.', line):
            continue
        _, _, targets = line.rpartition(' -> ')
        for dest in map(str.strip, targets.split('+')):
            if dest.startswith('hook: '):
                target = Path('templates/hooks') / dest[6:]
            elif dest.startswith('skills/'):
                target = Path('templates') / dest / 'SKILL.md'
            elif dest.startswith(('rules/', 'commands/')):
                target = Path('templates') / dest
            else:
                target = Path(dest)
            if target.is_absolute() or '..' in target.parts or not target.is_file():
                raise ValueError(f'empty or missing destination {dest!r} in {line}')


def verify(rules_retired, errors_retired):
    rules = Path('patterns/quick-reference.md').read_text()
    active = distinct('rules', re.findall(r'^(\d+)\. ', rules, re.M))
    legend = re.findall(r'^Retired so far: ([^-]+) --', rules, re.M)
    if len(legend) != 1 or distinct('legend', re.findall(r'\d+', legend[0])) != rules_retired:
        raise ValueError('Retired so far must match the rule ledger')
    reconcile('rules', active, rules_retired)
    check_destinations(rules)
    full = Path('patterns/agent-errors.md').read_text()
    index = Path('templates/skills/error-patterns/references/error-catalog.md').read_text()
    errors = distinct('errors', re.findall(r'^## Error #(\d+):', full, re.M))
    condensed = distinct('error index', re.findall(r'^- \*\*#(\d+):', index, re.M))
    reconcile('errors', errors, errors_retired)
    if errors != condensed:
        raise ValueError(f'error catalog and index disagree on IDs {sorted(errors ^ condensed)}')


def main():
    text = Path('.claude/rules/contributing.md').read_text()
    rules, rule_versions = read_ledger(text, '### Retirement Ledger')
    errors, error_versions = read_ledger(text, '## Error Retirement Ledger')
    if sys.argv[1:] == ['--versions']:
        print(*sorted(rule_versions | error_versions), sep='\n')
    else:
        verify(rules, errors)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
