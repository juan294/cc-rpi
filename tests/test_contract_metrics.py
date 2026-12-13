"""On-demand contract diagnostics through the public CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


METRICS = Path(__file__).resolve().parents[1] / 'templates/scripts/contract-metrics.py'
EDIT = {'ts': '2026-06-07T23:59:59Z', 'session_id': '', 'hook': 'verify-edit',
        'decision': 'block', 'rule': 'markdownlint', 'file': 'draft.md'}


class ContractMetricsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.path = self.root / 'contract events.jsonl'

    def report(self, *args):
        return subprocess.check_output([sys.executable, METRICS, *args], cwd=self.root, text=True)

    def metrics(self):
        return json.loads(self.report('--json', self.path))

    def test_missing_empty_invalid_and_restored_are_distinct(self):
        missing = self.metrics()
        self.assertEqual(missing.get('status'), 'unobserved')
        self.assertIsNone(missing['total'])
        self.assertIn(str(self.path), self.report(self.path))
        self.assertIn('.claude/metrics/contract-events.jsonl', self.report())
        self.assertEqual(list(self.root.iterdir()), [])
        self.path.touch()
        self.assertEqual(self.metrics()['status'], 'empty')
        self.assertIn('empty', self.report(self.path))
        self.path.write_bytes(b'bad JSON\n[]\n\xff\n')
        self.assertEqual(self.metrics()['status'], 'invalid')
        self.path.write_text(json.dumps(EDIT))
        restored = self.metrics()
        self.assertEqual(restored['schema_version'], 2)
        self.assertEqual((restored['status'], restored['total'], restored['invalid_rows']), ('observed', 1, 0))

    def test_unreadable_source_cannot_pass_as_missing(self):
        result = subprocess.run([sys.executable, METRICS, self.root], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(str(self.root), result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_utc_week_order_and_fixtures_are_independent(self):
        policy = dict(EDIT, hook='rpi-policy-codex', rule='protected-branch', file='')
        rows = [dict(policy, session_id='policy-test'),
                dict(policy, session_id='policy-test-other', ts='2026-06-08T01:30:00.123456+02:00'),
                dict(EDIT, ts='2026-06-07T20:01:00-04:00')]
        self.path.write_text('\n'.join(map(json.dumps, rows)))
        report = self.metrics()
        self.assertEqual(report['total'], 3)
        groups = report['by_provenance']
        self.assertEqual(groups['fixture']['by_hook'], {'rpi-policy-codex': {'block': 1}})
        unknown = groups['unknown']
        self.assertEqual(unknown['by_hook'], {'rpi-policy-codex': {'block': 1}, 'verify-edit': {'block': 1}})
        self.assertEqual(unknown['first_ts'], '2026-06-07T23:30:00.123456Z')
        self.assertEqual(unknown['last_ts'], '2026-06-08T00:01:00Z')
        self.assertEqual(unknown['weekly'], {'2026-W23': {'events': 1, 'blocks': 1},
                                             '2026-W24': {'events': 1, 'blocks': 1}})
        markdown = self.report(self.path)
        self.assertIn('| fixture | rpi-policy-codex | block | 1 |', markdown)
        self.assertIn('| unknown | rpi-policy-codex | block | 1 |', markdown)

    def test_tool_failure_does_not_count_as_repair(self):
        block = dict(EDIT, session_id='private-session')
        crash = dict(block, ts='2026-06-08T00:00:00Z', decision='allow', rule='markdownlint-error')
        data = '\n'.join(map(json.dumps, [block, crash]))
        self.path.write_text(data)
        markdown = self.report(self.path)
        report = self.metrics()
        for text in (markdown, json.dumps(report)):
            self.assertNotRegex(text.lower(), r'self[ _-]?correc|rate_pct|block rate|internaliz|learn|per 100|private-session')
        unknown = report['by_provenance']['unknown']
        self.assertEqual(unknown['by_hook'], {'verify-edit': {'block': 1, 'allow': 1}})
        self.assertEqual(unknown['by_rule_block'], {'verify-edit:markdownlint': 1})
        self.assertEqual(unknown['files_block'], {'draft.md': 1})
        self.assertEqual(self.path.read_text(), data)
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_invalid_rows_do_not_hide_valid_data_or_leak_raw_fields(self):
        invalid = [dict(EDIT, ts='2026-06-08T00:00:00'), dict(EDIT, ts='broken'),
                   dict(EDIT, hook=[]), dict(EDIT, decision=''), {'rule': 'private-invalid'},
                   dict(EDIT, file='bad\ud800')]
        self.path.write_text('\n'.join(map(json.dumps, [*invalid, EDIT])))
        report = self.metrics()
        self.assertEqual((report['status'], report['total'], report['invalid_rows']), ('partial', 1, 6))
        markdown = self.report(self.path)
        self.assertIn('6 invalid', markdown)
        self.assertNotIn('private-invalid', markdown + json.dumps(report))
