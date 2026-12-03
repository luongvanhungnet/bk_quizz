"""Strict output and native-minimal projection checks; semantic review stays separate."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import random
import sys

REPO=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(REPO/'rag-service'))

def parse(raw):
    from app.services.minimal_quiz import parse_minimal
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('Duplicate JSON key')
            out[k]=v
        return out
    data=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Invalid JSON constant')))
    if data is None:return None
    if not isinstance(data,dict) or set(data)!={'question','answer','distractors','explanation'}:raise ValueError('Expected exact experimental four-field schema')
    if not isinstance(data['explanation'],str) or not data['explanation'].strip():raise ValueError('Missing explanation')
    # Explicit projection, never claim the experimental raw JSON is native minimal.
    parse_minimal(json.dumps({k:data[k] for k in ('question','answer','distractors')},ensure_ascii=False))
    return data

def assess(root):
    root=Path(root);cases={r['id']:r for r in [json.loads(s) for s in (root/'bundle/test.jsonl').read_text(encoding='utf8').splitlines()]}
    reports={};blind=[]
    for model in ('base','sft'):
        rows=json.loads((root/f'evidence/results/{model}.generations.json').read_text(encoding='utf8'))
        assert len(rows)==24 and {r['id'] for r in rows}==set(cases)
        evaluated=[]
        for r in rows:
            c=cases[r['id']];error=None;data=None
            try:data=parse(r['raw'])
            except Exception as e:error=str(e)
            row={**r,'structure_valid':error is None,'error':error,'quiz':data,'expected_refusal':c['target'] is None,'correct_refusal':error is None and data is None and c['target'] is None,'unwanted_refusal':error is None and data is None and c['target'] is not None,'semantic_verified':False}
            evaluated.append(row)
            blind.append({'internal_model':model,'case_id':c['id'],'level':c['level'],'goal':c['goal'],'source':c['source'],'quiz':data,'raw':r['raw'] if error else None,'structure_error':error,'expected_refusal':c['target'] is None})
        reports[model]=evaluated
    random.Random(731).shuffle(blind)
    mapping={}
    for i,r in enumerate(blind,1):
        rid=f'B{i:02d}';mapping[rid]={'model':r.pop('internal_model'),'case_id':r['case_id']};r['blind_id']=rid
    for name,data in [('structural-assessment.json',reports),('blind-review-packet.json',blind),('blind-key.json',mapping)]:
        (root/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    return {model:{'total':len(rows),'structure_valid':sum(r['structure_valid'] for r in rows),'valid_quiz':sum(r['structure_valid'] and r['quiz'] is not None and not r['expected_refusal'] for r in rows),'correct_refusal':sum(r['correct_refusal'] for r in rows),'unwanted_refusal':sum(r['unwanted_refusal'] for r in rows)} for model,rows in reports.items()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root');args=p.parse_args();print(json.dumps(assess(args.root)))
