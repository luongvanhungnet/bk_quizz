import unittest
from benchmark_matrix import LEVELS, build_messages, canonical_quiz, codec

class MatrixTests(unittest.TestCase):
    def test_every_level_uses_focused_frozen_context_and_all_legacy_difficulties(self):
        snapshot={'chunks':[{'index':i,'page':i,'text':'source '+str(i)} for i in range(32)]}
        self.assertEqual({d for d,_ in LEVELS.values()},{'EASY','MEDIUM','HARD'})
        for variant in ['base','sft_theory_v2','sft_compact50','sft_minimal100','sft_repair200']:
            for level in LEVELS:
                messages,schema=build_messages(snapshot,variant,level)
                self.assertIn('EVIDENCE S',messages[1]['content'])
                self.assertNotIn('EVIDENCE S0 ',messages[1]['content'])
                self.assertIn(level,messages[1]['content'])
                self.assertEqual(schema['type'],'object')
    def test_normalization_rejects_duplicate_options_and_multiple_correct_answers(self):
        with self.assertRaises(ValueError):
            canonical_quiz('{"question":"Q","answer":"A","distractors":["a","B","C"]}','minimal')
        with self.assertRaises(ValueError):
            canonical_quiz('{"questions":[{"prompt":"Q","options":[{"text":"A","correct":true},{"text":"B","correct":true},{"text":"C","correct":false},{"text":"D","correct":false}]}]}','grounded')
    def test_native_codecs_have_same_comparison_shape(self):
        compact='{"status":"OK","questions":[{"stem":"Q","options":["A","B","C","D"],"answer_index":2,"explanation":"why"}],"reason":null}'
        quiz=canonical_quiz(compact,codec('sft_compact50'))
        self.assertEqual(quiz['answer'],'C')
        self.assertEqual(quiz['distractors'],['A','B','D'])

if __name__=='__main__': unittest.main()
