# Pipeline Codex → nguồn → quiz gọn → kiểm chứng → SFT

Workspace hiện tại: `D:/BKQuiz/AI/Qweun_sft_version/datasets/compact_quiz_seed50_v3_20261030`.
Bản xuất hiện tại: `exports/codex_reviewed_v2/`. Xem `AI/Qweun_sft_version/LATEST_COMPACT_SFT.json`.

## Đã thực hiện

- 50 mẫu do Codex soạn và đối chiếu nguồn: 43 câu SINGLE_CHOICE (4 lựa chọn, 1 đáp án) và 7 yêu cầu thiếu dữ kiện.
- 17 mẫu IT3190, 17 mẫu IT4653, 16 mẫu IT3323; giữ bản PDF gốc, SHA-256, số trang, snapshot native text và các EVIDENCE thực gửi.
- 25 câu thông thường, 10 câu phân biệt khái niệm dễ nhầm, 8 câu áp dụng, 7 từ chối; vị trí đáp án 0/1/2/3 là 11/11/11/10.
- Chia trước khi xuất theo nhóm kiến thức: 40 train, 5 validation, 5 test. Các mẫu cùng trang nguồn không đi qua hai split. Test có 3 câu trả lời được và 2 trường hợp thiếu dữ kiện; cả ba môn đều có trong test.
- Mỗi câu có gold_fact, conditions, lý do đúng/sai của từng lựa chọn, phạm vi stem và đánh giá tính duy nhất. Các lý do kiểm chứng nằm trong audit metadata; target SFT chỉ có câu trả lời cuối cùng theo hợp đồng gọn.
- 50 quyết định duyệt gắn hash nội dung và chuỗi lịch sử append-only. Reviewer origin là `codex`, human/expert_verified đều false. Không giả lập phê duyệt của người dùng hoặc chuyên gia độc lập.
- 43 câu qua 10 luật cũ sau khi dựng JSON chuẩn. Luật cấu trúc/trích dẫn không chứng minh đúng kiến thức. Có thêm 2 oracle số học cho phép trừ trung bình và so sánh ngưỡng.
- Tokenizer Qwen3 được kiểm tra SHA-256 với artifact đã pin. Không tải model. Mọi mẫu dưới 4096 token, không cắt. Labels chỉ gồm assistant content + im_end; prompt, empty think và padding không tính loss.

## Cách chạy

Từ `D:/BKQuiz`, dùng `rag-service/.venv/Scripts/python.exe` đã có dependency.

```powershell
$py = 'D:/BKQuiz/rag-service/.venv/Scripts/python.exe'
$workspace = 'D:/BKQuiz/AI/Qweun_sft_version/datasets/compact_quiz_seed50_v3_20261030'
& $py AI/Qweun_sft_version/compact_sft_tools/core.py --workspace $workspace audit
& $py -m unittest discover -s AI/Qweun_sft_version/compact_sft_tools -p test_core.py -v
```

Tạo một bản seed độc lập từ specs đã khóa (đường dẫn mới, không ghi đè):

```powershell
& $py AI/Qweun_sft_version/compact_sft_tools/author_seed50.py --workspace D:/BKQuiz/tmp/new-compact-seed
```

Duyệt từng mẫu, ghi rõ reviewer và origin. Sửa mẫu cần tạo workspace/version mới; quyết định cũ không áp dụng cho hash mới.

```powershell
& $py AI/Qweun_sft_version/compact_sft_tools/core.py --workspace $workspace review --id CQ50-001 --decision accept --actor 'Nguoi-duyet' --origin human --note 'Da doi chieu nguon va ca bon lua chon.'
& $py AI/Qweun_sft_version/compact_sft_tools/core.py --workspace $workspace export --output D:/BKQuiz/tmp/approved-export --human-only
```

Không có `--human-only` thì bản xuất có thể chứa mẫu được Codex duyệt, nhưng metadata vẫn ghi origin và không gắn nhãn human_verified. Chỉ quyết định mới nhất, accept và đúng sample hash mới được xuất; reject/revise hoặc thay đổi nội dung sẽ loại mẫu. Không ghi đè export đã tồn tại.

Kiểm tra token và tạo labels, dùng tokenizer đầy đủ đã pin (bản adapter SFT local thiếu chat_template/merges không dùng trực tiếp):

```powershell
& $py AI/Qweun_sft_version/compact_sft_tools/preflight.py --export D:/BKQuiz/tmp/approved-export --tokenizer AI/data_preprocessing/training_evaluations/cpt_27courses_20261023_001/extracted/cpt_27courses_20261023_001/train/adapter
```

## Duyệt riêng khỏi bước sinh

`REVIEW_PACKET.md` hiển thị câu, nguồn và lý do cho từng phương án. `blind-packet.jsonl` đảo lựa chọn và không hiển thị đáp án/giải thích của tác giả; khóa đối chiếu lưu riêng trong `blind-key.json`. Đây là thiết kế packet che đáp án, không phải tuyên bố Codex đã được chấm mù hoặc có một reviewer độc lập.

Reviewer trả JSONL gồm id, packet_sha256, choice (`A`–`D`, `INSUFFICIENT_EVIDENCE` hoặc `AMBIGUOUS`), reviewer và origin (`human`/`model`/`codex`).

```powershell
& $py AI/Qweun_sft_version/compact_sft_tools/review_packets.py --workspace $workspace --responses D:/BKQuiz/tmp/blind-reviews.jsonl
```

Lệnh này chỉ tính đồng ý với khóa tham chiếu, không tự accept mẫu và không coi đồng ý là độ chính xác chuyên gia.

## Mốc 200 rồi 1.000

`planning/200.work-orders.jsonl` có 150 nhiệm vụ bổ sung; `planning/1000.work-orders.jsonl` là kế hoạch 950 nhiệm vụ tính từ seed 50. Đây là work orders chưa có source/fact/split, không phải dữ liệu train và không được tính là mẫu đã sinh. Khóa nhóm validation/test hiện tại được giữ nguyên.

Mốc 200 cần bổ sung nhóm kiến thức mới và các mẫu có questionPlan/cognitiveLevel/complexityProfile đúng constraint thật của ứng dụng. Không chỉ diễn đạt lại 50 câu để đủ số lượng. Khi có 150–200 mẫu được duyệt, chạy thử với base và nhánh CPT27, dùng validation để chọn cấu hình; test không dùng sinh thêm dữ liệu hay chọn checkpoint. Chỉ mở rộng tiếp khi có kết quả đánh giá nội dung.

Pilot hiện tại dùng một câu mỗi request và chế độ difficulty cũ của hợp đồng gọn, chưa đại diện toàn bộ mức L1–L5 hoặc request nhiều câu. Không gắn profile định lượng giả để vượt constraint. Các ví dụ từ chối đều có nội dung đủ để đi qua bộ lọc text, nhưng thiếu thông tin cụ thể yêu cầu; không train model trên context chỉ tiêu đề mà runtime đã chặn trước model.

## Giới hạn

Ba PDF đã xuất hiện trong CPT27. Cách chia này đo tác vụ trên nhóm kiến thức được giữ riêng trong SFT mới, không chứng minh tổng quát hóa sang giáo trình chưa thấy. Bộ 9 câu đã dùng chẩn đoán trước đó chỉ còn là regression/development set. Snapshot native text không thay thế OCR/VLM cho hình/công thức. Kiểm tra near-duplicate dùng heuristic từ vựng, không chứng minh không có trùng ý nghĩa. Một số distractor trong pilot cố ý ở mức dễ; cần tăng tính hợp lý và độ phủ ở mốc 200.

Không sửa các dataset SFT cũ, không thay serving model, không bắt đầu training hoặc tải GPU. Chưa có mức cải thiện model được đo từ bộ dữ liệu này.
