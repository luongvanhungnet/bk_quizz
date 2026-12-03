# Kết quả pilot compact SFT — 30/10/2026

Đã train thật trên Google Colab Tesla T4, tải adapter về máy và đánh giá. **Chưa ghi nhận cải thiện chất lượng quiz; không thay model đang phục vụ bằng adapter này.** Loss giảm nhưng đầu ra vẫn lỗi trùng lựa chọn và nhiều phương án đúng.

## Huấn luyện

- Qwen/Qwen3-1.7B, revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`.
- Nhánh **base + compact SFT**, không tải hay tiếp tục adapter CPT27.
- Dữ liệu `compact_quiz_seed50_v3_20261030`, export `codex_reviewed_v2`: 40 train / 5 validation / 5 test. Chia theo nhóm kiến thức; test gồm 3 yêu cầu sinh quiz và 2 yêu cầu thiếu dữ kiện.
- QLoRA NF4 4 bit, r=16, alpha=32, dropout=0,05; 17.432.576 tham số train. Batch 1, tích lũy 4, learning rate 1e-4, seed 42, 3 epoch / 30 bước.
- Labels chỉ tính assistant content và EOS; prompt/padding/empty think không tính loss. Tokenizer local đã pin; cả 50 chuỗi token và labels được đối chiếu lại trong runtime. Không cắt mẫu; dài nhất 711 token.
- Thời gian train: **391,36 giây**. Chọn checkpoint-30 bằng validation loss, không dùng test để chọn checkpoint hoặc sửa dữ liệu.
- Torch 2.11.0+cu130, transformers 4.57.6, peft 0.18.1, accelerate 1.12.0, bitsandbytes 0.49.1. Phép tính CUDA thực đã chạy thành công.
- Validation loss: **3,8273 → 1,3356**. Sau epoch 1/2/3: 1,5918 / 1,3650 / 1,3356. Test teacher-forced loss: 1,1065. Các loss này không phải độ chính xác quiz.
- Adapter tải về có 392 tensor; cả 196 tensor LoRA B đều khác 0, khác với khởi tạo B=0 của fresh LoRA. Đây là adapter, không phải full weights/GGUF.

## Thiết kế đánh giá

Base và SFT nhận đúng cùng 5 input giữ riêng, cùng tokenizer/template, greedy decoding, thinking=false, max_new_tokens=1000, không grammar, không sửa JSON, không retry. Tất cả đầu ra base được lưu trước train và không tham gia quyết định checkpoint. SFT dùng checkpoint tốt nhất theo validation.

Đây là kiểm tra model sinh thô kết hợp codec thật của ứng dụng, chưa chạy toàn bộ REST/RAG/cognitive repair stack. Khác lượt benchmark 9 câu trước: bộ test này có input khác và có 2 refusal. Không so sánh trực tiếp tỷ lệ với benchmark 9 câu.

JSON compact được kiểm tra nghiêm ngặt, sau đó codec dựng canonical quiz và chấm **10 luật cũ giữ nguyên**. Từ chối không phải quiz nên không được xem là trượt luật quiz; đánh giá refusal riêng. Luật nguồn kiểm tra quote là chuỗi nguyên văn của đúng source; không chứng minh quote hỗ trợ kết luận.

| Tiêu chí | Base | Sau SFT |
|---|---:|---:|
| JSON parse được, không sửa | 5/5 | 4/5 |
| Qua hợp đồng compact, gồm cả refusal | 3/5 | 2/5 |
| Quiz qua 10 luật cũ trong 3 yêu cầu đủ dữ kiện | 2/3 | 1/3 |
| Từ chối hợp lệ ở 2 yêu cầu thiếu dữ kiện | 0/2 | 1/2 |
| Quiz chưa thấy lỗi nội dung rõ ràng qua rà soát Codex | 1/3* | 0/3 |

*CQ50-007 của base trả mục tiêu lấy thông tin hữu ích, phù hợp nguồn; stem chưa giới hạn rõ “theo nguồn” và distractor khá rộng. Chỉ là đánh giá có điều kiện của Codex, không phải phê duyệt chuyên gia.

Nếu đếm mọi quiz đầu ra bất kể yêu cầu ban đầu, base có 3 output qua 10 luật, SFT có 1. Con số 3 của base bao gồm CQ50-032 bịa “57 ms” ở yêu cầu đáng lẽ phải từ chối; **không được coi là 3 kết quả đúng**.

## Lỗi từng trường hợp

| ID / nguồn (trang PDF) | Base | Sau SFT |
|---|---|---|
| CQ50-007 / IT3190 p83 | Đáp án mục tiêu thông tin hữu ích được hỗ trợ; có caveat về phạm vi stem/distractor. Qua 10 luật. | A=C và B=D, hai cặp lựa chọn trùng. Bị codec chặn. |
| CQ50-017 / IT3190 p83 | Biết thiếu số quan sát nhưng trả status thiếu dữ kiện cùng một câu hỏi, evidence_ids rỗng, thiếu reason. Không dùng được. | Ý định từ chối phù hợp nguồn, nhưng thiếu dấu `}` cuối JSON. Không sửa để tính điểm. |
| CQ50-031 / IT4653 p285 | A nói tối ưu cho di động; D nói nhỏ gọn/nhanh trên di động. Cả A và D đều đúng, dù chỉ đánh dấu D. Qua luật cấu trúc nhưng không đạt nội dung. | A=C=D nguyên văn. Bị codec chặn. |
| CQ50-032 / IT4653 p285 | Lấy số trang in trên slide `57` làm `57 ms`. Nguồn không chứa phép đo. Quote nguyên văn vẫn qua luật cũ. | Từ chối đúng, JSON hợp lệ: thiếu mô hình/điện thoại/phép đo cụ thể. |
| CQ50-048 / IT3323 p215 | A=D nguyên văn; không có đáp án duy nhất. Bị codec chặn. | A (tổng hợp từ nút con) và C (kế thừa từ cha/anh em) cùng đúng với stem hỏi đặc điểm khác nhau. Qua 10 luật nhưng không đạt nội dung. |

Rà soát do Codex đối chiếu đúng snapshot nguồn và các phương án; không có người/chuyên gia độc lập hoặc chấm mù. Chi tiết nguồn và raw output nằm trong `SEMANTIC_REVIEW.md` và các file trả về.

## Kết luận và bước tiếp theo

Pilot 40 mẫu làm model học được kiểu JSON gọn và cải thiện một trường hợp từ chối, nhưng chưa cải thiện chất lượng quiz tổng thể. Validation loss giảm không chuyển thành đáp án duy nhất hoặc distractor tốt. Bộ test 5 mẫu quá nhỏ để ước lượng ổn định hay kết luận về tổng quát hóa.

Giữ adapter làm artifact thử nghiệm. Chưa có lượt train CPT+SFT mới. Không suy ra nhánh CPT27 sẽ tốt hay kém hơn từ lượt base+SFT này.

Mốc tiếp theo nên hoàn thành 150–200 mẫu train được duyệt như kế hoạch, tăng ví dụ phân biệt các phương án đều đúng một phần, câu hỏi giới hạn rõ đối tượng/điều kiện, refusal với số trang và số đo. Đây là giả thuyết cải thiện cần kiểm nghiệm, chưa chứng minh nguyên nhân lỗi. Dùng validation để chọn lịch train; giữ 5 test này thành benchmark đã quan sát, khóa một tập test mới độc lập trước vòng tiếp theo. Không sửa các target giữ riêng để khớp output.

Production vẫn cần grammar và codec kiểm tra JSON/option; grammar có thể hạn chế sai cú pháp nhưng không tự sửa hai phương án đúng. Không bật adapter này cho người dùng chỉ vì train hoàn tất.

## Artifact và tính toàn vẹn

- Input ZIP SHA-256: `f87bf2d49a90a1ffb26d159a18870d2ad0304abfc08ecc4dd1267c17b0ca0e4b`.
- Result ZIP SHA-256 đã đối chiếu với dòng Colab `PILOT_COMPLETED`: `e395de725b21c37e2ad32ab68a6e7cc1378134218e8fe2595e75b3fea6e14751`.
- `compact_pilot_results.zip`: adapter, tokenizer, config, môi trường, trainer state, loss và 10 raw outputs.
- `returned/automatic_evaluation.json`: codec và 10 luật cũ.
- `returned/completed.json`: bằng chứng 30 bước, checkpoint-30 và metric từ Colab.
- Code tái lập: `AI/Qweun_sft_version/compact_sft_tools/train_pilot.py`, `evaluate_pilot.py`, `package_pilot.py`, `make_pilot_notebook.py`.
- 14 unit test pipeline đạt; evaluator được kiểm tra bằng fixture reference riêng trong thư mục tạm, không lưu fixture vào kết quả model.
