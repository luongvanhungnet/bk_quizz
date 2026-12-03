import json
import unittest
from teacher_pilot_assess import parse

class OutputTests(unittest.TestCase):
    def test_refusal_is_distinct_from_invalid_and_valid_quiz(self):
        self.assertIsNone(parse('null'))
        q={'question':'Câu hỏi?','answer':'Đúng','distractors':['Sai 1','Sai 2','Sai 3'],'explanation':'Căn cứ nguồn.'}
        self.assertEqual(parse(json.dumps(q)),q)
        with self.assertRaises(ValueError):parse('```json\nnull\n```')

    def test_rejects_semantically_duplicate_unicode_options_and_duplicate_keys(self):
        q={'question':'Câu hỏi?','answer':'Đúng','distractors':[' đúng ','Sai 2','Sai 3'],'explanation':'Nguồn.'}
        with self.assertRaises(ValueError):parse(json.dumps(q))
        with self.assertRaises(ValueError):parse('{"question":"a","question":"b"}')

if __name__=='__main__':unittest.main()
