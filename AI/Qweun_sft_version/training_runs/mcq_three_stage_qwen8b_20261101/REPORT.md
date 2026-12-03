# Phương pháp 2 — MCQ ba công đoạn

Đã hoàn tất 24 yêu cầu có đáp án kiểm chứng và 6 trường hợp thiếu seed do host chặn. Baseline một lần gọi đạt **14/24** theo bốn tiêu chí MCQ; candidate ba công đoạn đạt **11/24**; sau gate cuối đạt **11/24**. Không thay model phục vụ.

Lời giải phải vừa được nguồn hỗ trợ vừa giải thích vì sao đáp án đúng. Câu nhận xét chung như “câu hỏi phù hợp với nguồn” không được tính là giải thích kiến thức. Hai nhãn supported và answers_why được lưu riêng.

| Biến thể | MCQ xuất được /24 | Đạt 4 tiêu chí /24 | Thêm lời giải đúng + không lộ đáp án /24 | Thêm payload trích dẫn hợp lệ /24 | 10 luật trên payload thật /24 |
|---|---:|---:|---:|---:|---:|
| control | 24 | 14 | 14 | 10 | 16 |
| candidate | 22 | 11 | 0 | 0 | 22 |
| accepted | 22 | 11 | 0 | 0 | 22 |

Recovery 2026-11-02: runtime cũ hết dữ liệu; khôi phục nguyên 15 kết quả hoàn tất từ archive đã kiểm tra SHA, chạy tiếp các đầu vào còn thiếu trên T4. Hash từng stage phục hồi đã được đối chiếu, không sinh lại hoặc chọn lại đầu ra cũ. Môi trường trước/sau được lưu riêng.


Cả baseline và pipeline cùng nhận mục tiêu, nguồn và **đáp án tham chiếu**; không nhận distractor tham chiếu. Không so sánh trực tiếp với 16/24 của Self-Refinement cũ để kết luận tác động chia bước, vì lượt cũ không được cung cấp đáp án. Đáp án do Codex đối chiếu nguồn, chưa có chuyên gia độc lập xác minh. Dùng lại test cũ để chẩn đoán, không phải test mới.

Nhiều mục tiêu đã có dạng câu hỏi; phép đo chưa chứng minh sinh câu hỏi mới hoặc mức nhận thức cao. Hai pipeline có prompt và tổng trần token khác nhau: đây là so sánh toàn bộ phương pháp, chưa cô lập riêng tác động chia bước với ngân sách ngang nhau.

Sáu MISSING_VERIFIED_ANSWER có 0 lần gọi model: đây là gate đầu vào của host, **không phải 6/6 từ chối đúng của LLM**. Các giá trị null trên 24 yêu cầu còn lại là không xuất được câu hỏi; không tự động quy thành nguồn thiếu dữ kiện.

Luật cũ trên minimal expansion dựng lại citation từ đầu nguồn, nên số pass đó chỉ dùng kiểm tra cấu trúc lịch sử. Cột payload thật đánh giá citation thực mà model đã sinh; không dùng bản dựng lại để che lỗi trích dẫn.

Gate cuối loại 0 candidate đạt đủ tiêu chí đầy đủ và chấp nhận 22 candidate chưa đạt. Quality precision phải đọc cùng số câu xuất được/24 để tránh đánh giá cao một gate từ chối gần hết.

Lỗi cụ thể: R200-197 lặp đáp án chỉ khác dấu chấm; R200-201 dùng word representations và word embeddings làm nhiễu dù nguồn xác nhận cả hai là tên đồng nghĩa; R200-208 có nhiễu lặp nghĩa. Bước 2 của cả 22 candidate chỉ nhận xét câu hỏi phù hợp nguồn. Gate cuối đều trả true và không loại câu nào. R200-204 và R200-207 bị chặn do quote chứa escape dạng chữ hoặc chép sai từ.

| Công đoạn | Lần gọi | Giây generate | Token sinh | Chạm trần token |
|---|---:|---:|---:|---:|---:|
| control_joint | 24 | 444.1 | 3959 | 0 |
| question | 24 | 59.3 | 463 | 0 |
| verification | 24 | 233.0 | 2032 | 0 |
| distractors | 22 | 86.5 | 667 | 0 |
| final_check | 22 | 186.8 | 1594 | 0 |

Thời gian không tính tải/nạp model. Không có retry; mỗi công đoạn dừng khi schema/bằng chứng/check không đạt. Khớp quote theo NFD/khoảng trắng rồi lấy lại chuỗi gốc, không chứng minh entailment. Nhãn final-check của Qwen chỉ điều khiển gate; đánh giá chất lượng dùng review nguồn riêng của Codex.

[Chi tiết và trạng thái](EVALUATION.json) · [Review MCQ](reviews/source_groups.json) · [Review lời giải/lộ đáp án](component_reviews.json) · [Ledger đáp án](answer_seed_ledger.json) · [Notebook](mcq_three_stage_colab.ipynb)
