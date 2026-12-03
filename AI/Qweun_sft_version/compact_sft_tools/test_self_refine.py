import json
import unittest
from self_refine import feedback_check,prompts

class ProtocolTests(unittest.TestCase):
    def test_quote_must_match_source(self):
        raw=json.dumps(dict(verdict='REVISE',errors=['Sai đáp án'],evidence=['Nguồn không có']))
        result=feedback_check(raw,'Đầu ra là số thực.')
        self.assertTrue(result['schema_valid']);self.assertFalse(result['quotes_exact'])

    def test_conflicting_pass_rejected(self):
        self.assertFalse(feedback_check(json.dumps(dict(verdict='PASS',errors=['Sai'],evidence=[])),'')['schema_valid'])

    def test_feedback_duplicate_keys_rejected(self):
        self.assertFalse(feedback_check('{"verdict":"PASS","verdict":"REVISE","errors":[],"evidence":[]}','')['schema_valid'])

    def test_both_stages_retain_original_evidence(self):
        original=[dict(role='system',content='format'),dict(role='user',content='GOAL + EVIDENCE')]
        for feedback in [None,'critique']:
            result=prompts(original,'candidate',feedback)
            self.assertEqual(json.loads(result[-1]['content'])['original_request'],'GOAL + EVIDENCE')
            self.assertNotIn('assistant',[m['role'] for m in result])

if __name__=='__main__':unittest.main()
