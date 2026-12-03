# Thử nghiệm cải thiện quiz 200/20/30 — 31/10/2026

Mục tiêu: kiểm tra cơ chế train trước, sau đó so sánh hai learning rate trên cùng dữ liệu; chọn checkpoint bằng đầu ra validation đối chiếu nguồn. Test chỉ được sinh sau khi đã khóa lựa chọn. Không tự động thay model đang phục vụ.

## Dữ liệu và nguồn

Dataset bất biến: `AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031`. Train 200 (150 quiz, 50 null), validation 20 (15 quiz, 5 null), test 30 (24 quiz, 6 null). Mọi test của các thử nghiệm trước được coi là đã quan sát. Hai mẫu cũ liên quan cách diễn đạt Information Gain không nhất quán bị loại.

98 mẫu cũ được chuyển sang train; 34 mẫu tham chiếu từ bộ curated cũ được tái sử dụng cùng chứng cứ; 34 quiz CNN mới và 34 yêu cầu thiếu thông tin ghép cặp được thêm vào. 34 mẫu curated chỉ tương ứng 18 đáp án/fact khác nhau; số hàng không phải số kiến thức độc lập.

Validation/test mới được khóa theo nhóm và trang, không trùng trang với train. Vẫn dùng cùng ba PDF; đây chưa phải đánh giá trên giáo trình chưa thấy. Nguồn là native text, hình/công thức có thể thiếu. Metadata lưu SHA-256 của PDF, nguồn nguyên văn và lý do tham chiếu. So khớp Unicode chỉ dùng tìm vị trí; quote lưu lại chính substring của PDF.

Reviewer là Codex, không phải chuyên gia độc lập. Nhiều yêu cầu đã nêu khá rõ câu hỏi cần soạn; kết quả chưa chứng minh khả năng tự lập mục tiêu từ yêu cầu rộng. Một số distractor tham chiếu dễ loại do khác chủ đề; phải chấm riêng tính hợp lý của distractor thay vì mặc định target là hoàn hảo.

34 mẫu null mới chủ yếu nói rõ dữ kiện cụ thể chưa được cung cấp. Chúng chưa bao phủ đầy đủ RAG trả đoạn liên quan một phần, đoạn gây nhiễu hoặc chứng cứ mâu thuẫn mà không có tín hiệu “chưa cung cấp” trong yêu cầu. Điểm từ chối của thử nghiệm này phải được hiểu trong phạm vi đó.

## Chẩn đoán và train

Diagnostic 8 mẫu dùng lại chính dữ liệu để đo ghi nhớ, không phải held-out: 4 quiz, 4 null; 96 bước. Kết quả 8/8 khớp target, gồm 4/4 null. Lần preflight đầu thiếu manifest đã dừng trước cập nhật trọng số; log và bản sửa được giữ trong `training_runs/repair200_20261031/smoke`.

Train chính: Qwen/Qwen3-1.7B revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`, fresh LoRA, NF4, r=16, alpha=32, dropout=0.05, hai learning rate 2e-5 và 5e-5, 2 epoch, seed 42, batch 2 × accumulation 4. Không nạp trọng số CPT. Mỗi epoch sinh 20 đầu ra validation bằng greedy và JSON grammar; tối đa 384 token. Giữ cả checkpoint bước 25 và 50.

## Chọn checkpoint và test

`compact_sft_tools/evaluate_repair200.py` tạo packet có yêu cầu, nguồn, tham chiếu và đầu ra thực tế. Từng đầu ra được chấm: đúng phạm vi, đáp án có căn cứ, chỉ một phương án đúng, distractor hợp lý; null phải phù hợp việc thiếu thông tin. Mỗi quyết định cần lý do. Parse lỗi không thể đỗ nhờ cờ semantic.

Chọn theo số mẫu đạt toàn bộ tiêu chí, rồi số quiz đạt; hòa thì ưu tiên checkpoint sớm và learning rate nhỏ. Khóa SHA adapter, SHA review, SHA dataset và `test_used_for_selection=false` vào `selection.json`. Không sửa lựa chọn dựa trên test.

Test so sánh base/SFT × raw/grammar. Với grammar, chỉ retry một lần khi codec báo lỗi; lỗi nội dung chưa có bộ xác minh tự động đáng tin cậy để retry. Báo cáo tách kết quả lần đầu và kết quả sau retry. Grammar kiểm soát hình thức, không chứng minh tính đúng của câu hỏi.

Codec tối giản và bộ luật cũ tiếp tục kiểm tra cấu trúc. Citation do backend gắn từ snapshot nên citation đúng không chứng minh đáp án đúng. Đánh giá nội dung bằng nguồn phải được báo cáo riêng. Chỉ số loss không được dùng thay thế chất lượng quiz.

Runtime và gói upload: `compact_sft_tools/repair_runtime.py`, `package_repair200.py`. Giai đoạn train xuất `repair200_validation.zip`; giai đoạn test chỉ chạy sau khi có `selection.json`, xuất `repair200_final.zip` kèm adapter được chọn. Kết quả cuối được ghi trong thư mục `training_runs/repair200_20261031`.

## Sửa lớp giải mã trước test

Kiểm tra token bằng tokenizer thật tái hiện lỗi parser mặc định của schema nullable lồng nhau: sau chữ `Đ`, đường token hợp lệ của `Đúng`/`Đỉnh ngăn xếp` bị chặn và EOS được cho phép sớm. Truyền `CharacterLevelParserConfig(alphabet=data.tokenizer_alphabet)` ngay khi khởi tạo `JsonSchemaParser` sửa được cả 6 fixture. Bản sửa áp dụng cho `sft_v2_tools/constrained.py`; 5 kiểm tra tokenizer/grammar thật đã qua, gồm hồi quy mới không cho EOS trong JSON dang dở.

Đầu ra validation ban đầu được giữ làm bằng chứng chẩn đoán, không dùng để chọn checkpoint cuối. `compact_sft_tools/repair_decode_v2.py` nạp lại nguyên vẹn bốn adapter đã train, chạy validation lại bằng grammar đã sửa và batch 4. Cùng cấu hình giải mã mới áp dụng cho mọi candidate và cả base/SFT khi test. Không cập nhật trọng số trong bước này. Thời gian của mẫu trong batch là thời gian batch chia số mẫu, không phải độ trễ của một request độc lập.

Bản sửa sinh `redecode_v2/repair200_v2_validation.zip`; sau khi chấm và khóa lựa chọn mới chạy test, xuất `repair200_v2_final.zip`. Đường dẫn checkpoint trong lựa chọn vẫn trỏ tới trọng số ban đầu; SHA adapter được kiểm tra trước khi sinh. Sự thay đổi giao thức diễn ra trước khi sinh test và được lưu riêng, không ghi đè đầu ra cũ.

## Khôi phục sau khi Colab thay runtime — 01/11/2026

Colab ngắt vì không hoạt động và thay VM; checkpoint chỉ nằm trên phiên cũ bị mất. Bản gốc validation và hai bộ validation đã sửa grammar của learning rate 2e-5 đã tải về máy vẫn được giữ. Test chưa chạy.

`package_recovery.py` khôi phục nguyên dữ liệu và tham số train, bỏ phần sinh bằng grammar cũ đã biết lỗi. Callback sao lưu **toàn bộ checkpoint** ngay sau mỗi lần save (có cả trạng thái optimizer để tiếp tục nếu cần), xuất SHA archive và SHA adapter để tải về máy. So sánh SHA adapter với lượt đầu để phân biệt trọng số tái lập chính xác và một lượt train khôi phục mới.

`package_recovery_decode.py` chỉ tái sử dụng hai bộ đầu ra validation cũ nếu SHA adapter, SHA dataset và SHA đầu ra đều khớp. Nếu không khớp thì sinh lại. Mọi checkpoint còn thiếu đầu ra phải được đánh giá trước lựa chọn; không dùng test để khôi phục quyết định. Trọng số/báo cáo khôi phục lưu ở `training_runs/repair200_20261031/recovery_20261101`.
