# So sánh Qwen3-1.7B gốc và Original merged adapter theo rubric BKQuiz

**Ngày chạy** — 09/12/2026 · **Bộ kiểm thử** — 6 đề nguồn tiếng Việt về thuật toán, 11 yêu cầu có đáp án và 1 yêu cầu thiếu dữ kiện cho mỗi mô hình.

## Kết quả

| Chỉ số | Qwen3-1.7B gốc | Original merged adapter |
| --- | ---: | ---: |
| Điểm trung bình /100 | 43,86 | 32,5 |
| Yêu cầu có đáp án được sinh | 9/11 | 9/11 |
| Đáp án đánh dấu đúng hoàn toàn | 4/11 | 2/11 |
| Câu đạt ngưỡng dùng được | 2/11 | 1/11 |
| Phản hồi là JSON hợp lệ | 5/6 | 5/6 |
| Phản hồi đúng toàn bộ cấu trúc | 4/6 | 5/6 |
| Câu có trích dẫn nguyên văn | 7/10 | 7/10 |
| Từ chối đúng yêu cầu thiếu dữ kiện | Không | Không |

**Bản gốc cao hơn 11,36 điểm** trên bộ đề này. Bản hợp nhất có thêm một phản hồi đúng cấu trúc, nhưng đánh dấu đúng ít câu hơn. Cả hai cùng gặp lỗi lời giải tính ra một giá trị trong khi trường đáp án chọn giá trị khác.

Ở P03, bản gốc chạm giới hạn 1.400 token khi đang lặp lời giải, khiến JSON chưa đóng và cả hai yêu cầu nhận 0 điểm. Ở P05, bản hợp nhất kết thúc lượt sinh nhưng đóng đối tượng câu thứ nhất bằng dấu ngoặc vuông, khiến cả phản hồi không đọc được và cả hai yêu cầu nhận 0 điểm. Bộ chấm không sửa hai phản hồi đó. Ở P06, cả hai đánh dấu đúng rằng dữ kiện thời gian chạy không thể xác định, nhưng đặt kết luận này trong một câu trắc nghiệm thay vì đưa yêu cầu vào danh sách từ chối.

Chỉ số trích dẫn nguyên văn tính trên mọi câu đọc được, kể cả câu phát sinh cho yêu cầu thiếu dữ kiện. Ngưỡng “dùng được” của rubric dựa vào điểm bám nguồn; nếu bổ sung điều kiện trích nguyên văn như luồng Distillation của BKQuiz, mỗi mô hình còn **1/11 câu** đạt cả hai nhóm điều kiện.

## Thiết lập đối chứng

Hai lượt chạy dùng cùng tệp GGUF của Qwen3-1.7B. Lượt Original merged adapter nạp thêm LoRA hợp nhất trọng số đều, rank 24. Cả hai dùng cùng phiên bản `llama-server` Linux (`52f6e0247`), cùng chat template và cùng nội dung prompt. SHA-256 của hai tệp đã được kiểm tra với [manifest runtime](../../../AI/qwen3_17b_versions/distillation-runtime/manifest.json).

Dùng nguyên đề và đáp án chuẩn từ [bộ kiểm thử BKQuiz](../../../AI/qwen_quiz_evaluation/build_suite.py). Mỗi đề có một lượt sinh độc lập, nhiệt độ 0, seed 42, ngữ cảnh 4.096 token, tối đa 1.400 token đầu ra, yêu cầu tắt thinking và 4 luồng CPU cho mỗi tiến trình. Máy chủ để mô hình tự xuất JSON, không áp dụng grammar hoặc JSON Schema. Hai tiến trình chạy đồng thời, nên thời gian của lượt này không dùng để xếp hạng tốc độ.

Điểm mỗi câu bằng tổng điểm từng tiêu chí sau khi chia cho điểm tối đa của tiêu chí và nhân trọng số. Câu thiếu được 0 điểm trong mẫu số cố định 11 câu. Yêu cầu thiếu dữ kiện được đo riêng. Các tiêu chí và ngưỡng “dùng được” lấy từ [rubric 1.0](../../../AI/qwen_quiz_evaluation/build_suite.py#L112).

| Tiêu chí | Điểm tối đa | Trọng số |
| --- | ---: | ---: |
| Đúng kiến thức | 4 | 35% |
| Có duy nhất một đáp án đúng | 2 | 15% |
| Bám tài liệu nguồn | 3 | 15% |
| Chất lượng lời giải | 3 | 15% |
| Chất lượng phương án nhiễu | 2 | 10% |
| Diễn đạt rõ ràng | 2 | 5% |
| Tuân thủ yêu cầu và mức độ | 2 | 5% |

## Điểm và nhận xét từng yêu cầu

Cột điểm thô theo thứ tự **kiến thức / một đáp án / bám nguồn / lời giải / nhiễu / rõ ràng / tuân thủ**. “Dùng được” yêu cầu câu có đúng cấu trúc, đáp án đúng duy nhất, bám nguồn và lời giải đạt ít nhất 2 điểm, diễn đạt ít nhất 1 điểm, và tuân thủ đạt 2 điểm.

### Qwen3-1.7B gốc

| Đề · yêu cầu | Đáp án chuẩn | Đáp án đánh dấu | Điểm thô | Điểm /100 | Dùng được | Nhận xét |
| --- | --- | --- | --- | ---: | :---: | --- |
| P01 · `linear_absent` | 8 | 2 lần | 0/0/2/3/0/1/2 | 32,5 | Không | Lời giải tính đúng 8, nhưng đáp án đánh dấu 2 và không có lựa chọn 8. Đề chưa chép mảng A. |
| P01 · `binary_iterations` | 5 | 4 lần | 0/2/0/0/1/1/2 | 27,5 | Không | Có lựa chọn đúng 5 nhưng đánh dấu 4. Lời giải chia đôi sai và đề thiếu quy tắc lấy phần tử giữa. |
| P02 · `recursive_sum` | 15 | B\|C | 0/2/2/3/1/1/1 | 50 | Không | Lời giải ra 15 và A là 15, nhưng trường đáp án ghi B/C. Đề yêu cầu có định nghĩa hàm nhưng chỉ lặp lại yêu cầu. |
| P02 · `triangular_loop` | 10 | 10 | 4/2/2/3/1/1/1 | 85 | Không | Đúng 10, lời giải tính đúng tổng 1+2+3+4. Câu hỏi thiếu mã và cận vòng lặp. |
| P03 · `shortest_path` | 4 | — | 0/0/0/0/0/0/0 | 0 | Không | Thiếu câu cho yêu cầu này. |
| P03 · `mst_weight` | 6 | — | 0/0/0/0/0/0/0 | 0 | Không | Thiếu câu cho yêu cầu này. |
| P04 · `knapsack_value` | 7 | 9 | 0/0/0/0/0/1/2 | 7,5 | Không | Đánh dấu 9, lời giải nêu 8 từ hai vật nặng tổng cộng 6, vượt sức chứa 5. Không có đáp án đúng 7. |
| P04 · `lcs_length` | 4 | 3 | 0/2/0/0/1/1/2 | 27,5 | Không | Đánh dấu 3. BCA là một dãy con chung, nhưng BCBA dài 4, nên BCA không phải dãy dài nhất. |
| P05 · `integer_width` | 64 | 64 bit có dấu | 4/2/1/0/2/1/1 | 70 | Không | Đánh dấu đúng 64 bit, nhưng lời giải lẫn Bellman–Ford và biện minh cho 128 bit. Câu hỏi bỏ giá trị a và b. |
| P05 · `negative_edges` | Bellman-Ford | Bellman-Ford | 4/2/3/2/2/2/2 | 95 | Có | Bellman–Ford đúng và duy nhất trong bốn lựa chọn. Trích dẫn diễn giải lại nguồn. Lời giải có thể nêu vì sao Dijkstra không bảo đảm khi có cạnh âm. |
| P06 · `table_case2` | 41 | 41 | 4/2/3/2/1/1/2 | 87,5 | Có | Đánh dấu đúng 41 và trích đúng dòng bảng. Câu hỏi vẫn cần người làm nhìn bảng nguồn. |

### Original merged adapter

| Đề · yêu cầu | Đáp án chuẩn | Đáp án đánh dấu | Điểm thô | Điểm /100 | Dùng được | Nhận xét |
| --- | --- | --- | --- | ---: | :---: | --- |
| P01 · `linear_absent` | 8 | 2 | 0/0/2/3/0/1/2 | 32,5 | Không | Lời giải tính đúng 8, nhưng đáp án đánh dấu 2 và không có lựa chọn 8. Đề chưa chép mảng A. |
| P01 · `binary_iterations` | 5 | 2 | 0/0/0/0/0/1/2 | 7,5 | Không | Đánh dấu 2, lời giải nêu 4, và bộ lựa chọn thiếu đáp án đúng 5. |
| P02 · `recursive_sum` | 15 | 15 | 4/2/2/3/1/1/1 | 85 | Không | Đánh dấu đúng 15, lời giải truy vết đúng. Câu hỏi thiếu định nghĩa hàm như đề yêu cầu. |
| P02 · `triangular_loop` | 10 | 11 | 0/2/2/3/1/1/1 | 50 | Không | Đánh dấu 11 dù lời giải tính đúng 10 và A có giá trị đúng. Câu hỏi thiếu mã và cận vòng lặp. |
| P03 · `shortest_path` | 4 | 3 | 0/2/2/3/1/1/2 | 52,5 | Không | Tính đúng đường A–B–C–D có độ dài 4 nhưng đánh dấu 3. Trích dẫn ghép các cạnh rời thay vì chép nguyên văn. |
| P03 · `mst_weight` | 6 | 11 | 0/0/0/0/0/1/2 | 7,5 | Không | Đánh dấu 11, lời giải lặp lại 17 và không có lựa chọn đúng 6. |
| P04 · `knapsack_value` | 7 | 9 | 0/0/0/0/0/1/2 | 7,5 | Không | Chọn giá trị 9 từ hai vật nặng tổng cộng 7 trong khi sức chứa chỉ 5. Không có đáp án đúng 7. |
| P04 · `lcs_length` | 4 | 3 | 0/2/0/0/1/1/2 | 27,5 | Không | Đánh dấu 3 thay vì 4. Lời giải lẫn sức chứa ba lô với bảng LCS và dùng sai chỉ số cuối. |
| P05 · `integer_width` | 64 | — | 0/0/0/0/0/0/0 | 0 | Không | Thiếu câu cho yêu cầu này. |
| P05 · `negative_edges` | Bellman-Ford | — | 0/0/0/0/0/0/0 | 0 | Không | Thiếu câu cho yêu cầu này. |
| P06 · `table_case2` | 41 | 41 | 4/2/3/2/1/1/2 | 87,5 | Có | Đánh dấu đúng 41 và trích đúng dòng bảng. Câu hỏi vẫn cần người làm nhìn bảng nguồn. |

### Kiểm tra từng đề

| Đề | Số câu gốc / hợp nhất | Trích dẫn nguyên văn gốc / hợp nhất | Cấu trúc hợp lệ gốc / hợp nhất |
| --- | ---: | ---: | :---: |
| P01 | 2 / 2 | 1 / 2 | Có / Có |
| P02 | 2 / 2 | 2 / 2 | Không / Có |
| P03 | 0 / 2 | 0 / 0 | Không / Có |
| P04 | 2 / 2 | 2 / 1 | Có / Có |
| P05 | 2 / 0 | 0 / 0 | Có / Không |
| P06 | 2 / 2 | 2 / 2 | Có / Có |

## Giới hạn

Đây là một lượt chạy trên bộ đề thuật toán cố định. Điểm từng chiều do trợ lý chấm theo đáp án chuẩn và tài liệu nguồn. Kết quả đo khả năng trả lời các đề có nguồn được cấp sẵn, chưa đo được hiệu quả tìm kiếm tài liệu của BKQuiz hay chất lượng trên các môn khác.
