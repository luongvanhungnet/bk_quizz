import copy
import json
import unittest
from mcq_three_stage import FLAGS,run_case,quote_span,final_check

SOURCE='Hồi quy có đầu ra là số thực. Phân loại có đầu ra là nhãn.'
CASE=dict(id='R200-001',goal='Phân biệt theo miền đầu ra',source=SOURCE,source_text=SOURCE,
    verified_answer='Hồi quy',answer_verification='codex_source_audit')
QUESTION='Dự đoán giá nhà dưới dạng số thực thuộc bài toán nào?'
DISTRACTORS=['Phân loại','Phân cụm','Phát hiện ngoại lai']
RESPONSES=[dict(question=QUESTION,explanation='Đầu ra là số thực nên là hồi quy.',evidence=[SOURCE],distractors=DISTRACTORS),
    dict(question=QUESTION),dict(status='SUPPORTED',question_ok=True,explanation='Đầu ra là số thực nên là hồi quy.',evidence=[SOURCE],reason='Có căn cứ.'),
    dict(distractors=DISTRACTORS),dict(**{k:True for k in FLAGS},reason='Đúng một lựa chọn.')]

class Fake:
    def __init__(self,values):self.values=iter(values);self.calls=[]
    def __call__(self,messages,cap):
        self.calls.append((messages,cap));v=next(self.values)
        if isinstance(v,Exception):raise v
        return dict(raw=json.dumps(v,ensure_ascii=False),seconds=1,new_tokens=10)

class PipelineTests(unittest.TestCase):
    def test_missing_verified_seed_never_calls_model(self):
        f=Fake([]);r=run_case(dict(CASE,verified_answer=None),f)
        self.assertEqual((r['status'],r['model_calls']),('MISSING_VERIFIED_ANSWER',0))
        self.assertFalse(f.calls)

    def test_unverified_seed_blocked(self):
        with self.assertRaises(ValueError):run_case(dict(CASE,answer_verification='unknown'),Fake([]))

    def test_success_locks_answer_and_backend_builds_four_choices(self):
        f=Fake(RESPONSES);r=run_case(CASE,f)
        self.assertEqual(r['status'],'ACCEPTED');self.assertEqual(len(f.calls),5)
        q=r['accepted_full'];self.assertEqual(len(q['options']),4)
        self.assertEqual(sum(o['correct'] for o in q['options']),1)
        self.assertEqual(next(o['text'] for o in q['options'] if o['correct']),CASE['verified_answer'])
        self.assertEqual(q['explanation'],RESPONSES[2]['explanation'])
        self.assertIn(q['answerCitations'][0]['evidenceQuote'],SOURCE)

    def test_unsupported_stops_before_distractors(self):
        values=copy.deepcopy(RESPONSES[:3]);values[2]['status']='INSUFFICIENT'
        f=Fake(values);r=run_case(CASE,f)
        self.assertEqual(r['status'],'REJECTED_VERIFICATION');self.assertEqual(len(f.calls),3)

    def test_bad_evidence_stops_pipeline(self):
        values=copy.deepcopy(RESPONSES[:3]);values[2]['evidence']=['Một trích dẫn không có trong nguồn.']
        r=run_case(CASE,Fake(values));self.assertEqual(r['status'],'INVALID_VERIFICATION')

    def test_whitespace_alignment_returns_native_quote(self):
        native='Hồi quycó đầu ra\n là số thực.'
        self.assertEqual(quote_span(native,'Hồi quy có đầu ra là số thực.'),native)
        with self.assertRaises(ValueError):quote_span(native,'số')

    def test_duplicate_choice_cannot_reach_final_check(self):
        values=copy.deepcopy(RESPONSES[:4]);values[3]['distractors'][0]=' HỒI QUY '
        f=Fake(values);r=run_case(CASE,f)
        self.assertEqual(r['status'],'INVALID_DISTRACTORS');self.assertEqual(len(f.calls),4)

    def test_final_rejection_keeps_candidate_for_review(self):
        values=copy.deepcopy(RESPONSES);values[4]['single_correct']=False
        r=run_case(CASE,Fake(values))
        self.assertEqual(r['status'],'REJECTED_FINAL')
        self.assertNotEqual(r['candidate_raw'],'null');self.assertEqual(r['accepted_raw'],'null')

    def test_string_boolean_is_not_a_judgment(self):
        v=copy.deepcopy(RESPONSES[4]);v['single_correct']='true'
        with self.assertRaises(ValueError):final_check(json.dumps(v))

    def test_resume_reuses_completed_calls(self):
        saved=[]
        with self.assertRaises(RuntimeError):run_case(CASE,Fake([*RESPONSES[:2],RuntimeError('disconnect')]),checkpoint=lambda r:saved.append(copy.deepcopy(r)))
        f=Fake(RESPONSES[2:]);r=run_case(CASE,f,saved[-1])
        self.assertEqual(r['status'],'ACCEPTED');self.assertEqual(len(f.calls),3)
        self.assertEqual(set(r['stages']),{'control_joint','question','verification','distractors','final_check'})

    def test_bad_question_stops_early(self):
        f=Fake([RESPONSES[0],{'question':QUESTION,'answer':'leak'}]);r=run_case(CASE,f)
        self.assertEqual(r['status'],'INVALID_QUESTION');self.assertEqual(len(f.calls),2)

if __name__=='__main__':unittest.main()
