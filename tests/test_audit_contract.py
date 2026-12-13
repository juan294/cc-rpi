"""Audit outcomes must survive synthesis, wave indexing, remediation and resume."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_workflow_contracts import ROOT, assignment, load, narrow, result


# Independently recorded before drafting the report. Never infer these from Markdown.
RETURNS = {'FE': [{'id': 'FE-H1', 'horizon': 'Before launch'}],
           'QA': [{'id': 'QA-M1', 'horizon': 'After launch'}],
           'BE': [], 'PE': [], 'DO': [], 'SE': [], 'AR': [], 'UX': [], 'AS': []}
HEADINGS = {
    'FE': '4. Frontend / UI Findings (Staff Frontend Engineer)',
    'BE': '5. Backend / API / Data Findings (Staff Backend Engineer)',
    'PE': '6. Performance and Scalability Findings (Performance Engineer)',
    'DO': '7. Reliability / DevOps / Observability Findings (DevOps / SRE Lead)',
    'SE': '8. Security / Privacy Findings (Security Reviewer)',
    'AR': '9. Code Quality / Maintainability Findings (Principal Architect)',
    'QA': '10. Testing / QA Findings (QA / Reliability Lead)',
    'UX': '11. UX Cohesion / Design System Findings (Product Designer / UX Lead)',
    'AS': '11a. Agent-Facing Surface Findings (Agent Surface Engineer)',
}
FE = """#### FE-H1 Saved score is recalculated
- **Severity:** high
- **Time horizon:** Before launch
- **Evidence type:** [evidence]
- **Files:** src/scores.py:12
- **What's happening:** Opening a saved result replaces the stored score.
- **Why it matters:** A later formula changes historical scores.
- **Recommendation:** Read the saved score.
- **Regression risk:** New entries must still use the current formula.
- **Expected impact:** Historical scores stay stable.
- **Effort estimate:** S"""
QA = """#### QA-M1 Saved route lacks a regression check
- **Severity:** medium
- **Time horizon:** After launch
- **Evidence type:** [evidence]
- **Files:** tests/scores.py:14
- **What's happening:** Only new scores have a test.
- **Why it matters:** Recalculation of stored scores goes unnoticed.
- **Recommendation:** Test reopening a saved score.
- **Regression risk:** A shared-view check can miss the saved route.
- **Expected impact:** An incorrect recalculation fails the test.
- **Effort estimate:** S"""


def fixture(*, empty=False, applicable=True):
    """Return original Markdown bytes, reviewer inventory and independent repair record."""
    expected = deepcopy(RETURNS)
    if not applicable:
        del expected['AS']
    if empty:
        expected = {key: [] for key in expected}
    audit = narrow()
    investigator = assignment('check', 'source-reviewer', domains=list(expected))
    investigator['root_causes'] = ['saved-score'] if not empty else []
    audit.update(schema_version=2, phase='pre-launch', approved_phases=['pre-launch'],
                 assignments=[investigator], results=[dict(result(investigator), expected_findings=expected)],
                 audit={'agent_surface': {'applicable': applicable, 'evidence': ['src/routes.py:8']}})
    # Synthesis has its own inputs and can be damaged independently of the returns.
    blocks = {} if empty else {'FE': FE, 'QA': QA}
    verdict = '- Verdict: READY' if empty else '- Verdict: CONDITIONAL'
    parts = ['# Pre-Launch Codebase Audit', '> Generated on 2026-01-02 | Branch: main',
             '## 1. Executive Summary', verdict, 'Inspect a saved score after a formula change.',
             '## 2. System Architecture Overview', 'The saved route loads a persisted score.',
             '## 3. End-to-End Flow Analysis', 'Save the score, change the formula, reopen it.']
    for domain, heading in HEADINGS.items():
        if domain != 'AS' or applicable:
            parts.extend(['## ' + heading, 'Reviewed the saved-score path.', blocks.get(domain, 'No findings.')])
    parts.extend(['## 12. Prioritized Action Plan', '| ID | Domain | Title | Severity | Time Horizon | Effort | Impact |\n'
                  '|---|---|---|---|---|---|---|' + ('' if empty else
                  '\n| FE-H1 | FE | Saved score | high | Before launch | S | Accuracy |\n'
                  '| QA-M1 | QA | Route check | medium | After launch | S | Coverage |'),
                  '## 13. Top 10 Highest-ROI Improvements', 'None' if empty else 'FE-H1 protects existing scores.',
                  '## 14. Before Launch / After Launch / Later Strategic',
                  '### Before launch (Wave 1)', 'None' if empty else '- FE-H1: Saved score is recalculated',
                  '### After launch (Wave 2)', 'None' if empty else '- QA-M1: Saved route lacks a regression check',
                  '### Later / strategic (Wave 3)', 'None', '## 15. Open Questions / Assumptions', 'None',
                  '## 16. Final Verdict', verdict, 'Only the saved route was exercised.'])
    report = ('\n\n'.join(parts) + '\n').encode()
    audit['audit']['report_sha256'] = hashlib.sha256(report).hexdigest()
    repair = narrow()
    owners = [assignment('fix', 'author', 'implementer'), assignment('review', 'reader', 'reviewer')]
    decisions = [] if empty else [{'id': 'FE-H1', 'disposition': 'resolved', 'evidence': ['tests/scores.py:21']},
                                  {'id': 'QA-M1', 'disposition': 'resolved', 'evidence': ['tests/scores.py:29']}]
    repair.update(schema_version=2, phase='remediate', approved_phases=['remediate'], candidate='tree-2',
                  assignments=owners, results=[result(o, 'tree-2') for o in owners], findings=decisions)
    return report, audit, repair


def legacy(record):
    record = deepcopy(record)
    record['schema_version'] = 1
    if 'audit' in record:
        del record['audit']['report_sha256']
        for item in record['results']:
            del item['expected_findings']
    return record


class AuditContract(unittest.TestCase):
    def setUp(self):
        self.engine = load('rpi-dispatch')
        self.report, self.audit, self.repair = fixture()

    def audit_errors(self, report=None):
        if report is not None:
            self.audit['audit']['report_sha256'] = hashlib.sha256(report).hexdigest()
        return self.engine.validate(self.audit, expect_phase='pre-launch', current_candidate='tree-1',
                                    report_bytes=report if report is not None else self.report)

    def repair_errors(self, candidate='tree-2'):
        return self.engine.validate(self.repair, expect_phase='remediate', current_candidate=candidate,
                                    report_bytes=self.report, coverage=self.audit)

    def rejects(self, errors, *tokens):
        for token in tokens:
            self.assertIn(token, '\n'.join(errors))

    def test_v1_is_never_an_acceptance_path_for_either_phase(self):
        for document in (self.audit, self.repair):
            old = legacy(document)
            with self.subTest(phase=old['phase']):
                self.rejects(self.engine.validate(old, report_text=self.report.decode()), 'schema_version')
                self.assertEqual(self.engine.inspect_v1(old, report_bytes=self.report), [])
                self.assertTrue(self.engine.inspect_v1(document, report_bytes=self.report))
        self.assertEqual(self.engine.validate(narrow()), [])

    def test_zero_findings_and_conditional_surface_and_repeat_acceptance(self):
        for empty in (False, True):
            for applicable in (False, True):
                with self.subTest(empty=empty, applicable=applicable):
                    self.report, self.audit, self.repair = fixture(empty=empty, applicable=applicable)
                    original = deepcopy(self.audit), deepcopy(self.repair)
                    self.assertEqual(self.audit_errors(), [])
                    self.assertEqual(self.repair_errors(), [])
                    self.assertEqual(self.repair_errors(), [])
                    self.assertEqual((self.audit, self.repair), original)

    def test_original_return_detects_loss_even_after_rehash(self):
        lost = self.report.replace(FE.encode(), b'')
        for damage in (lost, lost.replace(b'- FE-H1: Saved score is recalculated', b'None')):
            with self.subTest(both=b'- FE-H1:' not in damage):
                self.assertEqual(load('validate-findings').validate_text(damage.decode()), [])
                self.rejects(self.audit_errors(damage), 'FE-H1', 'missing')
                self.report = damage
                self.rejects(self.repair_errors(), 'FE-H1', 'missing')
        self.report = fixture()[0]
        self.assertEqual(self.audit_errors(self.report), [])
        self.assertEqual(self.repair_errors(), [])

    def test_headers_order_verdict_date_and_required_sections(self):
        for section in range(1, 17):
            with self.subTest(section=section):
                prefix = f'## {section}.'.encode()
                self.rejects(self.audit_errors(self.report.replace(prefix, b'## Changed.')), 'section', str(section))
        for before, after in ((b'2026-01-02', b'2026-02-31'), (b'## 16. Final Verdict', b'## 16. Final Verdict\n## 16. Final Verdict'),
                              (b'- Verdict: CONDITIONAL', b'- Verdict: READY')):
            with self.subTest(before=before):
                self.assertTrue(self.audit_errors(self.report.replace(before, after, 1)))
        self.rejects(self.audit_errors(self.report.replace(b'CONDITIONAL', b'READY')), 'CONDITIONAL')
        self.assertEqual(self.audit_errors(self.report + b'\n## Owner addendum 2026-01-08\nReview FE-H1.\n'), [])

    def test_domain_placement_and_ordinary_cross_references(self):
        self.assertEqual(self.audit_errors(self.report.replace(b'None\n\n## 16', b'Check FE-H1 before QA-M1.\n\n## 16')), [])
        for destination in (b'## 6.', b'## 16.'):
            moved = self.report.replace(FE.encode(), b'').replace(destination, FE.encode() + b'\n' + destination)
            with self.subTest(destination=destination):
                self.rejects(self.audit_errors(moved), 'FE-H1', 'section')

    def test_hiding_a_block_and_masking_a_field_are_rejected(self):
        for hidden in (' #### QA-L9 Missed', '   #### QA-L9 Missed', '    #### QA-L9 Missed', '\t#### QA-L9 Missed', '```markdown\n    #### QA-L9 Missed\n```'):
            with self.subTest(hidden=hidden):
                self.rejects(self.audit_errors(self.report + b'\n' + hidden.encode()), 'QA-L9')
        self.rejects(self.audit_errors(self.report.replace(FE.encode(), b'~~~\n' + FE.encode() + b'\n~~~')), 'FE-H1')
        disguised = self.report.replace(b'- **Files:** src/scores.py:12',
                                        b'Example: **Files:** src/fake.py:1\n- **Files:** missing-line')
        self.rejects(self.audit_errors(disguised), 'FE-H1', 'file:line')
        masked = self.report.replace(b'- **Time horizon:** Before launch',
                                     b'Example **Time horizon:** Before launch\n- **Time horizon:** Later')
        self.rejects(self.audit_errors(masked), 'FE-H1', 'horizon')

    def test_only_fields_outside_code_examples_count(self):
        fields = load('validate-findings')
        field = b'- **Files:** src/scores.py:12'
        for example in (b'```markdown\n' + field + b'\n```', b'  ~~~~\n~~~\n' + field + b'\n~~~~~'):
            with self.subTest(fence=example, genuine=False):
                report = self.report.replace(field, example)
                self.assertIn(('FE-H1', 'missing required field: Files'), fields.validate_text(report.decode()))
                self.rejects(self.audit_errors(report), 'FE-H1', 'Files')
            with self.subTest(fence=example, genuine=True):
                report = self.report.replace(field, example + b'\n' + field)
                self.assertEqual(fields.validate_text(report.decode()), [])
                self.assertEqual(self.audit_errors(report), [])
        hidden = self.report + b'\n```markdown\n#### QA-L9 Missed\n```\n'
        self.assertTrue(fields.validate_text(hidden.decode()))
        self.rejects(self.audit_errors(hidden), 'QA-L9')

    def test_code_examples_cannot_supply_a_clean_audit_or_its_verdict(self):
        clean, self.audit, _ = fixture(empty=True)
        for hidden in (b'```markdown\n' + clean + b'\n```\n',
                       clean.replace(b'- Verdict: READY', b'~~~\n- Verdict: READY\n~~~')):
            self.rejects(self.audit_errors(hidden), 'fence')
        self.assertEqual(self.audit_errors(clean + b'\n```sh\npytest -q\n```\n'), [])

    def test_zero_counter_and_false_empty_wave_are_rejected(self):
        for replacement in (b'', b'None\nNone', b'None\n- QA-M1: duplicate'):
            with self.subTest(replacement=replacement):
                self.rejects(self.audit_errors(self.report.replace(b'(Wave 3)\n\nNone', b'(Wave 3)\n\n' + replacement)), 'wave')
        self.rejects(self.audit_errors(self.report.replace(b'- FE-H1: Saved', b'None\n- FE-H1: Saved')), 'wave')
        self.audit['results'][0]['expected_findings']['FE'][0]['id'] = 'FE-H0'
        self.rejects(self.audit_errors(self.report.replace(b'FE-H1', b'FE-H0')), 'FE-H0')

    def test_blocker_and_strategic_are_independent_of_release_severity(self):
        self.audit['results'][0]['expected_findings']['FE'][0]['id'] = 'FE-B1'
        report = self.report.replace(b'FE-H1', b'FE-B1').replace(b'**Severity:** high', b'**Severity:** launch-blocker')
        self.rejects(self.audit_errors(report), 'NOT READY')
        self.assertEqual(self.audit_errors(report.replace(b'CONDITIONAL', b'NOT READY')), [])
        self.audit['results'][0]['expected_findings']['FE'][0]['id'] = 'FE-S1'
        self.report = self.report.replace(b'FE-H1', b'FE-S1').replace(b'**Severity:** high', b'**Severity:** strategic').replace(b'CONDITIONAL', b'READY')
        self.assertEqual(self.audit_errors(self.report), [])
        self.repair['findings'][0].update(id='FE-S1', disposition='accepted_known_issue',
                                          owner_approval='review.md:10#FE-S1', reason='Workaround confirmed.')
        self.rejects(self.repair_errors(), 'release_severity')
        self.repair['findings'][0].update(release_severity='S3')
        self.assertEqual(self.repair_errors(), [])

    def test_priority_table_matches_original_ids_even_after_rehash(self):
        rows = [line for line in self.report.splitlines() if line.startswith((b'| FE-H1 |', b'| QA-M1 |'))]
        fe, qa = rows
        original = b'\n'.join(rows)
        for replacement, error in (
            (b'', 'FE-H1: missing'),
            (qa.replace(b'Route check', b'Restore FE-H1'), 'FE-H1: missing'),
            (original + b'\n' + fe, 'FE-H1: duplicate'),
            (original + b'\n' + qa.replace(b'QA-M1', b'QA-M8'), 'QA-M8: unexpected'),
            (b'```markdown\n' + original + b'\n```', 'QA-M1: missing'),
        ):
            with self.subTest(replacement=replacement):
                report = self.report.replace(original, replacement)
                self.rejects(self.audit_errors(report), error, 'priority')
                self.rejects(self.engine.validate(self.repair, expect_phase='remediate', current_candidate='tree-2',
                                                  report_bytes=report, coverage=self.audit), error, 'priority')

    def test_priority_rows_require_an_intact_table(self):
        separator = b'|---|---|---|---|---|---|---|'
        for replacement in (b'|---|', b'|---|wrong|---|---|---|---|---|',
                            separator + b'\n```\nexample\n```'):
            with self.subTest(replacement=replacement):
                self.rejects(self.audit_errors(self.report.replace(separator, replacement)), 'priority')
        self.assertEqual(self.audit_errors(self.report.replace(b'| Title |', rb'| Title \| Notes |')), [])

    def test_priority_table_allows_empty_audits_links_prose_and_escaped_pipes(self):
        report = self.report.replace(b'| FE-H1 |', b'| [FE-H1](#saved-score) |')
        report = report.replace(b'| Saved score |', rb'| [Saved score](scores.md) \| QA-M8 |')
        report = report.replace(b'| ID |', b'See QA-M8 in the history.\n\n| ID |')
        self.assertEqual(self.audit_errors(report), [])
        aligned = report.replace(b'|---|', b'|:---:|').replace(b'\n|', b'\n')
        self.assertEqual(self.audit_errors(aligned), [])
        self.rejects(self.audit_errors(report.replace(b'\n|', b'\n    |')), 'priority table')
        clean, self.audit, _ = fixture(empty=True)
        self.assertEqual(self.audit_errors(clean), [])
        self.rejects(self.audit_errors(clean.replace(b'| ID |', b'| Description |')), 'priority table')
        unexpected = clean.replace(b'|---|---|---|---|---|---|---|', b'|---|---|---|---|---|---|---|\n| FE-H8 | FE | Extra |')
        self.rejects(self.audit_errors(unexpected), 'FE-H8: unexpected', 'priority')

    def test_wave_row_multiplicity_foreign_horizon_and_order(self):
        row = b'- FE-H1: Saved score is recalculated'
        for change, token in ((b'', 'FE-H1'), (row + b'\n' + row, 'duplicate'), (row + b'\n- FE-H8: extra', 'FE-H8'),
                              (b'- broken: typo', 'broken')):
            with self.subTest(change=change):
                self.rejects(self.audit_errors(self.report.replace(row, change)), token)
        self.rejects(self.audit_errors(self.report.replace(b'Before launch (Wave 1)', b'After launch (Wave 2)')), 'wave')
        moved = self.report.replace(row, b'').replace(b'- QA-M1:', row + b'\n- QA-M1:')
        self.rejects(self.audit_errors(moved), 'FE-H1', 'horizon')
        self.rejects(self.audit_errors(self.report.replace(b'** Before launch', b'** Later')), 'FE-H1', 'horizon')
        self.rejects(self.audit_errors(self.report.replace(b'** Before launch', b'** Before launch\n- **Time horizon:** Later')), 'duplicate', 'FE-H1')

    def test_coverage_domains_owner_evidence_original_id_and_horizon(self):
        for key, value, token in (('FE', [], 'FE-H1'), ('QA', None, 'QA'), ('BE', 'none', 'BE'),
                                  ('FE', [None], 'FE'), ('FE', [{'id': [], 'horizon': 'Later'}], 'id'),
                                  ('FE', [{'id': 'BE-H1', 'horizon': 'Before launch'}], 'BE-H1'),
                                  ('FE', [{'id': 'FE-H1', 'horizon': {}}], 'horizon'),
                                  ('FE', [{'id': 'FE-H1', 'horizon': 'Later'}], 'horizon'),
                                  ('FE', RETURNS['FE'] * 2, 'duplicate'), ('EX', [], 'EX')):
            with self.subTest(key=key, value=value):
                self.audit = fixture()[1]
                self.audit['results'][0]['expected_findings'][key] = value
                self.rejects(self.audit_errors(), token)
        self.audit = fixture()[1]
        del self.audit['results'][0]['expected_findings']['BE']
        self.rejects(self.audit_errors(), 'BE')
        del self.audit['results'][0]['expected_findings']
        self.rejects(self.audit_errors(), 'expected_findings')
        self.audit = fixture()[1]
        self.audit['results'][0]['evidence'] = []
        self.rejects(self.audit_errors(), 'evidence')
        self.audit = fixture()[1]
        self.audit['audit']['agent_surface']['applicable'] = False
        self.rejects(self.audit_errors(), 'AS')
        self.report, self.audit, _ = fixture(applicable=False)
        self.audit['audit']['agent_surface']['applicable'] = True
        self.rejects(self.audit_errors(), 'coverage gap: AS', '11a')

    def test_repair_rechecks_audit_independently_of_live_candidate(self):
        self.rejects(self.repair_errors('tree-1'), 'candidate')
        self.audit['candidate'] = 'another-audit'
        self.rejects(self.repair_errors(), 'candidate')
        self.audit = legacy(fixture()[1])
        self.rejects(self.repair_errors(), 'schema_version')
        self.audit = fixture()[1]
        self.audit['results'][0]['status'] = 'failed'
        self.rejects(self.repair_errors(), 'check', 'required result')
        self.audit = fixture()[1]
        self.repair['results'][1]['candidate'] = 'tree-1'
        self.rejects(self.repair_errors(), 'independent review')
        self.repair = fixture()[2]
        self.repair['assignments'][1]['owner'] = 'author'
        self.rejects(self.repair_errors(), 'independent review')

    def test_reviewer_cannot_review_their_own_changes_under_any_role(self):
        for other_role in (False, True):
            with self.subTest(other_role=other_role):
                self.repair = fixture()[2]
                if other_role:
                    helper = assignment('help', 'reader', 'investigator')
                    self.repair['assignments'].append(helper)
                    self.repair['results'].append(result(helper, 'tree-2'))
                self.repair['assignments'][-1]['allowed_actions'].append('write')
                self.repair['results'][-1].update(actions=['write'], changed_files=['src/scores.py'])
                self.repair['simplify'] = dict(mode='parent', changed_files=['src/scores.py'], invalidated_checks=[], checks=[])
                self.rejects(self.repair_errors(), 'independent review')
                independent = assignment('challenge', 'new-reader', 'reviewer')
                self.repair['assignments'].append(independent)
                self.repair['results'].append(result(independent, 'tree-2'))
                self.assertEqual(self.repair_errors(), [])

    def test_changed_repair_requires_simplify_scope_and_evidence(self):
        self.assertEqual(self.repair_errors(), [])
        self.repair['assignments'][0]['allowed_actions'].append('write')
        self.repair['results'][0].update(actions=['write'], changed_files=['src/scores.py'])
        self.rejects(self.repair_errors(), 'simplify')
        parent = dict(mode='parent', changed_files=['src/scores.py'], invalidated_checks=[], checks=[])
        self.repair['simplify'] = parent
        self.assertEqual(self.repair_errors(), [])
        for bad in (False, dict(parent, changed_files=[]), dict(parent, mode='standalone', invalidated_checks=['test'])):
            with self.subTest(simplify=bad):
                self.repair['simplify'] = bad
                self.assertTrue(self.repair_errors())
        self.repair['simplify']['checks'] = [dict(id='test', candidate='tree-2', status='pass', evidence=['tests/scores.py:21'])]
        self.assertEqual(self.repair_errors(), [])

    def test_ordinary_api_binds_phase_version_candidate_and_source(self):
        for doc in (self.audit, self.repair):
            phase = doc['phase']
            args = dict(expect_phase=phase, current_candidate=doc['candidate'], report_bytes=self.report)
            if phase == 'remediate':
                args['coverage'] = self.audit
            for key in args:
                with self.subTest(phase=phase, missing=key):
                    self.assertTrue(self.engine.validate(doc, **{k: v for k, v in args.items() if k != key}))
            for version in (1, True, 2.0, {}, None, 3):
                with self.subTest(phase=phase, version=version):
                    self.rejects(self.engine.validate(dict(doc, schema_version=version), **args), 'schema_version')
            other = dict(legacy(doc), phase='research', approved_phases=['research'])
            other.pop('audit', None)
            self.rejects(self.engine.validate(other, **args), 'phase')

    def test_disposition_identity_evidence_and_explicit_release_severity(self):
        item = self.repair['findings'][0]
        item.update(disposition='accepted_known_issue', release_severity='S3', reason='Workaround confirmed.',
                    owner_approval='decisions.md:5#FE-H1')
        self.assertEqual(self.repair_errors(), [])
        item['release_severity'] = 'S4'
        self.assertEqual(self.repair_errors(), [])
        for key, value in (('release_severity', 'S1'), ('release_severity', 'S2'), ('release_severity', None),
                           ('release_severity', []), ('reason', ' '), ('owner_approval', True),
                           ('owner_approval', 'decisions.md:5#FE-H10'), ('owner_approval', 'FE-H1'),
                           ('owner_approval', 'not approved FE-H1'), ('owner_approval', 'FE-H1: pending'),
                           ('owner_approval', 'not approved#FE-H1'), ('owner_approval', '#FE-H1'),
                           ('owner_approval', '  #FE-H1'), ('evidence', []), ('evidence', [None])):
            original = item[key]
            with self.subTest(key=key, value=value):
                item[key] = value
                self.rejects(self.repair_errors(), 'FE-H1', key)
                item[key] = original
        item['disposition'] = 'pending'
        self.rejects(self.repair_errors(), 'FE-H1')
        self.repair['findings'].append(deepcopy(item))
        self.rejects(self.repair_errors(), 'duplicate', 'FE-H1')
        self.repair['findings'] = [self.repair['findings'][1]]
        self.rejects(self.repair_errors(), 'FE-H1')
        self.repair['findings'][0]['id'] = 'SE-B8'
        self.rejects(self.repair_errors(), 'SE-B8', 'QA-M1')

    def test_digest_binds_actual_bytes_and_malformed_fields_block_repair(self):
        self.report = self.report.replace(b'\n', b'\r\n')
        self.rejects(self.audit_errors(), 'report_sha256', hashlib.sha256(self.report).hexdigest())
        self.rejects(self.repair_errors(), 'report_sha256')
        self.assertEqual(self.audit_errors(self.report), [])
        self.report = self.report.replace(b'**Files:** src/scores.py:12', b'**Files:** no-line')
        self.rejects(self.audit_errors(self.report), 'file:line')
        self.rejects(self.repair_errors(), 'file:line')
        self.audit['audit']['report_sha256'] = ['invalid']
        self.assertTrue(self.audit_errors())

    def test_cli_rejects_duplicate_nested_keys_in_handoff_and_coverage(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            report, source, record = (folder / path for path in ('report.md', 'coverage.json', 'repair.json'))
            report.write_bytes(self.report)
            inputs = {record: json.dumps(self.repair), source: json.dumps(self.audit)}
            for target, key, value in ((record, 'disposition', '"pending"'), (source, 'FE', '[{"id": "FE-H8"}]')):
                with self.subTest(file=target.name):
                    for path, data in inputs.items():
                        path.write_text(data)
                    target.write_text(inputs[target].replace(f'"{key}":', f'"{key}": {value}, "{key}":', 1))
                    r = subprocess.run([sys.executable, '-B', str(ROOT / 'templates/scripts/rpi-dispatch.py'),
                                        str(record), '--report', str(report), '--coverage', str(source),
                                        '--current-candidate', 'tree-2', '--expect-phase', 'remediate'],
                                       capture_output=True, text=True)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.rejects([r.stderr], 'duplicate', key, target.name)

    def test_cli_migration_and_history_are_read_only(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            script = ROOT / 'templates/scripts/rpi-dispatch.py'
            report = folder / 'report.md'
            record = folder / 'handoff.json'
            source = folder / 'coverage.json'
            report.write_bytes(self.report)
            source.write_text(json.dumps(self.audit))

            def check(status, *args):
                before = {p.name: p.read_bytes() for p in folder.iterdir()}
                r = subprocess.run([sys.executable, '-B', str(script), str(record), '--report', str(report), *args],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, status, r.stdout + r.stderr)
                if status:
                    self.assertNotIn('OK:', r.stdout)
                    self.assertNotIn('Traceback', r.stderr)
                self.assertEqual({p.name: p.read_bytes() for p in folder.iterdir()}, before)

            for doc in (self.audit, self.repair):
                args = ['--expect-phase', doc['phase'], '--current-candidate', doc['candidate']]
                if doc is self.repair:
                    args.extend(['--coverage', str(source)])
                record.write_text(json.dumps(legacy(doc)))
                check(3, '--inspect-v1')
                check(1, *args)
                renamed = dict(legacy(doc), phase='research', approved_phases=['research'])
                renamed.pop('audit', None)
                record.write_text(json.dumps(renamed))
                check(1, *args)
                record.write_text(json.dumps(legacy(doc)))
                check(1)
                record.write_text(json.dumps(doc))
                check(0, *args)
                check(1, '--inspect-v1')
                check(1)
                report.write_bytes(self.report.replace(b'\n', b'\r\n'))
                check(1, *args)
                report.write_bytes(self.report)
                if doc is self.repair:
                    check(1, *args[:-2])
                    source.write_text(json.dumps(legacy(self.audit)))
                    check(1, *args)
            report.unlink()
            check(2, '--inspect-v1')


if __name__ == '__main__':
    unittest.main()
