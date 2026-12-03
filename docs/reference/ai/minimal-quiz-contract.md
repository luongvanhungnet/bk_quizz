# Hợp đồng quiz tối giản, thử nghiệm 31/10/2026

Model chỉ sinh `question`, `answer`, `distractors` (3 chuỗi), hoặc JSON `null` khi thiếu dữ kiện. Một request có một đoạn nguồn và một mục tiêu. Không yêu cầu model sinh status/reason, explanation, source IDs, quote, difficulty, cognitive profile hoặc answer_index.

Backend ghép answer và 3 distractor, đảo vị trí, gắn cờ correct rồi gắn source snapshot. Phần explanation canonical của thử nghiệm là **căn cứ nguồn nguyên văn** do backend tạo, không phải giải thích suy luận do model viết. Mất khả năng có lời giải diễn giải riêng; đây là đánh đổi có chủ ý để đo chất lượng câu hỏi/đáp án trước.

`rag-service/app/services/minimal_quiz.py` thực hiện codec độc lập cho thử nghiệm. Provider đang phục vụ chưa được chuyển sang hợp đồng này và chưa thay model. Schema/codec chỉ kiểm tra hình thức, trùng lựa chọn và gắn đúng source; không chứng minh chỉ một phương án đúng về nội dung.

Dataset `AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031`: đúng 50 train / 20 validation / 30 test. Toàn bộ 50 mẫu đã được quan sát ở thử nghiệm trước chuyển sang train. 20 validation và 30 test được soạn mới, khóa theo nhóm kiến thức và trang nguồn khác train. Không xem các test cũ là test độc lập sau khi đã đưa vào train.

Train có 43 quiz/7 null; validation 16 quiz/4 null; test 24 quiz/6 null. Nguồn gốc vẫn là ba PDF IT3190, IT4653, IT3323. Có snapshot nguồn, SHA-256 PDF và metadata kiểm chứng; reviewer là Codex, không có chuyên gia độc lập. Số ví dụ không tương đương số nguồn độc lập: nhiều câu dùng chung trang/nhóm trong cùng split. Đây là đo tác vụ với tài liệu đã biết, không phải benchmark giáo trình chưa thấy.

Input giữ nội dung tài liệu, chỉ bỏ số trang in riêng ở cuối và khoảng trắng thừa. Quote backend lấy từ substring nguyên văn trước khi chuẩn hóa khoảng trắng, nên vẫn truy vết được. Trích xuất native text chưa thay thế OCR cho hình/công thức.

Lượt chạy dùng Qwen3-1.7B base + fresh LoRA SFT, pinned revision, 3 epoch, r=16, lr=1e-4. Validation loss chọn checkpoint; test chỉ đánh giá sau lựa chọn. Greedy, không grammar, không retry cho cả base/SFT để nhìn lỗi sinh thô. Giữ test cố định; không sửa dataset/checkpoint theo output test của lượt này.
