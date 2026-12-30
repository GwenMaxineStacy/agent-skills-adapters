import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class FusionTests(unittest.TestCase):
    def test_sources_and_triggers(self):
        approved = set(json.loads((ROOT / 'upstream/implicit.json').read_text()))
        entries = [s for source in ('matt', 'pstack')
                   for s in json.loads((ROOT / f'upstream/{source}.json').read_text(encoding='utf8'))['skills']]
        ids = {s['id'] for s in entries}
        self.assertEqual(len(ids), 95)
        self.assertEqual(len(entries), len(ids))
        index = (ROOT / 'docs/CHEATSHEET.zh-CN.md').read_text(encoding='utf8')
        self.assertCountEqual(re.findall(r'^\| `([a-z0-9-]+)` \|', index, re.M), ids)
        self.assertTrue({'writing-for-agents', 'swarm'} <= approved <= ids)
        self.assertTrue(ids.isdisjoint({'setup-benny', 'triage-issue-reports', 'reproduce-and-fix-issues'}))
        for entry in entries:
            name = entry['id']
            folder = SKILLS / name
            doc = (folder / 'SKILL.md').read_text(encoding='utf8')
            meta = yaml.safe_load(doc.split('---', 2)[1])
            policy = yaml.safe_load((folder / 'agents/openai.yaml').read_text(encoding='utf8')).get('policy', {})
            expected = name in approved or not entry['disable_model_invocation']
            self.assertEqual(not meta.get('disable-model-invocation', False), expected, name)
            self.assertEqual(policy.get('allow_implicit_invocation', True), expected, name)
            self.assertEqual(doc.count('**Alma execution contract**'), 1, name)
            self.assertIn('never delegate', doc, name)

    def test_routing_and_collisions(self):
        def skill(name):
            return (SKILLS / name / 'SKILL.md').read_text(encoding='utf8')
        for name in ('teach', 'tdd'):
            self.assertIn('## Pstack method', skill(name))
            self.assertIn('## Matt method', skill(name))
        for term in ('alma lead status --json', 'alma lead spawn', 'alma lead wait', 'alma lead read',
                     'alma lead send', 'alma lead archive', 'low positive', 'root, branch, HEAD'):
            self.assertIn(term, skill('swarm'))
        self.assertIn('writing4agent', skill('writing-for-agents'))
        self.assertNotIn('Once done, commit', skill('implement'))
        self.assertNotIn('git reset', skill('implement-spec'))
        for term in ('spawn_agent', 'agent_id', 'close_agent', 'native messages'):
            self.assertIn(term, skill('swarm'))
        self.assertNotIn('subagent_type', skill('swarm'))

        self.assertIn('Alma Lead', skill('implement-spec'))
        self.assertIn('swarm workflow', skill('arena'))
        self.assertIn('verified read-only permissions', skill('how'))
        self.assertIn('Wait for clearance', (SKILLS / 'poteto-mode/worker.md').read_text(encoding='utf8'))
        self.assertIn('alma herdr workspaces', (SKILLS / 'poteto-mode/playbooks/worktree-cleanup.md').read_text(encoding='utf8'))

    def test_replay_patches_offline(self):
        # Reverse only published patches in a scratch copy. Localized YAML is
        # generated separately and checked by the metadata tests above.
        from scripts.core import apply_patches_strict

        def files(folder):
            return {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()}

        with tempfile.TemporaryDirectory() as tmp:
            for source in ('matt', 'pstack'):
                manifest = json.loads((ROOT / f'upstream/{source}.json').read_text(encoding='utf8'))
                for entry in manifest['skills']:
                    name = entry['id']
                    with self.subTest(name=name):
                        patches = ROOT / 'patches' / source / name
                        self.assertTrue((patches / '999-alma.patch').is_file())
                        work = Path(tmp) / name
                        shutil.copytree(SKILLS / name, work)
                        expected = files(work)
                        for patch in sorted(patches.glob('*.patch'), reverse=True):
                            subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', '--reverse',
                                            '--whitespace=nowarn', str(patch)], check=True, cwd=work)
                        for path, content in files(patches / 'additions').items():
                            self.assertEqual((work / path).read_bytes(), content)
                            (work / path).unlink()
                        raw = {path.as_posix(): hashlib.sha256(data).hexdigest()
                               for path, data in files(work).items() if path.as_posix() != 'agents/openai.yaml'}
                        self.assertEqual(raw, {p: h for p, h in entry['upstream_hashes'].items()
                                               if p != 'agents/openai.yaml'})
                        apply_patches_strict(work, patches)
                        self.assertEqual(files(work), expected)

    @unittest.skipUnless(shutil.which('alma'), 'Local Alma CLI required')
    def test_lead_examples_against_local_help(self):
        help_text = subprocess.check_output(['alma', 'lead', 'help'], text=True, encoding='utf8',
                                            stderr=subprocess.STDOUT)
        doc = (SKILLS / 'swarm/SKILL.md').read_text(encoding='utf8')
        examples = re.findall(r'`alma lead ([a-z]+)([^`]*)`', doc)
        self.assertTrue(examples)
        for command, args in examples:
            if command == 'help':
                continue
            with self.subTest(command=command):
                usage = re.search(rf'(?m)^ +{command}\b.*(?:\n {{8,}}\[.*)*', help_text)
                self.assertIsNotNone(usage)
                for flag in re.findall(r'--[a-z-]+', args):
                    self.assertIn(flag, usage.group())
        self.assertIn('herdr', subprocess.check_output(['alma', 'swarm', 'help'], text=True,
                                                       stderr=subprocess.STDOUT))
