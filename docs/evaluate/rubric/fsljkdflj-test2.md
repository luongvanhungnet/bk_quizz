# Báo cáo chấm quiz test2 theo rubric

- **Chủ đề** — `fsljkdflj`
- **Quiz** — `test2`
- **Ngày đánh giá** — 09/12/2026
- **Phạm vi** — 9 câu trắc nghiệm đang lưu trong BKQuiz, theo thứ tự hiển thị của quiz
- **Tài liệu đối chiếu** — Các đoạn trích đã lập chỉ mục từ tài liệu môn *Nhập môn Học máy và Khai phá dữ liệu (IT3190)* gắn với quiz

## Kết quả tổng hợp

**Điểm trung bình 45,6/100**, tương ứng 410/900 điểm cho 9 câu. Có 4 câu đạt từ 80 điểm trở lên (1, 6, 7 và 9). Câu 7 có chất lượng tốt nhất, đạt 87,5 điểm, nhưng cần đổi mức nhận thức từ L2 sang L1. Câu 1 và câu 6 hỏi cùng một nội dung. Câu 9 có đáp án đúng, nhưng cả ba phương án nhiễu đều là câu hỏi.

## Cách chấm

Báo cáo áp dụng [rubric phiên bản 1.0 của dự án](../../../AI/qwen_quiz_evaluation/build_suite.py#L112) cho các câu đã lưu. Đối chiếu đáp án được đánh dấu, phương án nhiễu và lời giải với tài liệu gắn với quiz. Mức nhận thức đã lưu là mức yêu cầu khi chấm tiêu chí tuân thủ. Điểm mỗi tiêu chí bằng điểm đạt chia cho điểm tối đa rồi nhân với trọng số. Điểm trung bình được tính trên cả 9 câu.

| Tiêu chí | Điểm tối đa | Trọng số |
| --- | ---: | ---: |
| Đúng kiến thức | 4 | 35% |
| Có duy nhất một đáp án đúng | 2 | 15% |
| Bám tài liệu nguồn | 3 | 15% |
| Chất lượng lời giải | 3 | 15% |
| Chất lượng phương án nhiễu | 2 | 10% |
| Diễn đạt rõ ràng | 2 | 5% |
| Tuân thủ yêu cầu và mức nhận thức | 2 | 5% |

## Điểm từng câu

Các cột tiêu chí ghi điểm thô. Cột cuối là điểm sau khi áp dụng trọng số.

| Câu | Mức đã lưu | Đúng kiến thức /4 | Một đáp án /2 | Bám nguồn /3 | Lời giải /3 | Nhiễu /2 | Rõ ràng /2 | Tuân thủ /2 | Điểm /100 |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | L1 | 4 | 2 | 3 | 2 | 1 | 1 | 1 | 85 |
| 2 | L1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 5 |
| 3 | L1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 5 |
| 4 | L1 | 2 | 1 | 2 | 2 | 0 | 1 | 1 | 50 |
| 5 | L1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 5 |
| 6 | L1 | 4 | 2 | 3 | 2 | 1 | 1 | 1 | 85 |
| 7 | L2 | 4 | 2 | 3 | 2 | 1 | 2 | 1 | 87,5 |
| 8 | L3 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 7,5 |
| 9 | L4 | 4 | 2 | 3 | 2 | 0 | 2 | 0 | 80 |

## Nhận xét từng câu

1. **Lecture 6.** Đáp án khớp với mục “Phân loại và Đánh giá hiệu năng” trong đề cương. Câu hỏi phụ thuộc vào thứ tự bài giảng và trùng nội dung với câu 6.
2. **Phân cụm (clustering).** Đáp án nhầm phân cụm với phân loại. Tài liệu trình bày phân cụm trong phần học không giám sát. Hai lựa chọn về phát hiện cộng đồng diễn đạt cùng một ý bằng hai ngôn ngữ.
3. **Trends detection.** Tài liệu liệt kê phát hiện xu hướng như một ví dụ về học không giám sát. Đáp án lệch khỏi câu hỏi về phân loại. Một phương án nhiễu diễn đạt lại đáp án bằng tiếng Việt, còn lời giải lặp lại câu hỏi.
4. **Các nhóm giải thuật phân cụm.** Danh sách phương pháp có trong tài liệu, nhưng cụm “bài học chính” quá rộng để xác định đáp án. Ba phương án nhiễu đều ở dạng câu hỏi.
5. **k-Means.** Tài liệu nêu k-Means là phương pháp phân cụm dựa trên phân hoạch. Câu hỏi lại yêu cầu xác định nội dung về phân loại. Các lựa chọn còn lại đều là câu hỏi.
6. **Lecture 6.** Đáp án và lời giải khớp đề cương. Câu này kiểm tra cùng kiến thức và dùng cùng bộ lựa chọn với câu 1.
7. **Phân cụm (clustering).** Đáp án đúng, duy nhất và có căn cứ trong tài liệu. Câu hỏi yêu cầu gọi tên phương pháp nên phù hợp với L1. Các phương án nhiễu khá dễ loại.
8. **Phân cụm.** Đáp án tiếp tục đánh đồng phân cụm và phân loại. Các lựa chọn cùng dạng thuật ngữ, nhưng câu hỏi chỉ yêu cầu nhận biết và chưa có tình huống vận dụng để đạt L3.
9. **k-Means.** Đáp án là một phương pháp phân cụm có trong tài liệu. Ba phương án nhiễu là câu hỏi, khiến đáp án lộ rõ. Nhiệm vụ chỉ yêu cầu nhận biết tên phương pháp và chưa đạt L4.

## Ưu tiên chỉnh sửa

1. Giữ câu 7, đổi mức sang L1 và thay các phương án nhiễu bằng lựa chọn hợp lý hơn.
2. Viết lại câu 4 và câu 9 với yêu cầu cụ thể và các lựa chọn cùng dạng. Nếu giữ L4 cho câu 9, dùng một tình huống yêu cầu phân tích cách gán điểm hoặc cập nhật tâm trong k-Means.
3. Thay câu 2, 3, 5 và 8. Có thể dùng sự khác nhau giữa dữ liệu có nhãn trong học có giám sát và dữ liệu không nhãn trong phân cụm làm căn cứ xây dựng câu mới.
4. Gộp câu 1 và câu 6 thành một câu kiểm tra khái niệm phân loại, tránh lặp câu hỏi về số thứ tự bài giảng.
