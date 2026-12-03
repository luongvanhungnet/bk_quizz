"""Review packets omit the answer; comparisons measure agreement, not expert truth."""
import argparse,random
from pathlib import Path
from core import *

def packets(workspace):
    workspace=Path(workspace);audit_workspace(workspace)
    samples=rows(workspace/'candidates.jsonl');blind=[];keys=[];lines=['# Bộ 50 mẫu – nguồn và kiểm chứng từng lựa chọn','',
      'Tác giả và người đối chiếu hiện tại: Codex. Chưa có xác nhận của người dùng hoặc chuyên gia độc lập.','']
    for s in samples:
        sid=s['id'];target=s['target'];lines+=['## '+sid+' · '+s['course']+' · '+s['split'],'', '**Mục tiêu:** '+s['learning_goal'],'']
        packet={'id':sid,'source_group':s['source_group'],'split':s['split'],'request':s['input_message'],
                'evidence':s['evidence'],'sample_sha256':digest(s)}
        if target['status']=='OK':
            q=target['questions'][0];order=list(range(4));random.Random(sid).shuffle(order)
            packet.update(stem=q['stem'],options=[{'label':chr(65+i),'text':q['options'][j]} for i,j in enumerate(order)])
            gold=chr(65+order.index(q['answer_index']))
            lines+=['**Câu hỏi:** '+q['stem'],'']
            for check in s['verification']['options']:
                i=check['index'];lines += [f'{chr(65+i)}. '+check['option_text']+(' **[đáp án tác giả]**' if i==q['answer_index'] else ''),
                                          '   - Đối chiếu: '+check['reason']]
            lines+=['','**Giải thích cho người học:** '+q['explanation'],'']
        else:
            packet.update(stem=None,options=[]);gold='INSUFFICIENT_EVIDENCE'
            lines+=['**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE','',target['reason'],'']
        packet['packet_sha256']=digest(packet)
        blind.append(packet);keys.append({'id':sid,'packet_sha256':packet['packet_sha256'],'expected':gold,'sample_sha256':digest(s)})
        lines+=['**Bằng chứng được gửi cho model:**','']
        for e in s['evidence']:
            lines+=['- '+e['id']+' / '+e['source_id'],'','```text',e['text'],'```','']
    write_rows(workspace/'blind-packet.jsonl',blind);write(workspace/'blind-key.json',keys)
    (workspace/'REVIEW_PACKET.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    inputs={split:[{'id':s['id'],'messages':student_messages(s)[:-1],'source_group':s['source_group']} for s in samples if s['split']==split] for split in ['validation','test']}
    for split,items in inputs.items():write_rows(workspace/(split+'.evaluation-inputs.jsonl'),items)
    write(workspace/'evaluation_protocol.json',{'untouched_test_size':5,'validation_size':5,'original_nine':'development/regression, not unbiased test',
       'metrics':['valid output contract','factual correctness','exactly one semantically correct option','supported explanation','appropriate refusal','distractor plausibility'],
       'same_runtime_for_before_after':True,'answer_agreement_is_not_expert_accuracy':True,
       'dataset_inference_contract':'one-question compact legacy-difficulty request, no quantified cognitive plan',
       'sample_sha256':{s['id']:digest(s) for s in samples},'human_or_independent_reviews_completed':0})
    return {'packets':len(blind),'answers_visible_in_packet':False}


def score(workspace,responses):
    workspace=Path(workspace);keys={x['id']:x for x in read(workspace/'blind-key.json')}
    seen=set();results=[]
    for response in rows(responses):
        sid=response['id']
        if sid not in keys or sid in seen:raise ValueError('Unknown or duplicate review ID')
        if response.get('packet_sha256')!=keys[sid]['packet_sha256']:raise ValueError('Review belongs to another packet revision')
        if response.get('origin') not in ['human','model','codex']:raise ValueError('Reviewer provenance required')
        if not response.get('reviewer'):raise ValueError('Reviewer identity required')
        choice=response['choice']
        if choice not in ['A','B','C','D','INSUFFICIENT_EVIDENCE','AMBIGUOUS']:raise ValueError('Invalid reviewer choice')
        seen.add(sid);results.append({'id':sid,'reference_agreement':choice==keys[sid]['expected'],'choice':choice,
                                    'reviewer':response['reviewer'],'origin':response['origin']})
    return {'reviewed':len(results),'missing':sorted(set(keys)-seen),'agreement':sum(x['reference_agreement'] for x in results),
            'results':results,'expert_accuracy_claimed':False,'automatic_acceptance':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--responses',type=Path);a=p.parse_args()
    print(canonical(score(a.workspace,a.responses) if a.responses else packets(a.workspace)))
