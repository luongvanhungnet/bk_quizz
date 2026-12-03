import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from core import *

def example():
    text='Học có giám sát sử dụng dữ liệu có nhãn.'
    return {'schema':SCHEMA,'id':'x','source_group':'g','split':'train','course':'IT3190','kind':'standard',
        'sources':[{'id':'S1','course':'IT3190','page':1,'pdf_sha256':'unused','text':text}],
        'evidence':[{'id':'E1','source_id':'S1','text':text}], 'input_message':text,
        'target':{'status':'OK','questions':[{'stem':'Nguồn nêu dữ liệu loại nào?',
           'options':['Có nhãn','Không nhãn','Không dữ liệu','Chỉ số trang'],
           'answer_index':0,'explanation':text,'evidence_ids':['E1']}]},
        'verification':{'gold_fact':text,'conditions':'Dữ liệu học có giám sát theo nguồn.',
          'scope_check':'Câu hỏi chỉ xét khẳng định trong nguồn.','uniqueness_check':'Ba lựa chọn sai trong phạm vi này.',
          'options':[{'index':i,'option_text':v,'verdict':'SUPPORTED' if i==0 else 'REFUTED_UNDER_CONDITIONS',
            'reason':'Nguồn khẳng định dùng dữ liệu có nhãn, không phải loại mô tả trong phương án sai.',
            'evidence_ids':['E1']} for i,v in enumerate(['Có nhãn','Không nhãn','Không dữ liệu','Chỉ số trang'])]}}

class Tests(unittest.TestCase):
    def test_valid_contract(self): self.assertEqual(audit_sample(example())['question_count'],1)
    def test_rejects_wrong_source_quote(self):
        x=example();x['evidence'][0]['text']='Invented'
        with self.assertRaisesRegex(ValueError,'belong'):audit_sample(x)
    def test_rejects_unsupported_evidence_id(self):
        x=example();x['target']['questions'][0]['evidence_ids']=['E9']
        with self.assertRaises(ValueError):audit_sample(x)
    def test_every_distractor_needs_a_reason(self):
        x=example();x['verification']['options'][2]['reason']=''
        with self.assertRaises(ValueError):audit_sample(x)
    def test_wrong_answer_key_invalidates_proof(self):
        x=example();x['target']['questions'][0]['answer_index']=1
        with self.assertRaisesRegex(ValueError,'conflicts'):audit_sample(x)
    def test_refusal_requires_missing_information_record(self):
        x=example();x['target']={'status':'INSUFFICIENT_EVIDENCE','questions':[],'reason':'Missing data'}
        with self.assertRaises(ValueError):audit_sample(x)
    def test_physical_jsonl_preserves_unicode_line_separator(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'x.jsonl';write_rows(p,[{'text':'A\u2028B'},{'text':'C'}]);self.assertEqual(len(rows(p)),2)
    def test_cannot_export_changed_sample_under_old_acceptance(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);x=example();write_rows(w/'candidates.jsonl',[x]);review(w,'x','accept','Codex','Source and alternatives checked.','codex')
            x['target']['questions'][0]['stem']='Edited question?';write_rows(w/'candidates.jsonl',[x])
            with patch('core.audit_workspace',return_value={}):out=export(w,w/'out')
            self.assertEqual(out['counts'],{});self.assertEqual(out['omitted'],['x'])
    def test_latest_rejection_overrides_acceptance(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);write_rows(w/'candidates.jsonl',[example()]);review(w,'x','accept','Codex','Source checked before acceptance.','codex');review(w,'x','reject','User','Distractors need revision.','human')
            with patch('core.audit_workspace',return_value={}):out=export(w,w/'out')
            self.assertEqual(out['counts'],{})
    def test_codex_review_is_not_human_and_human_only_excludes_it(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);write_rows(w/'candidates.jsonl',[example()]);review(w,'x','accept','Codex','Source and alternatives checked.','codex')
            with patch('core.audit_workspace',return_value={}):
                a=export(w,w/'a');b=export(w,w/'b',human_only=True)
            self.assertFalse(a['human_verified']);self.assertEqual(a['counts'],{'train':1});self.assertEqual(b['counts'],{})
    def test_export_never_overwrites_an_existing_artifact(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);write_rows(w/'candidates.jsonl',[example()])
            with patch('core.audit_workspace',return_value={}):
                export(w,w/'a')
                with self.assertRaises(ValueError):export(w,w/'a')


    def test_frozen_workspace_rejects_changed_candidate_file(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);write_rows(w/'candidates.jsonl',[example()])
            write(w/'manifest.json',{'locked_files_sha256':{'candidates.jsonl':sha(w/'candidates.jsonl')},'pdf_sources':[],'split_lock':{'g':'train'}})
            (w/'candidates.jsonl').write_text('changed',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'Frozen artifact'):audit_workspace(w)
    def test_changed_pdf_fingerprint_is_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);source=w/'source.bin';source.write_bytes(b'original')
            write(w/'manifest.json',{'locked_files_sha256':{},'pdf_sources':[{'course':'IT3190','path':str(source),'sha256':sha(source)}]})
            source.write_bytes(b'edited')
            with self.assertRaisesRegex(ValueError,'Source PDF changed'):audit_workspace(w)
    def test_same_page_cannot_be_assigned_to_two_splits(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);source=w/'source.bin';source.write_bytes(b'fixture')
            a=example();b=copy.deepcopy(a);b.update(id='y',split='test',source_group='other')
            for x in [a,b]:x['sources'][0]['pdf_sha256']=sha(source)
            write_rows(w/'candidates.jsonl',[a,b])
            write(w/'manifest.json',{'locked_files_sha256':{},'pdf_sources':[{'course':'IT3190','path':str(source),'sha256':sha(source)}],'split_lock':{'g':'train','other':'test'}})
            pdf=SimpleNamespace(__getitem__=None)
            class FakePDF:
                def __getitem__(self,index):return SimpleNamespace(get_text=lambda **kwargs:a['sources'][0]['text'])
            with patch('fitz.open',return_value=FakePDF()):
                with self.assertRaisesRegex(ValueError,'page leakage'):audit_workspace(w)

if __name__=='__main__':unittest.main()
