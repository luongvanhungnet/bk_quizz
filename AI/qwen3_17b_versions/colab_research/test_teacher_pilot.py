import collections
import importlib.util
from pathlib import Path
import tempfile
import unittest
from teacher_pilot_data import build,LEVELS

class PilotDataTests(unittest.TestCase):
    def test_frozen_document_disjoint_splits_and_level_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            rows=build(d)
        self.assertEqual(collections.Counter(r['split'] for r in rows),{'train':48,'validation':12,'test':24})
        docs={s:{r['source_document'] for r in rows if r['split']==s} for s in ('train','validation','test')}
        self.assertFalse(docs['train']&docs['test']);self.assertFalse(docs['train']&docs['validation']);self.assertFalse(docs['validation']&docs['test'])
        for s in docs:self.assertEqual({r['level'] for r in rows if r['split']==s and r['target']},set(LEVELS))
        self.assertEqual(collections.Counter(r['level'] for r in rows if r['split']=='test' and r['target']),dict.fromkeys(LEVELS,4))

    def test_no_target_or_false_teacher_identity_in_inputs(self):
        with tempfile.TemporaryDirectory() as d:rows=build(d)
        for r in rows:
            self.assertEqual([m['role'] for m in r['messages']],['system','user'])
            self.assertIsNone(r['teacher']['model_id'])
            self.assertFalse(r['teacher']['model_id_verified'])
            if r['target']:
                self.assertEqual(len(r['target']['distractors']),3)
                self.assertTrue(r['teacher_review'])

if __name__=='__main__':unittest.main()
