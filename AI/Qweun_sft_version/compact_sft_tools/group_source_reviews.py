"""Deduplicate identical quiz content across variants for consistent source review."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from evaluate_repair200 import CRITERIA, inspect, parse_minimal, read, review_score, samples, save, sha


def group_key(identity,value):
    # Preserve case and internal whitespace. Only option order is irrelevant:
    # the backend shuffles distractors before presentation.
    content=json.dumps([identity,value.question,value.answer,sorted(value.distractors)],ensure_ascii=False)
    return identity+'--'+hashlib.sha256(content.encode('utf-8')).hexdigest()[:12]


def prepare(dataset,split,files,dest):
    reference=samples(dataset,split);dest.mkdir(parents=True,exist_ok=True)
    named=dest/'generations';named.mkdir(exist_ok=True)
    groups={};variants={}
    old_groups=read(dest/'source_groups.json')['groups'] if (dest/'source_groups.json').exists() else {}
    for file in files:
        variant=(file.parent.name+'-' if file.parent.name in ['lr2e5','lr5e5'] else '')+file.stem
        if variant in variants:raise ValueError('Duplicate variant')
        target=named/(variant+'.json')
        if target.exists():
            if sha(target)!=sha(file):raise ValueError('Preserve different generations')
        else:shutil.copyfile(file,target)
        outputs=read(target);automatic=inspect(outputs,reference)
        save(dest/(variant+'.automatic.json'),automatic)
        review_path=dest/(variant+'.review.json')
        if review_path.exists():
            review=read(review_path)
            if review['generation_sha256']!=sha(target):raise ValueError('Existing review hash mismatch')
            prior={r['id']:r for r in review['results']}
        else:
            review=dict(generation_sha256=sha(target),split=split,
                reviewer='Codex source review; identical content grouped; not independent expert review',results=[])
            prior={}
        reviewed=[]
        for output in outputs:
            ref=reference[output['id']]
            row=dict(id=ref['id'],course=ref['course'],pages=ref['pages'],goal=ref['goal'],
                source_text=ref['source_text'],input_text=ref['input_text'],target=ref['target'],
                raw=output['raw'],refusal_justified=None,**{k:None for k in CRITERIA},reason='')
            if ref['target'] is None:
                row['refusal_justified']=True
                row['reason']='Pre-test source audit: necessary specific data absent. Source proof: '+str(ref['proof'])
            else:
                try:value=parse_minimal(output['raw'])
                except (ValueError,TypeError) as error:
                    value='INVALID'
                    row.update({k:False for k in CRITERIA})
                    row['reason']='Contract failure; semantic criteria not assessed: '+str(error)[:350]
                if value is None:
                    row.update({k:False for k in CRITERIA})
                    row['reason']='Unwarranted refusal: pre-test source audit confirms required fact in supplied text.'
                elif value!='INVALID':
                    key=group_key(ref['id'],value)
                    if key not in groups:
                        groups[key]=dict(id=ref['id'],course=ref['course'],pages=ref['pages'],goal=ref['goal'],
                            input_text=ref['input_text'],source_text=ref['source_text'],generated=value.model_dump(),
                            occurrences=[],**{k:None for k in CRITERIA},reason='')
                        if key in old_groups:
                            groups[key].update({k:old_groups[key][k] for k in [*CRITERIA,'reason']})
                    groups[key]['occurrences'].append(variant)
                    previous=prior.get(ref['id'])
                    if previous and previous['raw']!=row['raw']:raise ValueError('Existing raw output changed')
                    if previous and all(type(previous[k]) is bool for k in CRITERIA) and previous['reason'].strip():
                        current=groups[key]
                        if all(type(current[k]) is bool for k in CRITERIA) and any(current[k]!=previous[k] for k in CRITERIA):
                            raise ValueError('Conflicting judgments for identical content')
                        current.update({k:previous[k] for k in [*CRITERIA,'reason']})
                    row['source_group']=key
            reviewed.append(row)
        review['results']=reviewed;save(review_path,review)
        variants[variant]=dict(generation=str(target.resolve()),generation_sha256=sha(target),review=str(review_path.resolve()))
    save(dest/'source_groups.json',dict(split=split,expert_verified=False,groups=groups,variants=variants))
    pending={k:g for k,g in groups.items() if not all(type(g[c]) is bool for c in CRITERIA) or not g['reason'].strip()}
    print(json.dumps(dict(groups=len(groups),pending=len(pending),items={k:{n:v for n,v in g.items() if n in ['id','course','pages','goal','generated','occurrences']} for k,g in pending.items()}),ensure_ascii=False,indent=2))


def finalize(dataset,split,dest):
    reference=samples(dataset,split);audit=read(dest/'source_groups.json')
    if audit['split']!=split:raise ValueError('Wrong split')
    summaries={}
    for variant,meta in audit['variants'].items():
        if sha(Path(meta['generation']))!=meta['generation_sha256']:raise ValueError('Generation changed')
        path=Path(meta['review']);review=read(path)
        for row in review['results']:
            if 'source_group' in row:
                group=audit['groups'][row['source_group']]
                value=parse_minimal(row['raw'])
                if group_key(row['id'],value)!=row['source_group']:raise ValueError('Group mismatch')
                if not all(type(group[c]) is bool for c in CRITERIA) or not group['reason'].strip():
                    raise ValueError('Pending source review: '+row['source_group'])
                row.update({k:group[k] for k in [*CRITERIA,'reason']})
        save(path,review);summaries[variant]=review_score(review,reference)
    save(dest/'source_review_summary.json',summaries)
    print(json.dumps(summaries,ensure_ascii=False,indent=2))


def apply_decisions(dest,split,decisions_file):
    audit=read(dest/'source_groups.json')
    if audit['split']!=split:raise ValueError('Wrong split')
    for key,decision in read(decisions_file).items():
        if set(decision)!={*CRITERIA,'reason'} or not all(type(decision[c]) is bool for c in CRITERIA) or not decision['reason'].strip():
            raise ValueError('Incomplete source decision: '+key)
        group=audit['groups'][key]
        if all(type(group[c]) is bool for c in CRITERIA) and any(group[c]!=decision[c] for c in CRITERIA):
            raise ValueError('Preserve previous completed decision: '+key)
        group.update(decision)
    save(dest/'source_groups.json',audit)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--split',choices=['validation','test'],required=True)
    p.add_argument('--dest',type=Path,required=True);p.add_argument('--mode',choices=['prepare','apply','finalize'],required=True)
    p.add_argument('--files',type=Path,nargs='*')
    p.add_argument('--decisions',type=Path)
    args=p.parse_args()
    if args.mode=='prepare':prepare(args.dataset,args.split,args.files,args.dest)
    elif args.mode=='apply':apply_decisions(args.dest,args.split,args.decisions)
    else:finalize(args.dataset,args.split,args.dest)
