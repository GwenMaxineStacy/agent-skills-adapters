import json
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
        self.assertEqual(len(ids), 97)
        self.assertEqual(len(entries), len(ids))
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
            self.assertIn('Orca execution contract', doc, name)

    def test_routing_and_collisions(self):
        def skill(name):
            return (SKILLS / name / 'SKILL.md').read_text(encoding='utf8')
        for name in ('teach', 'tdd'):
            self.assertIn('## Pstack method', skill(name))
            self.assertIn('## Matt method', skill(name))
        for term in ('dispatchId', 'worker_done', 'task fit first', 'worker-show', 'low positive'):
            self.assertIn(term, skill('swarm'))
        self.assertIn('writing4agent', skill('writing-for-agents'))
        self.assertNotIn('Once done, commit', skill('implement'))
        self.assertNotIn('git reset', skill('implement-spec'))
        for term in ('spawn_agent', 'agent_id', 'close_agent', 'dispatchId', 'worker_done', 'native messages'):
            self.assertIn(term, skill('swarm'))
        self.assertNotIn('subagent_type', skill('swarm'))
