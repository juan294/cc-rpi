"""A completed triage must never hide late arrivals or failed earlier reports."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'templates/scripts/rpi-triage-state.py'


class TriageStateTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('triage_state', SOURCE)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.temporary = tempfile.TemporaryDirectory(prefix='rpi triage é & ')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.reports = self.root / 'docs/agents'
        self.reports.mkdir(parents=True)
        self.local = self.root / '.rpi/local'
        self.summary = self.reports / 'triage-report.md'
        self.marker = self.reports / '.last-triage'
        self.state = self.local / 'triage-state.json'
        self.complete = {name: 'complete' for name in self.module.INVENTORIES}

    def report(self, name, text='report', stamp=10):
        path = self.reports / name
        path.write_text(text)
        os.utime(path, ns=(stamp, stamp))
        return path

    def finish(self, scan, outcomes=None, **kwargs):
        return self.module.checkpoint(self.root, scan,
            outcomes if outcomes is not None else {name: 'processed' for name in scan['selected']},
            kwargs.pop('inventories', self.complete), reported=kwargs.pop('reported', True), **kwargs)

    def test_late_arrival_and_modified_report_survive_scan_start_checkpoint(self):
        original = self.report('first-report.md')
        scan = self.module.scan(self.root, now_ns=100)
        self.report('late-report.md', stamp=110)
        original.write_text('changed during processing')
        os.utime(original, ns=(110, 110))
        result = self.finish(scan)
        self.assertTrue(result['checkpoint_advanced'])
        self.assertEqual((self.reports / '.last-triage').stat().st_mtime_ns, 100)
        following = self.module.scan(self.root, now_ns=120)
        self.assertEqual(set(following['selected']), {'first-report.md', 'late-report.md'})

    def test_failed_old_and_unknown_backdated_reports_are_never_skipped(self):
        self.report('failed-report.md')
        self.report('done-report.md')
        scan = self.module.scan(self.root, now_ns=100)
        self.finish(scan, {'failed-report.md': 'failed', 'done-report.md': 'processed'})
        self.report('backdated-report.md', stamp=1)
        following = self.module.scan(self.root, now_ns=120)
        self.assertEqual(set(following['selected']), {'failed-report.md', 'backdated-report.md'})

    def test_failed_query_or_incomplete_reporting_never_advances_marker(self):
        self.report('first-report.md')
        self.finish(self.module.scan(self.root, now_ns=100))
        for values in ({'inventories': {**self.complete, 'code_scanning': 'failed'}}, {'reported': False}):
            with self.subTest(values=values):
                scan = self.module.scan(self.root, now_ns=200)
                result = self.finish(scan, **values)
                self.assertFalse(result['checkpoint_advanced'])
                self.assertEqual((self.reports / '.last-triage').stat().st_mtime_ns, 100)

    def test_partial_scope_keeps_global_marker_and_unprocessed_inventory(self):
        self.report('one-report.md')
        self.report('two-report.md')
        scan = self.module.scan(self.root, only=['one-report.md'], now_ns=100)
        self.finish(scan)
        self.assertFalse((self.reports / '.last-triage').exists())
        following = self.module.scan(self.root, now_ns=200)
        self.assertEqual(following['selected'], ['two-report.md'])

    def test_missing_failed_report_is_an_explicit_discovery_gap(self):
        path = self.report('failed-report.md')
        self.finish(self.module.scan(self.root, now_ns=100), {'failed-report.md': 'failed'})
        path.unlink()
        scan = self.module.scan(self.root, now_ns=200)
        self.assertEqual(scan['missing_retry'], ['failed-report.md'])
        result = self.finish(scan)
        self.assertFalse(result['checkpoint_advanced'])

    def test_stale_scan_cannot_overwrite_newer_checkpoint(self):
        self.report('report-report.md')
        first = self.module.scan(self.root, now_ns=100)
        stale = self.module.scan(self.root, now_ns=110)
        self.finish(first)
        path = self.root / '.rpi/local/triage-state.json'
        before = path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'stale'):
            self.finish(stale)
        self.assertEqual(path.read_bytes(), before)

    def test_report_and_state_symlinks_preserve_outside_data(self):
        outside = self.root / 'outside.txt'
        outside.write_text('private sentinel')
        (self.reports / 'linked-report.md').symlink_to(outside)
        scan = self.module.scan(self.root, now_ns=100)
        self.assertTrue(scan['issues'])
        result = self.finish(scan)
        self.assertFalse(result['checkpoint_advanced'])
        state = self.root / '.rpi/local/triage-state.json'
        state.unlink()
        state.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.module.scan(self.root)
        self.assertEqual(outside.read_text(), 'private sentinel')

    def test_invalid_outcome_or_binding_rejects_before_state_write(self):
        self.report('report-report.md')
        scan = self.module.scan(self.root, now_ns=100)
        for invalid in ({'../outside': 'processed'}, {'report-report.md': 'ignored'}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.finish(scan, invalid)
        scan['root'] = str(self.root.parent)
        with self.assertRaises(ValueError):
            self.finish(scan)
        self.assertFalse((self.root / '.rpi/local/triage-state.json').exists())

    def test_full_scan_tracks_previously_explicit_nonstandard_report_names(self):
        report = self.report('audit.md')
        self.finish(self.module.scan(self.root, only=['audit.md'], now_ns=100))
        report.write_text('changed audit')
        scan = self.module.scan(self.root, now_ns=200)
        self.assertEqual(scan['selected'], ['audit.md'])
        self.finish(scan, {'audit.md': 'failed'})
        retry = self.module.scan(self.root, now_ns=300)
        self.assertEqual(retry['selected'], ['audit.md'])
        self.assertEqual(retry['missing_retry'], [])

    def test_unreadable_directory_cannot_become_an_empty_successful_scan(self):
        with patch('os.scandir', side_effect=PermissionError('fixture denied')):
            scan = self.module.scan(self.root, now_ns=100)
        self.assertTrue(scan['issues'])
        self.assertFalse(self.finish(scan)['checkpoint_advanced'])

    def test_report_fifo_is_a_gap_without_blocking_discovery(self):
        os.mkfifo(self.reports / 'fifo-report.md')
        scan = self.module.scan(self.root, now_ns=100)
        self.assertTrue(scan['issues'])
        self.assertFalse(self.finish(scan)['checkpoint_advanced'])

    def test_metadata_never_contains_report_contents_and_state_is_ignored(self):
        self.report('report-report.md', 'PRIVATE_REPORT_CONTENT')
        scan = self.module.scan(self.root, now_ns=100)
        self.assertNotIn('PRIVATE_REPORT_CONTENT', json.dumps(scan))
        self.finish(scan)
        self.assertIn('*', (self.root / '.rpi/local/.gitignore').read_text().splitlines())
        self.assertNotIn('PRIVATE_REPORT_CONTENT', (self.root / '.rpi/local/triage-state.json').read_text())

    def stage(self, text):
        self.local.mkdir(parents=True, exist_ok=True)
        (self.local / 'draft.md').write_text(text)
        return hashlib.sha256(text.encode()).hexdigest()

    def write(self, scan, text='new report', outcomes=None, inventories=None):
        expected = self.stage(text)
        result = self.module.write_report(self.root, scan,
            outcomes if outcomes is not None else {name: 'processed' for name in scan['selected']},
            self.complete if inventories is None else inventories, 'draft.md', expected)
        self.assertEqual(result['output_sha256'], expected)
        return result

    def test_confirmed_disabled_products_allow_a_visible_report_without_a_clean_checkpoint(self):
        self.finish(self.module.scan(self.root, now_ns=100))
        self.report(self.summary.name, 'last known report')
        seen = self.module.scan(self.root, now_ns=200)
        gaps = {
            'code_scanning': {'page': 1, 'status': 403, 'message': 'Code scanning is not enabled for this repository. Please enable code scanning in the repository settings.'},
            'secret_scanning': {'page': 1, 'status': 404, 'message': 'Secret scanning is disabled on this repository.'},
            'dependabot_alerts': {'page': 1, 'status': 403, 'message': 'Dependabot alerts are disabled for this repository.'},
        }
        statuses = {**self.complete, **gaps}
        report = '## Overall Status: YELLOW\n## Verification\n' + ''.join(f'- {source}: disabled\n' for source in gaps)
        for incomplete in (report.replace('YELLOW', 'GREEN'), report.split('- dependabot_alerts')[0]):
            with self.assertRaises(ValueError):
                self.write(seen, incomplete, inventories=statuses)
        for failure in ('failed', 'disabled', {'page': 1, 'status': 404, 'message': 'Not Found'},
                        {**gaps['code_scanning'], 'page': 2}, {**gaps['code_scanning'], 'status': 401},
                        gaps['secret_scanning'], {'page': 1, 'status': 403, 'message': 'API rate limit exceeded'}):
            with self.subTest(failure=failure), self.assertRaises(ValueError):
                self.write(seen, report, inventories={**statuses, 'code_scanning': failure})
        for failure in ({'dependency_prs': 'failed'}, {'reports': 'unprocessed'}, {'agent_failures': 'failed'}):
            with self.subTest(failure=failure), self.assertRaises(ValueError):
                self.write(seen, report, inventories={**statuses, **failure})
        self.assertEqual(self.summary.read_text(), 'last known report')
        self.assertEqual(self.summary.stat().st_mtime_ns, 10)
        result = self.write(seen, report, inventories=statuses)
        self.assertEqual(self.summary.read_text(), report)
        self.assertEqual((self.root / result['recovery']).read_text(), 'last known report')
        after = self.finish(seen, inventories=statuses, output_sha256=result['output_sha256'])
        self.assertFalse(after['checkpoint_advanced'])
        self.assertEqual(self.marker.stat().st_mtime_ns, 100)
        self.assertEqual(self.module.scan(self.root)['selected'], [self.summary.name])

    def test_single_gap_requires_disclosure_under_verification_and_rechecks_identical_bytes(self):
        report = '## Overall Status: RED\n## Verification\n- secret_scanning: disabled\n'
        first = self.module.scan(self.root, now_ns=100)
        digest = self.write(first, report)['output_sha256']
        self.finish(first, output_sha256=digest)
        seen = self.module.scan(self.root, now_ns=200)
        self.assertEqual(seen['selected'], [])
        response = {'page': 1, 'status': 404, 'message': 'Secret scanning is disabled on this repository.'}
        statuses = {**self.complete, 'secret_scanning': response}
        for change in ({'message': 'Not Found'}, {'page': True}, {'page': 1.0}, {'status': 404.0}, {'extra': 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.write(seen, report, inventories={**statuses, 'secret_scanning': {**response, **change}})
        for heading in ('## Carried Items', '## Verification\nAll six inventories complete.\n## Carried Items',
                        '## Verification\n## Verification', '## Overall Status: GREEN\n## Verification'):
            with self.subTest(heading=heading), self.assertRaises(ValueError):
                self.write(seen, report.replace('## Verification', heading), inventories=statuses)
        self.write(seen, report, inventories=statuses)
        result = self.finish(seen, inventories=statuses, output_sha256=digest)
        self.assertFalse(result['checkpoint_advanced'])
        self.assertEqual(result['checkpoint_ns'], 100)
        self.assertEqual(self.module.scan(self.root)['selected'], [self.summary.name])
        self.summary.unlink()
        self.assertTrue(self.module.scan(self.root)['issues'])

    def test_missing_code_analysis_is_distinct_from_disabled_and_does_not_hide_retries(self):
        failed = self.report('quality-report.md')
        seen = self.module.scan(self.root)
        response = {'page': 1, 'status': 404, 'message': 'no analysis found'}
        statuses = {**self.complete, 'code_scanning': response}
        report = '## Overall Status: YELLOW\n## Verification\n- code_scanning: no analysis found\n'
        outcomes = {failed.name: 'failed'}
        for change in ({'page': 2}, {'status': 403}, {'message': 'no analysis found.'}, {'message': []}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.write(seen, report, outcomes, {**statuses, 'code_scanning': {**response, **change}})
        with self.assertRaises(ValueError):
            self.write(seen, report.replace('no analysis found', 'disabled'), outcomes, statuses)
        result = self.write(seen, report, outcomes, statuses)
        saved = self.finish(seen, outcomes, inventories=statuses, output_sha256=result['output_sha256'])
        self.assertFalse(saved['checkpoint_advanced'])
        self.assertFalse(self.marker.exists())
        self.assertEqual(saved['retry'], [failed.name])
        retry = self.module.scan(self.root)
        self.assertEqual(retry['selected'], [failed.name, self.summary.name])
        digest = self.write(retry)['output_sha256']
        self.assertTrue(self.finish(retry, output_sha256=digest)['checkpoint_advanced'])
        self.assertEqual(self.module.scan(self.root)['selected'], [])

    def test_examples_cannot_supply_gap_evidence(self):
        seen = self.module.scan(self.root)
        response = {'page': 1, 'status': 404, 'message': 'no analysis found'}
        statuses = {**self.complete, 'code_scanning': response}
        lines = ['## Overall Status: YELLOW', '## Verification', '- code_scanning: no analysis found']
        report = '\n'.join(lines)
        for hidden in lines:
            for start, end in (('<!--', '-->'), ('```markdown', '```'), (' ~~~~', '~~~~')):
                draft = report.replace(hidden, f'{start}\n{hidden}\n{end}')
                with self.subTest(hidden=hidden, start=start), self.assertRaises(ValueError):
                    self.write(seen, draft, inventories=statuses)
        for extra in ('  ## Overall Status: GREEN', '  ## Verification'):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.write(seen, report + '\n' + extra, inventories=statuses)
        self.assertFalse(self.summary.exists())
        self.write(seen, '<!-- private note -->\n```\n## Overall Status: GREEN\n```\n' + report, inventories=statuses)

    def test_report_write_rejects_incomplete_or_inconsistent_discovery(self):
        self.report('old-report.md')
        seen = self.module.scan(self.root)
        for override in ({'full_scope': False}, {'issues': ['unreadable']}, {'missing_retry': ['lost.md']},
                         {'selected': seen['selected'] * 2}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                self.write({**seen, **override})
        with self.assertRaises(ValueError):
            self.write(seen, outcomes={'extra.md': 'processed'})
        for inventories in ({**self.complete, 'extra': 'complete'}, {'reports': 'complete'}):
            with self.assertRaises(ValueError):
                self.write(seen, inventories=inventories)
        self.assertFalse(self.summary.exists())

    def test_staged_file_requires_markdown_and_nonblank_bytes_even_with_correct_hash(self):
        seen = self.module.scan(self.root)
        digest = self.stage(' \n')
        with self.assertRaisesRegex(ValueError, 'draft.md'):
            self.module.write_report(self.root, seen, {}, self.complete, 'draft.md', digest)
        digest = self.stage('actual bytes')
        (self.local / 'draft.md').rename(self.local / 'draft.txt')
        with self.assertRaisesRegex(ValueError, 'draft.txt'):
            self.module.write_report(self.root, seen, {}, self.complete, 'draft.txt', digest)
        self.assertFalse(self.summary.exists())

    def test_conflicting_recovery_preserves_summary_and_existing_backup(self):
        self.report(self.summary.name, 'original')
        seen = self.module.scan(self.root)
        self.local.mkdir(parents=True)
        backup = self.local / ('triage-previous-' + seen['inventory'][self.summary.name]['sha256'] + '.md')
        backup.write_text('other bytes')
        with self.assertRaisesRegex(ValueError, 'conflicting recovery'):
            self.write(seen)
        self.assertEqual(backup.read_text(), 'other bytes')
        self.assertEqual(self.summary.read_text(), 'original')

    def test_replaced_writer_lock_belongs_to_the_new_writer(self):
        lock = self.local / 'triage.lock'
        with self.module.writer_lock(self.root):
            lock.unlink()
            lock.write_text('other writer')
        self.assertEqual(lock.read_text(), 'other writer')

    def test_missing_worktree_stays_missing_even_with_a_prior_empty_scan(self):
        checkout = self.root / 'worktree'
        checkout.mkdir()
        scan = self.module.scan(checkout)
        self.assertEqual(scan['selected'], [])
        checkout.rmdir()
        with self.assertRaisesRegex(ValueError, 'worktree'):
            self.module.checkpoint(checkout, scan, {}, self.complete, reported=True)
        self.assertFalse(checkout.exists())
        with self.assertRaisesRegex(ValueError, 'worktree'):
            self.module.scan(checkout)
        checkout.write_text('moved')
        with self.assertRaisesRegex(ValueError, 'worktree'):
            self.module.scan(checkout)

    def test_three_scans_skip_only_the_exact_known_output(self):
        self.report('quality-report.md')
        for index, expected in enumerate((['quality-report.md'], [], [])):
            scan = self.module.scan(self.root)
            self.assertEqual(scan['selected'], expected)
            result = self.write(scan, f'complete summary {index}')
            self.assertTrue(self.finish(scan, output_sha256=result['output_sha256'])['checkpoint_advanced'])
        self.assertEqual(set(json.loads(self.state.read_text())['records']), {'quality-report.md'})
        explicit = self.module.scan(self.root, only=[self.summary.name])
        self.assertEqual(explicit['selected'], [self.summary.name])
        self.finish(explicit)
        self.assertEqual(self.module.scan(self.root)['selected'], [])
        (self.reports / 'nested').mkdir()
        self.report('nested/triage-report.md', self.summary.read_text())
        self.report('backdated-report.md', stamp=1)
        self.report(self.summary.name, 'owner edit', stamp=1)
        self.assertEqual(self.module.scan(self.root)['selected'],
                         ['backdated-report.md', 'nested/triage-report.md', 'triage-report.md'])

    def test_legacy_record_is_reviewed_once_and_input_identity_survives(self):
        self.report(self.summary.name, 'review first')
        self.finish(self.module.scan(self.root))
        self.summary.unlink()
        missing = self.module.scan(self.root)
        self.assertEqual([issue['path'] for issue in missing['issues']], [self.summary.name])
        with self.assertRaisesRegex(ValueError, 'complete'):
            self.write(missing, 'lost the prior handoff')
        self.assertFalse(self.finish(missing)['checkpoint_advanced'])
        self.report(self.summary.name, 'review first')
        scan = self.module.scan(self.root)
        self.assertEqual(scan['selected'], [self.summary.name])
        result = self.write(scan)
        self.assertEqual((self.root / result['recovery']).read_text(), 'review first')
        self.finish(scan, output_sha256=result['output_sha256'])
        state = json.loads(self.state.read_text())
        self.assertEqual(state['output_sha256'], result['output_sha256'])
        self.assertEqual(state['records'][self.summary.name], {**scan['inventory'][self.summary.name], 'disposition': 'processed'})
        self.assertEqual(self.module.scan(self.root)['selected'], [])

    def test_summary_retry_blocks_replacement_until_success(self):
        first = self.module.scan(self.root)
        digest = self.write(first)['output_sha256']
        self.finish(first, output_sha256=digest)
        for outcomes in ({self.summary.name: 'failed'}, {}):
            with self.subTest(outcomes=outcomes):
                explicit = self.module.scan(self.root, only=[self.summary.name])
                self.finish(explicit, outcomes)
                retry = self.module.scan(self.root)
                self.assertEqual(retry['selected'], [self.summary.name])
                with self.assertRaisesRegex(ValueError, 'triage-report.md'):
                    self.write(retry, 'bad', outcomes)
                self.assertEqual(self.summary.read_text(), 'new report')
                result = self.write(retry, 'new report')
                self.finish(retry, output_sha256=result['output_sha256'])
                self.assertEqual(self.module.scan(self.root)['selected'], [])

    def test_complete_quiet_scan_replaces_identical_bytes_and_keeps_scan_start(self):
        hour = 3600 * 10**9
        clock = 1_797_178_253 * 10**9
        old = clock - 48 * hour
        text = ('> Generated on 2026-12-13 | 0 reports processed | 0 action items\n'
                '## Overall Status: YELLOW\n## Agent Failures\nNone\n## Carried Items\n- Q1 awaiting owner\n')
        first = self.module.scan(self.root, now_ns=old)
        digest = self.write(first, text)['output_sha256']
        self.finish(first, output_sha256=digest)
        os.utime(self.summary, ns=(old, old))
        before = self.summary.stat()
        self.assertEqual((clock - before.st_mtime_ns) // hour, 48)
        for scope, statuses in ((['quality-report.md'], self.complete), (None, {**self.complete, 'dependency_prs': 'failed'})):
            with self.subTest(scope=scope):
                scan = self.module.scan(self.root, only=scope, now_ns=clock)
                with self.assertRaisesRegex(ValueError, 'complete'):
                    self.write(scan, 'partial', inventories=statuses)
                self.assertFalse(self.finish(scan, inventories=statuses)['checkpoint_advanced'])
                self.assertEqual(self.marker.stat().st_mtime_ns, old)
                self.assertEqual(self.summary.read_text(), text)
                self.assertEqual(self.summary.stat().st_mtime_ns, old)
        quiet = self.module.scan(self.root, now_ns=clock)
        self.assertEqual(quiet['selected'], [])
        replace = os.replace

        def at_scan_time(source, destination):
            if destination == self.summary:
                os.utime(source, ns=(clock, clock))
            replace(source, destination)

        with patch.object(self.module.os, 'replace', at_scan_time):
            self.write(quiet, text)
        self.assertNotEqual(before.st_ino, self.summary.stat().st_ino)
        self.assertEqual((clock - self.summary.stat().st_mtime_ns) // hour, 0)
        self.assertTrue(self.finish(quiet, output_sha256=digest)['checkpoint_advanced'])
        self.assertEqual(self.marker.stat().st_mtime_ns, clock)
        self.assertEqual(self.module.scan(self.root)['selected'], [])

    def test_failed_unrelated_item_survives_a_successful_summary_refresh(self):
        failed = self.report('failed-report.md')
        scan = self.module.scan(self.root)
        outcomes = {failed.name: 'failed'}
        result = self.write(scan, outcomes=outcomes)
        saved = self.finish(scan, outcomes, output_sha256=result['output_sha256'])
        self.assertTrue(saved['checkpoint_advanced'])
        self.assertEqual(saved['retry'], [failed.name])
        self.assertEqual(self.module.scan(self.root)['selected'], [failed.name])
        failed.unlink()
        with self.assertRaisesRegex(ValueError, 'complete'):
            self.write(self.module.scan(self.root))
        self.report(failed.name)
        retry = self.module.scan(self.root)
        self.assertEqual(retry['selected'], [failed.name])
        self.finish(retry)
        self.assertEqual(self.module.scan(self.root)['selected'], [])

    def test_owner_edit_unexpected_creation_missing_and_competing_writers(self):
        missing = self.module.scan(self.root)
        self.report(self.summary.name, 'owner')
        with self.assertRaisesRegex(ValueError, 'triage-report.md'):
            self.write(missing)
        seen = self.module.scan(self.root)
        self.report(self.summary.name, 'changed', stamp=10)
        with self.assertRaisesRegex(ValueError, 'triage-report.md'):
            self.write(seen)
        self.assertEqual(self.summary.read_text(), 'changed')
        seen = self.module.scan(self.root)
        self.summary.unlink()
        with self.assertRaisesRegex(ValueError, 'triage-report.md'):
            self.write(seen)
        self.assertFalse(self.summary.exists())
        seen = self.module.scan(self.root)
        result = self.write(seen)
        with self.assertRaisesRegex(ValueError, 'triage-report.md'):
            self.write(seen, 'competing')
        self.finish(seen, output_sha256=result['output_sha256'])
        with self.assertRaisesRegex(ValueError, 'stale'):
            self.write(seen)
        self.assertEqual(self.summary.read_text(), 'new report')
        self.summary.unlink()
        lost = self.module.scan(self.root)
        self.assertTrue(lost['issues'])
        self.assertFalse(self.finish(lost)['checkpoint_advanced'])

    def test_invalid_staged_bytes_and_redirected_summary_cannot_claim_output(self):
        scan = self.module.scan(self.root)
        digest = self.stage('actual bytes')
        with self.assertRaisesRegex(ValueError, 'draft.md'):
            self.module.write_report(self.root, scan, {}, self.complete, 'draft.md', '0'*64)
        outside = self.root / 'outside.md'
        outside.write_text('actual bytes')
        self.summary.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.write(scan)
        with self.assertRaises(ValueError):
            self.finish(scan, output_sha256=digest)
        self.assertFalse(self.state.exists())
        self.summary.unlink()
        stage = self.local / 'draft.md'
        stage.unlink()
        stage.symlink_to(outside)
        with self.assertRaises(ValueError):
            self.module.write_report(self.root, scan, {}, self.complete, 'draft.md', digest)
        self.assertEqual(outside.read_text(), 'actual bytes')
        self.assertFalse(self.summary.exists())

    def test_output_hash_checked_after_delivery_and_in_persisted_state(self):
        scan = self.module.scan(self.root)
        digest = self.write(scan)['output_sha256']
        for invalid in (None, 42, 'abc', 'G'*64, '0'*64):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, 'output_sha256'):
                self.finish(scan, output_sha256=invalid)
        self.summary.write_text('owner edit after presentation')
        with self.assertRaisesRegex(ValueError, 'output_sha256'):
            self.finish(scan, output_sha256=digest)
        self.assertFalse(self.state.exists())
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.module.scan(self.root)['selected'], [self.summary.name])
        self.finish(scan)
        state = json.loads(self.state.read_text())
        self.state.write_text(json.dumps({**state, 'output_sha256': 'x'*64}))
        with self.assertRaisesRegex(ValueError, 'output_sha256'):
            self.module.scan(self.root)

    def test_partial_or_undelivered_scan_cannot_bless_owner_changes(self):
        self.report(self.summary.name, 'unverified')
        digest = hashlib.sha256(self.summary.read_bytes()).hexdigest()
        for scope, reported in (([self.summary.name], True), (None, False)):
            with self.subTest(scope=scope):
                scan = self.module.scan(self.root, only=scope)
                self.assertFalse(self.finish(scan, reported=reported, output_sha256=digest)['checkpoint_advanced'])
                self.assertNotIn('output_sha256', json.loads(self.state.read_text()))
                self.assertEqual(self.module.scan(self.root)['selected'], [self.summary.name])

    def test_lock_is_never_stolen_and_marker_failure_reports_persisted_state(self):
        scan = self.module.scan(self.root, now_ns=200)
        digest = self.stage('report')
        lock = self.local / 'triage.lock'
        lock.write_text('other writer')
        with self.assertRaises(FileExistsError):
            self.write(scan, 'report')
        with self.assertRaises(FileExistsError):
            self.finish(scan, output_sha256=digest)
        self.assertEqual(lock.read_text(), 'other writer')
        lock.unlink()
        self.write(scan, 'report')
        with patch('os.utime', side_effect=OSError('marker failure')):
            with self.assertRaisesRegex(OSError, 'triage-state.json.*200.*last-triage'):
                self.finish(scan, output_sha256=digest)
        self.assertEqual(json.loads(self.state.read_text())['checkpoint_ns'], 200)
        self.assertNotEqual(self.marker.stat().st_mtime_ns, 200)
        fresh = self.module.scan(self.root, now_ns=300)
        self.assertEqual(fresh['selected'], [])
        self.write(fresh, 'report')
        self.finish(fresh, output_sha256=digest)
        self.assertEqual(self.marker.stat().st_mtime_ns, 300)

    def test_owner_edit_after_backup_preserves_both_versions(self):
        self.report(self.summary.name, 'original')
        scan = self.module.scan(self.root)
        make_file = tempfile.NamedTemporaryFile

        def concurrent_edit(*args, **kwargs):
            if kwargs.get('dir') == self.reports:
                self.summary.write_text('latest owner edit')
            return make_file(*args, **kwargs)

        with patch('tempfile.NamedTemporaryFile', side_effect=concurrent_edit):
            with self.assertRaisesRegex(ValueError, 'triage-report.md'):
                self.write(scan)
        self.assertEqual(self.summary.read_text(), 'latest owner edit')
        self.assertEqual([p.read_text() for p in self.local.glob('triage-previous-*.md')], ['original'])
        self.assertFalse(list(self.reports.glob('.triage-*')))

    def test_missing_selected_summary_cannot_overwrite_unreviewed_content(self):
        self.report(self.summary.name, 'owner work')
        scan = self.module.scan(self.root)
        scan['selected'] = []
        with self.assertRaisesRegex(ValueError, 'selected'):
            self.write(scan)
        self.assertEqual(self.summary.read_text(), 'owner work')

    def test_cli_writes_and_checkpoints_then_rejects_stale_request(self):
        def run(operation, *options, status=0):
            result = subprocess.run([sys.executable, '-B', str(SOURCE), operation, '--root', str(self.root), *options],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, status, result.stderr)
            if status:
                self.assertIn('BLOCKED / WHY:', result.stderr)
                return result.stderr
            return json.loads(result.stdout)

        digest = self.stage('summary')
        scan_path = self.local / 'scan.json'
        scan_path.write_text(json.dumps(run('scan')))
        done_path = self.local / 'completion.json'
        done = {'outcomes': {}, 'inventories': self.complete, 'output_sha256': digest}
        done_path.write_text(json.dumps(done))
        paths = ['--scan', str(scan_path), '--completion', str(done_path)]
        self.assertEqual(run('write', *paths, '--staged', 'draft.md')['output_sha256'], digest)
        self.assertFalse(self.marker.exists())
        done_path.write_text(json.dumps({**done, 'reported': True}))
        self.assertTrue(run('checkpoint', *paths)['checkpoint_advanced'])
        self.assertIn('stale', run('checkpoint', *paths, status=2))
        self.assertEqual(run('scan')['selected'], [])
        self.assertEqual(run('scan', '--report', self.summary.name)['selected'], [self.summary.name])


if __name__ == '__main__':
    unittest.main()
