"""Strict minimal output + unchanged legacy quiz rules; semantics reviewed separately."""
import argparse,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'rag-service'))
from app.services.minimal_quiz import parse_minimal,expand_minimal

def evaluate(results,dataset):
    manifest=json.loads((dataset/'manifest.json').read_text(encoding='utf-8'))
    import hashlib
    for name,digest in manifest['files_sha256'].items():
        assert hashlib.sha256((dataset/name).read_bytes()).hexdigest()==digest
    samples={r['id']:r for r in [json.loads(l) for l in (dataset/'samples.jsonl').read_text(encoding='utf-8').split('\n') if l.strip()] if r['split']=='test'}
    spec=importlib.util.spec_from_file_location('legacy_rules',ROOT/'AI/qwen_quiz_evaluation/runs/2026-10-30-cpt-sft-rag/run_eval.py')
    rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
    reports={}
    for variant in ['base','sft']:
        generations=json.loads((results/f'{variant}.generations.json').read_text(encoding='utf-8'))
        assert len(generations)==30 and {r['id'] for r in generations}==set(samples)
        rows=[];seen=set()
        for output in generations:
            sample=samples[output['id']]
            row={**output,'expected_refusal':sample['target'] is None,'parse_valid':False,'contract_valid':False,
                 'valid_refusal':False,'old_rules_pass':False,'semantic_review':'PENDING_SOURCE_REVIEW'}
            try:
                rules.strict(output['raw']);row['parse_valid']=True
                value=parse_minimal(output['raw']);row['contract_valid']=True
                row['produced_refusal']=value is None
                row['status_agreement']=(value is None)==(sample['target'] is None)
                row['valid_refusal']=value is None and sample['target'] is None
                if value is not None:
                    q=expand_minimal(value,'S1',sample['quote'],seed=int(output['id'].split('-')[-1]))
                    checks,_=rules.check(json.dumps({'questions':[q]},ensure_ascii=False),{'evidence':[{'id':'S1','text':sample['source_text']}]})
                    key=rules.norm(q['prompt']);checks['unique_question_across_run']=key not in seen;seen.add(key)
                    row.update(canonical=q,checks=checks,old_rules_pass=all(checks.values()))
            except (ValueError,TypeError,KeyError) as e: row['error']=str(e)
            rows.append(row)
        reports[variant]=dict(total=30,expected_quiz=24,expected_refusal=6,
            parse_valid=sum(r['parse_valid'] for r in rows),contract_valid=sum(r['contract_valid'] for r in rows),
            correct_refusals=sum(r['valid_refusal'] for r in rows),
            quiz_legacy_pass=sum(r['old_rules_pass'] and not r['expected_refusal'] for r in rows),
            false_refusals=sum(r.get('produced_refusal',False) and not r['expected_refusal'] for r in rows),results=rows)
    (results/'automatic_evaluation.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({v:{k:n for k,n in report.items() if k!='results'} for v,report in reports.items()},ensure_ascii=False))
    return reports

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--dataset',type=Path,required=True)
    a=p.parse_args();evaluate(a.results,a.dataset)
