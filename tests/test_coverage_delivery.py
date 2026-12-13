"""Coverage delivery is exercised only against loopback with synthetic credentials."""
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/report-coverage.sh'
SECRET = 'synthetic-local-test-secret'


class CoverageDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.statuses = [202]
        owner = self

        class Receiver(BaseHTTPRequestHandler):
            def log_message(self, *_args):
                pass

            def do_POST(self):
                body = self.rfile.read(int(self.headers['Content-Length']))
                owner.requests.append((self.path, dict(self.headers), body))
                self.send_response(owner.statuses.pop(0) if owner.statuses else 202)
                self.end_headers()

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Receiver)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def invoke(self, **overrides):
        environment = {**os.environ, 'COVERAGE_SECRET': SECRET, 'REPO': 'fixture/cc-rpi',
                       'TEST_COUNT': '17', 'TEST_FILES': '4', 'TESTS_PASSED': '17', 'TESTS_FAILED': '0',
                       'COVERAGE_PERCENT': '83.25', 'SOURCE_COMMIT_SHA': 'a' * 40,
                       'COVERAGE_RUN_ID': '42', 'COVERAGE_WORKFLOW_REF': 'fixture/cc-rpi/.github/workflows/coverage.yml@refs/heads/main',
                       'SOURCE_TARGET_BRANCH': 'main', 'SOURCE_REPOSITORY': 'fixture/cc-rpi',
                       'COVERAGE_REPORTED_AT': '2026-09-05T12:00:00Z', 'COVERAGE_PROVIDER': 'github-actions',
                       'COVERAGE_ENDPOINT': f'http://127.0.0.1:{self.server.server_port}/synthetic-coverage',
                       'COVERAGE_MAX_ATTEMPTS': '2', 'COVERAGE_RETRY_DELAY_SECONDS': '0', **overrides}
        return subprocess.run(['bash', str(SCRIPT)], env=environment, capture_output=True, text=True, timeout=15)

    def test_payload_is_measured_signed_and_delivered_to_loopback(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.requests), 1)
        path, headers, body = self.requests[0]
        self.assertEqual(path, '/synthetic-coverage')
        expected = 'sha256=' + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
        self.assertTrue(hmac.compare_digest(headers['X-Coverage-Signature-256'], expected))
        payload = json.loads(body)
        self.assertEqual(payload['coveragePercent'], 83.25)
        self.assertEqual(payload['testCount'], 17)
        self.assertEqual(payload['passing'], 17)
        self.assertEqual(payload['source']['commitSha'], 'a' * 40)
        self.assertEqual(payload['source']['targetBranch'], 'main')
        self.assertNotIn(SECRET, result.stdout + result.stderr + body.decode())

    def test_signing_key_stays_out_of_process_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in ('openssl', 'node', 'curl'):
                wrapper = Path(directory) / name
                wrapper.write_text(
                    '#!/bin/sh\n'
                    f'case "$*" in *"{SECRET}"*) echo "key in arguments" >&2; exit 1;; esac\n'
                    'PATH="${PATH#*:}"\n'
                    f'exec {name} "$@"\n')
                wrapper.chmod(0o700)
            result = self.invoke(PATH=directory + os.pathsep + os.environ['PATH'])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(self.requests), 1)

    def test_github_ref_must_match_the_target_before_transport(self):
        prefix = 'fixture/cc-rpi/.github/workflows/coverage.yml@refs/'
        for ref in ('heads/topic', 'tags/main', 'heads/topic@refs/heads/main'):
            with self.subTest(ref=ref):
                result = self.invoke(COVERAGE_WORKFLOW_REF=prefix + ref)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('COVERAGE_WORKFLOW_REF', result.stderr)
                self.assertEqual(self.requests, [])
        result = self.invoke(COVERAGE_WORKFLOW_REF=prefix + 'heads/release/v3', SOURCE_TARGET_BRANCH='release/v3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.requests[-1][2])['source']['targetBranch'], 'release/v3')

    def test_local_batch_preserves_origin_and_separate_target(self):
        result = self.invoke(COVERAGE_PROVIDER='local-batch', COVERAGE_ORIGIN='fixture', SOURCE_TARGET_BRANCH='release')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.requests[-1][2])['source']['origin'], 'fixture')

    def test_transient_failure_retries_identical_signed_payload(self):
        self.statuses = [503, 202]
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(self.requests[0][2], self.requests[1][2])
        self.assertEqual(self.requests[0][1]['X-Coverage-Signature-256'], self.requests[1][1]['X-Coverage-Signature-256'])

    def test_invalid_measurement_never_reaches_receiver(self):
        result = self.invoke(TEST_COUNT='0')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.requests, [])
        self.assertNotIn(SECRET, result.stdout + result.stderr)

    def test_blank_coverage_is_rejected_but_zero_and_null_remain_distinct(self):
        blank = self.invoke(COVERAGE_PERCENT=' \t ')
        self.assertNotEqual(blank.returncode, 0)
        self.assertIn('COVERAGE_PERCENT', blank.stderr)
        self.assertEqual(self.requests, [])
        for raw, expected in (('0', 0), ('null', None)):
            result = self.invoke(COVERAGE_PERCENT=raw)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(self.requests[-1][2])['coveragePercent'], expected)

    def test_permanent_rejection_is_not_retried(self):
        self.statuses = [403]
        result = self.invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.requests), 1)


if __name__ == '__main__':
    unittest.main()
