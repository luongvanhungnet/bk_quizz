import json
import unittest
from validate_matrix_native import assess

class NativeValidationTests(unittest.TestCase):
    def test_minimal_native_limits_reject_a_structurally_complete_but_oversized_answer(self):
        result={'variant':'sft_repair200','raw':json.dumps({'question':'Q?','answer':'a'*301,'distractors':['B','C','D']})}
        self.assertFalse(assess(result)['native_contract_valid'])
    def test_valid_minimal_quiz_does_not_claim_semantic_verification(self):
        result={'variant':'sft_minimal100','raw':json.dumps({'question':'Q?','answer':'A','distractors':['B','C','D']})}
        report=assess(result)
        self.assertTrue(report['native_contract_valid'])
        self.assertFalse(report['semantic_quality_verified'])

if __name__=='__main__': unittest.main()
