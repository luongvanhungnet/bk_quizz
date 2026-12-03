"""Source/key-hidden review and paired analysis of the frozen Colab experiment."""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'AI/graph_rag_runs/multi_examiner_qwen8b_20261102'
sys.path.insert(0,str(ROOT/'rag-service'))
from app.services.minimal_quiz import parse_minimal
from evaluate_quiz_ablation import mcnemar,cluster_p
ARMS=['direct_source','enriched_one_shot','multi_candidate','multi_accepted']
LEVELS=['remember_understand','apply','analyze','evaluate','design_selection','create','unclassifiable']
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def content(p):return {k:p[k] for k in ['task_id','goal','target_bloom','source','question','options']}
def parse(raw):
    try:return parse_minimal(raw),True
    except (ValueError,TypeError):return None,False
def native(task,sources):return '\n\n'.join(f"[{c}]\n{sources[c]['text']}" for c in task['chunk_ids'])

def prepare(run):
    assert not (run/'blind_packet.json').exists(),'Preserve existing reviews'
    cloud=run/'returned';tasks={t['id']:t for t in read(cloud/'tasks.json')};sources={s['id']:s for s in read(cloud/'sources.json')}
    groups={};mapping={}
    for arm in ARMS:
        outputs=read(cloud/'results'/(arm+'.json'));assert len(outputs)==33
        for row in outputs:
            value,ok=parse(row['raw'])
            if not ok or value is None:continue
            signature=digest([row['id'],value.question,sorted([value.answer,*value.distractors])])
            if signature not in groups:
                task=tasks[row['id']];opts=[value.answer,*value.distractors];random.Random(int(signature[:8],16)).shuffle(opts)
                groups[signature]=dict(task_id=row['id'],goal=task['goal'],target_bloom=task['bloom'],source=native(task,sources),
                    question=value.question,options=dict(zip('ABCD',opts)),scope_correct=None,correct_choices=None,wrong_options_plausible=None,actual_bloom=None,reason='')
            mapping[arm+'|'+row['id']]=dict(signature=signature,model_answer=value.answer)
    order=list(groups);random.Random(220611).shuffle(order);items=[];ids={}
    for i,sig in enumerate(order):
        row=dict(groups[sig],packet_id=f'M{i+1:03}');row['content_sha256']=digest(content(row));items.append(row);ids[sig]=row['packet_id']
    for key in mapping.values():key['packet_id']=ids[key.pop('signature')]
    save(run/'blind_packet.json',dict(reviewer='Codex source review; condition labels and model key hidden, not independent expert or guaranteed blinded',items=items))
    save(run/'blind_key_private.json',mapping)
    print('SOURCE_GROUPS',len(items),'OUTPUT_OCCURRENCES',len(mapping))

def finalize(run):
    cloud=run/'returned';out=cloud/'results';manifest=read(cloud/'manifest.json')
    assert sha(cloud/'manifest.json')==sha(run/'input/manifest.json')
    for name,value in manifest['files'].items():assert sha(cloud/name)==sha(run/'input'/name)==value,name
    assert sha(run/'reference_private.json')==manifest['private_reference_sha256']
    old=ROOT/'AI/graph_rag_runs/quiz_ablation_sft17b_20261102';graph=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
    assert sha(old/'input/manifest.json')==manifest['previous_input_manifest_sha256']
    assert sha(graph/'export/relations_reviewed.jsonl')==manifest['graph_reviewed_sha256']
    completed=read(out/'completed.json');config=read(out/'config.json')
    assert completed['tasks']==33 and completed['outputs']==132 and sha(out/'config.json')==completed['config_sha256']
    assert config['model']=='Qwen/Qwen3-8B' and config['revision']=='b968826d9c46dd6066d109eabc6255188de91218'
    assert config['runtime_sha256']==sha(cloud/'multi_examiner_runtime.py') and config['manifest_sha256']==sha(cloud/'manifest.json')
    assert not config['answer_seeds_supplied'] and config['automatic_retries']==0 and config['max_revision_rounds']==1
    assert config['domain_corpus_sha256']==sha(cloud/'domain_corpus/corpus.json')
    corpus={r['id']:r for r in read(cloud/'domain_corpus/corpus.json')}
    for r in corpus.values():assert hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256']
    for entry in read(cloud/'domain_corpus/fetch_ledger.json'):
        if entry['status']=='downloaded_and_indexed':assert sha(cloud/'domain_corpus'/(entry['id']+'.pdf'))==entry['raw_sha256']
    tasks={t['id']:t for t in read(cloud/'tasks.json')};refs={r['id']:r for r in read(run/'reference_private.json')}
    sources={r['id']:r for r in read(cloud/'sources.json')};records={i:read(out/(i+'.json')) for i in tasks}
    packet=read(run/'blind_packet.json');items={p['packet_id']:p for p in packet['items']};keys=read(run/'blind_key_private.json')
    for p in items.values():
        assert digest(content(p))==p['content_sha256']
        assert p['goal']==tasks[p['task_id']]['goal'] and p['source']==native(tasks[p['task_id']],sources)
        assert type(p['scope_correct']) is bool and type(p['wrong_options_plausible']) is bool
        assert isinstance(p['correct_choices'],list) and len(set(p['correct_choices']))==len(p['correct_choices']) and set(p['correct_choices'])<=set('ABCD')
        assert p['actual_bloom'] in LEVELS and p['reason'].strip()
    legacy=[i for i,t in tasks.items() if t['block']=='legacy' and refs[i]['expected_supported']]
    negative=[i for i,r in refs.items() if not r['expected_supported']]
    hots=[i for i,t in tasks.items() if t['bloom'] in ['analyze','evaluate']]
    proxy=[i for i,t in tasks.items() if t['bloom']=='create_proxy']
    assert (len(legacy),len(negative),len(hots),len(proxy))==(18,6,6,3)
    scores={};summary={};csvrows=[]
    for arm in ARMS:
        outputs=read(out/(arm+'.json'));assert sha(out/(arm+'.json'))==completed['variant_sha256'][arm]
        scores[arm]={}
        for row in outputs:
            i=row['id'];raw=row['raw'];assert raw==records[i]['outputs'][arm]
            v,ok=parse(raw);quality=core=target=False;reason='invalid JSON/schema' if not ok else 'null';actual='unclassifiable'
            if v is not None:
                key=keys[arm+'|'+i];p=items[key['packet_id']]
                assert p['question']==v.question and sorted(p['options'].values())==sorted([v.answer,*v.distractors]) and key['model_answer']==v.answer
                chosen=next(k for k,x in p['options'].items() if x==v.answer)
                core=p['scope_correct'] and chosen in p['correct_choices']
                quality=core and p['correct_choices']==[chosen] and p['wrong_options_plausible']
                actual=p['actual_bloom'];reason=p['reason'];level=tasks[i]['bloom']
                target=quality and ((level=='analyze' and actual in ['analyze','evaluate']) or (level=='evaluate' and actual=='evaluate') or
                    (level=='create_proxy' and actual in ['design_selection','evaluate']) or level=='remember_understand')
            scores[arm][i]=dict(codec_valid=ok,emitted=v is not None,llm_or_gate_null=ok and v is None,quality=quality,core=core,target_bloom_success=target,actual_bloom=actual,reason=reason)
            csvrows.append(dict(arm=arm,task_id=i,block=tasks[i]['block'],requested_bloom=tasks[i]['bloom'],source_answerable=refs[i]['expected_supported'],**scores[arm][i],raw=raw))
        ss=scores[arm]
        emitted=sum(x['emitted'] for x in ss.values());good=sum(x['quality'] for i,x in ss.items() if i not in negative)
        summary[arm]=dict(legacy_quality=sum(ss[i]['quality'] for i in legacy),legacy_core=sum(ss[i]['core'] for i in legacy),legacy_denominator=18,
            hots_quality=sum(ss[i]['quality'] for i in hots),hots_target_success=sum(ss[i]['target_bloom_success'] for i in hots),hots_denominator=6,
            design_proxy_quality=sum(ss[i]['quality'] for i in proxy),design_proxy_alignment=sum(ss[i]['target_bloom_success'] for i in proxy),design_proxy_denominator=3,
            actual_creation_proven=False,correct_llm_null=None if arm=='multi_accepted' else sum(ss[i]['llm_or_gate_null'] for i in negative),
            missing_data_denominator=6,host_or_llm_null_on_missing=sum(ss[i]['llm_or_gate_null'] for i in negative),codec_valid=sum(x['codec_valid'] for x in ss.values()),
            emitted=emitted,all_positive_quality=good,quality_precision=good/emitted if emitted else None,nonemission_positive=sum(not ss[i]['emitted'] for i in legacy+hots+proxy))
    comparisons={}
    for arm,base in [('enriched_one_shot','direct_source'),('multi_candidate','direct_source'),('multi_candidate','enriched_one_shot')]:
        wins=[i for i in legacy if scores[arm][i]['quality'] and not scores[base][i]['quality']]
        losses=[i for i in legacy if not scores[arm][i]['quality'] and scores[base][i]['quality']]
        delta=lambda ids:sum(int(scores[arm][i]['quality'])-int(scores[base][i]['quality']) for i in ids)
        pages={c:delta([i for i in legacy if c in tasks[i]['chunk_ids']]) for c in sources}
        courses={c:delta([i for i in legacy if refs[i]['metadata']['course']==c]) for c in sorted({r['metadata']['course'] for r in refs.values()})}
        comparisons[arm+'__vs__'+base]=dict(wins=wins,losses=losses,net=len(wins)-len(losses),difference_percentage_points=100*(len(wins)-len(losses))/18,
            mcnemar_descriptive_p=mcnemar(len(wins),len(losses)),page_cluster_deltas=pages,page_cluster_p=cluster_p(list(pages.values())),
            pdf_cluster_deltas=courses,pdf_cluster_sensitivity_p=cluster_p(list(courses.values())),primary=arm=='multi_candidate' and base=='direct_source')
    by_stage=collections.defaultdict(lambda:dict(calls=0,seconds=0,tokens=0,input_tokens=0,cap_hits=0))
    for r in records.values():
        assert r['status']=='complete' and r['model_calls']==len(r['stages'])
        for name,v in r['stages'].items():
            x=by_stage[name];x['calls']+=1;x['seconds']+=v['seconds'];x['tokens']+=v['new_tokens'];x['input_tokens']+=v['input_tokens'];x['cap_hits']+=v['hit_token_cap']
        for tool in r['tool_calls'].values():
            assert digest(tool['pack'])==tool['trace']['pack_sha256']
            for passage in tool['pack']['domain_search']:
                original=corpus[passage['id']]
                assert passage['text']==original['text'][:550] and passage['text_sha256']==original['text_sha256']
    assert sum(s['calls'] for s in by_stage.values())==completed['model_calls']<=264
    roles={k:v for k,v in by_stage.items() if k not in ['direct_source','enriched_one_shot']}
    cost=dict(by_stage=by_stage,total_calls=completed['model_calls'],all_generate_seconds=sum(x['seconds'] for x in by_stage.values()),
        multi_generate_seconds=sum(x['seconds'] for x in roles.values()),multi_calls=sum(x['calls'] for x in roles.values()),
        domain_fetch_ledger=read(cloud/'domain_corpus/fetch_ledger.json'))
    critic=dict(accepted=sum(r['candidate_accepted'] for r in records.values()),
        false_accept_positive=[i for i in legacy+hots+proxy if records[i]['candidate_accepted'] and not scores['multi_candidate'][i]['quality']],
        false_accept_hots=[i for i in hots if records[i]['candidate_accepted'] and not scores['multi_candidate'][i]['target_bloom_success']],
        false_reject_quality=[i for i in legacy+hots+proxy if not records[i]['candidate_accepted'] and scores['multi_candidate'][i]['quality']],
        revisions=len([r for r in records.values() if 'revision' in r['stages']]))
    primary=comparisons['multi_candidate__vs__direct_source']
    result=dict(model=config['model'],revision=config['revision'],metrics=summary,comparisons=comparisons,cost=cost,critic=critic,
        pilot_primary_improvement_supported=primary['net']>0 and primary['page_cluster_p']<.05,full_system_improvement_proven=False,
        expert_verified=False,reviewer=packet['reviewer'],runtime_released=read(run/'STATE.json').get('runtime_released',False),serving_changed=False,
        limitations=read(cloud/'analysis_plan.json')['limitations'])
    save(run/'EVALUATION.json',result);save(run/'paired_decisions.json',scores)
    with (run/'all_132_outputs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
    lines=['# Multi-Examiner áp dụng cho BKQuiz — phép thử Colab','',
        'Bản áp dụng bốn vai trò Identificador/Explorador/Fabricator/Revisor, cùng Qwen3-8B NF4 FP16 greedy, thinking tắt. Không nạp SFT/CPT hoặc cấp đáp án mẫu. 24 mục tiêu cũ (18 có căn cứ, 6 thiếu số liệu) và 9 mục tiêu mới (6 Analyze/Evaluate, 3 chọn thiết kế). Có tối đa một vòng sửa; không retry để chọn câu tốt nhất.','',
        '| Phiên bản | MCQ cũ đạt /18 | HOTS đạt MCQ /6 | HOTS đạt cả thao tác /6 | Chọn thiết kế đạt /3 | LLM null đúng /6 | Xuất MCQ /33 |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for a,m in summary.items():lines.append(f"| {a} | {m['legacy_quality']} | {m['hots_quality']} | {m['hots_target_success']} | {m['design_proxy_quality']} | {m['correct_llm_null'] if m['correct_llm_null'] is not None else '— (có host gate)'} | {m['emitted']} |")
    lines+=['','direct_source = một lần gọi, chỉ nguồn gốc. enriched_one_shot = một lần gọi với graph/Bloom/tìm kiếm chuyên ngành. multi_candidate = kết quả sau chuỗi agent và tối đa một lần sửa. multi_accepted = áp dụng gate của Revisor; đọc cùng coverage và false accept/reject, không coi mọi null do host là model từ chối đúng.','',
        '## So sánh cặp cùng model, nguồn và mục tiêu','', '| So sánh | Sai→đúng | Đúng→sai | Chênh lệch điểm % | p theo 6 trang | p nhạy cảm theo 3 PDF |','|---|---:|---:|---:|---:|---:|']
    for name,c in comparisons.items():lines.append(f"| {name} | {len(c['wins'])} | {len(c['losses'])} | {c['difference_percentage_points']:.1f} | {c['page_cluster_p']:.4f} | {c['pdf_cluster_sensitivity_p']:.4f} |")
    lines+=['',('Tín hiệu tăng đạt tiêu chí pilot ở so sánh chính; chưa chứng minh tổng quát hóa.' if result['pilot_primary_improvement_supported'] else 'Chưa đủ bằng chứng chứng minh cải thiện ở so sánh chính.'),
        'Không chọn nhánh tốt nhất sau khi xem kết quả để thay so sánh chính. Ba cụm PDF quá ít để phép sign-flip hai phía đạt p < 0,05 (nhỏ nhất 0,25). Đây không phải kiểm định hiệu quả trên giáo viên hoặc học sinh.','',
        '## Chi phí và critic','',f"Toàn bộ {cost['total_calls']} lần gọi generate: {cost['all_generate_seconds']:.1f} giây. Riêng chuỗi multi-agent: {cost['multi_calls']} lần gọi, {cost['multi_generate_seconds']:.1f} giây; chưa tính tải model/cài môi trường và tìm kiếm CPU.",
        f"Revisor chấp nhận {critic['accepted']}/33; sửa {critic['revisions']} trường hợp; false accept trên yêu cầu có căn cứ {len(critic['false_accept_positive'])}; loại nhầm câu đạt {len(critic['false_reject_quality'])}. Nhãn critic không được dùng làm nhãn đánh giá chất lượng.",'',
        '| Công đoạn | Calls | Giây generate | Token sinh | Chạm trần |','|---|---:|---:|---:|---:|']
    for name,c in by_stage.items():lines.append(f"| {name} | {c['calls']} | {c['seconds']:.1f} | {c['tokens']} | {c['cap_hits']} |")
    lines+=['','## So sánh lịch sử (không phải đối chứng cùng điều kiện)','',
        '| Lượt trước | Kết quả ghi nhận | Giới hạn so với lượt này |','|---|---|---|',
        '| Graph ablation SFT 1.7B | text/graph_auto/graph_reviewed: 1/18; text+graph: 3/18 | Cùng 24 mục tiêu/nguồn legacy, khác model và decoding LMFE |',
        '| Qwen3-8B Self-Refinement | nháp 16/24; sau hai vòng 16/24; null 0/6 | 30 mục tiêu cũ khác danh sách này; không cấp đáp án |',
        '| Qwen3-8B MCQ ba công đoạn | control 14/24; ba bước 11/24 | Được cấp đáp án kiểm chứng; 6 thiếu seed bị host chặn, không phải LLM từ chối |','',
        'Không suy ra tăng do phương pháp Multi-Examiner từ chênh lệch với model 1.7B hoặc các lượt có đáp án mẫu. Kết luận phương pháp dựa trên các so sánh cặp mới cùng 8B ở trên.','',
        '## Cách áp dụng và giới hạn','',
        'Tham khảo mô tả bốn vai trò trong [bản tác giả](https://www.preprints.org/manuscript/202503.1067), liên kết tới [bản Applied Sciences](https://doi.org/10.3390/app15105719). Trang/PDF nhà xuất bản trả 403/429 khi kiểm tra; không tuyên bố tái lập đúng code/prompts/bộ dữ liệu bản cuối. Bản BKQuiz dùng graph 19 cạnh đã được Codex duyệt từ lần trích thật trước, Bloom KB nhỏ tự biên soạn và TF-IDF trên PDF chuyên ngành tải thật trong Colab. Đây là tìm kiếm trên corpus giới hạn, không phải search engine mở.','',
        'Câu được chấm theo nguồn gốc với nhãn/key được ẩn và lựa chọn đảo; reviewer vẫn là Codex đã biết dự án, không có chuyên gia độc lập. Chấm mọi lựa chọn có thể đúng, kể cả đồng nghĩa/bao hàm. Chất lượng MCQ, actual Bloom và key đúng là các tiêu chí riêng. Các câu chọn thiết kế có sẵn không chứng minh Bloom Create hoặc sáng tạo của người học.','',
        'Không tái lập thang Likert sáu chiều hoặc đánh giá của 30 giáo viên trong bài báo. Chưa đo độ đa dạng ngân hàng câu hỏi qua nhiều seeds hoặc hiệu quả học tập; không dùng pilot để khẳng định các chỉ số đó.','']
    lines+=['- '+x for x in result['limitations']]
    lines+=['',f"Runtime đã được giải phóng trước khi chấm local: {result['runtime_released']}. Không thay model phục vụ hoặc RAG.",'',
        '[Dữ liệu và thống kê](EVALUATION.json) · [Tất cả 132 đầu ra](all_132_outputs.csv) · [Packet chấm nguồn](blind_packet.json) · [Quyết định từng cặp](paired_decisions.json) · [Kế hoạch khóa trước](ANALYSIS_PLAN.json)']
    (run/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    state=read(run/'STATE.json');state.update(status='complete',generation_complete=True,source_review_complete=True,evaluation_sha256=sha(run/'EVALUATION.json'));save(run/'STATE.json',state)
    print(json.dumps(dict(metrics=summary,comparisons=comparisons,cost_calls=cost['total_calls'],source_groups=len(items),critic=critic),ensure_ascii=True,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=RUN);p.add_argument('--mode',choices=['prepare','finalize'],required=True);a=p.parse_args()
    prepare(a.run) if a.mode=='prepare' else finalize(a.run)
