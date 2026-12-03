# Pilot dữ liệu SFT quiz gọn – 50 mẫu

Đã triển khai bộ công cụ tạo dữ liệu, kiểm tra nguồn, kiểm chứng từng phương án, sổ duyệt gắn hash và xuất SFT. Bản được chọn là **v3**, export **codex_reviewed_v2**.

## Dữ liệu đã tạo

| Nội dung | Số lượng |
|---|---:|
| Tổng mẫu | 50 |
| Quiz 4 lựa chọn, 1 đáp án | 43 |
| Thiếu dữ kiện → từ chối | 7 |
| Train / validation / test | 40 / 5 / 5 |
| IT3190 / IT4653 / IT3323 | 17 / 17 / 16 |
| Nhóm kiến thức khóa split | 21 |

Test gồm 3 câu trả lời được và 2 yêu cầu thiếu dữ kiện, bao phủ cả ba môn. Vị trí đáp án trong 43 câu: 11/11/11/10.

## Kiểm chứng

- 50/50 mẫu qua hợp đồng compact. Snapshot nguồn được đối chiếu lại với chính trang PDF và SHA-256 nguồn. Không có trang nguồn chung giữa các split trong bộ này.
- 43/43 quiz qua nguyên 10 luật của đợt đánh giá cũ sau khi dựng JSON chuẩn. 7 mẫu từ chối không được tính là quiz qua luật.
- Có gold_fact, điều kiện câu hỏi và lý do riêng cho bốn phương án. Codex đã đối chiếu nguồn; không giả lập reviewer độc lập hoặc người dùng phê duyệt.
- Hai ví dụ số học có oracle xác định: so sánh ngưỡng 8 > 5 và trừ trung bình của 2, 4, 6.
- Tokenizer/template khớp hash Qwen3 đã pin; 50/50 mẫu dưới 4096 token, dài nhất 711 token. Không truncation. Labels chỉ gồm assistant content + EOS.
- Bộ công cụ có 14 kiểm thử qua: nhãn đáp án/proof xung đột, nguồn/trang sai, nội dung đã đổi, quyết định mới nhất, xuất theo reviewer origin, không ghi đè và JSONL Unicode.

## Artifact sử dụng

- [Đọc 50 mẫu, nguồn và lý do từng phương án](REVIEW_PACKET.md)
- [Train JSONL](exports/codex_reviewed_v2/train.messages.jsonl)
- [Validation JSONL](exports/codex_reviewed_v2/validation.messages.jsonl)
- [Test JSONL](exports/codex_reviewed_v2/test.messages.jsonl)
- [Báo cáo tokenizer](exports/codex_reviewed_v2/tokenization_report.json)
- [Quyết định duyệt có provenance](reviews.jsonl)
- [Packet không hiển thị đáp án tác giả](blind-packet.jsonl)
- [Kế hoạch mở rộng](expansion_plan.json)

## Phần chưa thực hiện

Chưa train model, chưa tạo 200 hoặc 1.000 mẫu. Đã lập 150 nhiệm vụ cần bổ sung để đạt 200 và kế hoạch 950 nhiệm vụ từ seed để đạt 1.000; các work orders chưa được coi là dữ liệu train. Theo lộ trình, cần bổ sung source/fact riêng, kiểm chứng rồi chạy pilot 150–200 mẫu trước khi mở rộng tiếp.

Pilot hiện chỉ có request một câu theo hợp đồng compact/difficulty cũ; chưa bao phủ toàn bộ questionPlan/cognitiveLevel/complexityProfile của ứng dụng. Mốc 200 phải bổ sung các chế độ này bằng profile trung thực, không gán số để vượt constraint.

Human_verified và expert_verified đều false. Ba PDF đã được CPT27 nhìn thấy; test giữ riêng nhóm kiến thức trong SFT mới, không phải kiểm tra giáo trình hoàn toàn mới. Chưa có bằng chứng model đã cải thiện. Chín câu benchmark trước chỉ dùng regression/development, không làm final test độc lập.
