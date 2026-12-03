"""Validate measured outputs against the project's native wire contracts, offline."""
import argparse
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO/'rag-service'))
sys.path.insert(0, str(REPO/'AI/Qweun_sft_version/sft_v2_tools'))

def assess(result):
    from app.services.minimal_quiz import parse_minimal
    from app.services.compact_quiz import CompactQuizOutput
    from app.schemas.hybrid import GroundedQuizOutput
    from benchmark_matrix import canonical_quiz, codec
    from quality import compact_schema
    from jsonschema import validate
    variant=result['variant'];kind=codec(variant);raw=result['raw']
    try:
        canonical_quiz(raw,kind)
        if kind=='minimal':
            if parse_minimal(raw) is None: raise ValueError('Expected a quiz, not refusal')
        elif kind=='compact':
            CompactQuizOutput.model_validate_json(raw)
        elif kind=='theory':
            validate(json.loads(raw),compact_schema(result['retrieved_evidence_ids']))
        else:
            GroundedQuizOutput.model_validate_json(raw)
        return {'native_contract_valid':True,'errors':[], 'semantic_quality_verified':False,
                'validator':'BKQuiz native codec + canonical single-answer checks'}
    except Exception as error:
        return {'native_contract_valid':False,'errors':[str(error)[:1600]],'semantic_quality_verified':False,
                'validator':'BKQuiz native codec + canonical single-answer checks'}

def main(root,output):
    reports={}
    for path in sorted(Path(root).glob('*.json')):
        record=json.loads(path.read_text(encoding='utf-8'))
        if isinstance(record,dict) and record.get('result'):
            reports[record['result']['request_id']]=assess(record['result'])
    Path(output).write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'total':len(reports),'native_valid':sum(r['native_contract_valid'] for r in reports.values())}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True)
    args=p.parse_args();main(args.results,args.output)
