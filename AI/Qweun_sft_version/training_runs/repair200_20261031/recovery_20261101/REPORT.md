# Kết quả SFT quiz 200/20/30

Đã train, chọn checkpoint bằng validation và chạy đủ bốn chế độ test. **Chưa chứng minh được cải thiện chất lượng nội dung; không thay model đang phục vụ.**

Model là checkpoint Qwen3-1.7B gốc của dự án, không gắn adapter CPT; fresh LoRA r=16, alpha=32, dropout=0,05, NF4 trên T4. Hai learning rate 2e-5 và 5e-5, mỗi lượt 2 epoch/50 bước. Không dùng test để chọn checkpoint.

## Chọn bằng validation

| Learning rate | Bước | Đạt đủ 4 tiêu chí /20 | Đúng căn cứ, mục tiêu và một đáp án /15 |
|---|---:|---:|---:|
| 2e-5 | 25 | 0 | 2 |
| 2e-5 | 50 | 1 | 3 |
| 5e-5 | 25 | 3 | 3 |
| 5e-5 | 50 | 2 | 3 |

**Đã khóa 5e-5, bước 25**, đạt 3/20. Checkpoint bước 50 có loss thấp hơn nhưng không có chất lượng validation tốt hơn. SHA adapter: `0fcaf6ca025f1b1d6523204fea289dbb921456a0f7a898d21081087d3dd298e1`.

## Test cùng 30 đầu vào

| Biến thể | JSON cuối /30 | Codec đầu → cuối /30 | 10 luật cũ /24 quiz | Đúng mục tiêu + nguồn + một đáp án /24 | Đủ 4 tiêu chí /24 | Null đúng /6 |
|---|---:|---:|---:|---:|---:|---:|
| base-raw | 25 | 23 → 23 | 20 | 10 | 9 | 0 |
| base-guided | 29 | 28 → 28 | 23 | 10 | 9 | 0 |
| sft-raw | 23 | 9 → 9 | 9 | 4 | 3 | 0 |
| sft-guided | 28 | 9 → 9 | 9 | 4 | 3 | 0 |

Raw là sinh thô. Guided dùng grammar Unicode đã sửa và tối đa **một lần** sửa khi codec báo lỗi. Chỉ chấm nội dung đầu ra cuối; không diễn giải số mẫu sửa được cấu trúc thành số mẫu sửa được nội dung.

| Biến thể guided | Mẫu dùng retry | Sửa codec thành công | Trả null nhầm /24 quiz |
|---|---:|---:|---:|
| base-guided | 2 | 0 | 0 |
| sft-guided | 21 | 0 | 0 |

Chênh lệch số mẫu đạt toàn bộ tiêu chí (SFT − base): raw **-6/30**, guided **-6/30**. Đây là thống kê trên bộ nhỏ này, không phải bằng chứng khái quát hóa hay kiểm định chuyên gia.

Bốn tiêu chí nội dung: đúng mục tiêu/đối tượng, đáp án có căn cứ, chỉ một lựa chọn đúng về nghĩa, ba đáp án nhiễu hợp lý. Trường hợp thiếu dữ kiện phải trả `null`. Đầu ra không qua codec được tính không đạt; các tiêu chí ngữ nghĩa của nó không được đánh giá. Review có lý do theo từng ID/trang nguồn; nội dung trùng hoàn toàn được dùng cùng quyết định để giữ nhất quán.

10 luật cũ chủ yếu kiểm tra cấu trúc, cờ correct và cặp source/quote. Backend gắn quote nguyên văn từ snapshot, vì vậy trích dẫn hợp lệ **không chứng minh đáp án đúng**. Ví dụ SFT raw R200-210 gán chức năng RA cho DL dù nguồn IT3323 trang 290 phân biệt rõ; R200-198 trả khoảng 0,5 trong khi IT4653 trang 478 nêu độ tương đồng 0.

## Dữ liệu và giới hạn

200 train (150 quiz/50 null), 20 validation (15/5), 30 test (24/6). Trang và nhóm giữ riêng giữa các tập, nhưng vẫn dùng cùng ba PDF IT3190, IT4653, IT3323. 30 mẫu test được đối chiếu với 16 trang native text trước khi sinh; không phải benchmark giáo trình mới. Không dùng OCR/hình ở lượt này.

Reviewer là Codex, không phải chuyên gia độc lập. Nhiều yêu cầu đã nêu rõ câu hỏi; một số distractor tham chiếu dễ hoặc khác chủ đề. Bốn tiêu chí trên chưa phải đánh giá đầy đủ về giá trị sư phạm; có câu đạt tiêu chí nguồn/lựa chọn nhưng stem đã cho nhiều gợi ý.

50 mẫu null chiếm 25% số hàng nhưng chỉ **100/11.235 token giám sát (0,89%)**. Đây là dấu hiệu mất cân bằng cần thử nghiệm, chưa chứng minh là nguyên nhân duy nhất của lỗi từ chối. Lượt này giữ nguyên loss để so sánh hai learning rate; chưa áp dụng trọng số theo mẫu.

## Độ tin cậy và artifact

Diagnostic ghi nhớ 8 mẫu đạt 8/8, gồm 4 null; nạp lại adapter vào model gốc mới vẫn 8/8. Đây là kiểm tra cơ chế, không phải held-out. Colab đã thay runtime khi ngắt do không hoạt động; cả bốn checkpoint đã được khôi phục với SHA adapter khớp chính xác và sao lưu đầy đủ cả optimizer trên máy.

Grammar đã sửa lỗi chặn đường token tiếng Việt như Đúng/Đỉnh. Test vẫn có JSON lỗi control character và các đáp án trùng, nên không bỏ validator hoặc nâng số retry không giới hạn. Model chỉ sinh question/answer/distractors hoặc null; backend sở hữu vị trí/cờ đáp án và citation. Codec mặc định đảo đáp án ngẫu nhiên; đánh giá dùng seed theo ID để tái lập. Đã qua 28 kiểm tra dữ liệu/codec và 5 kiểm tra grammar với tokenizer thật.

- [Lựa chọn đã khóa](selection.json)
- [Số liệu tổng hợp](FINAL_EVALUATION.json)
- [Nhận xét theo nội dung test](test_reviews/source_groups.json)
- [Bốn backup đầy đủ](checkpoint_archives/)
- [Trọng số đúng checkpoint được chọn](weights/lr5e5/checkpoint-25/)
- [Adapter và đầu ra test trả về](final/results/final/)

Ưu tiên tiếp theo là sửa chất lượng nhãn/nhiễu và tăng các cặp cùng context nhưng khác mục tiêu, đồng thời thử loss chuẩn hóa theo mẫu để null có trọng số phù hợp. Cần khóa test mới nếu dùng lỗi test này để sửa dataset hoặc chọn cấu hình. Các thay đổi đó chưa được áp dụng vào trọng số đang báo cáo.
