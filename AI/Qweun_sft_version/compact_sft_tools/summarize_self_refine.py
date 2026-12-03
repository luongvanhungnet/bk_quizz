"""Require source reviews before publishing paired self-refinement quality metrics."""
import argparse
import json
from pathlib import Path
from evaluate_repair200 import read,save,sha,samples,review_score

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
RUN=ROOT/'AI/Qweun_sft_version/training_runs/self_refine_qwen8b_20261101'

def main(run):
    cloud=run/'returned';results=cloud/'results';reviews=run/'reviews'
    completion=read(results/'completed.json');config=read(results/'config.json')
    assert sha(cloud/'input_manifest.json')==sha(run/'input/input_manifest.json')
    assert config['input_manifest_sha256']==sha(cloud/'input_manifest.json')
    for name,digest in read(cloud/'input_manifest.json')['files'].items():
        assert sha(cloud/name)==digest,name
    assert config['runtime_sha256']==sha(cloud/'self_refine.py')
    assert completion['total']==config['limit']==30
    assert completion['config_sha256']==sha(results/'config.json')
    assert config['gold_exposed_to_model'] is False and config['rounds']==2
    reference=samples(DATA,'test');metrics={};decisions={};records={}
    for i in range(3):
        name=f'round-{i}';file=results/(name+'.json')
        assert sha(file)==completion['stages'][name+'.json']
        review=read(reviews/(name+'.review.json'))
        assert review['generation_sha256']==sha(file)
        rows={r['id']:r for r in read(file)}
        assert all(r['raw']==rows[r['id']]['raw'] for r in review['results'])
        metrics[name]=review_score(review,reference)
        auto=read(reviews/(name+'.automatic.json'))
        metrics[name].update({k:auto[k] for k in ['final_json_valid','final_contract_valid','quiz_legacy_pass','false_refusal']})
        null_strings=0
        for identity,row in rows.items():
            try:value=json.loads(row['raw'])
            except ValueError:continue
            null_strings+=reference[identity]['target'] is None and isinstance(value,dict) and str(value.get('answer','')).strip().casefold()=='null'
        metrics[name]['null_string_as_answer_on_missing_data']=null_strings
        decisions[i]={r['id']:(r['raw'].strip()=='null' and r['refusal_justified'] is True if reference[r['id']]['target'] is None else all(r[c] is True for c in ['scope_correct','answer_supported','single_correct','distractors_plausible'])) for r in review['results']}
    for identity in reference:
        r=read(results/(identity+'.json'));assert len(r['stages'])==3
        assert all(r['stages'][i]['output']['raw']=={x['id']:x for x in read(results/f'round-{i}.json')}[identity]['raw'] for i in range(3))
        records[identity]=r
    transitions={}
    for i in [1,2]:
        counts=dict(wrong_to_right=0,right_to_wrong=0,right_to_right=0,wrong_to_wrong=0,
            structurally_rejected=0,critic_schema_valid=0,critic_quotes_exact=0,critic_false_pass=0,critic_pass=0,
            revise_but_same_content=0,revise_but_same_failing_content=0)
        for identity,r in records.items():
            previous=decisions[i-1][identity];current=decisions[i][identity]
            counts[('right' if previous else 'wrong')+'_to_'+('right' if current else 'wrong')]+=1
            stage=r['stages'][i];checks=stage['critique']['checks']
            counts['structurally_rejected']+=not stage['candidate_contract_valid']
            counts['critic_schema_valid']+=checks['schema_valid']
            counts['critic_quotes_exact']+=checks['schema_valid'] and bool(checks['value']['evidence']) and checks['quotes_exact']
            passed=checks['schema_valid'] and checks['value']['verdict']=='PASS'
            counts['critic_pass']+=passed;counts['critic_false_pass']+=passed and not previous
            def canonical(raw):
                try:
                    value=json.loads(raw)
                    if isinstance(value,dict) and isinstance(value.get('distractors'),list):value['distractors']=sorted(value['distractors'])
                    return json.dumps(value,ensure_ascii=False,sort_keys=True)
                except ValueError:return raw
            same=canonical(r['stages'][i-1]['output']['raw'])==canonical(stage['output']['raw'])
            revise=checks['schema_valid'] and checks['value']['verdict']=='REVISE'
            counts['revise_but_same_content']+=revise and same
            counts['revise_but_same_failing_content']+=revise and same and not current
        transitions[f'{i-1}_to_{i}']=counts
    costs={}
    for i in range(3):
        calls=[r['stages'][0]['output'] for r in records.values()] if i==0 else [c for r in records.values() for c in [r['stages'][i]['critique'],r['stages'][i]['candidate']]]
        costs[f'round-{i}']=dict(calls=len(calls),seconds=sum(c['seconds'] for c in calls),
            new_tokens=sum(c['new_tokens'] for c in calls),input_tokens=sum(c['input_tokens'] for c in calls),
            hit_token_cap=sum(c['hit_token_cap'] for c in calls),peak_gpu_bytes=max(c['peak_gpu_bytes'] for c in calls))
    summary=dict(model=config['model'],revision=config['revision'],metrics=metrics,transitions=transitions,costs=costs,
        review='Codex source review, not independent expert',reused_test=True,serving_changed=False,
        improved_on_this_diagnostic=metrics['round-2']['semantic_pass']>metrics['round-0']['semantic_pass'])
    save(run/'EVALUATION.json',summary)
    lines=['# Qwen3-8B Self-Refinement — kết quả','',
        f"**Chưa cải thiện nội dung trên phép thử này:** {metrics['round-0']['correct_quizzes']}/24 quiz ở bản nháp và {metrics['round-2']['correct_quizzes']}/24 sau hai vòng; từ chối đúng {metrics['round-2']['correct_refusals']}/6. JSON hợp lệ tăng từ {metrics['round-0']['final_json_valid']}/30 lên {metrics['round-2']['final_json_valid']}/30.",'',
        'Đã chạy cùng model cho bản nháp và hai vòng phản biện/sửa trên Tesla T4, NF4 4-bit, FP16, thinking tắt. Không thay model phục vụ.','',
        '| Phiên bản | JSON /30 | Codec /30 | 10 luật cũ /24 | Đủ 4 tiêu chí /24 | Null đúng /6 | Tổng đạt /30 |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for name,m in metrics.items():lines.append(f"| {name} | {m['final_json_valid']} | {m['final_contract_valid']} | {m['quiz_legacy_pass']} | {m['correct_quizzes']} | {m['correct_refusals']} | {m['semantic_pass']} |")
    lines+=['','| Chuyển vòng | Sai → đúng | Đúng → sai | Bản sửa lỗi cấu trúc bị loại | Critic PASS sai |','|---|---:|---:|---:|---:|']
    for name,t in transitions.items():lines.append(f"| {name} | {t['wrong_to_right']} | {t['right_to_wrong']} | {t['structurally_rejected']} | {t['critic_false_pass']} |")
    total_seconds=sum(c['seconds'] for c in costs.values())
    lines+=['',f"Tổng thời gian các lần generate: **{total_seconds/60:.1f} phút**, so với **{costs['round-0']['seconds']/60:.1f} phút** cho bản nháp, khoảng **{total_seconds/costs['round-0']['seconds']:.1f} lần**. Không tính thời gian cài môi trường/tải/nạp model. Tổng {sum(c['new_tokens'] for c in costs.values()):,} token sinh qua 150 lần gọi; không lần nào chạm trần token. GPU được quan sát khoảng 8.313 MiB qua nvidia-smi; số peak tensor PyTorch nằm riêng trong EVALUATION.json.",
        '',f"Critic yêu cầu REVISE nhưng bản sửa vẫn giữ cùng nội dung và vẫn không đạt: vòng 1 **{transitions['0_to_1']['revise_but_same_failing_content']}** mẫu, vòng 2 **{transitions['1_to_2']['revise_but_same_failing_content']}** mẫu. Đây là quan sát về đầu ra, không chứng minh model bỏ qua mọi nhận xét; một số nhận xét cũng sai.",
        '', 'Ví dụ: R200-200 giữ các lựa chọn đồng nghĩa về từ lân cận/ngữ cảnh qua cả hai vòng; R200-212 được critic báo PASS nhưng biến toàn cục chồng với loại phi cục bộ. R200-196 được nhận xét đúng là thiếu số đỉnh bệnh viện, nhưng bản sửa đặt chuỗi "null" vào answer thay vì trả giá trị JSON null. R200-191 bị critic nói đáp án không có căn cứ dù chính bằng chứng nêu màu trắng là biến ẩn.']
    lines+=['','Bốn tiêu chí: đúng mục tiêu, đáp án có căn cứ nguồn, chỉ một lựa chọn đúng về nghĩa, nhiễu hợp lý. Nhận xét của chính model không được dùng làm nhãn đánh giá. Reviewer là Codex, chưa có chuyên gia độc lập xác minh. Đây là 30 đầu vào test cũ (24 quiz, 6 thiếu dữ kiện), tái sử dụng để chẩn đoán; không phải bằng chứng tổng quát hóa trên test mới.','',
        'Hai vòng cố định; bản sửa lỗi codec bị loại và giữ bản trước. Điều này chỉ bảo vệ cấu trúc, không chặn sửa đúng thành sai về nội dung. Chi phí tính cả phản biện và mọi candidate bị loại; JSON hợp lệ hoặc trích dẫn nguyên văn không bảo đảm đáp án đúng.','',
        '[Chi tiết, chi phí và chuyển trạng thái](EVALUATION.json) · [Review theo nguồn](reviews/source_groups.json) · [Notebook tái lập](self_refine_colab.ipynb)','',
        f"Model revision: `{config['revision']}`. Runtime SHA256: `{config['runtime_sha256']}`."]
    (run/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    state=read(run/'STATE.json');state.update(status='complete',generation_complete=True,source_review_complete=True,
        semantic_improvement_on_reused_diagnostic=summary['improved_on_this_diagnostic'],serving_changed=False)
    save(run/'STATE.json',state)
    print(json.dumps(summary,ensure_ascii=True,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--run',type=Path,default=RUN);main(parser.parse_args().run)
