import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]/'AI/graph_rag_runs/multi_examiner_qwen8b_20261102/input'
sys.path.insert(0,str(ROOT))
from multi_examiner_runtime import gate,rank,review_payload,run_case,ToolBox
Q=json.dumps(dict(question='DL lưu địa chỉ nào?',answer='Caller frame',distractors=['Return instruction','Return value','Lexical enclosing frame']))

class MultiExaminerControlTests(unittest.TestCase):
    def test_reviewer_is_not_given_the_model_key(self):
        task=dict(id='case',goal='DL',bloom='remember_understand')
        payload,key=review_payload(task,'source',Q,dict(bloom_search={}))
        self.assertNotIn('answer',payload['quiz'])
        self.assertEqual(len(payload['quiz']['options']),4)
        self.assertEqual(payload['quiz']['options'][key],'Caller frame')

    def test_gate_requires_unique_supported_model_answer(self):
        _,key=review_payload(dict(id='c',goal='DL',bloom='remember_understand'),'s',Q,dict(bloom_search={}))
        r=dict(verdict='PASS',correct_options=[key],scope_ok=True,distractors_ok=True,bloom_ok=True,feedback='ok')
        self.assertTrue(gate(json.dumps(r),Q,key))
        r['correct_options']=[key,next(k for k in 'ABCD' if k!=key)]
        self.assertFalse(gate(json.dumps(r),Q,key))
        r['correct_options']=[key];r['bloom_ok']=False
        self.assertFalse(gate(json.dumps(r),Q,key))
        self.assertFalse(gate('{}',Q,key))

    def test_rank_and_frozen_inputs_do_not_include_private_answers(self):
        rows=[dict(id='b',text='return address instruction'),dict(id='a',text='prior likelihood posterior')]
        self.assertEqual(rank('Bayes prior',rows,'text',1)[0]['id'],'a')
        tasks=json.loads((ROOT/'tasks.json').read_text(encoding='utf8'))
        self.assertEqual(len(tasks),33)
        for t in tasks:self.assertEqual(set(t),{'id','chunk_ids','goal','bloom','block','query_terms'})

    def test_missing_data_still_calls_model_and_resume_avoids_replay(self):
        tasks=json.loads((ROOT/'tasks.json').read_text(encoding='utf8'));task=next(t for t in tasks if t['id']=='AB-04')
        calls=[];tools=ToolBox(ROOT,[])
        def generate(messages,cap):
            calls.append(messages)
            system=messages[0]['content']
            if 'Identificador' in system:raw=json.dumps(dict(terms=['Bayes'],operation='identify'))
            elif 'Explorador' in system:raw=json.dumps(dict(evidence_ids=[],risk='missing number',strategy='keep goal'))
            elif 'Revisor' in system:raw=json.dumps(dict(verdict='PASS',correct_options=[],scope_ok=True,distractors_ok=True,bloom_ok=True,feedback='source missing numbers'))
            else:raw='null'
            return dict(raw=raw)
        record=run_case(task,tools,generate)
        self.assertEqual(len(calls),6)
        self.assertEqual(record['model_calls'],6)
        self.assertTrue(record['candidate_accepted'])
        run_case(task,tools,generate,record)
        self.assertEqual(len(calls),6)

    def test_one_revision_bound_and_structural_fallback_are_auditable(self):
        task=json.loads((ROOT/'tasks.json').read_text(encoding='utf8'))[0]
        calls=[]
        def generate(messages,cap):
            calls.append(messages);s=messages[0]['content']
            if 'Identificador' in s:raw=json.dumps(dict(terms=['Bayes'],operation='identify'))
            elif 'Explorador' in s:raw=json.dumps(dict(evidence_ids=[],risk='x',strategy='x'))
            elif 'Vai trò Revisor' in s:raw=json.dumps(dict(verdict='REVISE',correct_options=[],scope_ok=False,distractors_ok=False,bloom_ok=False,feedback='check source'))
            elif 'Sửa bản nháp' in s:raw='{"broken":'
            else:raw=Q
            return dict(raw=raw)
        r=run_case(task,ToolBox(ROOT,[]),generate)
        self.assertEqual(len(calls),8)
        self.assertEqual(r['outputs']['multi_candidate'],Q)
        self.assertEqual(r['outputs']['multi_accepted'],'null')
        self.assertFalse(r['candidate_accepted'])
        self.assertIn('revision_rejected_structural',r)

if __name__=='__main__':unittest.main()
