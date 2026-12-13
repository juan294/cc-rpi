"""Black-box checks for the two permanent ID spaces and the shared version rule."""
from pathlib import Path
import shutil
import subprocess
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
        for directory in ('templates', 'scripts', '.codex/skills', '.claude-plugin', 'patterns', 'methodology'):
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
