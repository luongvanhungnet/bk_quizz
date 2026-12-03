"""Plan new authoring work only; these work orders are never training examples."""
import argparse
from collections import Counter
from pathlib import Path
from core import *

def plan(workspace,target):
    workspace=Path(workspace);audit_workspace(workspace)
    current=rows(workspace/'candidates.jsonl');have=Counter(s['kind'] for s in current)
    if target not in [200,1000]:raise ValueError('Supported milestones: 200 or 1000')
    wanted=({'standard':100,'distinction':40,'application':30,'insufficient':30} if target==200 else
            {'standard':500,'distinction':200,'application':150,'insufficient':150})
    orders=[]
    for kind,total in wanted.items():
        if have[kind]>total:raise ValueError('Existing mixture already exceeds target quota')
        for i in range(total-have[kind]):
            orders.append({'work_order_id':f'S{target}-{kind}-{i+1:04d}','kind':kind,
             'status':'AWAITING_SOURCE_FACT_AND_SPLIT_ASSIGNMENT','training_example':False,
             'requirements':['curate a distinct source-supported fact, not a superficial paraphrase',
                'assign source_group and split before teacher sees the job; preserve split_lock',
                'include realistic RAG noise and keep all facts necessary for the correct answer',
                'write gold fact and conditions before quiz; verify each option separately',
                'for stage 200 add explicit cognitive-plan examples and validate their honest profiles',
                'generate only final compact answer in student target; keep option proofs in audit metadata',
                'use source-based critic and answer-hidden packet; record reviewer provenance honestly']})
    folder=workspace/'planning';folder.mkdir(exist_ok=True)
    path=folder/(str(target)+'.work-orders.jsonl')
    if path.exists():raise ValueError('Plan already exists; do not overwrite assigned work')
    write_rows(path,orders)
    result={'target_total':target,'existing_samples':len(current),'work_orders':len(orders),
            'remaining_mixture':dict(Counter(x['kind'] for x in orders)),'new_training_examples_created':0,
            'test_groups_locked':read(workspace/'split_lock.json'),'training_started':False}
    write(folder/(str(target)+'.plan.json'),result)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--target',type=int,required=True);a=p.parse_args()
    print(canonical(plan(a.workspace,a.target)))
