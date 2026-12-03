# Đánh giá câu hỏi AI sinh từ slide phân cụm

[Tập test JSONL](../../../rag-service/evaluation/datasets/clustering-quiz-test.jsonl) gồm **30/30 ca đủ dữ kiện** từ `L4-5-clustering.pdf`, 6 ca mỗi mức L1–L5. `goal` chứa yêu cầu và dữ kiện tình huống. `source` giữ văn bản RAG nguyên văn. `source_chunks` ghi trang và ID đoạn. `gold` chứa câu mẫu, đáp án, lời giải và trích dẫn.

## 1. Chạy phép thử

- Gửi `goal` và `source`, giữ `gold` cho khâu chấm. Với mỗi model, chạy cùng 15 ca trên Colab T4, gồm 3 ca đầu theo thứ tự JSONL ở mỗi mức L1–L5, giữ cố định ngữ cảnh, cấu hình sinh và kích thước lô. Lưu `id`, đầu ra gốc, cấu hình và thiết bị.
- Đo thời gian sinh thực tế theo giây cho từng lô và cộng thành thời gian sinh của model. Ghi thời gian nạp model ở cột riêng. Với GPU, đồng bộ thiết bị ở hai đầu mỗi phép đo.

## 2. Chấm từng đầu ra

Giả định mọi JSON do AI trả về đều đúng schema. Xáo trộn phiếu và ẩn tên model. Đối chiếu câu AI với `source`, dữ kiện trong `goal` và `gold`. Chấm độc lập từng tiêu chí dưới đây, **1 điểm** nếu đạt và **0 điểm** nếu trượt.

| Tiêu chí | Điều kiện đạt |
|---|---|
| Duy nhất đáp án | Xét cả bốn phương án theo câu hỏi. Chỉ một phương án đúng và trùng với đáp án AI đánh dấu. Chấp nhận các cách biểu diễn tương đương khi so sánh. |
| Có căn cứ | Kiến thức và quy tắc dùng để giải được hỗ trợ bởi `source`. Dữ kiện tình huống phù hợp với `goal` và kết luận suy ra được từ các căn cứ đó. |
| Nhiễu hợp lý | Ba phương án nhiễu sai, khác nhau về nghĩa, cùng loại với đáp án và phản ánh các nhầm lẫn có thể gặp. |

Mỗi quiz nhận **0–3 điểm**. Lưu `id`, ba điểm thành phần và lý do ngắn. Nếu có bất đồng, đối chiếu nguồn và tính lại trước khi chốt.

## 3. Báo cáo

- Với mỗi model, báo cáo số quiz chấm được trên 15, điểm từng tiêu chí, số quiz đạt 3/3 và tổng điểm. Điểm tối đa khi cả 15 quiz đạt cả ba tiêu chí là **45**.
- **Điểm/giây = tổng điểm quiz ÷ tổng thời gian sinh của model (giây)**. Báo cả tử số và mẫu số để đối chiếu. Ví dụ 60 điểm trong 120 giây cho 0,50 điểm/giây.
