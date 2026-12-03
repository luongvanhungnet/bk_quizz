# Phương pháp 2: sinh MCQ theo ba công đoạn

Qwen3-8B revision `b968826d9c46dd6066d109eabc6255188de91218`, NF4 4-bit, FP16, batch 1, thinking tắt, chạy trên Tesla T4 qua Colab MCP. Không fine-tune hoặc thay model phục vụ.

1. **Sinh câu hỏi:** mục tiêu + nguồn + đáp án đã được đối chiếu. Model chỉ trả câu hỏi; backend giữ nguyên đáp án.
2. **Giải thích và kiểm chứng:** nguồn + mục tiêu + câu hỏi + đáp án. Model trả trạng thái SUPPORTED/UNSUPPORTED/INSUFFICIENT, question_ok, giải thích, bằng chứng và lý do. Chỉ đi tiếp khi SUPPORTED, question_ok=true, lời giải có nội dung và bằng chứng tìm được trong nguồn.
3. **Sinh distractor:** nguồn + mục tiêu + câu hỏi + đáp án + giải thích + bằng chứng. Chỉ trả ba nhiễu. Backend kiểm tra schema, độ dài, số lựa chọn, chuỗi rỗng và trùng sau chuẩn hóa.
4. **Kiểm tra cuối:** model kiểm tra mục tiêu, đáp án, lời giải, đúng một lựa chọn đúng, nhiễu hợp lý, câu hỏi không tiết lộ đáp án. Chỉ xuất MCQ khi tất cả cờ là boolean true và codec hợp lệ. Mọi câu bị chặn vẫn được lưu để đánh giá tỷ lệ loại nhầm. Không có retry hoặc vòng sửa ẩn.

Bằng chứng model viết được căn chỉnh theo NFD và khoảng trắng để xử lý văn bản PDF; backend lấy lại **chuỗi con gốc**, không thay nguồn bằng trích dẫn đã diễn đạt lại. Khớp chuỗi không chứng minh quan hệ suy ra; vẫn cần review ngữ nghĩa theo nguồn. Không tự động chứng minh ba lựa chọn sai về nghĩa chỉ bằng kiểm tra trùng chuỗi.

MCQ xuất cuối có bốn lựa chọn, đúng một cờ correct, lời giải thật từ bước 2 và citation lấy từ nguồn gốc. Ba biến thể được giữ riêng: control (sinh đồng thời một lần), candidate (sau ba công đoạn, trước gate cuối), accepted (sau gate cuối). Trạng thái lỗi tách rõ thiếu seed, JSON lỗi, không qua kiểm chứng và không qua kiểm tra cuối; không coi mọi trường hợp bị chặn là nguồn thiếu dữ kiện.

## Đáp án đầu vào và đối chứng

Dùng lại 30 yêu cầu cũ của repair200. **24 câu có đáp án tham chiếu được Codex đối chiếu nguồn trước đây**, chưa có chuyên gia độc lập xác nhận. Gói đưa lên model có các đáp án này theo đúng yêu cầu của phương pháp; không chứa distractor hoặc proof tham chiếu. Ledger lưu nguồn/trang và SHA của bản audit. Đây là thử nghiệm có đáp án được cung cấp, không phải kiểm tra model tự tìm đáp án.

Baseline một lần gọi cũng nhận đúng mục tiêu + nguồn + đáp án đó, và phải sinh câu hỏi, giải thích, evidence và nhiễu trong một lần. Không so sánh trực tiếp số đạt với Self-Refinement trước đây để quy toàn bộ chênh lệch cho chia bước, vì thử nghiệm cũ không được cung cấp đáp án.

Sáu yêu cầu không có đáp án kiểm chứng bị host chặn **trước mọi lần gọi LLM** với MISSING_VERIFIED_ANSWER. Báo riêng, không tính thành 6/6 từ chối đúng của LLM. Khi vận hành trên dữ liệu mới cần một bước tạo và duyệt seed riêng; pipeline này chưa giải quyết tự động công đoạn đó. Không dùng sáu nhãn thiếu seed để kết luận model biết phát hiện nguồn thiếu thông tin.

Đánh giá chính trên 24 đầu vào có seed: bốn tiêu chí nguồn như cũ, số câu xuất được, độ chính xác trên các câu được chấp nhận, số candidate tốt bị loại, chất lượng lời giải và dấu hiệu lộ đáp án. Lưu chi phí từng công đoạn và số đầu ra chạm giới hạn token. Tái dùng test cũ chỉ để chẩn đoán, không phải benchmark độc lập.

## Tệp và cách chạy

- Runtime: `AI/Qweun_sft_version/compact_sft_tools/mcq_three_stage.py`.
- Gói, notebook, ledger, trạng thái và kết quả: `AI/Qweun_sft_version/training_runs/mcq_three_stage_qwen8b_20261101/`.
- Kiểm tra giao thức: `rag-service/.venv/Scripts/python.exe -m unittest discover -s AI/Qweun_sft_version/compact_sft_tools -p test_mcq_three_stage.py`.
- Notebook: `mcq_three_stage_colab.ipynb`; chọn T4, tải `mcq_three_stage_input.zip` vào `/content/`, chạy setup, run, progress, export. Setup kiểm tra Python/pip và bộ thư viện; dùng lại môi trường CUDA khỏe, chỉ cài vào venv khi probe không đạt.
- Tải ZIP kết quả qua Files → Download và kiểm tra SHA-256 được in trong cell. Giữ archive gốc và toàn bộ đầu ra từng công đoạn. Sau khi tiến trình trước dừng, có thể chạy tiếp từ checkpoint bằng đúng input/runtime SHA. Không khởi chạy hai tiến trình đồng thời trên cùng thư mục.

Lượt triển khai dùng các lệnh thêm/chạy/đọc cell của chính Colab MCP qua SDK FastMCP. Khi tab nền ngừng phản hồi và lệnh MCP timeout, mở phiên MCP mới; GPU và các tệp trong `/content/` của runtime hiện tại vẫn được kiểm tra trước khi tiếp tục. Không bỏ xác thực token/origin hoặc thay đổi cookie/security.

Đánh giá lời giải lưu riêng hai nhãn: được nguồn hỗ trợ và thực sự giải thích vì sao đáp án đúng. Một nhận xét “câu hỏi phù hợp với nguồn” không thay thế lời giải kiến thức. Review nguồn của Codex là bước đánh giá ngoài pipeline, chưa phải xác minh chuyên gia.

Giới hạn thiết kế: nhiều mục tiêu cũ đã viết sẵn dưới dạng câu hỏi, nên phép đo này chủ yếu kiểm tra lắp MCQ và nhiễu, không chứng minh khả năng tạo câu hỏi mới hoặc mức nhận thức cao hơn. Baseline có trần 384 token; bốn bước có tổng trần lớn hơn và prompt khác nhau. Đây là so sánh hai pipeline có cùng đầu vào, chưa cô lập riêng tác động của việc chia bước với ngân sách token ngang nhau.
