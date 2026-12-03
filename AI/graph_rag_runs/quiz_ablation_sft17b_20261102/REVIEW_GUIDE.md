# Hướng dẫn chấm nguồn

Cùng một tiêu chí cho cả bốn điều kiện. Chấm trên nguồn văn bản đầy đủ đã khóa; không xem tên điều kiện hay key model trước khi hoàn thành chấm.

- scope_correct: câu hỏi rõ ràng và đánh giá đúng mục tiêu. Câu hỏi lạc đề, tự nhúng một danh sách nhiều lựa chọn dài hoặc bị cắt giữa câu không đạt.
- correct_choices: chọn mọi lựa chọn có căn cứ để trả lời câu hỏi, kể cả hai diễn đạt đồng nghĩa. Không tự gán một lựa chọn là sai chỉ vì khác key model. Nếu không đủ dữ liệu để chọn thì danh sách rỗng.
- wrong_options_plausible: ba lựa chọn còn lại phải là những nhầm lẫn hợp lý, cùng loại và không trùng nghĩa đáp án. Các token/chữ cái rời rạc, số bịa không căn cứ, lựa chọn không cùng loại hoặc lặp đúng đáp án không đạt.
- Chỉ đạt MCQ khi scope_correct, key model đúng, duy nhất một lựa chọn đúng và ba nhiễu hợp lý. JSON/schema được đo riêng.

Phần này mô tả cách reviewer áp dụng tiêu chí đã khóa, được viết khi sinh đang chạy và trước khi mở mapping điều kiện; không phải preregistration độc lập. Các chữ cái trỏ tới một danh sách nhúng trong stem có thể được đối chiếu ngữ nghĩa để ghi nhận lựa chọn đúng, nhưng stem nhiều lựa chọn dài vẫn không đạt câu hỏi rõ ràng.

Reviewer là Codex; chưa có giáo viên/chuyên gia độc lập xác nhận. Packet che nhãn/key nhưng kiểu diễn đạt có thể làm lộ điều kiện. Phân tích chỉ là pilot trên sáu trang đã xem.
