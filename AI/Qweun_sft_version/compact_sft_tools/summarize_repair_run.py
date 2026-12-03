"""Publish a report only after four complete test variants and locked source reviews."""
import argparse
import json
from pathlib import Path
from evaluate_repair200 import read,save,sha


def main(run,dataset,final,archive,archive_sha):
    if sha(archive)!=archive_sha:raise ValueError('Final download hash mismatch')
    selected=read(run/'selection.json')
    if sha(run/'selection.json')!='f95bbe6330b466be1887827e983b66750681775b2b267985d64471e1ca061c0a':
        raise ValueError('Selection changed after test started')
    completed=read(final/'results/final/completed.json')
    if completed['selection']!=selected or selected['test_used_for_selection'] is not False:
        raise ValueError('Selection provenance mismatch')
    adapter=final/'results/final/adapter/adapter_model.safetensors'
    if sha(adapter)!=completed['adapter_sha256'] or sha(adapter)!=selected['adapter_sha256']:
        raise ValueError('Final adapter differs from selected checkpoint')
    for candidate in selected['candidates']:
        path=Path(candidate['checkpoint']);name=path.parent.name+'-validation-step-'+path.name.split('-')[-1]+'.review.json'
        if sha(run/'reviews'/name)!=candidate['review_sha256']:raise ValueError('Validation review changed')
    source=read(run/'test_reviews/source_review_summary.json')
    variants=['base-raw','base-guided','sft-raw','sft-guided']
    if set(source)!=set(variants):raise ValueError('Four completed source-reviewed variants required')
    metrics={}
    for variant in variants:
        automatic=read(run/'test_reviews'/(variant+'.automatic.json'))
        review=read(run/'test_reviews'/(variant+'.review.json'))
        generation=final/'results/final'/(variant+'.json')
        if review['generation_sha256']!=sha(generation):raise ValueError('Wrong reviewed generation')
        if automatic['total']!=30 or source[variant]['total']!=30 or automatic['expected_quiz']!=24 or automatic['expected_refusal']!=6:
            raise ValueError('Incomplete test')
        metrics[variant]={**{k:v for k,v in automatic.items() if k!='results'},**source[variant]}
    delta={mode:metrics['sft-'+mode]['semantic_pass']-metrics['base-'+mode]['semantic_pass'] for mode in ['raw','guided']}
    result=dict(status='trained_and_evaluated',model='Qwen/Qwen3-1.7B',revision='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e',
        cpt_weights_loaded=False,dataset=str(dataset.resolve()),dataset_manifest_sha256=sha(dataset/'manifest.json'),
        selected_checkpoint=selected['checkpoint'],adapter=str(adapter.resolve()),adapter_sha256=sha(adapter),
        selection_sha256=sha(run/'selection.json'),test_used_for_selection=False,metrics=metrics,
        paired_test_semantic_count_delta=delta,semantic_improvement_demonstrated=False,
        reviewer='Codex source review; identical generated content grouped across variants',expert_verified=False,
        serving_changed=False,final_archive_sha256=archive_sha,recommendation='do_not_promote_based_on_this_experiment',
        evaluated_on='2026-11-01',dataset_quality_expert_approved=False,
        code_checks=dict(data_and_codec=28,real_tokenizer_grammar=5))
    save(run/'FINAL_EVALUATION.json',result)
    lines=['# Kết quả SFT quiz 200/20/30', '',
      'Đã train, chọn checkpoint bằng validation và chạy đủ bốn chế độ test. **Chưa chứng minh được cải thiện chất lượng nội dung; không thay model đang phục vụ.**', '',
      'Model là checkpoint Qwen3-1.7B gốc của dự án, không gắn adapter CPT; fresh LoRA r=16, alpha=32, dropout=0,05, NF4 trên T4. Hai learning rate 2e-5 và 5e-5, mỗi lượt 2 epoch/50 bước. Không dùng test để chọn checkpoint.', '',
      '## Chọn bằng validation', '',
      '| Learning rate | Bước | Đạt đủ 4 tiêu chí /20 | Đúng căn cứ, mục tiêu và một đáp án /15 |',
      '|---|---:|---:|---:|']
    for name,score in read(run/'reviews/source_review_summary.json').items():
        lr='2e-5' if name.startswith('lr2e5') else '5e-5';step=name.split('-')[-1]
        lines.append(f"| {lr} | {step} | {score['semantic_pass']} | {score['core_correct_quizzes']} |")
    lines+=['', '**Đã khóa 5e-5, bước 25**, đạt 3/20. Checkpoint bước 50 có loss thấp hơn nhưng không có chất lượng validation tốt hơn. SHA adapter: `'+selected['adapter_sha256']+'`.', '',
      '## Test cùng 30 đầu vào', '',
      '| Biến thể | JSON cuối /30 | Codec đầu → cuối /30 | 10 luật cũ /24 quiz | Đúng mục tiêu + nguồn + một đáp án /24 | Đủ 4 tiêu chí /24 | Null đúng /6 |',
      '|---|---:|---:|---:|---:|---:|---:|']
    for name in variants:
        m=metrics[name]
        lines.append(f"| {name} | {m['final_json_valid']} | {m['first_contract_valid']} → {m['final_contract_valid']} | {m['quiz_legacy_pass']} | {m['core_correct_quizzes']} | {m['correct_quizzes']} | {m['correct_refusals']} |")
    lines+=['', 'Raw là sinh thô. Guided dùng grammar Unicode đã sửa và tối đa **một lần** sửa khi codec báo lỗi. Chỉ chấm nội dung đầu ra cuối; không diễn giải số mẫu sửa được cấu trúc thành số mẫu sửa được nội dung.', '',
      '| Biến thể guided | Mẫu dùng retry | Sửa codec thành công | Trả null nhầm /24 quiz |', '|---|---:|---:|---:|']
    for name in ['base-guided','sft-guided']:
        m=metrics[name];lines.append(f"| {name} | {m['retry_used']} | {m['retry_recovered']} | {m['false_refusal']} |")
    lines+=['',f"Chênh lệch số mẫu đạt toàn bộ tiêu chí (SFT − base): raw **{delta['raw']:+d}/30**, guided **{delta['guided']:+d}/30**. Đây là thống kê trên bộ nhỏ này, không phải bằng chứng khái quát hóa hay kiểm định chuyên gia.", '',
      'Bốn tiêu chí nội dung: đúng mục tiêu/đối tượng, đáp án có căn cứ, chỉ một lựa chọn đúng về nghĩa, ba đáp án nhiễu hợp lý. Trường hợp thiếu dữ kiện phải trả `null`. Đầu ra không qua codec được tính không đạt; các tiêu chí ngữ nghĩa của nó không được đánh giá. Review có lý do theo từng ID/trang nguồn; nội dung trùng hoàn toàn được dùng cùng quyết định để giữ nhất quán.', '',
      '10 luật cũ chủ yếu kiểm tra cấu trúc, cờ correct và cặp source/quote. Backend gắn quote nguyên văn từ snapshot, vì vậy trích dẫn hợp lệ **không chứng minh đáp án đúng**. Ví dụ SFT raw R200-210 gán chức năng RA cho DL dù nguồn IT3323 trang 290 phân biệt rõ; R200-198 trả khoảng 0,5 trong khi IT4653 trang 478 nêu độ tương đồng 0.', '',
      '## Dữ liệu và giới hạn', '',
      '200 train (150 quiz/50 null), 20 validation (15/5), 30 test (24/6). Trang và nhóm giữ riêng giữa các tập, nhưng vẫn dùng cùng ba PDF IT3190, IT4653, IT3323. 30 mẫu test được đối chiếu với 16 trang native text trước khi sinh; không phải benchmark giáo trình mới. Không dùng OCR/hình ở lượt này.', '',
      'Reviewer là Codex, không phải chuyên gia độc lập. Nhiều yêu cầu đã nêu rõ câu hỏi; một số distractor tham chiếu dễ hoặc khác chủ đề. Bốn tiêu chí trên chưa phải đánh giá đầy đủ về giá trị sư phạm; có câu đạt tiêu chí nguồn/lựa chọn nhưng stem đã cho nhiều gợi ý.', '',
      '50 mẫu null chiếm 25% số hàng nhưng chỉ **100/11.235 token giám sát (0,89%)**. Đây là dấu hiệu mất cân bằng cần thử nghiệm, chưa chứng minh là nguyên nhân duy nhất của lỗi từ chối. Lượt này giữ nguyên loss để so sánh hai learning rate; chưa áp dụng trọng số theo mẫu.', '',
      '## Độ tin cậy và artifact', '',
      'Diagnostic ghi nhớ 8 mẫu đạt 8/8, gồm 4 null; nạp lại adapter vào model gốc mới vẫn 8/8. Đây là kiểm tra cơ chế, không phải held-out. Colab đã thay runtime khi ngắt do không hoạt động; cả bốn checkpoint đã được khôi phục với SHA adapter khớp chính xác và sao lưu đầy đủ cả optimizer trên máy.', '',
      'Grammar đã sửa lỗi chặn đường token tiếng Việt như Đúng/Đỉnh. Test vẫn có JSON lỗi control character và các đáp án trùng, nên không bỏ validator hoặc nâng số retry không giới hạn. Model chỉ sinh question/answer/distractors hoặc null; backend sở hữu vị trí/cờ đáp án và citation. Codec mặc định đảo đáp án ngẫu nhiên; đánh giá dùng seed theo ID để tái lập. Đã qua 28 kiểm tra dữ liệu/codec và 5 kiểm tra grammar với tokenizer thật.', '',
      '- [Lựa chọn đã khóa](selection.json)', '- [Số liệu tổng hợp](FINAL_EVALUATION.json)',
      '- [Nhận xét theo nội dung test](test_reviews/source_groups.json)', '- [Bốn backup đầy đủ](checkpoint_archives/)',
      '- [Trọng số đúng checkpoint được chọn](weights/lr5e5/checkpoint-25/)',
      '- [Adapter và đầu ra test trả về](final/results/final/)', '',
      'Ưu tiên tiếp theo là sửa chất lượng nhãn/nhiễu và tăng các cặp cùng context nhưng khác mục tiêu, đồng thời thử loss chuẩn hóa theo mẫu để null có trọng số phù hợp. Cần khóa test mới nếu dùng lỗi test này để sửa dataset hoặc chọn cấu hình. Các thay đổi đó chưa được áp dụng vào trọng số đang báo cáo.']
    (run/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    pointer=dict(status='trained_and_evaluated',dataset=str(dataset.resolve()),run=str(run.resolve()),report=str((run/'REPORT.md').resolve()),
        model=result['model'],selected_checkpoint=result['selected_checkpoint'],adapter=str(adapter.resolve()),adapter_sha256=sha(adapter),
        semantic_improvement_demonstrated=False,serving_changed=False,test_used_for_selection=False)
    save(run.parents[2]/'LATEST_REPAIR_SFT.json',pointer)
    state=read(run.parent/'STATE.json');state.update(status='complete',test_complete=True,test_executed=True,serving_changed=False)
    save(run.parent/'STATE.json',state)
    print(json.dumps(dict(deltas=delta,report=str((run/'REPORT.md').resolve()),metrics=metrics),ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['run','dataset','final','archive']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--archive-sha',required=True)
    args=p.parse_args();main(args.run,args.dataset,args.final,args.archive,args.archive_sha)
