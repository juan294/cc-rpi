"""Offline release cases. No GitHub connection or model activity."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'templates/scripts/rpi-runs.py'
REPO = 'fixture/project'
SHA = 'a' * 40


def run_row(number, **changes):
    return dict({'id': number, 'run_attempt': 1, 'repository': {'full_name': REPO},
                 'workflow_id': number, 'event': 'push', 'head_branch': 'main', 'head_sha': SHA,
                 'name': 'Verify', 'status': 'completed', 'conclusion': 'success'}, **changes)


def pages(*rows):
    return [{'total_count': len(rows), 'workflow_runs': rows[i:i + 20]}
            for i in range(0, max(1, len(rows)), 20)]


class ReleaseInventoryTests(unittest.TestCase):
    def inspect(self, data, status, *required, script=SCRIPT):
        result = subprocess.run([sys.executable, '-B', script, REPO, SHA, *required],
                                input=data if isinstance(data, str) else json.dumps(data),
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout + result.stderr

    def test_twenty_successes_do_not_hide_failure_on_page_two(self):
        rows = [run_row(i) for i in range(1, 21)]
        data = pages(*rows, run_row(21, name=None, conclusion='failure'))
        required = [f'{i}:push:main' for i in range(1, 22)]
        self.assertIn('failure', self.inspect(data, 1, *required))
        self.assertIn('incomplete', self.inspect(data[:1], 2, *required))
        data[1]['workflow_runs'][0]['conclusion'] = 'success'
        self.assertIn('success', self.inspect(data, 0, *required))

    def test_missing_is_distinct_from_unknown_and_wrong_event_or_ref(self):
        for data in (pages(), pages(run_row(1, event='pull_request')), pages(run_row(1, head_branch='next')),
                     pages(run_row(2))):
            self.assertIn('missing', self.inspect(data, 1, '1:push:main'))
        for data in ([], {}, [None], [dict(total_count=True, workflow_runs=[])], pages({}),
                     pages(run_row(1, head_sha='b' * 40)), pages(run_row(1, repository={'full_name': 'other/fork'})),
                     pages(run_row(1), run_row(1)), pages(run_row(1, workflow_id=True))):
            with self.subTest(data=data):
                self.assertIn('unknown', self.inspect(data, 2, '1:push:main'))

    def test_ambiguous_evidence_is_unknown(self):
        data = pages(run_row(1))
        key = '1:push:main'
        raw = json.dumps(data).replace('"conclusion":', '"conclusion":"failure","conclusion":')
        for payload, keys in ((raw, [key]), (data, [key, key])):
            with self.subTest(keys=keys):
                self.assertIn('duplicate', self.inspect(payload, 2, *keys))

    def test_attempts_and_cancelled_siblings_remain_visible(self):
        data = pages(run_row(1, status='in_progress', conclusion=None),
                     run_row(2, workflow_id=1, run_attempt=2), run_row(3, conclusion='cancelled'))
        out = self.inspect(data, 1, '1:push:main', '3:push:main')
        for token in ('in_progress', 'cancelled', 'success', 'attempt 2'):
            self.assertIn(token, out)
        self.assertIn('skipped', self.inspect(pages(run_row(1, conclusion='skipped')), 1, '1:push:main'))

    def test_bundled_helpers_match_and_refuse_an_empty_obligation(self):
        for client in ('claude', 'codex'):
            for skill in ('rpi-fix-ci', 'rpi-release'):
                folder = ROOT / 'generated' / client / 'skills' / skill
                for path in ('references/release-monitor.md', 'scripts/rpi-runs.py'):
                    self.assertIn(path, (folder / 'SKILL.md').read_text())
                    self.assertEqual((folder / path).read_bytes(), (ROOT / 'templates' / path).read_bytes())
                self.inspect(pages(run_row(1)), 2, script=folder / 'scripts/rpi-runs.py')
                self.inspect(pages(run_row(1)), 0, '1:push:main', script=folder / 'scripts/rpi-runs.py')

    def test_documented_request_stops_on_denial_and_only_reads_one_inventory(self):
        manual = (ROOT / 'templates/references/release-monitor.md').read_text()
        example = manual.split('```bash\n', 1)[1].split('```', 1)[0].strip()
        request = r'''pages=$(gh api --paginate --slurp "repos/$repo/actions/runs?head_sha=$sha&per_page=100") &&
printf '%s\n' "$pages" | python3 "$skill/scripts/rpi-runs.py" "$repo" "$sha" "$@"'''
        self.assertEqual(example, request)
        stub = '''gh() {
  printf 'read %s\\n' "$*" >&2
  printf '%s\\n' "$inventory"
  return "$denied"
}
python3() { "$interpreter" "$@"; }
'''
        query = f'read api --paginate --slurp repos/{REPO}/actions/runs?head_sha={SHA}&per_page=100'
        for denied, data, status, match in (
            ('4', pages(run_row(1)), 4, ''),
            ('0', pages(), 1, 'missing'),
            ('0', pages(run_row(1, status='in_progress', conclusion=None)), 1, 'in_progress'),
            ('0', pages(run_row(1)), 0, 'completed success'),
        ):
            with self.subTest(denied=denied, expected=match):
                result = subprocess.run(
                    ['bash', '--noprofile', '--norc', '-c', stub + request, 'monitor', '1:push:main'],
                    env={'repo': REPO, 'sha': SHA, 'skill': str(SCRIPT.parent.parent), 'denied': denied,
                         'inventory': json.dumps(data), 'interpreter': sys.executable},
                    text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertEqual(result.stderr.splitlines(), [query])
                if denied == '4':
                    self.assertEqual(result.stdout, '')
                else:
                    self.assertIn(match, result.stdout)
