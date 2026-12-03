"""Evaluate returned raw generations through the real codec and original rules."""
import argparse,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'rag-service'))
from app.services.compact_quiz import CompactQuizOutput,expand_compact_question

def main(result_path):
    latest=json.loads((ROOT/'AI/Qweun_sft_version/LATEST_COMPACT_SFT.json').read_text())
    samples={r['id']:r for r in (json.loads(l) for l in (Path(latest['workspace'])/'candidates.jsonl').read_text(encoding='utf-8').split('\n') if l.strip())}
    spec=importlib.util.spec_from_file_location('frozen_rules',ROOT/'AI/qwen_quiz_evaluation/runs/2026-10-30-cpt-sft-rag/run_eval.py')
    rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
    reports={}
    for variant in ('base','sft'):
        rows=json.loads((result_path/f'{variant}.generations.json').read_text(encoding='utf-8'))
        assert {r['id'] for r in rows}=={i for i,s in samples.items() if s['split']=='test'}
        results=[];seen=set()
        for row in rows:
            sample=samples[row['id']]
            result={**row,'expected_status':sample['target']['status'],'source_group':sample['source_group'],
                    'semantic_correctness':'REQUIRES_SOURCE_REVIEW','compact_valid':False,'old_rules_pass':False}
            try:
                payload=CompactQuizOutput.model_validate(rules.strict(row['raw']))
                result['compact_valid']=True
                result['status_agreement']=payload.status==sample['target']['status']
                if payload.status=='OK':
                    assert len(payload.questions)==1, 'Expected one question'
                    evidence={e['id']:(e['source_id'],e['text']) for e in sample['evidence']}
                    compact=payload.questions[0].model_dump()
                    canonical=expand_compact_question(compact,evidence).model_dump(mode='json')
                    # The older four-options rule intentionally checks exact option keys.
                    canonical['options']=[{k:o[k] for k in ('text','correct')} for o in canonical['options']]
                    checks,_=rules.check(json.dumps({'questions':[canonical]},ensure_ascii=False),
                        {'evidence':sample['sources']})
                    key=rules.norm(canonical['prompt'])
                    checks['unique_question_across_run']=key not in seen;seen.add(key)
                    result.update(canonical=canonical,checks=checks,old_rules_pass=all(checks.values()))
                else:
                    result['refusal_reason']=payload.reason
            except (ValueError,TypeError,KeyError,AssertionError) as error:
                result['error']=str(error)
            results.append(result)
        reports[variant]={'total':len(results),'compact_valid':sum(r['compact_valid'] for r in results),
            'status_agreement':sum(r.get('status_agreement',False) for r in results),
            'old_rules_quiz_pass':sum(r['old_rules_pass'] for r in results),'results':results}
    (result_path/'automatic_evaluation.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:{a:b for a,b in v.items() if a!='results'} for k,v in reports.items()},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('results',type=Path)
    main(parser.parse_args().results)
