"""The published audit examples must work from both extracted client bundles."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def invoke(root, *arguments):
    return subprocess.run([sys.executable, '-B', *arguments], cwd=root,
                          text=True, capture_output=True, timeout=15)


class AuditBundleTests(unittest.TestCase):
    def test_examples_are_a_working_pair_with_the_installed_scripts(self):
        for harness in ('claude', 'codex'):
            with self.subTest(harness=harness), tempfile.TemporaryDirectory() as work:
                source = ROOT / 'generated' / harness / 'skills'
                root = Path(work)
                audit = root / 'rpi-pre-launch'
                repair = root / 'rpi-remediate'
                for skill in (audit, repair):
                    shutil.copytree(source / skill.name, skill)
                    entry = (skill / 'SKILL.md').read_text()
                    for name in ('references/audit-report.md', 'references/dispatch.md',
                                 'scripts/rpi-dispatch.py', 'scripts/validate-findings.py'):
                        self.assertTrue(name in entry, f'{skill.name} must name {name}')
                        self.assertEqual((skill / name).read_bytes(), (ROOT / 'templates' / name).read_bytes())

                example = (audit / 'references/audit-report.md').read_bytes()
                sample, = re.findall(rb'^```markdown\n(.*?)^```$', example, re.M | re.S)
                handoffs = re.findall(rb'^```json\n(.*?)^```$', example, re.M | re.S)
                self.assertEqual(len(handoffs), 2)
                for name in ('rpi-implement', 'rpi-validate'):
                    shared = (source / name / 'references/dispatch.md').read_bytes()
                    self.assertNotIn(handoffs[0], shared)
                    self.assertNotIn(handoffs[1], shared)
                coverage, fixes = map(json.loads, handoffs)
                self.assertEqual(coverage['audit']['report_sha256'], hashlib.sha256(sample).hexdigest())
                report = root / 'pre-launch-report.md'
                report.write_bytes(sample)
                original = root / 'pre-launch-coverage.json'
                original.write_bytes(handoffs[0])
                final = root / 'remediation-coverage.json'
                final.write_bytes(handoffs[1])
                for skill, record, phase, candidate, extra in (
                    (audit, original, 'pre-launch', coverage['candidate'], []),
                    (repair, final, 'remediate', fixes['candidate'], ['--coverage', original]),
                ):
                    fields = invoke(root, skill / 'scripts/validate-findings.py', report)
                    self.assertEqual(fields.returncode, 0, fields.stdout + fields.stderr)
                    command = [skill / 'scripts/rpi-dispatch.py', record, '--expect-phase', phase,
                               '--current-candidate', candidate, '--report', report, *extra]
                    for _ in range(2):
                        check = invoke(root, *command)
                        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                    report.write_bytes(sample.replace(b'\n', b'\r\n'))
                    changed = invoke(root, *command)
                    self.assertEqual(changed.returncode, 1, changed.stdout + changed.stderr)
                    self.assertIn('sha256', (changed.stdout + changed.stderr).lower())
                    report.write_bytes(sample)
                self.assertEqual(original.read_bytes(), handoffs[0])
                self.assertEqual(final.read_bytes(), handoffs[1])
