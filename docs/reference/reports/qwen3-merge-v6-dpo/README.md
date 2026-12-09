# Hồ sơ thực nghiệm merge, V6 và DPO

Thư mục này lưu kết quả tóm tắt và thông tin định danh cần để đối chiếu
[báo cáo chất lượng câu hỏi](../../../DANH-GIA-CHAT-LUONG-NOI-DUNG-CAU-HOI-AI.md).
Các tệp JSON được sao chép từ kết quả đã kiểm tra trong workspace.

- [Merge manifest](merge.json) ghi hash ba adapter đầu vào, revision của base và hash đầu ra.
- [Điểm kiểm tra nhiều mức](merge-mixed-scores.json) và [điểm năm câu L1](merge-easy-scores.json) so sánh merge với CPT27 smoke bước 1.
- [Điểm năm câu L1 sau V6](v6-easy-scores.json) và [kiểm tra từ chối V6](v6-validation-gate.json) ghi kết quả của checkpoint tiếp tục huấn luyện.
- [Phân bố cặp DPO](dpo-data-gate.json), [hồ sơ huấn luyện đã xác minh](dpo-training.json), [kiểm tra từ chối DPO và SFT đối chứng](dpo-validation-status.json) và [điểm năm câu L1 sau DPO](dpo-easy-scores.json) ghi kết quả pilot.

Trọng số, ZIP huấn luyện và dữ liệu làm việc vẫn nằm trong các thư mục
`tmp/qwen3-top3-merge/`, `tmp/qwen3-top3-v6/` và `tmp/qwen3-targeted-dpo/`.
[Manifest runtime](../../../../AI/qwen3_17b_versions/distillation-runtime/manifest.json)
ghi checksum để đối chiếu gói mô hình. Cung cấp tệp `Qwen3_Top3_Merge.gguf`
riêng cho môi trường triển khai và xác minh SHA-256 theo manifest.
