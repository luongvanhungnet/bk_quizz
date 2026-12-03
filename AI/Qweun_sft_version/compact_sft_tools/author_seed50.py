"""Build an immutable, source-snapshotted 50-example Codex pilot."""
from pathlib import Path
import argparse
from collections import Counter
import fitz
from core import *
from seed_specs import SPECS

GROUPS={
 'ML-clustering':('IT3190','train'),'ML-basics':('IT3190','train'),'ML-kdd':('IT3190','test'),'ML-outliers':('IT3190','train'),'ML-preprocessing':('IT3190','train'),
 'ML-model-selection':('IT3190','validation'),'ML-discretization':('IT3190','train'),
 'DL-convolution':('IT4653','train'),'DL-initialization':('IT4653','train'),'DL-activations':('IT4653','train'),'DL-preprocessing':('IT4653','train'),
 'DL-batch-normalization':('IT4653','validation'),'DL-optimization':('IT4653','train'),
 'DL-pytorch':('IT4653','train'),'DL-deployment':('IT4653','test'),
 'CC-language-processors':('IT3323','train'),'CC-lexical':('IT3323','train'),
 'CC-syntax':('IT3323','train'),'CC-grammar':('IT3323','train'),'CC-types-attributes':('IT3323','train'),'CC-attributes':('IT3323','test')}


def build(workspace):
    workspace=Path(workspace)
    if workspace.exists() and any(workspace.iterdir()): raise ValueError('Workspace already contains artifacts; do not overwrite')
    expected={'standard':25,'distinction':10,'application':8,'insufficient':7}
    assert dict(Counter(s['kind'] for s in SPECS))==expected
    assert len(SPECS)==50
    workspace.mkdir(parents=True,exist_ok=True)
    documents={};pdf_sources=[]
    for course in ['IT3190','IT4653','IT3323']:
        path=next(Path('D:/bk_quizz_data/slide_processed/pdf').glob(course+'-*.pdf'))
        documents[course]=fitz.open(path)
        pdf_sources.append({'course':course,'path':str(path),'sha256':sha(path),'pages':len(documents[course])})
    pdf_hash={s['course']:s['sha256'] for s in pdf_sources}
    candidates=[];answer_number=0
    for i,spec in enumerate(SPECS,1):
        course,split=GROUPS[spec['group']]
        sources=[{'id':'S1','course':course,'page':spec['pages'][0], 'pages':spec['pages'],
                  'pdf_sha256':pdf_hash[course],
                  'text':'\n\n'.join(documents[course][page-1].get_text(sort=True).strip() for page in spec['pages'])}]
        if not all(has_quiz_content(s['text']) for s in sources):
            raise ValueError('Unreachable title-only source: '+str(spec['pages']))
        mapping,context=evidence_cards({s['id']:s['text'] for s in sources},4096)
        evidence=[{'id':key,'source_id':source,'text':quote} for key,(source,quote) in mapping.items()]
        target_ids=list(mapping)[:3]
        message=('Tạo 1 câu trắc nghiệm có đáp án xác định được kết quả cụ thể của yêu cầu sau: ' if spec['kind']=='insufficient' else 'Tạo 1 câu hỏi mức EASY hoặc MEDIUM theo mục tiêu sau: ')+spec['goal']+'\n<context>\n'+context+'\n</context>'
        sample={'schema':SCHEMA,'id':f'CQ50-{i:03d}','course':course,'source_group':spec['group'],
                'split':split,'kind':spec['kind'],'learning_goal':spec['goal'],'sources':sources,'evidence':evidence,
                'input_message':message,'author':'Codex in current user-authorized conversation',
                'human_verified':False,'expert_verified':False,'cpt_seen_courses':True,
                'cognitive_contract':'compact legacy difficulty; quantified cognitive plan deferred to the 200-sample stage'}
        if spec['kind']=='insufficient':
            target={'status':'INSUFFICIENT_EVIDENCE','questions':[],'reason':spec['missing']}
            verification={'missing_information':spec['missing'],
                          'scope_check':'Nguồn không cung cấp dữ kiện hoặc cấu trúc cụ thể mà yêu cầu cần xác định.'}
        else:
            desired=answer_number%4;answer_number+=1
            alternatives=[(spec['correct'],spec['explanation'])]+spec['wrongs']
            alternatives=alternatives[-desired:]+alternatives[:-desired] if desired else alternatives
            answer=next(j for j,o in enumerate(alternatives) if o[0]==spec['correct'])
            target={'status':'OK','questions':[{'stem':spec['stem'],'options':[o[0] for o in alternatives],
                    'answer_index':answer,'explanation':spec['explanation'],'evidence_ids':target_ids}], 'reason':None}
            verification={'gold_fact':spec['explanation'],'conditions':spec['stem'],
                          'options':[{'index':j,'option_text':text,
                                      'verdict':'SUPPORTED' if j==answer else 'REFUTED_UNDER_CONDITIONS',
                                      'reason':reason,'evidence_ids':target_ids} for j,(text,reason) in enumerate(alternatives)],
                          'scope_check':'Stem giới hạn theo nguồn hoặc tình huống nêu rõ, không suy ra tính chất mạnh hơn nguồn.',
                          'uniqueness_check':'Codex đối chiếu: đáp án được hỗ trợ; ba lựa chọn còn lại không trả lời đúng stem trong điều kiện đã nêu.',
                          'independent_blind_review':False,'semantic_entailment_automatically_proven':False}
        sample.update(target=target,verification=verification)
        audit_sample(sample);candidates.append(sample)
    assert dict(Counter(s['split'] for s in candidates))=={'train':40,'validation':5,'test':5}
    write_rows(workspace/'candidates.jsonl',candidates)
    write(workspace/'source_inventory.json',pdf_sources)
    write(workspace/'split_lock.json',{key:v[1] for key,v in GROUPS.items()})
    write(workspace/'author_specs.json',SPECS)
    plan={'seed':{'total':50,'splits':{'train':40,'validation':5,'test':5},'kinds':expected},
          'stage_200':{'total':200,'kinds':{'standard':100,'distinction':40,'application':30,'insufficient':30},
                       'requirements':['keep current heldout groups fixed','add quantified cognitive-plan examples with honest source-based profiles and application checks',
                                       'tokenizer preflight without truncation','review distractor plausibility before expansion','train 150-200 reviewed examples and compare on untouched evaluation set']},
          'stage_1000':{'total':1000,'kinds':{'standard':500,'distinction':200,'application':150,'insufficient':150},
                        'requirements':['grow distinct knowledge/source groups, not paraphrase inflation','use student errors from development, not final test',
                                        'compare base and CPT continuation with same runtime','measure factual correctness, unique answer and grounded explanation independently of schema']},
          'training_started':False,
          'previous_nine':'development/regression already used for diagnosis; not an unbiased final test',
          'test_scope':'heldout knowledge groups within CPT-seen PDFs, not unseen-document generalization'}
    write(workspace/'expansion_plan.json',plan)
    names=['candidates.jsonl','source_inventory.json','split_lock.json','author_specs.json','expansion_plan.json']
    manifest={'schema':SCHEMA,'split_lock':read(workspace/'split_lock.json'),'pdf_sources':pdf_sources,
              'locked_files_sha256':{name:sha(workspace/name) for name in names},
              'runtime_files_sha256':{'compact_quiz.py':sha(REPO/'rag-service/app/services/compact_quiz.py')},
              'human_verified':False,'expert_verified':False,'status':'codex_authored_source_checked_pilot',
              'group_policy':'knowledge groups locked; all variants of a source page stay in its split',
              'known_limit':'PDFs already seen in CPT; small group holdout does not measure unseen-document transfer'}
    write(workspace/'manifest.json',manifest)
    report=audit_workspace(workspace);write(workspace/'audit_report.json',report)
    return workspace

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);args=p.parse_args()
    print(build(args.workspace))
