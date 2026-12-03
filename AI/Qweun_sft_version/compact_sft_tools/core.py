"""Source-bound compact quiz SFT authoring, auditing and review-bound export."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from difflib import SequenceMatcher

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'rag-service'))
from app.services.compact_quiz import CompactQuizOutput, COMPACT_INSTRUCTION, evidence_cards, expand_compact_question
from app.services.quiz_context_quality import has_quiz_content

SCHEMA = 'bkquiz-compact-source-verified-v1'
def canonical(value): return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
def digest(value): return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()
def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''): h.update(block)
    return h.hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def rows(path):
    with Path(path).open(encoding='utf-8') as source:
        return [json.loads(line) for line in source if line.strip()]
def write(path, value): Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def write_rows(path, values): Path(path).write_text(''.join(canonical(v)+'\n' for v in values), encoding='utf-8')
def norm(value): return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', value)).strip().casefold()


def target_text(value):
    output=CompactQuizOutput.model_validate(value)
    ordered={'status':output.status,'questions':[q.model_dump(exclude_none=True) for q in output.questions],'reason':output.reason}
    return json.dumps(ordered,ensure_ascii=False,separators=(',',':'))


def student_messages(sample):
    return [{'role': 'system', 'content': COMPACT_INSTRUCTION},
            {'role': 'user', 'content': sample['input_message']},
            {'role': 'assistant', 'content': target_text(sample['target'])}]


def audit_sample(sample):
    if sample['schema'] != SCHEMA: raise ValueError('Unsupported sample schema')
    output = CompactQuizOutput.model_validate(sample['target'])
    cards = {e['id']: (e['source_id'], e['text']) for e in sample['evidence']}
    if len(cards) != len(sample['evidence']): raise ValueError('Duplicate evidence IDs')
    by_source = {s['id']: s for s in sample['sources']}
    for evidence in sample['evidence']:
        if evidence['source_id'] not in by_source or evidence['text'] not in by_source[evidence['source_id']]['text']:
            raise ValueError('Evidence does not belong to its source')
        if evidence['text'] not in sample['input_message']: raise ValueError('Evidence absent from actual input')
    if not cards: raise ValueError('No evidence cards sent to student')
    if output.status == 'INSUFFICIENT_EVIDENCE':
        if not sample['verification'].get('missing_information'): raise ValueError('Missing refusal justification')
        return {'status': 'INSUFFICIENT_EVIDENCE', 'question_count': 0}
    if len(output.questions) != 1: raise ValueError('Seed pilot requests one question')
    q = output.questions[0]
    expand_compact_question(q.model_dump(), cards)
    verification = sample['verification']
    if not verification.get('gold_fact') or not verification.get('conditions'):
        raise ValueError('Gold fact and application conditions required')
    checks = verification['options']
    if len(checks) != 4 or sorted(c['index'] for c in checks) != [0, 1, 2, 3]:
        raise ValueError('Every option requires its own verification')
    for check in checks:
        i = check['index']
        if check['option_text'] != q.options[i]: raise ValueError('Verification bound to wrong option')
        expected = 'SUPPORTED' if i == q.answer_index else 'REFUTED_UNDER_CONDITIONS'
        if check['verdict'] != expected: raise ValueError('Verification conflicts with target answer')
        if len(check['reason'].strip()) < 20: raise ValueError('Missing substantive option-specific reason')
        if not check['evidence_ids'] or not set(check['evidence_ids']) <= set(cards):
            raise ValueError('Option verification references unknown evidence')
    if not verification.get('scope_check') or not verification.get('uniqueness_check'):
        raise ValueError('Question scope and unique-answer review required')
    return {'status': 'OK', 'question_count': 1}


def review(workspace, sample_id, decision, actor, note, origin='human'):
    workspace = Path(workspace)
    sample = next(s for s in rows(workspace/'candidates.jsonl') if s['id'] == sample_id)
    if decision not in {'accept', 'reject', 'revise'} or origin not in {'human', 'codex'}:
        raise ValueError('Invalid review decision/origin')
    if not actor.strip() or len(note.strip()) < 10: raise ValueError('Reviewer and meaningful note required')
    if decision == 'accept': audit_sample(sample)
    log = workspace/'reviews.jsonl'
    previous = rows(log) if log.exists() else []
    entry = {'sequence': len(previous)+1, 'sample_id': sample_id, 'sample_sha256': digest(sample),
             'decision': decision, 'actor': actor, 'origin': origin, 'note': note,
             'independent_expert': False, 'previous_sha256': digest(previous[-1]) if previous else None}
    with log.open('a', encoding='utf-8') as f: f.write(canonical(entry)+'\n')
    return entry


def audit_workspace(workspace):
    workspace = Path(workspace); manifest = read(workspace/'manifest.json')
    for relative, wanted in manifest['locked_files_sha256'].items():
        if sha(workspace/relative) != wanted: raise ValueError('Frozen artifact changed: '+relative)
    for name,wanted in manifest.get('runtime_files_sha256',{}).items():
        if name != 'compact_quiz.py' or sha(REPO/'rag-service/app/services'/name)!=wanted:
            raise ValueError('Runtime contract changed; create a new dataset version')
    for source in manifest['pdf_sources']:
        if sha(source['path']) != source['sha256']: raise ValueError('Source PDF changed: '+source['path'])
    import fitz
    pdfs = {source['course']: fitz.open(source['path']) for source in manifest['pdf_sources']}
    samples = rows(workspace/'candidates.jsonl'); groups={}; pages={}; seen={}; fingerprints={}
    for sample in samples:
        audit_sample(sample)
        group = sample['source_group']; split=sample['split']
        if group not in manifest['split_lock'] or manifest['split_lock'][group] != split:
            raise ValueError('Sample moved across source-group split')
        for s in sample['sources']:
            pdf_info = next(p for p in manifest['pdf_sources'] if p['course']==s['course'])
            if s['pdf_sha256'] != pdf_info['sha256']: raise ValueError('Snapshot names the wrong source PDF')
            expected = '\n\n'.join(pdfs[s['course']][p-1].get_text(sort=True).strip() for p in s.get('pages',[s['page']]))
            if s['text'] != expected: raise ValueError('Snapshot no longer matches actual PDF page text')
            for page in s.get('pages',[s['page']]):
                key=(s['course'],page)
                if key in pages and pages[key]!=split: raise ValueError('Source page leakage')
                pages[key]=split
            source_hash=hashlib.sha256(norm(s['text']).encode()).hexdigest()
            if source_hash in fingerprints and fingerprints[source_hash]!=split:
                raise ValueError('Identical source context crosses splits')
            fingerprints[source_hash]=split
        groups[group]=split
        if sample['target']['status']=='OK':
            stem=norm(sample['target']['questions'][0]['stem'])
            if stem in seen: raise ValueError('Duplicate question stem')
            seen[stem]=sample['id']
    # Flag similar text for review; do not claim semantic leakage detection.
    similarities=[]
    positive=[s for s in samples if s['target']['status']=='OK']
    for i,a in enumerate(positive):
        for b in positive[i+1:]:
            x=norm(a['target']['questions'][0]['stem']);y=norm(b['target']['questions'][0]['stem'])
            score=SequenceMatcher(None,x,y).ratio()
            if score>=.86: similarities.append({'a':a['id'],'b':b['id'],'score':round(score,3),'cross_split':a['split']!=b['split']})
    review_log=rows(workspace/'reviews.jsonl') if (workspace/'reviews.jsonl').exists() else []
    for i,entry in enumerate(review_log):
        if entry['sequence']!=i+1 or entry['previous_sha256']!=(digest(review_log[i-1]) if i else None):
            raise ValueError('Review history was rewritten or reordered')
    if any(s['cross_split'] for s in similarities): raise ValueError('Near-duplicate question crosses splits')
    return {'samples':len(samples),'splits':dict(Counter(s['split'] for s in samples)),
            'courses':dict(Counter(s['course'] for s in samples)),
            'kinds':dict(Counter(s['kind'] for s in samples)),
            'statuses':dict(Counter(s['target']['status'] for s in samples)),
            'source_groups':len(groups),'similar_stem_flags':similarities,
            'automatic_entailment_verified':False,'human_verified':False}


def export(workspace, output, human_only=False):
    workspace=Path(workspace); report=audit_workspace(workspace)
    history=rows(workspace/'reviews.jsonl') if (workspace/'reviews.jsonl').exists() else []
    latest={r['sample_id']:r for r in history}; accepted=[]; omitted=[]
    for sample in rows(workspace/'candidates.jsonl'):
        r=latest.get(sample['id'])
        if not r or r['decision']!='accept' or r['sample_sha256']!=digest(sample) or (human_only and r['origin']!='human'):
            omitted.append(sample['id']);continue
        accepted.append((sample,r))
    output=Path(output)
    if output.exists(): raise ValueError('Export directory already exists; create an immutable new export')
    output.mkdir(parents=True)
    for split in ['train','validation','test']:
        selected=[(s,r) for s,r in accepted if s['split']==split]
        write_rows(output/(split+'.messages.jsonl'),[{'messages':student_messages(s)} for s,_ in selected])
        write_rows(output/(split+'.metadata.jsonl'),[{'id':s['id'],'source_group':s['source_group'],
            'source_pages':[{'course':p['course'],'page':p['page'],'pages':p.get('pages',[p['page']]),'pdf_sha256':p['pdf_sha256']} for p in s['sources']],
            'sample_sha256':digest(s),'review_sequence':r['sequence'],'review_origin':r['origin'],
            'human_verified':r['origin']=='human','expert_verified':False,'cpt_seen_courses':True,
            'cognitive_contract':'legacy difficulty only; no quantified cognitive plan in seed pilot'} for s,r in selected])
    result={'schema':SCHEMA,'counts':dict(Counter(s['split'] for s,_ in accepted)),'omitted':omitted,
            'human_only':human_only,'human_verified':bool(accepted) and all(r['origin']=='human' for _,r in accepted),
            'expert_verified':False,'stage':'codex_reviewed_pilot_not_training_run',
            'training_started':False,'readiness':'requires tokenizer preflight and pilot evaluation before training expansion',
            'files_sha256':{p.name:sha(p) for p in output.iterdir()},'audit':report}
    write(output/'manifest.json',result)
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True)
    sub=p.add_subparsers(dest='command',required=True);sub.add_parser('audit')
    e=sub.add_parser('export');e.add_argument('--output',type=Path,required=True);e.add_argument('--human-only',action='store_true')
    r=sub.add_parser('review');r.add_argument('--id',required=True);r.add_argument('--decision',choices=['accept','reject','revise'],required=True);r.add_argument('--actor',required=True);r.add_argument('--note',required=True);r.add_argument('--origin',choices=['human','codex'],default='human')
    args=p.parse_args()
    if args.command=='audit': result=audit_workspace(args.workspace)
    elif args.command=='export': result=export(args.workspace,args.output,args.human_only)
    else: result=review(args.workspace,args.id,args.decision,args.actor,args.note,args.origin)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
