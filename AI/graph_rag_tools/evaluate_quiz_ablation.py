"""Condition-hidden source packets and paired, page-cluster-aware analysis."""
import argparse
import collections
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'rag-service'))
from app.services.minimal_quiz import parse_minimal
RUN=ROOT/'AI/graph_rag_runs/quiz_ablation_sft17b_20261102'
ARMS=['text','graph_auto','graph_reviewed','text_graph_auto']
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def mcnemar(wins,losses):
    n=wins+losses
    return min(1.0,2*sum(math.comb(n,i) for i in range(min(wins,losses)+1))/2**n) if n else 1.0

def cluster_p(differences):
    observed=abs(sum(differences))
    return sum(abs(sum(s*d for s,d in zip(signs,differences)))>=observed for signs in itertools.product([-1,1],repeat=len(differences)))/2**len(differences)

def prepare(run):
    assert not (run/'blind_packet.json').exists(),'Preserve existing packet'
    refs={r['id']:r for r in read(run/'reference_private.json')};out=run/'returned/results';groups={};mapping={}
    for arm in ARMS:
        outputs=read(out/(arm+'.json'));assert {r['id'] for r in outputs}==set(refs)
        for row in outputs:
            try:value=parse_minimal(row['raw'])
            except (ValueError,TypeError):continue
            if value is None:continue
            # Preserve question and exact option wording, merge only identical content for this task.
            signature=digest([row['id'],value.question,sorted([value.answer,*value.distractors])])
            if signature not in groups:
                options=[value.answer,*value.distractors];random.Random(int(signature[:8],16)).shuffle(options)
                groups[signature]=dict(task_id=row['id'],goal=refs[row['id']]['goal'],source=refs[row['id']]['source'],question=value.question,
                    options=dict(zip('ABCD',options)),scope_correct=None,correct_choices=None,wrong_options_plausible=None,reason='')
            mapping[arm+'|'+row['id']]=dict(signature=signature,model_answer=value.answer)
    keys=list(groups);random.Random(8801).shuffle(keys);packet=[];private={}
    for i,key in enumerate(keys):
        row=dict(groups[key],packet_id=f'B{i+1:03}');row['content_sha256']=digest({k:v for k,v in row.items() if k not in ['scope_correct','correct_choices','wrong_options_plausible','reason']})
        packet.append(row);private[key]=row['packet_id']
    for item in mapping.values():item['packet_id']=private[item.pop('signature')]
    save(run/'blind_packet.json',dict(reviewer='Codex source review; condition names and model key hidden in packet; not independent expert or guaranteed blinded',items=packet))
    save(run/'blind_key_private.json',mapping)
    print('PACKETS',len(packet),'OCCURRENCES',len(mapping))

def finalize(run):
    cloud=run/'returned';out=cloud/'results';manifest=read(cloud/'manifest.json')
    assert sha(cloud/'manifest.json')==sha(run/'input/manifest.json')
    for name,value in manifest['files'].items():
        # Returned archive omits large adapter/tokenizer; verify against frozen local input.
        assert sha(run/'input'/name)==value,name
        if (cloud/name).exists():assert sha(cloud/name)==value,name
    assert sha(run/'reference_private.json')==manifest['private_reference_sha256']
    graph=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
    assert sha(graph/'input/manifest.json')==manifest['graph_source_manifest_sha256']
    assert sha(graph/'returned/results/relations_raw.json')==manifest['graph_raw_sha256']
    assert sha(graph/'reviews.json')==manifest['graph_review_sha256']
    assert sha(graph/'export/relations_reviewed.jsonl')==manifest['graph_reviewed_sha256']
    refs={r['id']:r for r in read(run/'reference_private.json')};tasks=read(cloud/'tasks.json');assert len(tasks)==24
    completed=read(out/'completed.json');config=read(out/'config.json');assert completed['tasks']==24 and completed['outputs']==96
    assert sha(out/'config.json')==completed['config_sha256'] and config['manifest_sha256']==sha(cloud/'manifest.json')
    assert config['adapter_sha256']==manifest['files']['adapter/adapter_model.safetensors']
    assert config['runtime_sha256']==sha(cloud/'quiz_ablation_runtime.py')
    assert config['chat_template_sha256']==manifest['files']['tokenizer/chat_template.jinja']
    assert config['answer_seeds_supplied'] is False and config['retries']==0
    contexts=read(cloud/'contexts.json');records={t['id']:read(out/(t['id']+'.json')) for t in tasks}
    auto=[r for r in read(graph/'returned/results/relations_raw.json') if r['evidence_valid']]
    curated=[json.loads(s) for s in (graph/'export/relations_reviewed.jsonl').read_text(encoding='utf8').splitlines()]
    for c in read(cloud/'sources.json'):
        def text(rows):return '\n'.join(f"{r['node_1']['name']} | {r['relationship']} | {r['node_2']['name']}" for r in rows if r['metadata']['chunk_id']==c['id'])
        original='\n'.join(' '.join(l.split()) for l in c['text'].splitlines() if l.strip())
        assert contexts[c['id']]==dict(text=original,graph_auto=text(auto),graph_reviewed=text(curated),text_graph_auto=original+'\n\nQuan hệ trích xuất:\n'+text(auto))
        assert all(refs[t['id']]['source']==c['text'] for t in tasks if t['chunk_id']==c['id'])
    packets=read(run/'blind_packet.json');by_id={p['packet_id']:p for p in packets['items']};keys=read(run/'blind_key_private.json')
    for p in by_id.values():
        payload={k:v for k,v in p.items() if k not in ['scope_correct','correct_choices','wrong_options_plausible','reason','content_sha256']}
        assert digest(payload)==p['content_sha256']
        assert type(p['scope_correct']) is bool and type(p['wrong_options_plausible']) is bool
        assert type(p['correct_choices']) is list and len(set(p['correct_choices']))==len(p['correct_choices']) and set(p['correct_choices'])<=set('ABCD') and p['reason'].strip()
        assert p['source']==refs[p['task_id']]['source'] and p['goal']==refs[p['task_id']]['goal']
    scores={};summary={}
    for arm in ARMS:
        outputs=read(out/(arm+'.json'));assert completed['variant_sha256'][arm]==sha(out/(arm+'.json'))
        scores[arm]={};valid=json_valid=emitted=quality=core=null_neg=nonemit_pos=caps=tokens=inputs=0
        for row in outputs:
            identity=row['id'];ref=refs[identity];stored=records[identity]['outputs'][arm]
            assert row['raw']==stored['raw'] and stored['context_sha256']==hashlib.sha256(contexts[ref['chunk_id']][arm].encode()).hexdigest()
            caps+=stored['hit_token_cap'];tokens+=stored['new_tokens'];inputs+=stored['input_tokens']
            try:json.loads(row['raw']);json_valid+=1
            except (ValueError,TypeError):pass
            try:value=parse_minimal(row['raw']);ok=True
            except (ValueError,TypeError):value=None;ok=False
            valid+=ok;emitted+=value is not None;good=core_good=False;reason='invalid JSON/schema' if not ok else 'null'
            if value is not None:
                key=keys[arm+'|'+identity];p=by_id[key['packet_id']]
                assert p['question']==value.question and sorted(p['options'].values())==sorted([value.answer,*value.distractors]) and key['model_answer']==value.answer
                chosen=next(letter for letter,text in p['options'].items() if text==value.answer)
                core_good=p['scope_correct'] and chosen in p['correct_choices']
                good=core_good and p['correct_choices']==[chosen] and p['wrong_options_plausible']
                reason=p['reason']
            if ref['expected_supported']:
                quality+=good;core+=core_good;nonemit_pos+=value is None
            else:null_neg+=ok and value is None
            scores[arm][identity]=dict(quality=good,core=core_good,emitted=value is not None,codec_valid=ok,reason=reason)
        summary[arm]=dict(source_answerable=18,source_insufficient=6,json_syntax_valid=json_valid,codec_valid=valid,emitted_mcq=emitted,quality_mcq=quality,core_correct=core,
            correct_llm_null=null_neg,nonemission_on_answerable=nonemit_pos,token_cap_hits=caps,generated_tokens=tokens,input_tokens=inputs)
    positive=[i for i,r in refs.items() if r['expected_supported']];comparisons={}
    for arm in ARMS[1:]:
        wins=[i for i in positive if scores[arm][i]['quality'] and not scores['text'][i]['quality']]
        losses=[i for i in positive if not scores[arm][i]['quality'] and scores['text'][i]['quality']]
        page_delta={c:sum(int(scores[arm][i]['quality'])-int(scores['text'][i]['quality']) for i in positive if refs[i]['chunk_id']==c) for c in contexts}
        document_delta={course:sum(int(scores[arm][i]['quality'])-int(scores['text'][i]['quality']) for i in positive if refs[i]['metadata']['course']==course) for course in sorted({r['metadata']['course'] for r in refs.values()})}
        comparisons[arm]=dict(wins=wins,losses=losses,net=len(wins)-len(losses),difference_percentage_points=100*(len(wins)-len(losses))/18,
            paired_mcnemar_p=mcnemar(len(wins),len(losses)),page_cluster_differences=page_delta,cluster_signflip_p=cluster_p(list(page_delta.values())),
            document_cluster_differences=document_delta,document_sensitivity_p=cluster_p(list(document_delta.values())),primary=arm=='graph_reviewed')
    primary=comparisons['graph_reviewed'];supported=primary['net']>0 and primary['cluster_signflip_p']<0.05
    result=dict(model=config['model'],adapter_sha256=config['adapter_sha256'],metrics=summary,comparisons=comparisons,
        primary_pilot_improvement_supported=supported,total_batch_generate_seconds=sum(r['batch_seconds'] for r in records.values()),
        reviewer=packets['reviewer'],limitations=read(cloud/'analysis_plan.json')['limitations'],full_system_improvement_proven=False,serving_changed=False)
    save(run/'EVALUATION.json',result);save(run/'paired_decisions.json',scores)
    lines=['# Graph Maker có cải thiện chất lượng MCQ?','',
        'Đối chứng cùng Qwen3-1.7B + adapter SFT checkpoint-25 đã chọn, 24 mục tiêu khóa trước khi sinh; không cấp đáp án. Bốn điều kiện cùng prompt/chat template, greedy, NF4 FP16, LMFE, 384 token, không retry. 18 mục tiêu có căn cứ ở nguồn đầy đủ và 6 mục tiêu thiếu số liệu. Mỗi điều kiện đều gọi LLM cho mọi mục tiêu.','',
        '| Ngữ cảnh | MCQ đạt 4 tiêu chí /18 | Đúng cốt lõi /18 | Null đúng /6 | Không xuất trên yêu cầu có căn cứ /18 | JSON/schema hợp lệ /24 |',
        '|---|---:|---:|---:|---:|---:|']
    for arm,m in summary.items():lines.append(f"| {arm} | {m['quality_mcq']} | {m['core_correct']} | {m['correct_llm_null']} | {m['nonemission_on_answerable']} | {m['codec_valid']} |")
    lines += ['','text = native text gốc chuẩn hóa khoảng trắng. graph_auto = 23 quan hệ khớp quote, chưa lọc ngữ nghĩa. graph_reviewed = 19 quan hệ do Codex đối chiếu/lọc. text_graph_auto = văn bản gốc cộng quan hệ tự động. Không coi phần duyệt Codex là khả năng tự động của Graph Maker.','',
        '## So sánh cặp với text','', '| Điều kiện | Sai→đúng | Đúng→sai | Chênh lệch điểm % | McNemar p (mô tả) | p theo 6 trang | p nhạy cảm theo 3 PDF |','|---|---:|---:|---:|---:|---:|---:|']
    for arm,c in comparisons.items():lines.append(f"| {arm} | {len(c['wins'])} | {len(c['losses'])} | {c['difference_percentage_points']:.1f} | {c['paired_mcnemar_p']:.4f} | {c['cluster_signflip_p']:.4f} | {c['document_sensitivity_p']:.4f} |")
    lines += ['', 'So sánh chính được khóa là graph_reviewed với text; hai điều kiện còn lại là thăm dò, không chọn nhánh tốt nhất rồi gọi là kiểm định chính. Các mục tiêu cùng trang tương quan, vì vậy p McNemar chỉ mô tả; phép sign-flip dùng sáu trang làm cụm.','',
        'Độ nhạy theo ba PDF được bổ sung sau khi bắt đầu sinh nhưng trước khi mở mapping điều kiện. Ba PDF là quá ít để đạt p hai phía dưới 0,05 bằng phép sign-flip này (nhỏ nhất 0,25). Pilot không chứng minh được lợi ích tổng quát giữa các tài liệu bằng kiểm định đó. Giữ nguyên kế hoạch chính và không tăng cỡ mẫu bằng cách đếm lại các câu cùng nguồn.','',
        ('Kết quả chính cho thấy tăng trên pilot với p cụm < 0,05; vẫn chưa chứng minh tổng quát hóa hoặc cải thiện hệ thống đầy đủ.' if supported else 'Kết quả chưa đủ để chứng minh cải thiện ở so sánh chính trên pilot.'),'',
        f"Tổng thời gian generate cho cả 96 đầu ra: {result['total_batch_generate_seconds']:.1f} giây, chưa tính tải/nạp model và 250,6 giây trích graph trước đó. Bốn điều kiện chạy chung batch mỗi mục tiêu, không suy diễn latency riêng mỗi nhánh từ thời gian batch. Chi phí token được lưu ở EVALUATION.json.",'',
        '## Giới hạn và cách chấm','',
        'Packet che tên điều kiện và key đáp án model, đảo lựa chọn và gộp đầu ra giống nhau để chấm nhất quán. Reviewer Codex đã biết bối cảnh dự án nên không tuyên bố chấm mù tuyệt đối hoặc có chuyên gia độc lập. Reviewer chọn mọi lựa chọn có căn cứ trong nguồn; chỉ đạt khi đúng mục tiêu, đúng duy nhất key model và nhiễu hợp lý. Null ở mục tiêu có căn cứ trong nguồn gốc là thất bại coverage đầu-cuối; có thể là từ chối hợp lý sau khi graph đã làm mất thông tin.','']
    lines += ['- '+s for s in result['limitations']]
    lines += ['','Không có đối chứng bản tóm tắt văn xuôi giữ cùng tập facts, nên chưa tách lợi ích cấu trúc graph khỏi chọn lọc/làm sạch nguồn. SFT này chưa được huấn luyện riêng cho định dạng quan hệ; khác biệt có thể bao gồm tác động đổi định dạng đầu vào.']
    lines += ['','Không đánh giá giải thích/citation do hợp đồng minimal-v1 không sinh các trường đó; không tự động thay model hoặc RAG phục vụ. Muốn kết luận rộng hơn cần tài liệu mới, nhiều cụm trang hơn và reviewer chuyên môn độc lập.','',
        '[Kế hoạch đã khóa](ANALYSIS_PLAN.json) · [Packet chấm nguồn](blind_packet.json) · [Đối chiếu từng cặp](paired_decisions.json) · [Số liệu](EVALUATION.json) · [Notebook](quiz_ablation_colab.ipynb)']
    (run/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    state=read(run/'STATE.json');state.update(status='complete',generation_complete=True,source_review_complete=True,evaluation_sha256=sha(run/'EVALUATION.json'));save(run/'STATE.json',state)
    print(json.dumps(result,ensure_ascii=True,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=RUN);p.add_argument('--mode',choices=['prepare','finalize'],required=True);a=p.parse_args()
    prepare(a.run) if a.mode=='prepare' else finalize(a.run)
