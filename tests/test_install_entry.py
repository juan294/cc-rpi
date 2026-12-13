"""The compatibility entry point must not overwrite unknown user commands."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / 'scripts/install.sh'


class InstallationEntryTests(unittest.TestCase):
    def invoke(self, *args, unsupported_runtime=False):
        with tempfile.TemporaryDirectory(prefix='rpi entry & quote ') as temporary:
            root = Path(temporary)
            checkout = root / 'source with spaces'
            (checkout / 'scripts').mkdir(parents=True)
            shutil.copy2(INSTALLER, checkout / 'scripts/install.sh')
            engine = checkout / 'templates/scripts/rpi-distribution.py'
            engine.parent.mkdir(parents=True)
            engine.write_text('import sys\nprint("ENGINE", repr(sys.argv[1:]))\n')
            commands = checkout / 'templates/commands'
            commands.mkdir()
            for name in ('bootstrap', 'adopt', 'update', 'detach'):
                (commands / (name + '.md')).write_text('upstream command\n')
            user_commands = root / 'user-commands'
            user_commands.mkdir()
            sentinel = user_commands / 'update.md'
            sentinel.write_text('custom command sentinel\n')
            runtime_path = str(Path(sys.executable).parent) + os.pathsep + os.environ.get('PATH', '')
            if unsupported_runtime:
                binaries = root / 'bin'
                binaries.mkdir()
                python = binaries / 'python3'
                python.write_text('#!/bin/sh\nexit 1\n')
                python.chmod(0o755)
                runtime_path = str(binaries) + os.pathsep + runtime_path
            result = subprocess.run(['bash', str(checkout / 'scripts/install.sh'), *args],
                                    env={**os.environ, 'PATH': runtime_path, 'CLAUDE_COMMANDS_DIR': str(user_commands)},
                                    capture_output=True, text=True)
            return result, sentinel.read_text(), sorted(p.name for p in user_commands.iterdir())

    def test_real_wrapper_applies_only_the_saved_plan_and_preserves_owner_settings(self):
        with tempfile.TemporaryDirectory(prefix="rpi wrapper ' & ") as tmp:
            root = Path(tmp).resolve()
            source = root / 'source'
            packaged = Path(os.environ.get('RPI_PACKAGE_TEST_SOURCE', INSTALLER.parents[1] / 'generated/codex'))
            shutil.copytree(packaged / 'runtime', source)
            (source / 'scripts').mkdir(exist_ok=True)
            wrapper = source / 'scripts/install.sh'
            shutil.copyfile(INSTALLER, wrapper)
            target = root / 'owner'
            settings = target / '.claude/settings.json'
            settings.parent.mkdir(parents=True)
            settings.write_text('{"permissions":{"ask":["Read(Owner)"]},"model":"owner-choice"}')
            env = {'PATH': str(Path(sys.executable).parent) + os.pathsep + os.environ['PATH'],
                   'HOME': tmp, 'GIT_CONFIG_NOSYSTEM': '1', 'PYTHONDONTWRITEBYTECODE': '1'}

            def invoke(*args):
                result = subprocess.run(['bash', str(wrapper), *args], cwd=target, env=env,
                                        capture_output=True, text=True, timeout=90)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            def snapshot():
                return {p.relative_to(target): (p.read_bytes(), p.stat().st_mtime_ns)
                        for p in target.rglob('*') if p.is_file()}

            before = snapshot()
            plan = root / 'reviewed plan.json'
            invoke('--target', target, '--harness', 'claude', '--allow-capabilities', 'config:claude-policy',
                   '--output', plan)
            self.assertEqual(json.loads(plan.read_bytes())['status'], 'ready')
            self.assertEqual(snapshot(), before)
            invoke('--apply', plan)
            installed = json.loads(settings.read_bytes())
            self.assertEqual(installed['model'], 'owner-choice')
            self.assertIn('Read(Owner)', installed['permissions']['ask'])
            policy = json.loads((source / 'templates/adapters/claude-policy.json').read_bytes())
            self.assertEqual(len(policy['entries']), 12)
            for record in policy['entries']:
                parent, key = record['pointer']
                self.assertEqual(installed[parent][key].count(record['value']), 1, record['id'])
            resource = 'rpi-release/references/release-monitor.md'
            self.assertEqual((target / '.claude/skills' / resource).read_bytes(),
                             (packaged / 'skills' / resource).read_bytes())
            before = snapshot()
            invoke('--check', '--target', target, '--harness', 'claude')
            self.assertEqual(snapshot(), before)

    def test_unsupported_python_blocks_before_engine_execution(self):
        for arguments in (('--check',), ('--apply', '/tmp/plan.json'),
                          ('--target', '/tmp/project', '--output', '/tmp/plan.json')):
            with self.subTest(arguments=arguments):
                result, sentinel, _ = self.invoke(*arguments, unsupported_runtime=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('Python 3.11', result.stderr)
                self.assertNotIn('ENGINE', result.stdout)
                self.assertEqual(sentinel, 'custom command sentinel\n')

    def test_the_runtime_fix_reruns_the_same_command_on_a_supported_python(self):
        import shlex
        for arguments in (('--check',), ('--apply', '/tmp/plan with space.json'),
                          ('--target', "/tmp/π & 'quoted'", '--output', '/tmp/plan.json', '--harness', 'claude')):
            with self.subTest(arguments=arguments):
                result, _, _ = self.invoke(*arguments, unsupported_runtime=True)
                self.assertNotEqual(result.returncode, 0)
                why, fix = result.stderr.strip().split(' / FIX: ', 1)
                self.assertIn('Python 3.11 or newer', why)
                self.assertIn('python3 on PATH is', why)
                self.assertTrue(fix.startswith('uv python install 3.13 && uv run --python 3.13 '), fix)
                rerun = shlex.split(fix.split('uv run --python 3.13 ', 1)[1])
                self.assertEqual(rerun[0], 'bash')
                self.assertTrue(os.path.isabs(rerun[1]) and rerun[1].endswith('source with spaces/scripts/install.sh'), rerun[1])
                self.assertEqual(tuple(rerun[2:]), arguments, 'the original arguments, unchanged')

    def test_default_requires_explicit_destination_and_preserves_unknown_commands(self):
        result, sentinel, files = self.invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('BLOCKED', result.stdout + result.stderr)
        self.assertEqual(sentinel, 'custom command sentinel\n')
        self.assertEqual(files, ['update.md'])

    def test_project_plan_preserves_literal_destination_and_route(self):
        result, sentinel, files = self.invoke('--target', "/tmp/π & 'quoted'", '--harness', 'codex', '--route', 'direct', '--output', '/tmp/plan.json', '--allow-capabilities', 'config:claude-policy')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('config:claude-policy', result.stdout)
        self.assertIn("'plan'", result.stdout)
        self.assertIn("π &", result.stdout)
        self.assertIn("'codex'", result.stdout)
        self.assertIn("'direct'", result.stdout)
        self.assertEqual(sentinel, 'custom command sentinel\n')
        self.assertEqual(files, ['update.md'])

    def test_apply_delegates_exact_plan_without_inventing_selection(self):
        result, _, _ = self.invoke('--apply', "/tmp/plan with '&.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("'apply', '--plan'", result.stdout)
        self.assertNotIn("'--target'", result.stdout)

    def test_fake_user_roots_are_explicitly_bound(self):
        result, _, _ = self.invoke('--scope', 'user', '--state-root', '/tmp/state',
                                   '--claude-skill-root', '/tmp/claude', '--codex-skill-root', '/tmp/codex',
                                   '--output', '/tmp/plan.json')
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ('--state-root', '/tmp/state', '--claude-skill-root', '/tmp/claude', '--codex-skill-root', '/tmp/codex'):
            self.assertIn(expected, result.stdout)

    def test_missing_option_value_is_actionable(self):
        result, _, _ = self.invoke('--target')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('BLOCKED', result.stderr)

    def test_check_delegates_read_only_source_and_generated_validation(self):
        result, sentinel, files = self.invoke('--check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("'validate'", result.stdout)
        self.assertIn("'check-generated'", result.stdout)
        self.assertIn('source with spaces', result.stdout)
        self.assertEqual(sentinel, 'custom command sentinel\n')
        self.assertEqual(files, ['update.md'])


if __name__ == '__main__':
    unittest.main()
