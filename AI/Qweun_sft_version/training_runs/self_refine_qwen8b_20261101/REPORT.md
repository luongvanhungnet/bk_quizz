# Qwen3-8B Self-Refinement — kết quả

**Chưa cải thiện nội dung trên phép thử này:** 16/24 quiz ở bản nháp và 16/24 sau hai vòng; từ chối đúng 0/6. JSON hợp lệ tăng từ 28/30 lên 30/30.

Đã chạy cùng model cho bản nháp và hai vòng phản biện/sửa trên Tesla T4, NF4 4-bit, FP16, thinking tắt. Không thay model phục vụ.

| Phiên bản | JSON /30 | Codec /30 | 10 luật cũ /24 | Đủ 4 tiêu chí /24 | Null đúng /6 | Tổng đạt /30 |
|---|---:|---:|---:|---:|---:|---:|
| round-0 | 28 | 28 | 23 | 16 | 0 | 16 |
| round-1 | 30 | 30 | 24 | 16 | 0 | 16 |
| round-2 | 30 | 30 | 24 | 16 | 0 | 16 |

| Chuyển vòng | Sai → đúng | Đúng → sai | Bản sửa lỗi cấu trúc bị loại | Critic PASS sai |
|---|---:|---:|---:|---:|
| 0_to_1 | 0 | 0 | 0 | 2 |
| 1_to_2 | 0 | 0 | 0 | 2 |

Tổng thời gian các lần generate: **24.2 phút**, so với **3.4 phút** cho bản nháp, khoảng **7.2 lần**. Không tính thời gian cài môi trường/tải/nạp model. Tổng 13,027 token sinh qua 150 lần gọi; không lần nào chạm trần token. GPU được quan sát khoảng 8.313 MiB qua nvidia-smi; số peak tensor PyTorch nằm riêng trong EVALUATION.json.

Critic yêu cầu REVISE nhưng bản sửa vẫn giữ cùng nội dung và vẫn không đạt: vòng 1 **8** mẫu, vòng 2 **10** mẫu. Đây là quan sát về đầu ra, không chứng minh model bỏ qua mọi nhận xét; một số nhận xét cũng sai.

Ví dụ: R200-200 giữ các lựa chọn đồng nghĩa về từ lân cận/ngữ cảnh qua cả hai vòng; R200-212 được critic báo PASS nhưng biến toàn cục chồng với loại phi cục bộ. R200-196 được nhận xét đúng là thiếu số đỉnh bệnh viện, nhưng bản sửa đặt chuỗi "null" vào answer thay vì trả giá trị JSON null. R200-191 bị critic nói đáp án không có căn cứ dù chính bằng chứng nêu màu trắng là biến ẩn.

Bốn tiêu chí: đúng mục tiêu, đáp án có căn cứ nguồn, chỉ một lựa chọn đúng về nghĩa, nhiễu hợp lý. Nhận xét của chính model không được dùng làm nhãn đánh giá. Reviewer là Codex, chưa có chuyên gia độc lập xác minh. Đây là 30 đầu vào test cũ (24 quiz, 6 thiếu dữ kiện), tái sử dụng để chẩn đoán; không phải bằng chứng tổng quát hóa trên test mới.

Hai vòng cố định; bản sửa lỗi codec bị loại và giữ bản trước. Điều này chỉ bảo vệ cấu trúc, không chặn sửa đúng thành sai về nội dung. Chi phí tính cả phản biện và mọi candidate bị loại; JSON hợp lệ hoặc trích dẫn nguyên văn không bảo đảm đáp án đúng.

[Chi tiết, chi phí và chuyển trạng thái](EVALUATION.json) · [Review theo nguồn](reviews/source_groups.json) · [Notebook tái lập](self_refine_colab.ipynb)

Model revision: `b968826d9c46dd6066d109eabc6255188de91218`. Runtime SHA256: `9659f4b5015eb0791019b93f1fa006f0bb8c63953c4daa1566622929c49cb119`.
