# So sánh Qwen3-1.7B gốc và Original merged adapter

Các lượt đánh giá đã lưu cho thấy cả hai phiên bản đều gặp lỗi về tính duy nhất của đáp án, độ bám nguồn và chất lượng phương án nhiễu. **Chưa có kết quả đối đầu trên cùng bộ ca và cùng cấu hình sinh** trong các hồ sơ dùng cho báo cáo này. Vì vậy, các số dưới đây mô tả từng lượt chạy và chưa xác định phiên bản nào tốt hơn.

## Phiên bản

| Phiên bản | Cấu hình |
| --- | --- |
| **Qwen3-1.7B gốc (Base)** | Chạy mô hình nền Qwen3-1.7B không nạp adapter. |
| **Qwen3-1.7B · Original merged adapter** | Model ID `Qwen3_Top3_Merge`. Nạp adapter LoRA rank 24, hợp nhất với trọng số 1/3 cho mỗi adapter CPT27 smoke bước 1, Native SFT và Theory SFT v2. |

[Hồ sơ hợp nhất và checksum](../../reference/reports/qwen3-merge-v6-dpo/merge.json) · [Đăng ký mô hình trong BKQuiz](../../../backend/src/main/resources/db/migration/V34__register_top3_merged_quiz_model.sql)

## Kết quả chấm nội dung đã có

| Phiên bản và tập ca | Đáp án đúng và duy nhất | Bám nguồn | Nhiễu hợp lý | Tổng điểm | Đạt cả ba tiêu chí |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base · 15 ca phân cụm trên T4 | 3/15 | 4/15 | 3/15 | 10/45 | 3/15 |
| Original merged adapter · 5 ca phân cụm L1 | 2/5 | 3/5 | 0/5 | 5/15 | 0/5 |
| Original merged adapter · 5 ca phân cụm từ L1 đến L5 | 0/5 | 1/5 | 0/5 | 1/15 | 0/5 |

Mỗi lượt cho tối đa một điểm ở mỗi tiêu chí. Lượt Base dùng 15 ca với DeepSeek V4 Pro chấm. Hai lượt của adapter hợp nhất dùng bộ ca khác, với `cpt27_smoke_1` làm mốc đối chiếu. Phiếu L1 ghi nhận các phương án trùng nghĩa như “tâm cụm” và “trung bình các điểm trong cụm”. Ở lượt nhiều mức, một câu chọn hạt nhân mới thiếu các khoảng cách cần thiết và đánh dấu sai ứng viên. [Báo cáo Base trên 15 ca](../../DANH-GIA-CHAT-LUONG-NOI-DUNG-CAU-HOI-AI.md) · [Điểm merge L1](../../reference/reports/qwen3-merge-v6-dpo/merge-easy-scores.json) · [Điểm merge L1–L5](../../reference/reports/qwen3-merge-v6-dpo/merge-mixed-scores.json)

## Hành vi khi nguồn thiếu dữ kiện

Trong lượt validation riêng trên tài liệu Python, Original merged adapter từ chối nhầm **25/50 ca đủ dữ kiện** và sinh quiz ở **0/10 ca thiếu dữ kiện**. Chưa có số liệu Base trên cùng 60 ca để tính chênh lệch. [Báo cáo validation](../../DANH-GIA-CHAT-LUONG-NOI-DUNG-CAU-HOI-AI.md#tách-chất-lượng-quiz-khỏi-hành-vi-từ-chối)

## Liên hệ với quiz `test2`

Quiz `test2` có điểm trung bình **45,6/100** trên 9 câu đã lưu theo rubric 7 tiêu chí, với **4/9 câu đạt từ 80 điểm**. Báo cáo chưa ghi model ID sinh các câu này, nên điểm 45,6 chưa thể gán cho Base hoặc Original merged adapter. Thang điểm 100 của `test2` cũng khác với thang 3 điểm mỗi ca trong bảng trên. [Báo cáo test2](fsljkdflj-test2.md) · [Rubric 7 tiêu chí](../../../AI/qwen_quiz_evaluation/build_suite.py#L112)

## Phép so sánh trực tiếp đề xuất

1. Cố định 9 yêu cầu sinh câu hỏi dùng để đối chiếu với `test2`, gồm đoạn nguồn, mục tiêu câu hỏi và mức nhận thức của từng ca.
2. Dùng cùng checkpoint nền, lượng tử hóa, runtime, prompt, seed và ngân sách token cho hai lượt. Chỉ thay đổi việc nạp adapter `Qwen3_Top3_Merge`.
3. Lưu đầu ra gốc kèm model ID và chấm ẩn tên phiên bản theo cùng rubric 7 tiêu chí. Báo cáo điểm theo từng ca, điểm trung bình trên đủ 9 yêu cầu, số câu đạt từ 80 điểm và số lượt thiếu đầu ra hoặc lỗi định dạng. Nếu kiểm tra hành vi từ chối, thêm cùng một tập ca thiếu dữ kiện cho cả hai phiên bản.
