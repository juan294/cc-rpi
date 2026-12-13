"""Independent behavioral contracts for the portable/native renderer."""
from fnmatch import fnmatchcase
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import yaml

import test_lifecycle_adopters as adopters

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("distribution", ROOT / "templates/scripts/rpi-distribution.py")
distribution = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(distribution)


def rendered_mapping(tree, name):
    package = json.loads(tree["codex/runtime/templates/distribution.json"])
    return next(c["mapping"] for c in package["components"] if c["id"] == "rule:" + name)


def rule_paths(tree, harness, name):
    header = tree[f"{harness}/rules/{name}.md"].split(b"---\n", 2)[1]
    return yaml.safe_load(header)["paths"]


def matches_example(paths, path):
    """Illustrate root and nested paths without claiming native client discovery."""
    return any(fnmatchcase(path, pattern) or fnmatchcase(path, pattern.removeprefix("**/"))
               for pattern in paths)


class InstallationTests(unittest.TestCase):
    setUp = adopters.LifecycleAdopterTests.setUp
    write = adopters.LifecycleAdopterTests.write
    invoke = adopters.LifecycleAdopterTests.invoke
    plan = adopters.LifecycleAdopterTests.plan
    apply_ready = adopters.LifecycleAdopterTests.apply_ready
    snapshot = adopters.LifecycleAdopterTests.snapshot

    capabilities = ("--allow-capabilities", "config:claude-policy", "--allow-capabilities", "config:codex-hooks",
                    "--allow-capabilities", "resource:codex-permissions")

    def make_source(self):
        self.source = ROOT

    def test_fresh_install_only_registers_prefixed_workflows_and_keeps_custom_commands(self):
        self.assertFalse(any("/commands/" in name for name in distribution.render_tree(ROOT)))
        self.apply_ready("install", *self.capabilities)
        commands = self.project / ".claude/commands"
        self.assertFalse(any(commands.glob("*.md")))
        names = ("plan", "status", "implement")
        for root in (".claude/skills", ".agents/skills"):
            for name in names:
                self.assertTrue((self.project / root / f"rpi-{name}/SKILL.md").is_file())
                self.assertFalse((self.project / root / name).exists())

        custom = {self.write(commands, name + ".md", "Project " + name): name for name in names}
        update = self.apply_ready("update", *self.capabilities)
        retained = {item["destination"] for item in update["retained"]}
        for path, name in custom.items():
            self.assertIn(path.relative_to(self.project).as_posix(), retained)
            self.assertEqual(path.read_text(), "Project " + name)

    def test_plugin_route_rejects_competing_direct_skills_without_writes(self):
        destinations = {".agents/skills/rpi-plan", ".claude/skills/rpi-plan"}
        for destination in destinations:
            self.write(self.project, destination + "/SKILL.md", "Project " + destination)
        self.write(self.project, ".agents/skills/owner/SKILL.md", "Unrelated")
        before = self.snapshot(include_local=True)
        plan, path = self.plan("install", "--route", "plugin", *self.capabilities)
        self.assertEqual(plan["status"], "conflict")
        self.assertEqual({item["destination"] for item in plan["conflicts"]}, destinations)
        self.assertEqual(self.invoke("apply", "--plan", path).returncode, 2)
        self.assertEqual(self.snapshot(include_local=True), before)

        for destination in destinations:
            saved = self.workspace / "owner" / destination
            saved.parent.mkdir(parents=True)
            (self.project / destination).rename(saved)
        self.apply_ready("install", "--route", "plugin", *self.capabilities)
        self.assertEqual((self.project / ".agents/skills/owner/SKILL.md").read_text(), "Unrelated")
        for destination in destinations:
            self.assertFalse((self.project / destination / "SKILL.md").exists())
            saved = self.workspace / "owner" / destination / "SKILL.md"
            self.assertEqual(saved.read_text(), "Project " + destination)


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="rpi 'quote' & space ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write("templates/skills/rpi-example/SKILL.md", '---\nname: "rpi-example"\ndescription: "Run an example workflow."\n---\n\nRead references/detail.md. Treat the request literally.\n')
        self.write("templates/skills/rpi-example/references/detail.md", "# Detail\nMeaningful bundled resource.\n")
        self.write("templates/instructions/policy.md", "Retain TDD and phase acceptance.\n")
        self.write("templates/instructions/rule-map.md", "Read .rpi/rules/testing.md for tests.\n")
        self.write("templates/rules/testing.md", "# Testing\nUse TDD.\n")
        self.manifest = {
            "schema_version": 1, "version": "9.9.9", "managed_root_budget_bytes": 8192,
            "components": [
                {"id": "skill:rpi-example", "kind": "skill", "category": "workflow", "name": "rpi-example",
                 "source": "templates/skills/rpi-example", "harnesses": ["claude", "codex"], "scope": "project",
                 "selection": "default", "dependencies": [], "resources": ["references/detail.md"],
                 "former_paths": [".claude/commands/example.md"], "aliases": ["example"], "explicit_only": True,
                 "ownership": {"direct": "cc-rpi", "plugin": "native-manager"}},
                {"id": "rule:testing", "kind": "rule", "source": "templates/rules/testing.md",
                 "harnesses": ["claude", "codex"], "scope": "project", "selection": "default", "dependencies": [],
                 "mapping": {"mode": "conditional", "paths": ["**/tests/**"], "tasks": ["testing"]}},
                *[{"id": "instruction:" + name, "kind": "instruction", "source": "templates/instructions/" + name + ".md",
                   "harnesses": ["claude", "codex"], "scope": "project", "selection": "default", "dependencies": []}
                  for name in ("policy", "rule-map")]],
            "consolidations": [], "self_application": {"claude": "direct", "codex": "direct", "domains": []}}
        self.adapters = {
            "claude": {"schema_version": 1, "harness": "claude", "preamble": "The request is supplied as literal arguments: $ARGUMENTS\n\n",
                       "frontmatter": {"argument-hint": "[request]"}, "explicit_field": "disable-model-invocation"},
            "codex": {"schema_version": 1, "harness": "codex", "preamble": "", "frontmatter": {},
                      "sidecar": "agents/openai.yaml", "explicit_field": "policy.allow_implicit_invocation"}}
        self.save()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def save(self):
        self.write("templates/distribution.json", json.dumps(self.manifest))
        for harness, adapter in self.adapters.items():
            self.write("templates/adapters/" + harness + ".json", json.dumps(adapter))

    def render(self, **kwargs):
        self.save()
        return distribution.render_tree(self.root, **kwargs)

    def test_adapter_receipts_match_the_render_and_refresh_on_reconstruction(self):
        lifecycle = distribution.load_sibling("rpi-lifecycle")
        request = dict(source=str(self.root), target=str(self.root / "project"), scope="project",
                       harnesses=["claude", "codex"], action="install")
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.root / "private-home")):
            for route in ("direct", "plugin"):
                with self.subTest(route=route):
                    request["route"] = route
                    with mock.patch.object(distribution, "load_adapter", wraps=distribution.load_adapter) as reads:
                        plan = lifecycle.make_plan(distribution, request)
                    self.assertEqual(plan["status"], "ready", plan["conflicts"])
                    self.assertCountEqual([call.args[1] for call in reads.call_args_list], request["harnesses"])
                    node = next(op["after"] for op in plan["operations"] if op["destination"] == "manifest.json")
                    installed = json.loads(lifecycle.node_bytes(node))
                    expected = {name: hashlib.sha256(lifecycle.serialized(adapter)).hexdigest()
                                for name, adapter in self.adapters.items()}
                    for entry in installed["entries"]:
                        adapter = entry["adapter"]
                        self.assertEqual(adapter["sha256"], expected[adapter["harness"]])
                    if route == "plugin":
                        for name, install in installed["installations"].items():
                            self.assertEqual(install["expected_package"]["adapter"], expected[name])
                    self.adapters["claude"]["preamble"] += "Changed after planning.\n"
                    self.save()
                    with self.assertRaisesRegex(lifecycle.Conflict, "plan changed"):
                        lifecycle.validate_plan(distribution, plan)

    def test_deterministic_full_resources_native_fields_and_shared_body(self):
        first = self.render()
        self.assertEqual(first, self.render())
        common = distribution.parse_skill(self.root / "templates/skills/rpi-example/SKILL.md")[1]
        for harness in ("claude", "codex"):
            self.assertTrue(first[harness + "/skills/rpi-example/SKILL.md"].endswith(common))
            self.assertEqual(first[harness + "/skills/rpi-example/references/detail.md"], b"# Detail\nMeaningful bundled resource.\n")
        self.assertIn(b"disable-model-invocation: true", first["claude/skills/rpi-example/SKILL.md"])
        self.assertNotIn(b"$ARGUMENTS", first["codex/skills/rpi-example/SKILL.md"])
        self.assertNotIn(b"disable-model-invocation", first["codex/skills/rpi-example/SKILL.md"])
        self.assertIn(b"allow_implicit_invocation: false", first["codex/skills/rpi-example/agents/openai.yaml"])

    def test_rendered_modes_follow_the_source_executable_bit_not_the_umask(self):
        import os
        self.write("templates/skills/rpi-example/references/tool.sh", "#!/bin/sh\necho tool\n")
        self.write("templates/skills/rpi-example/SKILL.md", '---\nname: "rpi-example"\ndescription: "Run an example workflow."\n---\n\nRead references/detail.md and references/tool.sh. Treat the request literally.\n')
        (self.root / "templates/skills/rpi-example/references/tool.sh").chmod(0o755)
        (self.root / "templates/skills/rpi-example/references/detail.md").chmod(0o600)
        self.manifest["components"][0]["resources"].append("references/tool.sh")
        tree = self.render()
        expected = {"claude/skills/rpi-example/references/tool.sh": 0o755, "claude/skills/rpi-example/references/detail.md": 0o644,
                    "claude/skills/rpi-example/SKILL.md": 0o644, "claude/AGENTS.md": 0o644}
        self.assertEqual({name: tree.modes[name] for name in expected}, expected)
        self.assertEqual(distribution.file_inventory(tree)["claude/skills/rpi-example/references/tool.sh"]["mode"], "755")
        for mask in (0o077, 0o022):
            with self.subTest(umask=oct(mask)):
                output = self.root / ("out-%o" % mask)
                previous = os.umask(mask)
                try:
                    distribution.write_tree(tree, output)
                finally:
                    os.umask(previous)
                for name, mode in expected.items():
                    self.assertEqual((output / name).stat().st_mode & 0o777, mode, name)
                distribution.check_tree(tree, output)
                (output / "claude/skills/rpi-example/references/tool.sh").chmod(0o644)  # Exec bit lost, as an installer might.
                with self.assertRaisesRegex(ValueError, "generated drift: claude/skills/rpi-example/references/tool.sh"):
                    distribution.check_tree(tree, output)

    def test_malformed_and_provider_metadata_rejected(self):
        for line in ('description: |\n  multiline', 'description: "ok"\nmodel: "haiku"', 'description: {bad: yaml}', 'description: "one"\ndescription: "two"'):
            with self.subTest(line=line):
                self.write("templates/skills/rpi-example/SKILL.md", '---\nname: "rpi-example"\n' + line + '\n---\nBody\n')
                with self.assertRaises(ValueError):
                    self.render()

    def test_empty_duplicate_missing_dependency_resource_and_escaped_source_fail(self):
        original = json.loads(json.dumps(self.manifest))
        mutations = [lambda m: m.update(components=[]),
                     lambda m: m["components"].append(m["components"][0]),
                     lambda m: m["components"][0].update(dependencies=["skill:absent"]),
                     lambda m: m["components"][0].update(resources=["references/missing.md"]),
                     lambda m: m["components"][0].update(source="../outside"),
                     lambda m: m["components"][1].pop("mapping")]
        for mutate in mutations:
            self.manifest = json.loads(json.dumps(original))
            mutate(self.manifest)
            with self.assertRaises(ValueError):
                self.render()

    def test_domains_are_selected_explicitly(self):
        skill = json.loads(json.dumps(self.manifest["components"][0]))
        skill.update(id="skill:example-domain", name="example-domain", category="domain", selection="optional", source="templates/skills/example-domain", resources=[], aliases=[])
        self.manifest["components"].append(skill)
        self.write("templates/skills/example-domain/SKILL.md", '---\nname: example-domain\ndescription: "Domain facts."\n---\nFacts.\n')
        self.assertNotIn("claude/skills/example-domain/SKILL.md", self.render(domains=[]))
        self.assertIn("claude/skills/example-domain/SKILL.md", self.render(domains=["example-domain"]))

    def test_unsupported_codex_adapter_field_fails(self):
        self.adapters["codex"]["frontmatter"] = {"disable-model-invocation": True}
        with self.assertRaises(ValueError):
            self.render()

    def test_native_fields_and_explicit_policy_require_native_types(self):
        for field, value in (("user-invocable", "false"), ("disable-model-invocation", []), ("argument-hint", True)):
            with self.subTest(field=field):
                self.adapters["claude"]["frontmatter"] = {field: value}
                with self.assertRaises(ValueError):
                    self.render()
        self.adapters["claude"]["frontmatter"] = {}
        self.manifest["components"][0]["explicit_only"] = 1
        with self.assertRaises(ValueError):
            self.render()

    def test_root_budget_includes_markers_and_cycles_are_rejected(self):
        tree = self.render()
        size = len(tree["codex/AGENTS.md"])
        self.manifest["managed_root_budget_bytes"] = size
        self.render()
        self.manifest["managed_root_budget_bytes"] = size - 1
        with self.assertRaises(ValueError):
            self.render()
        self.manifest["managed_root_budget_bytes"] = 8192
        self.write("templates/instructions/policy.md", "@CLAUDE.md\n")
        with self.assertRaises(ValueError):
            self.render()

    def test_testing_rule_reaches_task_and_path_examples_in_rendered_package(self):
        tree = distribution.render_tree(ROOT)
        mapping = rendered_mapping(tree, "testing")
        self.assertIn("test", mapping["tasks"])
        for harness in ("claude", "codex"):
            self.assertIn(b"tests, fixtures and validation | `.rpi/rules/testing.md`", tree[harness + "/AGENTS.md"])
            paths = rule_paths(tree, harness, "testing")
            self.assertEqual(paths, mapping["paths"])
            self.assertTrue(matches_example(paths, "tests/test_a.py"))
            self.assertTrue(matches_example(paths, "app/tests/test_a.py"))
            self.assertFalse(matches_example(paths, "src/button.css"))

    def test_conditional_rule_without_a_root_link_blocks_rendering(self):
        self.write("templates/instructions/rule-map.md", "Run tests.\n")
        with self.assertRaisesRegex(ValueError, "rule:testing: missing root rule-map reachability"):
            self.render()

    def test_the_inventory_receipt_is_0644_whatever_the_umask(self):
        import os
        tree = self.render()
        for mask in (0o077, 0o022, 0o002):
            with self.subTest(umask=oct(mask)):
                output = self.root / ("receipt-%o" % mask)
                previous = os.umask(mask)
                try:
                    distribution.write_tree(tree, output)
                    distribution.write_tree(tree, output)  # An update of an existing output keeps the rule.
                finally:
                    os.umask(previous)
                self.assertEqual((output / "distribution-inventory.json").stat().st_mode & 0o777, 0o644)

    def test_render_preserves_modified_owned_and_unowned_outputs_before_writes(self):
        output = self.root / "generated"
        distribution.write_tree({"first.txt": b"original", "second.txt": b"second"}, output)
        (output / "second.txt").write_bytes(b"user sentinel")
        with self.assertRaises(ValueError):
            distribution.write_tree({"first.txt": b"changed", "second.txt": b"new"}, output)
        self.assertEqual((output / "first.txt").read_bytes(), b"original")
        self.assertEqual((output / "second.txt").read_bytes(), b"user sentinel")
        extension = output / "custom.txt"
        extension.write_bytes(b"extension")
        (output / "second.txt").write_bytes(b"second")
        distribution.write_tree({"first.txt": b"original", "second.txt": b"second"}, output)
        self.assertEqual(extension.read_bytes(), b"extension")

    def test_render_rejects_output_and_receipt_symlinks(self):
        for receipt in (False, True):
            with self.subTest(receipt=receipt):
                output = self.root / ("receipt-output" if receipt else "file-output")
                distribution.write_tree({"file.txt": b"original"}, output)
                victim = output / ("distribution-inventory.json" if receipt else "file.txt")
                sentinel = output / "sentinel.txt"
                sentinel.write_bytes(victim.read_bytes())
                before = sentinel.read_bytes()
                victim.unlink()
                victim.symlink_to("sentinel.txt")
                with self.assertRaises(ValueError):
                    distribution.write_tree({"file.txt": b"changed"}, output)
                self.assertEqual(sentinel.read_bytes(), before)

    def test_shared_resource_mapping_copies_bytes_and_preserves_layout(self):
        self.write("shared/source.md", "shared source\n")
        self.manifest["components"][0]["resources"] = [
            {"source": "shared/source.md", "destination": "references/detail.md"}]
        original = self.root / "templates/skills/rpi-example/references/detail.md"
        original.unlink()
        original.symlink_to("../../../../shared/source.md")
        self.assertEqual(self.render()["codex/skills/rpi-example/references/detail.md"], b"shared source\n")

    def test_real_yaml_validation_has_nonempty_positive_and_negative_control(self):
        tree = self.render()
        self.assertEqual(distribution.check_native(tree), 3)
        tree["codex/skills/rpi-example/agents/openai.yaml"] = b"policy: [broken\n"
        with self.assertRaises(Exception):
            distribution.check_native(tree)

    def test_manifest_cannot_silently_omit_authored_skill_or_rule(self):
        self.write("templates/skills/unlisted/SKILL.md", '---\nname: unlisted\ndescription: "Must be enumerated."\n---\nBody.\n')
        with self.assertRaises(ValueError):
            self.render()

    def install_self_fixture(self):
        tree = self.render()
        for harness, directory in (("claude", ".claude/skills"), ("codex", ".agents/skills")):
            prefix = harness + "/skills/"
            for name, data in tree.items():
                if name.startswith(prefix):
                    self.write(directory + "/" + name[len(prefix):], data.decode())
        self.write("AGENTS.md", tree["codex/AGENTS.md"].decode())
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.write(".rpi/rules/testing.md", "# Testing\nUse TDD.\n")
        self.write(".claude/rules/testing.md", "# Testing\nUse TDD.\n")
        self.write(".claude/skills/drawio/personal.txt", "local extension sentinel")

    def test_self_application_preserves_local_extension_and_rejects_duplicate_route(self):
        self.install_self_fixture()
        self.assertGreater(distribution.check_self(self.root, self.manifest), 0)
        self.assertEqual((self.root / ".claude/skills/drawio/personal.txt").read_text(), "local extension sentinel")
        self.manifest["self_application"]["codex"] = "plugin"
        with self.assertRaises(ValueError):
            distribution.check_self(self.root, self.manifest)

    def test_codex_helper_is_discovered_from_only_one_project_directory(self):
        name = "codex-simplify"
        roots = (".agents/skills", ".codex/skills")
        found = [root for root in roots if (ROOT / root / name / "SKILL.md").is_file()]
        self.assertEqual(found, [".agents/skills"])

    def test_self_check_rejects_a_second_codex_registration_and_preserves_local_skills(self):
        self.install_self_fixture()
        self.write(".codex/skills/owner/SKILL.md", "Owner skill.\n")
        self.assertGreater(distribution.check_self(self.root, self.manifest), 0)
        self.write(".codex/skills/rpi-example/SKILL.md", "Older copy.\n")
        with self.assertRaisesRegex(ValueError, "duplicate.*[.]codex/skills/rpi-example"):
            distribution.check_self(self.root, self.manifest)

    def test_native_self_check_requires_exact_one_entry_and_supports_scalars(self):
        self.install_self_fixture()
        self.manifest['components'].append({'id': 'config:test', 'kind': 'config', 'source': 'templates/adapters/test-config.json',
            'scope': 'project', 'selection': 'default', 'dependencies': [], 'harnesses': ['claude'],
            'destinations': {'claude': '.claude/settings.json'}})
        self.write('templates/adapters/test-config.json', json.dumps({'schema_version': 1, 'entries': [
            {'id': 'ask', 'mode': 'entry', 'pointer': ['permissions', 'ask'], 'value': 'Bash(git push:*)'},
            {'id': 'flag', 'mode': 'value', 'pointer': ['flag'], 'value': True}]}))
        valid = {'permissions': {'ask': ['Bash(git push:*)', 'unrelated']}, 'flag': True, 'private': 'preserve'}
        self.write('.claude/settings.json', json.dumps(valid))
        self.assertGreater(distribution.check_self(self.root, self.manifest), 0)
        for document in ({**valid, 'permissions': {'ask': ['Bash(git push:*)'] * 2}},
                         {**valid, 'flag': False}, {**valid, 'flag': 1}):
            self.write('.claude/settings.json', json.dumps(document))
            before = (self.root / '.claude/settings.json').read_bytes()
            with self.assertRaisesRegex(ValueError, 'native setup entry drift'):
                distribution.check_self(self.root, self.manifest)
            self.assertEqual((self.root / '.claude/settings.json').read_bytes(), before)

    def test_local_extension_validation_preserves_general_yaml(self):
        directory = self.root / ".claude/skills/drawio"
        self.write(".claude/skills/drawio/SKILL.md", "---\nname: drawio\ndescription: >\n  General YAML is user-owned.\n---\n\nEditable source retained.\n")
        original = (directory / "SKILL.md").read_bytes()
        self.assertEqual(distribution.check_local_skills([directory.parent]), 1)
        self.assertEqual((directory / "SKILL.md").read_bytes(), original)
        self.write(".claude/skills/drawio/SKILL.md", "---\nname: drawio\n---\nMissing description\n")
        with self.assertRaises(ValueError):
            distribution.check_local_skills([directory.parent])

    def test_skill_entrypoint_symlink_cannot_escape_source_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            external = Path(tmp) / "SKILL.md"
            entrypoint = self.root / "templates/skills/rpi-example/SKILL.md"
            external.write_bytes(entrypoint.read_bytes())
            entrypoint.unlink()
            entrypoint.symlink_to(external)
            with self.assertRaises(ValueError):
                self.render()

    def test_noncanonical_resource_paths_cannot_alias_reserved_entrypoint(self):
        entrypoint = self.root / "templates/skills/rpi-example/SKILL.md"
        entrypoint.write_text(entrypoint.read_text() + "\n./SKILL.md SKILL.md/ references/../SKILL.md\n")
        for destination in ("./SKILL.md", "SKILL.md/", "references/../SKILL.md"):
            with self.subTest(destination=destination):
                self.manifest["components"][0]["resources"] = [
                    {"source": "templates/skills/rpi-example/references/detail.md", "destination": destination}]
                with self.assertRaises(ValueError):
                    self.render()

    def test_nested_skill_entrypoint_is_not_silently_excluded_from_resources(self):
        self.write("templates/skills/rpi-example/references/SKILL.md", "Undeclared nested resource")
        with self.assertRaises(ValueError):
            self.render()

    def test_encoding_failure_is_not_reported_as_a_candidate_source_defect(self):
        # The real fault an ASCII filesystem encoding produces for a Unicode path.
        try:
            (json.dumps({"path": "r\udcc3\udca9pertoire"}, ensure_ascii=False) + "\n").encode()
            self.fail("expected the surrogate payload to be unencodable")
        except UnicodeError as error:
            encoding_fault = error
        fix = distribution.blocked_fix(encoding_fault)
        self.assertIn("PYTHONUTF8=1", fix)
        self.assertIn("not at fault", fix)
        self.assertNotIn("templates/distribution.json", fix)
        # A genuine manifest fault must still point at the manifest.
        self.assertIn("templates/distribution.json", distribution.blocked_fix(KeyError("components")))


if __name__ == "__main__":
    unittest.main()
