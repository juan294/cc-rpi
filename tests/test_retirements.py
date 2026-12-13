"""Black-box checks for the two permanent ID spaces and the shared version rule."""
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LEDGER = '.claude/rules/contributing.md'
INDEX = 'templates/skills/error-patterns/references/error-catalog.md'
ERRORS = 'patterns/agent-errors.md'
RULES = 'patterns/quick-reference.md'


class RetirementTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for directory in ('templates', 'scripts', '.claude-plugin', 'patterns', 'methodology'):
            shutil.copytree(ROOT / directory, self.root / directory, symlinks=True)
        for name in (LEDGER, 'GUIDE.md', 'README.md', 'CHANGELOG.md'):
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)

    def verify(self, name, failure=None):
        proc = subprocess.run(['bash', f'templates/scripts/verify-{name}.sh'], cwd=self.root,
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, int(bool(failure)), proc.stdout + proc.stderr)
        if failure:
            for fragment in ('BLOCKED:', 'WHY:', 'FIX:', failure):
                self.assertIn(fragment, proc.stdout)

    def change(self, name, before, after):
        path = self.root / name
        original = path.read_text()
        self.assertIn(before, original)
        path.write_text(original.replace(before, after, 1))
        return original

    def check_catalog(self, failure=None):
        # Isolate the ID check from all displayed totals and Git history.
        result = subprocess.run([sys.executable, 'scripts/check-catalog.py'], cwd=self.root,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, int(bool(failure)), result.stderr)
        if failure:
            self.assertIn(failure, result.stderr)

    def test_highest_rule_must_move_to_ledger_on_retirement(self):
        last = max(map(int, re.findall(r'^(\d+)\. ', (self.root / RULES).read_text(), re.M)))
        self.change(RULES, f'\n{last}. ', '\n')
        self.check_catalog(f'rules catalog missing IDs [{last}]')
        self.change(RULES, 'Retired so far: ', f'Retired so far: {last}, ')
        self.change(LEDGER, '### Retirement Ledger', f'### Retirement Ledger\n| {last} | v3.0.0 | Merged | Rule #17 |')
        self.check_catalog()

    def test_highest_error_cannot_disappear_from_both_copies(self):
        last = max(map(int, re.findall(r'^## Error #(\d+):', (self.root / ERRORS).read_text(), re.M)))
        self.change(ERRORS, f'## Error #{last}:', '')
        self.change(INDEX, f'- **#{last}:', '')
        self.check_catalog(f'errors catalog missing IDs [{last}]')
        self.change(LEDGER, '## Error Retirement Ledger', f'## Error Retirement Ledger\n| {last} | v3.0.0 | Merged | Error #17 |')
        self.check_catalog()

    def test_new_rule_requires_recording_its_allocation(self):
        last = runpy.run_path(str(self.root / 'scripts/check-catalog.py'))['LAST_ID']['rules']
        with (self.root / RULES).open('a') as rules:
            rules.write(f'\n{last + 1}. Fixture -> rules/testing.md\n')
        self.check_catalog(f'unallocated IDs [{last + 1}]')
        self.change('scripts/check-catalog.py', f"'rules': {last}", f"'rules': {last + 1}")
        self.check_catalog()

    def test_equal_counts_cannot_hide_a_duplicate_or_substituted_id(self):
        for path, before, after in (
            (INDEX, '#17:', '#18:'), (INDEX, '#17:', '#117:'),
            (ERRORS, '## Error #17:', '## Error #117:'),
            (RULES, '\n17. ', '\n117. '),
        ):
            with self.subTest(path=path, after=after):
                original = self.change(path, before, after)
                try:
                    self.verify('counts', 'catalog')
                finally:
                    (self.root / path).write_text(original)
        self.verify('counts')

    def test_every_rule_has_complete_destinations(self):
        for suffix in ('', ' -> skills/rpi-update-docs + '):
            with self.subTest(suffix=suffix):
                original = self.change(RULES, '81. Format Markdown tables -> skills/rpi-update-docs',
                                       '81. Format Markdown tables' + suffix)
                try:
                    self.verify('counts', 'destination')
                finally:
                    (self.root / RULES).write_text(original)

    def test_indented_duplicate_in_either_table_blocks_both_gates(self):
        for heading, number in (('### Retirement Ledger', 67), ('## Error Retirement Ledger', 41)):
            original = self.change(LEDGER, heading, f'{heading}\n | {number} | v9.8.7 | Merged | duplicate |')
            for name in ('counts', 'version'):
                with self.subTest(ledger=heading, gate=name):
                    self.verify(name, 'ledger')
            (self.root / LEDGER).write_text(original)

    def test_missing_ledger_never_passes(self):
        (self.root / LEDGER).unlink()
        for name in ('counts', 'version'):
            with self.subTest(name=name):
                self.verify(name, 'ledger')

    def test_ledger_namespaces_are_independent(self):
        self.verify('counts')
        original = self.change(LEDGER, '## Error Retirement Ledger', '## Missing')
        self.verify('counts', 'ledger')
        self.verify('version', 'ledger')
        (self.root / LEDGER).write_text(original)
        self.change(LEDGER, '| 41 ', '| 45 ')
        self.verify('counts', 'catalog')

    def test_second_pending_version_in_error_ledger_blocks(self):
        for heading, version in (('### Retirement Ledger', '9.8.7'), ('## Error Retirement Ledger', '9.8.8')):
            self.change(LEDGER, heading, f'{heading}\n\n| 901 | v{version} | Merged | fixture |')
        self.verify('version', 'more than one unreleased version')
