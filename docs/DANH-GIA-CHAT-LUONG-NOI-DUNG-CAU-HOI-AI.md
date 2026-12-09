# Đánh giá chất lượng nội dung câu hỏi do AI sinh trong BKQuiz

**Kết luận thực nghiệm:** Trên 15 ca phân cụm, checkpoint CPT thử ở bước 1 có nhiều câu đạt cả ba tiêu chí nhất trong nhóm đại diện, 5/15. SFT native đạt 4/15 với cùng tổng điểm. Trong thử nghiệm mới, cả DPO và SFT đối chứng đều sinh quiz ở ít nhất một ca thiếu dữ kiện, vượt mức 0 của bản merge gốc. BKQuiz giữ bản merge gốc làm mốc so sánh.

## Dữ liệu có thể xem trên web

Mở **`/danh-gia-cau-hoi-ai.html`** trên frontend BKQuiz khi chạy local hoặc khi bản build tương ứng được triển khai. [Tệp HTML](../frontend/public/danh-gia-cau-hoi-ai.html) cũng mở trực tiếp được. Trang hiển thị 30 ca, có bộ lọc theo mức và phiên bản. Mỗi ca có yêu cầu, đoạn nguồn, đáp án và lời giải tham chiếu. Với 15 ca benchmark, trang hiển thị 90 đầu ra gốc cùng phiếu chấm và lý do theo từng ca.

Tập phân cụm có sáu ca ở mỗi mức. L1 kiểm tra nhớ, L2 hiểu, L3 áp dụng, L4 phân tích, L5 thử thách. Benchmark T4 chọn ba ca đầu ở mỗi mức. Cả 30 ca đều có đủ dữ kiện. Mỗi đầu vào chỉ gửi yêu cầu và đoạn nguồn cho mô hình. Câu mẫu, đáp án, lời giải và trích dẫn dành cho khâu chấm. [Tập ca JSONL](../rag-service/evaluation/datasets/clustering-quiz-test.jsonl) · [Hồ sơ benchmark](../rag-service/evaluation/reports/clustering-t4-15/README.md)

## Cách chấm chất lượng nội dung

1. **Đáp án đúng và duy nhất.** Xét đủ bốn lựa chọn theo chính câu hỏi mà mô hình tạo. Chỉ một lựa chọn được phép đúng và nó phải trùng với đáp án được đánh dấu. Ví dụ, trong K-means, “tâm cụm” và “trung bình các điểm trong cụm” có thể mô tả cùng một đáp án. Dùng một phương án làm đáp án và phương án kia làm nhiễu khiến câu trượt tiêu chí.
2. **Bám nguồn.** Cách giải phải suy ra từ đoạn nguồn và dữ kiện trong yêu cầu. Với ca chọn hạt nhân mới, cần giữ nguyên các cặp khoảng cách trong câu hỏi, lấy khoảng cách nhỏ nhất của từng ứng viên và chọn giá trị lớn nhất trong số đó. Chọn đúng một chữ cái khi đề bỏ mất bảng khoảng cách vẫn làm mất căn cứ để người học tự giải.
3. **Nhiễu hợp lý.** Ba nhiễu phải sai, khác nhau về nghĩa, cùng loại với đáp án và phản ánh nhầm lẫn có thể gặp. Lặp ý bằng cách đổi vài từ vẫn là trùng. Ví dụ, “K-means không nhạy với ngoại lai” và “ngoại lai không ảnh hưởng kết quả phân cụm” cùng phủ nhận một ảnh hưởng.

Mỗi tiêu chí được 0 hoặc 1 điểm, chấm độc lập. **Câu đạt 3/3** là chỉ số gần nhất với số câu có thể dùng theo rubric. Tổng điểm phản ánh cả các câu đạt một phần. Ví dụ, 15/45 điểm có thể đến từ năm câu đạt đủ hoặc nhiều câu đạt một phần. Kiểm tra JSON và khả năng đọc đầu ra được ghi riêng với nội dung. Chấm theo phiếu ẩn tên mô hình, trích lý do theo ca và giữ đầu ra nguyên gốc để kiểm tra lại. Benchmark T4 sử dụng DeepSeek V4 Pro làm giám khảo. [Rubric gốc](reference/ai/danh-gia-quiz-rag-clustering.md) · [Điểm và lý do từng ca](../rag-service/evaluation/reports/clustering-t4-15/rubric-scores.json)

## Kết quả trên cùng 15 ca phân cụm

Mỗi nhóm chọn một bản đại diện theo hướng huấn luyện. Bản gốc là đối chứng. Những checkpoint khác của cùng hướng vẫn có trong kết quả đầy đủ.

| Hướng | Phiên bản | Duy nhất /15 | Bám nguồn /15 | Nhiễu /15 | Tổng /45 | Đạt 3/3 |
|---|---|---:|---:|---:|---:|---:|
| Gốc | Qwen3-1.7B | 3 | 4 | 3 | 10 | 3/15 |
| Tiếp tục tiền huấn luyện | cpt27_smoke_1 | 5 | 5 | 5 | 15 | 5/15 |
| Tinh chỉnh có giám sát | sft_native | 5 | 6 | 4 | 15 | 4/15 |
| Tối ưu ưu tiên | Distillation_v5 | 2 | 4 | 2 | 8 | 2/15 |
| Phản hồi lặp | Distillation_v6 | 3 | 5 | 3 | 11 | 3/15 |
| Học tăng cường | Distillation_v7 (pilot) | 3 | 5 | 3 | 11 | 3/15 |

CPT smoke bước 1 và SFT native cùng đạt 15 điểm, nhưng phân bố lỗi khác nhau. Nếu ưu tiên số câu đạt đủ, CPT đứng đầu trong nhóm này. SFT native có thêm một ca bám nguồn và có ít hơn một ca nhiễu hợp lý. Trên L4, cả sáu phiên bản đều đạt 0/9. Trong toàn bộ benchmark 23 phiên bản, chỉ Minimal100 ghi 1/9 ở L4. Cỡ mẫu nhỏ và chỉ có một tài liệu, nên kết quả có giá trị để chỉ ra lỗi cụ thể, chưa đủ để xếp hạng tổng quát.

## Tách chất lượng quiz khỏi hành vi từ chối

Tập phân cụm toàn ca đủ dữ kiện, vì vậy cần một phép đo riêng có ca thiếu dữ kiện. Pilot mới dùng tập validation đóng băng gồm **50 ca đủ và 10 ca thiếu** từ tài liệu Python. Các nhóm train và đánh giá có ID tách biệt. Với mỗi phiên bản, theo dõi riêng số câu đạt đủ tiêu chí, số lượt từ chối nhầm trên ca đủ dữ kiện và số lượt sinh quiz trên ca thiếu dữ kiện. Tách riêng lỗi cấu trúc khỏi hai lỗi quyết định này.

**Can thiệp được thử:** xuất phát từ cùng adapter merge, dùng 64 cặp huấn luyện chia đều cho bốn lỗi gồm có hai đáp án đúng, nhiễu trùng, bịa câu khi thiếu dữ kiện và từ chối khi đủ dữ kiện. Với hai lỗi về khả năng trả lời, dùng 16 bộ nguồn ghép cặp, giữ mục tiêu và chỉ bỏ đoạn thiết yếu ở bản thiếu. Với các lỗi lựa chọn, có dùng phương án nhiễu sửa có kiểm soát. Teacher kiểm tra nội dung và bốn lựa chọn trước khi nhận cặp. Hai nhánh chạy một epoch, dùng cùng dữ liệu ưu tiên. SFT đối chứng chỉ học vế được chọn, còn DPO dùng cả hai vế.

| Phiên bản | Ca validation đã chạy | Từ chối nhầm quan sát được | Sinh quiz khi thiếu dữ kiện | Đạt điều kiện tiếp tục |
|---|---:|---:|---:|---|
| Merge gốc | 60/60 | 25 | 0 | Mốc so sánh |
| Chosen-only SFT | 12/60 | 1 | 1 | Dừng sớm tại ca `doc-val-0-009` |
| DPO | 8/60 | 0 | 1 | Dừng sớm tại ca `doc-val-0-004` |

Quy tắc chọn đã đặt trước là tăng số câu đạt đủ tiêu chí và giữ cả hai loại lỗi từ chối bằng hoặc thấp hơn baseline. Chỉ một quiz trên ca thiếu đã vượt mức 0 của baseline, dù còn chạy thêm bao nhiêu ca. Các số từ chối nhầm của hai nhánh dừng sớm có mẫu số khác, vì vậy bảng này không cho phép kết luận nhánh nào có tỷ lệ từ chối nhầm tốt hơn. Không có lượt test 120 ca cho checkpoint nào vì cả hai đã trượt validation. Loss huấn luyện chỉ phục vụ kiểm tra tiến trình và không được dùng thay cho điểm nội dung.

Bằng chứng tóm tắt có thể đưa vào Git nằm trong [hồ sơ merge, V6 và DPO](reference/reports/qwen3-merge-v6-dpo/README.md). Dữ liệu huấn luyện, đầu ra đầy đủ và ZIP adapter vẫn lưu cục bộ. Đã xác minh hash của cả hai adapter và xác nhận Colab không còn runtime hoạt động sau khi dừng. Trang web công khai trong repo dùng hồ sơ phân cụm đã có, còn pilot Python được trình bày riêng vì khác dữ liệu, rubric và độ phủ phép đo.
