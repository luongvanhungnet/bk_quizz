import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'rag-service'))
from app.services.minimal_quiz import parse_minimal,expand_minimal

class ContractTests(unittest.TestCase):
    def test_minimal_maps_one_correct_after_shuffle(self):
        q=parse_minimal('{"question":"Hỏi?","answer":"A","distractors":["B","C","D"]}')
        out=expand_minimal(q,'S1','nguyên văn',12)
        self.assertEqual(sum(o['correct'] for o in out['options']),1)
        self.assertEqual(next(o['text'] for o in out['options'] if o['correct']),'A')
        self.assertEqual(out['answerCitations'][0]['evidenceQuote'],'nguyên văn')
    def test_refusal_has_no_synthetic_quiz(self):
        self.assertIsNone(parse_minimal('null'))
        self.assertIsNone(expand_minimal(None,'S1','nguồn'))
    def test_duplicate_answer_and_distractor_blocked(self):
        with self.assertRaises(ValueError):parse_minimal('{"question":"Hỏi?","answer":"A","distractors":[" a ","C","D"]}')
    def test_json_repair_not_silent(self):
        with self.assertRaises(ValueError):parse_minimal('{"question":"Hỏi?"')
    def test_duplicate_keys_blocked(self):
        with self.assertRaises(ValueError):parse_minimal('{"answer":"A","answer":"B"}')
    def test_extra_fields_blocked(self):
        with self.assertRaises(ValueError):parse_minimal('{"question":"Hỏi?","answer":"A","distractors":["B","C","D"],"correct":true}')

if __name__=='__main__':unittest.main()
