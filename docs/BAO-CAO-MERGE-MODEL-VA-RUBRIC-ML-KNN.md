# Báo cáo nhiệm vụ hợp nhất ba phiên bản Qwen3 và đánh giá trên ML_KNN

**Ngày đối chiếu dữ liệu** — 09/12/2026. **Phạm vi** — quy trình tạo `Qwen3_Top3_Merge`, rubric BKQuiz 1.0 và kết quả bốn quiz thuộc chủ đề `ML_KNN` trong PostgreSQL của môi trường đang chạy.

## 1. Nhiệm vụ hợp nhất ba phiên bản

Mục tiêu của nhiệm vụ “merge 3 other versions” là tạo một adapter LoRA từ ba phiên bản Qwen3-1.7B đã huấn luyện, sau đó đưa vào BKQuiz để đối chiếu khả năng sinh câu hỏi. Ba adapter được chọn đều đạt **15/45 điểm** trong benchmark phân cụm 15 ca trên Colab T4. Số câu đạt đồng thời ba tiêu chí của benchmark lần lượt là 5, 4 và 4. Đây là căn cứ chọn phiên bản trong thí nghiệm này.

| Adapter đầu vào | Nguồn gốc | Benchmark phân cụm T4 |
|---|---|---|
| `cpt27_smoke_1` | Checkpoint smoke bước 1 của CPT trên văn bản từ 27 học phần CNTT | 15/45 điểm, 5/15 câu đạt đủ |
| `sft_theory_v2` | SFT trên mẫu soạn từ đoạn lý thuyết thuộc 13 học phần | 15/45 điểm, 4/15 câu đạt đủ |
| `sft_native` | SFT trên câu hỏi và đáp án trích từ lớp chữ PDF đề thi | 15/45 điểm, 4/15 câu đạt đủ |

Quy trình có bốn bước được ghi trong hồ sơ:

1. **Khóa đầu vào.** Dùng chung mô hình gốc `Qwen/Qwen3-1.7B` tại revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`. Manifest ghi SHA-256 riêng cho cả ba adapter.
2. **Hợp nhất adapter.** Gán trọng số `1/3` cho mỗi adapter. Adapter đầu ra có LoRA rank **24**. Bước tạo phiên bản này hợp nhất trọng số đã học. Hồ sơ merge không ghi thêm epoch, vòng cập nhật gradient hay thuật toán ghép ma trận cụ thể.
3. **Xuất và xác minh.** Artifact PEFT có SHA-256 `3fa557fb5055c73c2392d3d4aa80250dd3f00b79373f7d34d3ace15265a77db4`. Tệp adapter runtime `Qwen3_Top3_Merge.gguf` có SHA-256 `935820214bcbb0e649c57e12075ac8697a653ef38b04bbb4e44640b99ac53e5c`. Hash của tệp GGUF trong workspace đã được tính lại và khớp manifest.
4. **Tích hợp.** Migration V34 đăng ký ID `Qwen3_Top3_Merge`, tên hiển thị **Qwen3-1.7B · Original merged adapter**. Khi suy luận qua llama.cpp, runtime nạp mô hình gốc và adapter GGUF. Quiz `new_version` trong `ML_KNN` dùng chính ID này.

Các thử nghiệm SFT tiếp nối và DPO sau merge có checkpoint, tập đánh giá và hồ sơ riêng. Dữ liệu `new_version` xác định artifact merge gốc.

Nguồn đối chiếu gồm [manifest hợp nhất](reference/reports/qwen3-merge-v6-dpo/merge.json), [benchmark T4](../rag-service/evaluation/reports/clustering-t4-15/README.md), [migration V34](../backend/src/main/resources/db/migration/V34__register_top3_merged_quiz_model.sql) và [manifest runtime](../AI/qwen3_17b_versions/distillation-runtime/manifest.json).

## 2. Phương pháp đánh giá rubric đang dùng

BKQuiz dùng rubric **1.0** cho quiz gồm toàn câu trắc nghiệm một đáp án. Chủ sở hữu có thể mở phiếu tại `/quizzes/:quizId/rubric`, lưu nháp rồi chốt. Mỗi phiếu gắn với snapshot câu hỏi, phiên bản nội dung và phiên bản rubric. Chốt phiếu yêu cầu đủ điểm cho mọi tiêu chí của mọi câu trong snapshot. Phiếu đã chốt được giữ lại khi quiz đổi nội dung.

| Tiêu chí | Tối đa | Trọng số | Căn cứ chấm |
|---|---:|---:|---|
| Đúng kiến thức | 4 | 35% | Kiểm tra đáp án được đánh dấu bằng cách tự giải hoặc đối chiếu với nguồn. Mốc 4 là đúng hoàn toàn, 2 là đúng một phần, 0 là sai hoặc thiếu. |
| Một đáp án đúng | 2 | 15% | Soát tất cả phương án. Mốc 2 là chỉ một phương án đúng, 1 là mơ hồ, 0 là nhiều hoặc không có phương án đúng. |
| Bám nguồn | 3 | 15% | Đối chiếu dữ kiện, đáp án và căn cứ. Mốc 3 là bám sát, 2 là thiếu nhẹ, 1 là thiếu căn cứ, 0 là mâu thuẫn nguồn. |
| Lời giải | 3 | 15% | Đối chiếu lập luận và kết luận. Mốc 3 là đúng, 2 là chưa đầy đủ, 1 là lặp đáp án, 0 là sai hoặc thiếu. |
| Phương án nhiễu | 2 | 10% | Mốc 2 là khác biệt và hợp lý, 1 là dễ loại, 0 là trùng hoặc sai dạng. |
| Rõ ràng | 2 | 5% | Mốc 2 là rõ và đủ dữ kiện, 1 là thiếu chi tiết, 0 là khó hiểu. |
| Tuân thủ yêu cầu | 2 | 5% | Mốc 2 là đúng nhiệm vụ và mức nhận thức, 1 là lệch nhẹ, 0 là sai nhiệm vụ. |

**Điểm câu** bằng tổng của `(điểm thô / điểm tối đa) × trọng số` trên bảy tiêu chí. **Điểm quiz** là trung bình các điểm câu trong snapshot, làm tròn hai chữ số thập phân. Công thức này cho điểm chất lượng trên số câu đã lưu và được chấm. Độ phủ sinh câu được tính riêng bằng số câu hiện có chia số câu yêu cầu.

Benchmark phân cụm dùng một rubric khác gồm ba tiêu chí nhị phân là đáp án đúng và duy nhất, bám nguồn, nhiễu hợp lý. Năm ca có tối đa 15 điểm, 15 ca có tối đa 45 điểm. Điểm đạt đủ ba tiêu chí là một chỉ số riêng. Bộ kiểm thử thuật toán ngoại tuyến dùng rubric 100 điểm, nhưng chấm 0 cho yêu cầu có đáp án mà mô hình bỏ sót và đo riêng ca thiếu dữ kiện.

Nguồn gồm [mã QuizRubricController](../backend/src/main/java/com/genquiz/bk/quiz/QuizRubricController.java), [migration phiếu chấm](../backend/src/main/resources/db/migration/V35__quiz_rubric_reviews.sql) và [rubric benchmark phân cụm](reference/ai/danh-gia-quiz-rag-clustering.md).

## 3. Kết quả thực tế trong chủ đề ML_KNN

Kết quả dưới đây được lấy bằng truy vấn chỉ đọc trên PostgreSQL. ID mô hình và yêu cầu lấy từ job sinh quiz. Số câu hiện có lấy từ bảng câu hỏi. Điểm lấy từ phiếu đã chốt trong `quiz_rubric_reviews`. Cả bốn job yêu cầu **10 câu một đáp án**, chế độ **BALANCED**, và đều có trạng thái `SUCCEEDED`.

| Quiz | Mô hình | Câu hiện có / yêu cầu | Câu đã chấm | Điểm chốt /100 |
|---|---|---:|---:|---:|
| `baseline` | Qwen3-1.7B gốc (`base`) | 3/10 | — | Chưa có phiếu chốt |
| `baseline 2` | Qwen3-1.7B gốc (`base`) | 7/10 | 7 | **82,14** |
| `cpt27` | CPT27 smoke bước 1 (`adapter-0b12f4ee0c482c02d07c`) | 7/10 | 7 | **68,21** |
| `new_version` | Original merged adapter (`Qwen3_Top3_Merge`) | 4/10 | 4 | **81,88** |

### Điểm thô trung bình từng tiêu chí

| Tiêu chí | Tối đa | baseline 2 | cpt27 | new_version |
|---|---:|---:|---:|---:|
| Đúng kiến thức | 4 | 3,71 | 2,86 | 3,50 |
| Một đáp án đúng | 2 | 1,86 | 1,57 | 1,50 |
| Bám nguồn | 3 | 2,43 | 2,00 | 2,50 |
| Lời giải | 3 | 2,43 | 1,86 | 2,50 |
| Phương án nhiễu | 2 | 1,14 | 1,14 | 1,75 |
| Rõ ràng | 2 | 1,29 | 1,43 | 1,25 |
| Tuân thủ yêu cầu | 2 | 1,00 | 1,14 | 1,25 |

Bản merge có điểm cao nhất về nhiễu (1,75/2), đồng thời đạt 2,50/3 ở bám nguồn và lời giải. Qwen gốc ở `baseline 2` có điểm cao nhất về đúng kiến thức và tính duy nhất của đáp án. Điểm chốt của bản merge thấp hơn `baseline 2` **0,26 điểm** và cao hơn CPT27 smoke **13,67 điểm**. Bản merge chỉ có 4 câu để chấm, so với 7 của mỗi bản đối chiếu đã chốt. Hai lần chạy Qwen gốc cũng cho độ phủ khác nhau, 3/10 và 7/10.

### Nhật ký đầu ra

Các số dưới đây đếm bản ghi trong `quiz_generation_outputs`. Chúng gồm các lần thử và có thể vượt số câu yêu cầu. Mẫu số của bảng là số bản ghi được lưu cho từng quiz.

| Quiz | Hợp lệ | Lỗi bằng chứng | Lỗi định dạng | Từ chối | Câu không hợp lệ | Tổng bản ghi |
|---|---:|---:|---:|---:|---:|---:|
| `baseline` | 3 | 0 | 0 | 0 | 7 | 10 |
| `baseline 2` | 7 | 10 | 2 | 1 | 0 | 20 |
| `cpt27` | 7 | 10 | 2 | 1 | 0 | 20 |
| `new_version` | 4 | 10 | 4 | 2 | 0 | 20 |

Lỗi bằng chứng xuất hiện 10 lần ở mỗi quiz có phiếu chốt. Bản merge có thêm lỗi định dạng và lượt từ chối so với hai quiz còn lại. Không có nhãn đủ/thiếu dữ kiện cho từng lượt trong thống kê này, nên số lần từ chối chỉ thể hiện hành vi quan sát được.

## 4. Đối chiếu với các lượt thử đã lưu

| Phép thử | Đối chứng | Bản merge | Nhận xét |
|---|---|---|---|
| Năm ca phân cụm từ L1 đến L5, rubric 3 tiêu chí | CPT27 smoke 1/15 | 1/15 | Cả hai có 0/5 câu đạt đủ ba tiêu chí. |
| Năm ca L1 phân cụm, rubric 3 tiêu chí | CPT27 smoke 3/15 | 5/15 | Điểm từng tiêu chí tăng, cả hai vẫn có 0/5 câu đạt đủ ba tiêu chí. |
| Sáu đề thuật toán tiếng Việt ngày 09/12, rubric 100 điểm | Qwen gốc 43,86/100, 2/11 câu dùng được | 32,50/100, 1/11 câu dùng được | Bản merge đúng toàn bộ cấu trúc ở 5/6 phản hồi so với 4/6 của base. Base đánh dấu đúng 4/11 đáp án, merge 2/11. |

Trên `ML_KNN`, bản hợp nhất có điểm nội dung gần Qwen gốc trong số câu đã qua kiểm tra và được lưu, với điểm phương án nhiễu cao hơn. Qwen gốc ở `baseline 2` có điểm chốt cao nhất và đủ 7/10 câu. Trên bộ đề thuật toán có mẫu số cố định, Qwen gốc dẫn 11,36 điểm. Ba kết quả cho thấy lợi ích của merge phụ thuộc vào tập đánh giá và chỉ số dùng để đo. Cần giữ nguyên cách tính và mẫu số khi trình bày lại từng phép thử.

Bằng chứng gồm [điểm phân cụm nhiều mức](reference/reports/qwen3-merge-v6-dpo/merge-mixed-scores.json), [điểm phân cụm L1](reference/reports/qwen3-merge-v6-dpo/merge-easy-scores.json) và [đối chứng thuật toán giữa base và bản merge](evaluate/rubric/qwen3-17b-base-vs-original-merged-adapter.md).


## 5. AI chấm — ML_KNN

**Người chấm** — AI (Codex). **Rubric** — BKQuiz 1.0, thang 100 điểm theo mục 2. **Ngày kiểm tra dữ liệu** — 11/12/2026.

Truy vấn chỉ đọc trên PostgreSQL theo cấu hình local không tìm thấy chủ đề `ML_KNN` hoặc bốn quiz ở mục 3. Báo cáo ngày 09/12 ghi nhận 21 câu đã lưu. Cần nội dung từng câu, các phương án, đáp án đã đánh dấu, lời giải, trích đoạn nguồn và yêu cầu sinh quiz để AI chấm độc lập. Các điểm phiếu chốt ở mục 3 thuộc lần đánh giá trước.

| Quiz | Số câu ghi nhận ngày 09/12 | Điểm AI /100 |
|---|---:|---|
| `baseline` | 3 | Chưa chấm |
| `baseline 2` | 7 | Chưa chấm |
| `cpt27` | 7 | Chưa chấm |
| `new_version` | 4 | Chưa chấm |

## 6. Kết quả đối chiếu các phiên bản sau huấn luyện với Qwen3-1.7B gốc

### Chất lượng câu hỏi trên 15 ca phân cụm

Benchmark Colab T4 dùng cùng 15 ca cho mọi phiên bản và chấm ba tiêu chí nhị phân gồm đáp án đúng và duy nhất, bám nguồn và nhiễu hợp lý. Ba phiên bản sau huấn luyện đạt 15/45 điểm, cao hơn bản gốc 5 điểm. `cpt27_smoke_1` tăng từ 3 lên 5 câu đạt đủ tiêu chí, mức tăng lớn nhất trong benchmark này. Tập đánh giá gồm 15 ca từ một tài liệu. [Báo cáo benchmark 23 mô hình](../rag-service/evaluation/reports/clustering-t4-15/README.md).

| Phiên bản | Tổng điểm | Câu đạt đủ ba tiêu chí |
|---|---:|---:|
| Qwen3-1.7B gốc | 10/45 | 3/15 |
| `cpt27_smoke_1` | 15/45 | 5/15 |
| `sft_native` | 15/45 | 4/15 |
| `sft_theory_v2` | 15/45 | 4/15 |
| `Distillation_v6` | 11/45 | 3/15 |

### Hành vi từ chối và định dạng đầu ra

| Phiên bản và tập kiểm thử | Chỉ số cải thiện so với bản gốc | Kết quả đi kèm |
|---|---|---|
| `Distillation_v6` (checkpoint `V6-r3`), 120 yêu cầu từ tài liệu Python | Từ chối nhầm khi đủ dữ kiện giảm từ 44/100 xuống 4/100. | Số câu đạt đủ sáu tiêu chí tăng từ 1/100 lên 3/100. Từ chối đúng khi thiếu dữ kiện giảm từ 14/20 xuống 4/20. [Báo cáo V0–V7](../tmp/deepseek-qwen17b-v0-v7-20261125/bao-cao-ket-qua.md). |
| Minimal100 SFT, 30 ca | JSON hợp lệ tăng từ 20/30 lên 28/30. | Số đầu ra đáp ứng đầy đủ hợp đồng Minimal giảm từ 13/30 xuống 11/30. [Báo cáo kiểm thử SFT](reference/reports/KET-QUA-TEST-HAI-PHIEN-BAN-SFT-VS-BASE.html). |
| Teacher-SFT, 24 ca phân cụm | Từ chối đúng khi thiếu dữ kiện tăng từ 0/4 lên 4/4. | Từ chối nhầm khi đủ dữ kiện tăng từ 0/20 lên 19/20. [Báo cáo Teacher-SFT](reference/reports/THU-NGHIEM-TEACHER-SFT-VS-BASE-20261112.txt). |

### Đối chiếu theo rubric 100 điểm

Trong các lượt thử thuật toán đã rà, điểm bản CPT tăng từ **40,91 lên 41,14/100** so với bản gốc. Ở lượt thử bản merge gốc, điểm giảm từ **43,86 xuống 32,50/100**. Cả hai báo cáo tính điểm trên 11 yêu cầu đủ dữ kiện cho mỗi mô hình và ghi riêng ca thiếu dữ kiện. [Phiếu chấm CPT](../AI/Qwen_cpt_version/local_qwen3/results/ollama_pair_001/rubric_review/REPORT_100.md) · [Phiếu chấm bản merge](evaluate/rubric/qwen3-17b-base-vs-original-merged-adapter.md).
