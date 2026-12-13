"""The project overlay block: exact text, position and harness parity in the real workflow skills."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('distribution', ROOT / 'templates/scripts/rpi-distribution.py')
distribution = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(distribution)


FRAGMENT = 'templates/references/project-overlay.md'


def marker(name):
    return f'<!-- rpi-overlay: .rpi/project/{name}.md from {FRAGMENT} -->'


def overlay_block(name):
    return (
        '## Project overlay\n'
        '\n'
        'Open `.rpi/project/' + name + '.md` directly by that path (a file search or glob can skip the hidden `.rpi` '
        'directory). If it exists, read it completely before you start, together with the controlling '
        "instructions. It adds this project's procedure and checks and can make this workflow stricter. It cannot grant "
        'push, tag, merge, deployment or publication authority. It cannot relax a gate: a rule that blocks or permits a '
        'release, publication, merge, deployment or phase acceptance, or a safety or authorization rule. It can change '
        'other procedure detail only under a `## Declared overrides` heading that quotes the stock rule, gives the reason '
        'and names the owner decision. Name the overlay you read, and any declared override you applied, in the handoff.\n')


def rpi_skills():
    """(workflow skills, lifecycle skills) from the validated distribution manifest."""
    skills = [c for c in distribution.load_manifest(ROOT)['components']
              if c['kind'] == 'skill' and c['name'].startswith('rpi-')]
    return [c for c in skills if c['scope'] == 'project'], [c for c in skills if c['scope'] == 'user']


def skill_body(component):
    return distribution.parse_skill(ROOT / component['source'] / 'SKILL.md')[1].decode('utf-8')


class SkillOverlayBlockTests(unittest.TestCase):
    def test_workflow_and_lifecycle_split(self):
        workflow, lifecycle = rpi_skills()
        self.assertEqual(len(workflow), 16)
        self.assertEqual(sorted(c['name'] for c in lifecycle), ['rpi-adopt', 'rpi-bootstrap', 'rpi-detach', 'rpi-update'])

    def test_every_workflow_skill_opens_its_sections_with_the_marker(self):
        # The block sits directly before the skill's own first section, so it never takes in lead text as its own.
        for component in rpi_skills()[0]:
            name = component['name']
            with self.subTest(skill=name):
                text = skill_body(component)
                self.assertEqual(text.count('<!-- rpi-overlay:'), 1)
                self.assertNotIn('## Project overlay', text)
                lead, block, rest = text.partition('\n\n' + marker(name) + '\n\n')
                self.assertTrue(block, name + ': exact block missing')
                self.assertNotIn('\n## ', '\n' + lead, name + ': a section precedes the block')
                self.assertRegex(rest, r'^## \S', name + ': the original first section must follow the block')

    def test_only_project_workflows_participate(self):
        tree = distribution.render_tree(ROOT, include_runtime=False)
        for component in distribution.load_manifest(ROOT)['components']:
            if component['kind'] != 'skill' or (component['scope'] == 'project' and component['category'] == 'workflow'):
                continue
            with self.subTest(skill=component['name']):
                text = skill_body(component)
                self.assertNotIn('## Project overlay', text)
                self.assertNotIn('.rpi/project/', text)
                self.assertEqual(tree.provenance[component['id']], {})

    def test_both_harness_renders_carry_the_same_block(self):
        tree = distribution.render_tree(ROOT)
        self.assertEqual(tree['codex/runtime/' + FRAGMENT], (ROOT / FRAGMENT).read_bytes())
        for component in rpi_skills()[0]:
            name = component['name']
            for harness in ('claude', 'codex'):
                with self.subTest(skill=name, harness=harness):
                    rendered = tree[harness + '/skills/' + name + '/SKILL.md'].decode('utf-8')
                    self.assertEqual(rendered.count(overlay_block(name)), 1)
                    self.assertTrue(rendered.endswith(skill_body(component).replace(marker(name), overlay_block(name).rstrip('\n'))))


class OverlaySourceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest_path = self.root / 'templates/distribution.json'
        self.manifest = json.loads((ROOT / 'templates/distribution.json').read_text())
        self.skill = next(c for c in self.manifest['components'] if c['id'] == 'skill:rpi-brainstorm')
        self.skill.update(resources=[], dependencies=[])
        policy = {'id': 'instruction:policy', 'kind': 'instruction', 'source': 'templates/policy.md',
                  'harnesses': ['claude', 'codex'], 'scope': 'project', 'selection': 'default', 'dependencies': []}
        self.manifest.update(components=[self.skill, policy], runtime_sources=[FRAGMENT], consolidations=[])
        (self.root / 'templates/adapters').mkdir(parents=True)
        for harness in policy['harnesses']:
            adapter = Path(f'templates/adapters/{harness}.json')
            (self.root / adapter).write_bytes((ROOT / adapter).read_bytes())
        (self.root / policy['source']).write_text('Read the instructions.\n')
        self.slot = marker(self.skill['name'])
        self.source = self.root / self.skill['source'] / 'SKILL.md'
        self.source.parent.mkdir(parents=True)
        self.entry = ('---\nname: rpi-brainstorm\ndescription: "Example"\n---\n'
                      f'\nLead.\n\n{self.slot}\n\n## Start\n\nRead.\n')
        self.source.write_text(self.entry)
        self.fragment = self.root / FRAGMENT
        self.fragment.parent.mkdir()
        self.block = ('<!-- authority -->\n## Project overlay\n\nOpen `.rpi/project/{{skill}}.md` directly by that path '
                      '(<!-- discovery -->hidden<!-- /discovery -->). Read it completely. It cannot grant access.\n'
                      '<!-- /authority -->\n')
        self.fragment.write_text(self.block)
        self.manifest['overlay_discovery_sha256'] = hashlib.sha256(b'hidden').hexdigest()
        self.save()

    def save(self):
        self.manifest_path.write_text(json.dumps(self.manifest))

    def identity(self):
        tree = distribution.render_tree(self.root, include_runtime=False)
        return tree.provenance[self.skill['id']]

    def test_exact_slot_only_and_first_section(self):
        for mutation in ('', self.slot * 2, self.slot.replace('brainstorm', 'status'),
                         self.slot.replace(FRAGMENT, 'other.md'), '## Other\n\n' + self.slot,
                         '{{skill}}\n\n' + self.slot, self.slot + '\n\nLate lead.', self.slot + '\n\n## Project overlay',
                         self.slot + '\n\n## Project overlay  ', '  ## Earlier\n\n' + self.slot):
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*overlay'):
                self.source.write_text(self.entry.replace(self.slot, mutation))
                distribution.load_manifest(self.root)
        self.source.write_text(self.entry)
        distribution.load_manifest(self.root)

    def test_legacy_unmarked_workflow_and_ineligible_marker(self):
        self.skill['scope'] = 'user'
        self.save()
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*overlay'):
            distribution.load_manifest(self.root)
        self.skill['scope'] = 'project'
        del self.manifest['runtime_sources']
        del self.manifest['overlay_discovery_sha256']
        self.save()
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*overlay'):
            distribution.load_manifest(self.root)
        self.source.write_text(self.entry.replace(self.slot, ''))
        self.assertEqual(self.identity(), {})

    def test_fragment_must_be_declared_available_and_contained(self):
        self.manifest['runtime_sources'] = []
        self.save()
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*project-overlay.md'):
            distribution.load_manifest(self.root)
        self.manifest['runtime_sources'] = [FRAGMENT]
        self.save()
        self.fragment.unlink()
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*project-overlay.md'):
            distribution.load_manifest(self.root)
        self.fragment.symlink_to(ROOT / FRAGMENT)
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*project-overlay.md'):
            distribution.load_manifest(self.root)
        self.fragment.unlink()
        self.fragment.write_text(self.block)
        distribution.load_manifest(self.root)

    def test_unclassified_text_and_unresolved_tokens_rejected(self):
        for mutation in (self.block + 'Other.\n', self.block * 2, self.block.replace('hidden', 'unreviewed'),
                         self.block.replace('project/', 'other/'), self.block.replace('access', '{{other}}'),
                         self.block.replace('access.', 'access.\n## Surprise'),
                         self.block.replace('access.', 'access.\n  ## Surprise'),
                         self.block.replace('<!-- /discovery -->', ''), self.block.replace('<!-- authority -->', '')):
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*project-overlay.md'):
                self.fragment.write_text(mutation)
                distribution.load_manifest(self.root)

    def test_line_limit_includes_expanded_text(self):
        raw = self.entry.split('---\n', 2)[2]
        self.source.write_text(self.entry + 'More\n' * (500 - len(raw.splitlines())))
        self.assertEqual(len(distribution.parse_skill(self.source)[1].splitlines()), 500)
        with self.assertRaisesRegex(ValueError, 'rpi-brainstorm.*500'):
            distribution.load_manifest(self.root)

    def test_procedure_covers_metadata_lead_and_body_except_marker(self):
        initial = self.identity()
        self.assertEqual(set(initial), {'procedure_sha256', 'authority_sha256', 'fragment_sha256'})
        self.assertEqual(initial['procedure_sha256'], hashlib.sha256(self.entry.replace(self.slot, '').encode()).hexdigest())
        self.assertEqual(initial['fragment_sha256'], hashlib.sha256(self.fragment.read_bytes()).hexdigest())
        self.assertRegex(initial['authority_sha256'], '^[a-f0-9]{64}$')
        for change in ('Example', 'Lead.', 'Read.'):
            with self.subTest(change=change):
                self.source.write_text(self.entry.replace(change, change + '!'))
                changed = self.identity()
                self.assertNotEqual(initial['procedure_sha256'], changed['procedure_sha256'])
                self.assertEqual(initial['authority_sha256'], changed['authority_sha256'])

    def test_only_reviewed_discovery_is_exempt_from_authority_review(self):
        initial = self.identity()
        self.fragment.write_text(self.block.replace('hidden', 'not indexed'))
        self.manifest['overlay_discovery_sha256'] = hashlib.sha256(b'not indexed').hexdigest()
        self.save()
        discovery = self.identity()
        self.assertEqual(initial['procedure_sha256'], discovery['procedure_sha256'])
        self.assertEqual(initial['authority_sha256'], discovery['authority_sha256'])
        self.assertNotEqual(initial['fragment_sha256'], discovery['fragment_sha256'])
        for original, weakened in (('Read it completely', 'Read if convenient'), ('cannot grant', 'can grant')):
            with self.subTest(original=original):
                self.fragment.write_text(self.block.replace('hidden', 'not indexed').replace(original, weakened))
                changed = self.identity()
                self.assertNotEqual(discovery['authority_sha256'], changed['authority_sha256'])
                self.assertEqual(discovery['procedure_sha256'], changed['procedure_sha256'])


if __name__ == '__main__':
    unittest.main()
