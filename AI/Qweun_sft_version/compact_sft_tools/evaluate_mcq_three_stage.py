"""Paired answer-conditioned evaluation; host refusals never count as LLM skill."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
from evaluate_repair200 import read,save,sha,samples,review_score,legacy_rules,parse_minimal
from group_source_reviews import prepare as prepare_groups,finalize as finalize_groups

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
RUN=ROOT/'AI/Qweun_sft_version/training_runs/mcq_three_stage_qwen8b_20261101'
VARIANTS=('control','candidate','accepted')

def components(run):
    reference=samples(DATA,'test');results=run/'returned/results';items=[]
    for identity,ref in reference.items():
        if ref['target'] is None:continue
        record=read(results/(identity+'.json'))
        for variant in ['control','candidate']:
            raw=record[variant+'_raw']
            try:value=parse_minimal(raw)
            except (ValueError,TypeError):continue
            if value is None:continue
            if variant=='control':
                try:explanation=json.loads(record['stages']['control_joint']['raw']).get('explanation','')
                except (ValueError,AttributeError):explanation=''
            else:explanation=record.get('verification',{}).get('explanation','')
            payload=dict(id=identity,variant=variant,goal=ref['goal'],source_text=ref['source_text'],
                question=value.question,answer=value.answer,explanation=explanation)
            digest=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
            items.append(dict(**payload,content_sha256=digest,question_not_revealed=None,explanation_supported=None,explanation_answers_why=None,reason=''))
    return items

def prepare(run):
    results=run/'returned/results'
    prepare_groups(DATA,'test',[results/(v+'.json') for v in VARIANTS],run/'reviews')
    path=run/'component_reviews.json'
    if path.exists():raise ValueError('Preserve component reviews')
    save(path,dict(reviewer='Codex source review, not independent expert',items=components(run)))

def finalize(run):
    cloud=run/'returned';results=cloud/'results';reference=samples(DATA,'test')
    completion=read(results/'completed.json');config=read(results/'config.json')
    assert config['verified_answer_supplied'] is True and config['reference_distractors_supplied'] is False
    assert completion['total']==30 and completion['answer_seeded_cases']==24 and completion['host_missing_seed']==6
    assert sha(cloud/'input_manifest.json')==sha(run/'input/input_manifest.json')==config['input_manifest_sha256']
    manifest=read(cloud/'input_manifest.json')
    for name,digest in manifest['files'].items():assert sha(cloud/name)==digest,name
    assert sha(run/'answer_seed_ledger.json')==manifest['answer_seed_ledger_sha256']
    assert config['runtime_sha256']==sha(cloud/'mcq_three_stage.py')
    assert completion['config_sha256']==sha(results/'config.json')
    cases={r['id']:r for r in read(cloud/'cases.json')};records={i:read(results/(i+'.json')) for i in reference}
    for i,r in records.items():
        assert r['id']==i
        if reference[i]['target'] is None:
            assert cases[i]['verified_answer'] is None and r['status']=='MISSING_VERIFIED_ANSWER' and r['model_calls']==0 and not r['stages']
        else:assert cases[i]['verified_answer']==reference[i]['target']['answer']
    recovery=None
    if (cloud/'recovery.json').exists():
        recovery=read(cloud/'recovery.json')
        assert sha(run/'mcq_three_stage_mid.zip')==recovery['archive_sha256']
        assert recovery['restored_cases']==15 and recovery['completed_cases']==15
        for identity,stages in recovery['restored_stage_sha256'].items():
            for stage,digest in stages.items():
                assert hashlib.sha256(json.dumps(records[identity]['stages'][stage],sort_keys=True,ensure_ascii=False).encode()).hexdigest()==digest
        assert read(run/'mid/results/environment.json')==recovery['original_environment']
    finalize_groups(DATA,'test',run/'reviews')
    host_summary=read(run/'reviews/source_review_summary.json')
    for item in host_summary.values():
        item['host_missing_seed']=item.pop('correct_refusals')
        item['legacy_semantic_pass_including_host']=item.pop('semantic_pass')
        item['llm_refusal_assessed']=False
    save(run/'reviews/source_review_summary.json',host_summary)
    actual=read(run/'component_reviews.json')['items'];expected=components(run)
    assert len(actual)==len(expected)
    extras={}
    for row,expected_row in zip(actual,expected,strict=True):
        assert all(row[k]==expected_row[k] for k in expected_row if k not in ['question_not_revealed','explanation_supported','explanation_answers_why','reason'])
        assert type(row['question_not_revealed']) is bool and type(row['explanation_supported']) is bool and type(row['explanation_answers_why']) is bool and row['reason'].strip()
        extras[(row['variant'],row['id'])]=row
    metrics={};decisions={};rules=legacy_rules()
    for variant in VARIANTS:
        generation=results/(variant+'.json')
        assert completion['variants'][variant+'.json']==sha(generation)
        outputs=read(generation);assert len(outputs)==30 and {r['id'] for r in outputs}==set(reference)
        assert all(row['raw']==records[row['id']][variant+'_raw'] for row in outputs)
        review=read(run/'reviews'/(variant+'.review.json'))
        assert review['generation_sha256']==sha(generation)
        assert all(r['raw']==records[r['id']][variant+'_raw'] for r in review['results'])
        score=review_score(review,reference)
        auto=read(run/'reviews'/(variant+'.automatic.json'))
        valid=emitted=full_good=publishable=explanation_good=explanation_substantive=no_leak=actual_payload_valid=0;decisions[variant]={}
        for row in review['results']:
            identity=row['id']
            if reference[identity]['target'] is None:continue
            try:value=parse_minimal(row['raw']);codec=True
            except (ValueError,TypeError):value=None;codec=False
            valid+=codec
            emitted+=value is not None
            good=value is not None and all(row[k] for k in ['scope_correct','answer_supported','single_correct','distractors_plausible'])
            extra=extras.get(('candidate' if variant=='accepted' else variant,identity)) if value is not None else None
            if value is not None:assert extra is not None
            explanation_good+=bool(extra and extra['explanation_supported'])
            explanation_substantive+=bool(extra and extra['explanation_answers_why'])
            no_leak+=bool(extra and extra['question_not_revealed'])
            full=bool(good and extra['explanation_supported'] and extra['explanation_answers_why'] and extra['question_not_revealed'])
            full_good+=full;decisions[variant][identity]=dict(mcq_good=good,full_good=full,emitted=value is not None)
            payload=records[identity].get(variant+'_full')
            if payload is not None:
                assert payload['type']=='SINGLE_CHOICE' and len(payload['options'])==4
                assert sum(o['correct'] is True for o in payload['options'])==1
                assert next(o['text'] for o in payload['options'] if o['correct'])==cases[identity]['verified_answer']
                assert payload['explanation']==extra['explanation']
                for citation_key in ['questionCitations','answerCitations','explanationCitations']:
                    assert payload[citation_key]
                    assert all(c['sourceId']=='S1' and c['evidenceQuote'] in reference[identity]['source_text'] for c in payload[citation_key])
                checks,_=rules.check(json.dumps({'questions':[payload]},ensure_ascii=False),{'evidence':[{'id':'S1','text':reference[identity]['source_text']}]})
                actual_payload_valid+=all(checks.values())
                publishable+=bool(full and all(checks.values()))
        metrics[variant]=dict(answer_seeded_cases=24,codec_valid_including_null=valid,emitted_mcq=emitted,
            four_criteria_mcq=score['correct_quizzes'],core_correct_mcq=score['core_correct_quizzes'],
            four_criteria_plus_explanation_and_no_leak=full_good,with_valid_cited_payload=publishable,explanation_supported=explanation_good,explanation_answers_why=explanation_substantive,question_not_revealed=no_leak,
            old_rules_minimal_expansion=auto['quiz_legacy_pass'],old_rules_actual_full_payload=actual_payload_valid,
            host_missing_seed_cases=6,host_gate_not_llm_refusal=True,
            emitted_full_quality_precision=publishable/emitted if emitted else None)
    costs={}
    for stage in config['stage_caps']:
        calls=[r['stages'][stage] for r in records.values() if stage in r['stages']]
        costs[stage]=dict(calls=len(calls),seconds=sum(c['seconds'] for c in calls),new_tokens=sum(c['new_tokens'] for c in calls),
            input_tokens=sum(c['input_tokens'] for c in calls),hit_token_cap=sum(c['hit_token_cap'] for c in calls),
            peak_gpu_bytes=max((c['peak_gpu_bytes'] for c in calls),default=0))
    transitions=dict(control_bad_to_candidate_good=sum(not decisions['control'][i]['full_good'] and decisions['candidate'][i]['full_good'] for i in decisions['control']),
        control_good_to_candidate_bad=sum(decisions['control'][i]['full_good'] and not decisions['candidate'][i]['full_good'] for i in decisions['control']),
        good_candidate_rejected_by_final=sum(decisions['candidate'][i]['full_good'] and not decisions['accepted'][i]['emitted'] for i in decisions['control']),
        bad_candidate_accepted_by_final=sum(not decisions['candidate'][i]['full_good'] and decisions['accepted'][i]['emitted'] for i in decisions['control']))
    summary=dict(model=config['model'],revision=config['revision'],metrics=metrics,costs=costs,transitions=transitions,
        status_counts=dict(collections.Counter(r['status'] for r in records.values())),
        recovery=recovery,answer_conditioned=True,reused_test=True,reviewer='Codex source review, not independent expert',serving_changed=False)
    save(run/'EVALUATION.json',summary)
    lines=['# Phương pháp 2 — MCQ ba công đoạn','',
        f"Đã hoàn tất 24 yêu cầu có đáp án kiểm chứng và 6 trường hợp thiếu seed do host chặn. Baseline một lần gọi đạt **{metrics['control']['four_criteria_mcq']}/24** theo bốn tiêu chí MCQ; candidate ba công đoạn đạt **{metrics['candidate']['four_criteria_mcq']}/24**; sau gate cuối đạt **{metrics['accepted']['four_criteria_mcq']}/24**. Không thay model phục vụ.",'',
        'Lời giải phải vừa được nguồn hỗ trợ vừa giải thích vì sao đáp án đúng. Câu nhận xét chung như “câu hỏi phù hợp với nguồn” không được tính là giải thích kiến thức. Hai nhãn supported và answers_why được lưu riêng.','',
        '| Biến thể | MCQ xuất được /24 | Đạt 4 tiêu chí /24 | Thêm lời giải đúng + không lộ đáp án /24 | Thêm payload trích dẫn hợp lệ /24 | 10 luật trên payload thật /24 |',
        '|---|---:|---:|---:|---:|---:|']
    for name,m in metrics.items():lines.append(f"| {name} | {m['emitted_mcq']} | {m['four_criteria_mcq']} | {m['four_criteria_plus_explanation_and_no_leak']} | {m['with_valid_cited_payload']} | {m['old_rules_actual_full_payload']} |")
    if recovery:lines+=['','Recovery 2026-11-02: runtime cũ hết dữ liệu; khôi phục nguyên 15 kết quả hoàn tất từ archive đã kiểm tra SHA, chạy tiếp các đầu vào còn thiếu trên T4. Hash từng stage phục hồi đã được đối chiếu, không sinh lại hoặc chọn lại đầu ra cũ. Môi trường trước/sau được lưu riêng.','']
    lines+=['','Cả baseline và pipeline cùng nhận mục tiêu, nguồn và **đáp án tham chiếu**; không nhận distractor tham chiếu. Không so sánh trực tiếp với 16/24 của Self-Refinement cũ để kết luận tác động chia bước, vì lượt cũ không được cung cấp đáp án. Đáp án do Codex đối chiếu nguồn, chưa có chuyên gia độc lập xác minh. Dùng lại test cũ để chẩn đoán, không phải test mới.','',
        'Nhiều mục tiêu đã có dạng câu hỏi; phép đo chưa chứng minh sinh câu hỏi mới hoặc mức nhận thức cao. Hai pipeline có prompt và tổng trần token khác nhau: đây là so sánh toàn bộ phương pháp, chưa cô lập riêng tác động chia bước với ngân sách ngang nhau.','',
        'Sáu MISSING_VERIFIED_ANSWER có 0 lần gọi model: đây là gate đầu vào của host, **không phải 6/6 từ chối đúng của LLM**. Các giá trị null trên 24 yêu cầu còn lại là không xuất được câu hỏi; không tự động quy thành nguồn thiếu dữ kiện.','',
        'Luật cũ trên minimal expansion dựng lại citation từ đầu nguồn, nên số pass đó chỉ dùng kiểm tra cấu trúc lịch sử. Cột payload thật đánh giá citation thực mà model đã sinh; không dùng bản dựng lại để che lỗi trích dẫn.','',
        f"Gate cuối loại {transitions['good_candidate_rejected_by_final']} candidate đạt đủ tiêu chí đầy đủ và chấp nhận {transitions['bad_candidate_accepted_by_final']} candidate chưa đạt. Quality precision phải đọc cùng số câu xuất được/24 để tránh đánh giá cao một gate từ chối gần hết.",'',
        'Lỗi cụ thể: R200-197 lặp đáp án chỉ khác dấu chấm; R200-201 dùng word representations và word embeddings làm nhiễu dù nguồn xác nhận cả hai là tên đồng nghĩa; R200-208 có nhiễu lặp nghĩa. Bước 2 của cả 22 candidate chỉ nhận xét câu hỏi phù hợp nguồn. Gate cuối đều trả true và không loại câu nào. R200-204 và R200-207 bị chặn do quote chứa escape dạng chữ hoặc chép sai từ.','',
        '| Công đoạn | Lần gọi | Giây generate | Token sinh | Chạm trần token |','|---|---:|---:|---:|---:|---:|']
    for name,c in costs.items():lines.append(f"| {name} | {c['calls']} | {c['seconds']:.1f} | {c['new_tokens']} | {c['hit_token_cap']} |")
    lines+=['','Thời gian không tính tải/nạp model. Không có retry; mỗi công đoạn dừng khi schema/bằng chứng/check không đạt. Khớp quote theo NFD/khoảng trắng rồi lấy lại chuỗi gốc, không chứng minh entailment. Nhãn final-check của Qwen chỉ điều khiển gate; đánh giá chất lượng dùng review nguồn riêng của Codex.','',
        '[Chi tiết và trạng thái](EVALUATION.json) · [Review MCQ](reviews/source_groups.json) · [Review lời giải/lộ đáp án](component_reviews.json) · [Ledger đáp án](answer_seed_ledger.json) · [Notebook](mcq_three_stage_colab.ipynb)']
    (run/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    state=read(run/'STATE.json');state.update(status='complete',generation_complete=True,source_review_complete=True,
        component_review_complete=True,serving_changed=False,result_variants=completion['variants'])
    save(run/'STATE.json',state)
    print(json.dumps(summary,ensure_ascii=True,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=RUN);p.add_argument('--mode',choices=['prepare','finalize'],required=True)
    args=p.parse_args();prepare(args.run) if args.mode=='prepare' else finalize(args.run)
