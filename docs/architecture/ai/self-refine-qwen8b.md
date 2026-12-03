# Qwen3-8B self-refinement trên Colab T4

Thử nghiệm ngày 01/11/2026, không thay model phục vụ. Qwen3-8B chính thức, không phải bản Base, chạy NF4 4-bit, FP16, batch 1, thinking tắt. Revision Hugging Face được khóa và lưu trước khi nạp model.

Mỗi đầu vào có ba phiên bản: bản nháp, sau vòng phản biện/sửa thứ nhất, sau vòng thứ hai. Cùng một model thực hiện cả ba vai trò, dùng prompt riêng. Mỗi vòng nhận lại mục tiêu và nguồn gốc, không nối lịch sử vô hạn. Critic phải kiểm tra đúng mục tiêu, căn cứ nguồn, một đáp án đúng về nghĩa, và nhiễu hợp lý; có quyền bác bỏ null hoặc yêu cầu null nếu thiếu dữ kiện. Nhận xét được lưu với kiểm tra schema và trích nguyên văn, không được coi là ground truth.

Giới hạn 384 token cho mỗi lần sinh, 4096 token đầu vào; đầu vào quá dài bị chặn thay vì cắt âm thầm. Hai vòng cố định giúp so sánh theo cặp. Không dừng vì model tự báo PASS. Nếu bản sửa không qua codec, giữ bản trước và lưu cả bản sửa bị loại; việc chấp nhận cấu trúc không bảo đảm chất lượng ngữ nghĩa. Không có vòng sửa định dạng ẩn hoặc retry vô hạn.

30 đầu vào lấy từ bộ test cũ của repair200, gồm 24 yêu cầu có căn cứ và 6 thiếu dữ kiện. Đây là chẩn đoán tái sử dụng test, không phải test mới độc lập. Gói đưa lên Colab chỉ chứa system/user và nguồn, không có đáp án tham chiếu, proof hay quyết định đánh giá. So sánh chính là ba phiên bản của cùng Qwen3-8B; không gán khác biệt so với Qwen3-1.7B hoàn toàn cho self-refinement.

Kết quả cần chấm bằng 10 luật cũ và review nguồn bốn tiêu chí riêng với critic của model, báo cả số sửa đúng thành sai, sai thành đúng, null đúng/sai, tổng token, thời gian và VRAM. Reviewer Codex không thay thế chuyên gia độc lập. Chỉ coi là cải thiện khi dữ liệu thực nghiệm hỗ trợ kết luận.

Mã: `AI/Qweun_sft_version/compact_sft_tools/self_refine.py`. Gói và notebook: `AI/Qweun_sft_version/training_runs/self_refine_qwen8b_20261101/`. Tạo gói: `python AI/Qweun_sft_version/compact_sft_tools/package_self_refine.py`; lệnh này cố ý từ chối ghi đè input đã khóa. Để tái chạy, mở `self_refine_colab.ipynb`, chọn T4 và tải `self_refine_input.zip` vào `/content/`; sau đó chạy setup, launch, progress, export. Không chạy launch lần nữa khi tiến trình cũ còn hoạt động. Kết quả lưu sau từng bước, có thể tiếp tục bằng cùng input và runtime SHA sau khi tiến trình trước đã dừng.

Kết nối MCP cũ bị `anyio.BrokenResourceError` khi trình duyệt đến sau khi phiên khởi tạo client đã hết hạn. Lượt triển khai dùng một phiên mới của đúng server Colab MCP đã cấu hình, qua SDK FastMCP. Không sửa hoặc bỏ xác thực token/origin; server vẫn chỉ nghe IPv4/IPv6 loopback. Tương tác UI chỉ để xác nhận kết nối MCP và chọn GPU; chỉnh sửa/chạy notebook dùng MCP.

Nếu `files.download` gặp lỗi hiển thị JavaScript, đóng thông báo rồi tải ZIP đã tạo từ Files → menu của file → Download. Không cần đổi cookie/security hoặc tải lại scratchpad. Luôn kiểm tra SHA-256 được in trong cell trước khi giải nén. Artifact kết quả không chứa trọng số model; model chính thức được tái tải theo revision đã khóa.
