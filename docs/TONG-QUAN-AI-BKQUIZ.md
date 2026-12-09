# Trí tuệ nhân tạo trong BKQuiz

Tài liệu tổng hợp kiến trúc, luồng sinh câu hỏi, dữ liệu huấn luyện, các phiên bản mô hình, kết quả đánh giá và cách vận hành. Nội dung phản ánh mã nguồn và hồ sơ có trong workspace ngày 09/12/2026. Các số liệu thực nghiệm được dẫn lại từ hồ sơ của từng lượt chạy.

## 1. AI phục vụ những tác vụ nào?

| Tác vụ | Thành phần thực hiện | Đầu ra |
|---|---|---|
| Lập chỉ mục tài liệu học tập | Spring Boot, RAG FastAPI và worker lập chỉ mục | Văn bản, chunk, embedding và snapshot để tìm kiếm |
| Tìm kiếm và hỏi đáp theo tài liệu | RAG FastAPI | Đoạn liên quan hoặc câu trả lời kèm căn cứ |
| Sinh quiz theo tài liệu | Spring worker và RAG FastAPI | Câu hỏi, phương án, đáp án, lời giải, trích dẫn và trạng thái kiểm tra |
| Sinh quiz bằng mô hình được chọn | Spring worker, Ollama hoặc llama.cpp | Kết quả theo mô hình cùng hồ sơ từng lần sinh |
| So sánh và chấm câu hỏi | Giao diện BKQuiz, bộ chấm và bộ dữ liệu ngoại tuyến | Ma trận so sánh, điểm rubric, nhận xét và đầu ra gốc |
| Chuẩn bị dữ liệu và huấn luyện | Script, notebook và báo cáo trong thư mục AI | Các tập train/validation/test, adapter, checkpoint và manifest |

React/Vite hiển thị tài liệu, yêu cầu sinh quiz, tiến độ job và kết quả. Spring Boot xác thực người dùng, quản lý quyền sở hữu, điều phối job và lưu quiz vào PostgreSQL. RAG FastAPI xử lý tài liệu, truy xuất ngữ cảnh và giao tiếp với các nhà cung cấp mô hình. Phần nghiên cứu nằm trong thư mục [AI](../AI), cùng các bộ đánh giá trong [rag-service/evaluation](../rag-service/evaluation).

## 2. Từ tài liệu đến ngữ cảnh

1. **Tiếp nhận.** Dịch vụ hỗ trợ PDF, DOCX, PPTX, TXT và Markdown. Giới hạn mặc định là 20 MB/tệp, 100 tài liệu và 500 MB/người dùng. Dịch vụ kiểm tra định dạng, quyền sở hữu và hash để nhận diện bản trùng đang hoạt động. API v2 tạo job lập chỉ mục với khả năng theo dõi, thử lại hoặc hủy.
2. **Trích xuất.** Với PDF, PyMuPDF đọc bố cục có cấu trúc. Vùng công thức chưa chắc chắn có thể được cắt ở 300 DPI và gửi tới Gemini Vision, theo lô tối đa bốn vùng. LaTeX vượt kiểm tra mới được đưa vào văn bản truy xuất. Văn bản thô được giữ để đối chiếu. Khi Vision lỗi hoặc hết hạn mức, tài liệu vẫn có thể sẵn sàng với trạng thái toán `PARTIAL`. PDF scan thiếu lớp chữ có thể trả lỗi `SCANNED_PDF_REQUIRES_OCR`. Pipeline OCR/VLM ngoại tuyến dành cho nghiên cứu được mô tả ở mục 6.
3. **Chia đoạn và tạo embedding.** Mặc định mỗi chunk có khoảng 1.200 ký tự và chồng lấn 200 ký tự. Mô hình embedding là `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, mặc định chạy cục bộ với ONNX INT8. Profile local hỗ trợ SQLite và FAISS. Hướng triển khai production dùng PostgreSQL và Qdrant.
4. **Quản lý snapshot.** Metadata và chỉ mục người dùng được tách theo chủ sở hữu. Truy xuất lấy dữ liệu thuộc snapshot đang hoạt động. Khi lập lại chỉ mục PDF, snapshot cũ tiếp tục phục vụ nếu job mới thất bại. Header lớp học là metadata và không tự cấp quyền truy cập tài liệu.
5. **Truy xuất.** Với Hybrid RAG, truy vấn có thể được viết lại dựa trên lịch sử hội thoại. Kết quả cosine từ vector store được kết hợp với tìm kiếm từ khóa BM25 bằng Reciprocal Rank Fusion. Cross-encoder đa ngôn ngữ `mmarco-mMiniLMv2-L12-H384-v1` có thể sắp xếp lại ứng viên. Pipeline loại đoạn trùng, tăng độ đa dạng và giới hạn độ dài ngữ cảnh. Nếu reranker không tải được, kết quả RRF tiếp tục được dùng. Hybrid, rewrite và reranker có cờ cấu hình riêng.
6. **Trích dẫn.** Khi sinh quiz, dịch vụ đối chiếu nguyên văn, dạng chuẩn hóa, độ giống từ vựng và độ giống ngữ nghĩa cục bộ. Với đối sánh gần đúng, đoạn nguồn phải đủ điểm và đủ khác biệt so với ứng viên kế tiếp. Trích dẫn trả về lấy nguyên văn từ chunk. Với hỏi đáp, mô hình nhận ngữ cảnh truy xuất và đầu ra được kiểm tra căn cứ.

Nguồn triển khai và cấu hình nằm trong [README RAG](../rag-service/README.md), [rag-service/app/services](../rag-service/app/services) và [Settings](../rag-service/app/core/config.py).

## 3. Sinh quiz trong ứng dụng

### Luồng RAG

Người dùng chọn nguồn, số lượng và yêu cầu nhận thức trong Workspace. Spring kiểm tra tài liệu và đưa tác vụ vào hàng đợi. Cấu hình mặc định cho phép tối đa 100 câu và 10 nguồn mỗi lần sinh. Worker chia kế hoạch thành lô tối đa 20 câu, gọi RAG qua streaming nội bộ và dùng checkpoint để giữ tiến độ từng lô. Định danh `planSlotId` giúp ghép đúng yêu cầu và gọi lại các vị trí còn thiếu. Khi lưu, backend ghi câu hỏi, thông tin mô hình, cảnh báo và dữ liệu sử dụng nếu có.

RAG hỗ trợ chuỗi dự phòng **Gemini API key → Gemini OAuth ADC → Ollama Qwen** cho tác vụ sinh quiz v2 khi bật cấu hình tương ứng. Gemini mặc định chia tối đa 10 câu mỗi lần gọi. Ollama mặc định dùng `qwen3:1.7b`, tối đa hai câu mỗi lần gọi, tắt thinking và streaming ở tầng provider, và có thể tách lô thành từng câu khi chạm trần đầu ra. Hỏi đáp và query rewrite dùng cấu hình Gemini riêng. Streaming Spring–RAG và streaming từ provider là hai tầng khác nhau.

Service kiểm tra kiểu dữ liệu, lựa chọn, đáp án, yêu cầu của slot, trích dẫn và ràng buộc nhận thức. Các câu hợp lệ có thể được giữ khi tạo lại slot thiếu. Backend lưu trạng thái kiểm tra và cảnh báo để người dùng đối chiếu với nguồn.

| Mức | Thao tác cần thể hiện trong câu hỏi | Độ khó tương ứng |
|---|---|---|
| L1 | Nhận biết khái niệm hoặc dữ kiện | EASY |
| L2 | Hiểu và diễn giải | MEDIUM |
| L3 | Áp dụng quy tắc hoặc phương pháp vào trường hợp cụ thể | MEDIUM |
| L4 | Phân tích quan hệ, điều kiện hoặc nhiều bước | HARD |
| L5 | Xử lý tình huống thử thách cần kết hợp kiến thức | HARD |

`BALANCED` và `MIXED` là chế độ phối trộn. Việc chấm mức nhận thức xem xét thao tác người học phải thực hiện, gồm số khái niệm, các bước suy luận, tình huống mới, so sánh và khả năng chép trực tiếp đáp án từ nguồn.

Mã chính nằm ở [QuizGenerationHandler](../backend/src/main/java/com/genquiz/bk/quiz/QuizGenerationHandler.java), [Grounded Quiz](../rag-service/app/services/grounded_quiz_service.py) và [cấu hình Spring](../backend/src/main/resources/application.yml).

### Luồng chọn mô hình nghiên cứu

Khi payload chỉ định `modelId`, Spring chuyển tác vụ cho `SelectedModelGenerator`. Handler lấy chunk thuộc snapshot đang hoạt động của chủ sở hữu, tạo prompt và gọi Ollama hoặc một tiến trình `llama-server` cục bộ. Registry và manifest xác định phiên bản, runtime, trọng số gốc, adapter hoặc GGUF. Model thiếu tệp cần thiết có thể báo `ARTIFACT_MISSING`. Tên hiển thị của model và tình trạng chạy được cần kiểm tra riêng.

Nhánh Distillation biểu diễn câu hợp lệ bằng `status=ok` cùng câu hỏi, đáp án, ba nhiễu, lời giải và bằng chứng. `status=insufficient` biểu diễn nguồn thiếu dữ kiện. Các nhánh khác có thể dùng hợp đồng riêng. Kết quả và lỗi theo lần sinh được lưu để đối chiếu. Chất lượng quiz cần xem ở cả cấu trúc, nội dung và hành vi khi nguồn thiếu dữ kiện.

- `/quiz/compare` xem các đợt so sánh, phiên bản, mức câu hỏi, đầu ra và nhận xét đã lưu qua `/api/ai-comparisons`.
- `/quiz/results` xem lịch sử sinh và danh mục mô hình qua `/api/quiz-generation-results`.
- `/quizzes/:quizId/rubric` mở phiếu rubric của quiz. Mã nguồn có API đọc phiếu và chốt đánh giá qua `/api/quizzes/{quizId}/rubric`.

Tham chiếu [mã runtime và lưu kết quả](../backend/src/main/java/com/genquiz/bk/research), [registry Qwen3-1.7B](../AI/qwen3_17b_versions/registry.json), [manifest runtime](../AI/qwen3_17b_versions/distillation-runtime/manifest.json) và [giao diện](../frontend/src/app/routes.tsx).

## 4. Các hợp đồng đầu ra và phương án sinh câu

| Hướng | Nội dung và mục đích |
|---|---|
| Grounded Quiz | JSON có cấu trúc cho quiz nhiều slot, kèm đáp án, giải thích và trích dẫn. Ứng dụng kiểm tra rồi chuyển đổi sang cấu trúc lưu trữ quiz. |
| Compact | JSON rút gọn để giảm số trường và token mô hình phải sinh. Codec chuẩn hóa đầu ra và liên kết bằng chứng với ngữ cảnh. |
| Minimal | Một câu gồm `question`, `answer`, ba `distractors` hoặc JSON `null`. Backend gắn căn cứ nguồn và sắp xếp lựa chọn. Phép thử tập trung vào chất lượng câu và lựa chọn. |
| Distillation | Kết quả phân biệt `ok` với `insufficient`, kèm lời giải và bằng chứng nguyên văn khi tạo câu. |
| Mẫu có bộ giải kiểm chứng | Hướng riêng cho dạng tính toán có thể kiểm tra bằng thuật toán. Đáp án được tạo từ bài toán có dữ kiện và quy tắc giải xác định. |

Schema giúp kiểm soát định dạng. Tính duy nhất của đáp án, sự đầy đủ của dữ kiện, chất lượng nhiễu và tính đúng của lời giải vẫn cần được chấm theo nội dung. Trích dẫn tồn tại trong nguồn mới xác nhận được vị trí bằng chứng. Người chấm còn phải kiểm tra bằng chứng đó có hỗ trợ đáp án hay không.

Xem [Compact](reference/ai/compact-quiz-contract.md), [Minimal](reference/ai/minimal-quiz-contract.md) và [ví dụ dùng bộ giải kiểm chứng](guides/ai/SINH-QUIZ-MAU-KIEM-CHUNG-LOCAL.txt).

## 5. Mô hình và lịch sử huấn luyện

### Qwen3-1.7B, CPT và SFT

CPT tiếp tục huấn luyện dự đoán token kế tiếp trên văn bản chuyên ngành. SFT huấn luyện theo cặp yêu cầu và đầu ra mẫu. LoRA lưu phần thích nghi dưới dạng adapter. Có thể nạp adapter với mô hình gốc hoặc hợp nhất rồi xuất GGUF để suy luận. Khi ghi kết quả cần giữ revision của base, nguồn adapter, checksum, mức lượng tử hóa và cấu hình giải mã.

| Phiên bản | Dữ liệu và nguồn gốc |
|---|---|
| `base` | Qwen/Qwen3-1.7B gốc, dùng làm đối chứng. |
| `cpt_it3170` | CPT từ slide và giáo trình Thuật toán ứng dụng. Có bản hợp nhất và xuất GGUF Q4_K_M. |
| `cpt27` | LoRA CPT trên khoảng 134 đơn vị tài liệu của 27 học phần CNTT. Lượt chính 395 bước. Có các mốc smoke 1/2 và checkpoint bước 375/395. |
| `sft_native` | Tinh chỉnh từ base trên bộ câu hỏi PDF native đã hoàn thiện, 281 train, 40 validation, 40 test. |
| `cpt27_sft_native` | Tiếp tục chính adapter CPT27 trên bộ native 281/40/40. |
| `sft_theory_v2` | Tinh chỉnh từ base trên mẫu soạn từ lý thuyết thuộc 13 học phần, 270/30/100. |
| `sft_compact50` | Bộ Compact đã rà soát, 40/5/5. Adapter chọn tại bước 30. |
| `sft_minimal100` | Bộ Minimal từ IT3190, IT4653 và IT3323, 50/20/30. Chọn bước 26. |
| `sft_repair200` | Mở rộng Minimal, 200/20/30. Train có 150 quiz và 50 mẫu null. Thử learning rate 2e-5 và 5e-5 với mốc 25/50. Bản được chọn là bước 25 ở nhánh 5e-5. |

Nguồn chi tiết gồm [danh mục phiên bản](DANH-SACH-PHIEN-BAN-QWEN3-1.7B-VA-DU-LIEU-HUAN-LUYEN.txt), [báo cáo huấn luyện](reference/reports/BAO-CAO-TRAIN-CAC-PHIEN-BAN-QWEN3.txt), [nhánh CPT](../AI/Qwen_cpt_version/README.md) và [nhánh SFT](../AI/Qweun_sft_version/README.md).

### Distillation V0–V7

Nhánh teacher–student dùng tài liệu Python 3.13.5 và 240 yêu cầu train, gồm 40 yêu cầu cho mỗi mức L1–L5 cùng 40 yêu cầu thiếu dữ kiện. Qwen3-1.7B là student và DeepSeek cung cấp ứng viên, lời giải, bản sửa hoặc điểm tùy phương pháp.

| Phiên bản | Cách tạo hoặc học từ dữ liệu |
|---|---|
| V0 | Base dùng làm đường chuẩn và sinh đầu ra ứng viên. |
| V1 | SFT trên ứng viên teacher đầu tiên vượt bộ lọc. |
| V2 | SFT trên quiz kèm phần giải thích công khai do teacher tạo. |
| V3 | SFT trên ứng viên teacher được xếp hạng cao nhất. |
| V4 | SFT trên đầu ra V0 được DeepSeek sửa. |
| V5 | DPO từ V1 trên 240 cặp ưu tiên. V5-control là SFT từ V1 chỉ học phía chosen. |
| V6 | SFT tiếp từ V1 qua ba vòng, mỗi vòng gồm 80 bản sửa mới và 80 mẫu phát lại từ V1. Mốc runtime là V6-r3. |
| V7 | GRPO pilot từ V1, bốn phản hồi mỗi yêu cầu, cập nhật theo phần thưởng. Hồ sơ ghi tám nhóm và checkpoint V7-pilot. |

Nhánh merge ba adapter và các pilot V6/DPO tiếp sau có manifest và dữ liệu đánh giá riêng. Khi đọc kết quả cần dùng đầy đủ tên thí nghiệm và lineage vì nhãn V6 hoặc DPO xuất hiện ở nhiều lượt. Tệp `Qwen3_Top3_Merge.gguf` được cấp riêng khi triển khai và đối chiếu SHA-256 theo manifest.

Xem [teacher distillation](../AI/qwen3_17b_versions/teacher_distillation/README.md), [thao tác Colab V0–V7](guides/ai/HUONG-DAN-CHAY-THU-CONG-COLAB-BKQUIZ-V0-V7.md), [hồ sơ triển khai](reference/reports/THAY-DOI-TRIEN-KHAI-BKQUIZ-V0-V7-20261125.txt) và [hồ sơ merge, V6 và DPO](reference/reports/qwen3-merge-v6-dpo/README.md).

## 6. Chuẩn bị dữ liệu nghiên cứu

- **Corpus CPT.** Văn bản đến từ slide/PDF và giáo trình. Pipeline chuẩn hóa văn bản, xử lý công thức, bảng, trang trùng và dùng OCR/VLM khi cần. Các nhánh xử lý theo vùng có báo cáo riêng để đối chiếu phương án tiền xử lý. [Pipeline dữ liệu](../AI/data_preprocessing/README.md) · [Bản xử lý vùng v5.0.1](../AI/Qwen_cpt_version/region_preprocessing_v5_0_1/REPORT.md)
- **Đề thi native và hàng đợi ảnh.** Bộ đề thi ghi 742 mẫu trích xuất. Tập native hoàn thiện gồm 361 mẫu. Hàng đợi rà soát có 7.305 ảnh từ 7.231 trang. Các trang cần xử lý được loại khỏi tập native. Hồ sơ danh mục hiện chưa xác nhận checkpoint nào được huấn luyện trên bản xuất câu hỏi từ hàng đợi ảnh. [Dataset đề thi](../AI/Qweun_sft_version/datasets/sft_exams_20261024/README.md) · [Quy trình duyệt ảnh](../AI/Qweun_sft_version/review_workspaces/exams_20261024/README_DUYET_HAI_DOT.md)
- **Mẫu có nguồn và mẫu thiếu dữ kiện.** Compact, Minimal và Repair200 giữ đoạn nguồn cùng đầu ra mong đợi. Minimal khóa validation/test theo nhóm kiến thức và trang khác train. Nhiều mẫu vẫn đến từ cùng một số PDF nên độ độc lập theo tài liệu thấp hơn số lượng mẫu. [Mẫu train/test](reference/reports/MAU-TRAIN-TEST-COMPACT-MINIMAL.html) · [Thiết kế Repair200](architecture/ai/repair200-experiment.md)
- **Teacher và dữ liệu ưu tiên.** Nhánh Qwen2.5-7B thử soạn lời giải và quiz từ lý thuyết. Nhánh DeepSeek có dữ liệu SFT, bản sửa, cặp chosen/rejected và checkpoint theo từng phiên bản đã ghi nhận. Pilot merge có 64 cặp cho bốn loại lỗi, gồm hai đáp án đúng, nhiễu trùng, sinh khi thiếu và từ chối khi đủ. [Lịch sử phiên bản](DANH-SACH-PHIEN-BAN-QWEN3-1.7B-VA-DU-LIEU-HUAN-LUYEN.txt) · [Hồ sơ pilot](reference/reports/qwen3-merge-v6-dpo/README.md)

Khi tái lập thí nghiệm, hồ sơ cần truy được tài liệu và đoạn nguồn, nguồn gốc nhãn, cách chia tập, revision, hash adapter, prompt, decoder, đầu ra thô, số lần thử và lý do chấm. Kết quả Colab và tệp trọng số có thể nằm ngoài Git. Dùng manifest để xác minh trước khi chạy lại.

## 7. GraphRAG và các pipeline nhiều công đoạn

Các thử nghiệm Qwen3-8B khảo sát đồ thị kiến thức, tự sửa câu, chia công đoạn và sinh nhiều ứng viên. Chúng có script và báo cáo riêng trong thư mục AI.

| Thử nghiệm | Kết quả được ghi nhận |
|---|---|
| Graph Maker | Trích thực thể và quan hệ từ đoạn nguồn, lưu phần tự động và phần đã duyệt để so sánh. |
| Ablation GraphRAG với SFT 1.7B | Trên 18 yêu cầu có căn cứ, text, graph tự động và graph đã duyệt đều đạt 1/18 theo bốn tiêu chí. Text kết hợp graph tự động đạt 3/18. Cả bốn điều kiện đạt 0/6 ca null đúng. |
| Self-Refinement Qwen3-8B | Nháp và kết quả sau hai vòng đều đạt 16/24 trong phép thử được ghi nhận, với 0/6 ca null đúng. |
| MCQ ba công đoạn Qwen3-8B | Đối chứng đạt 14/24 và pipeline ba công đoạn đạt 11/24 khi được cấp đáp án đã kiểm chứng. Sáu ca thiếu seed được host chặn. |
| Multi-Examiner Qwen3-8B | Ở 18 mục tiêu cũ, sinh trực tiếp từ nguồn đạt 15/18, one-shot có ngữ cảnh làm giàu đạt 8/18, nhiều ứng viên đạt 9/18 và nhóm qua bộ lọc cuối đạt 8/18. |
| IT3190, năm phương pháp | Cả năm phương pháp xuất đủ 10/10 MCQ. Số lần gọi từ 11 ở baseline đến 60 ở Multi-Examiner, thời gian sinh tương ứng 174,1 và 1.478,9 giây trong lượt này. |

Xem [Graph Maker](../AI/graph_rag_runs/graphmaker_qwen8b_20261102/REPORT.md), [GraphRAG ablation](../AI/graph_rag_runs/quiz_ablation_sft17b_20261102/REPORT.md), [Self-Refinement](architecture/ai/self-refine-qwen8b.md), [MCQ ba công đoạn](architecture/ai/mcq-three-stage.md), [Multi-Examiner](../AI/graph_rag_runs/multi_examiner_qwen8b_20261102/REPORT.md) và [IT3190](../AI/graph_rag_runs/it3190_five_methods_20261102/REPORT.md).

## 8. Đánh giá và các kết quả chính

Kết quả cần đọc theo bốn lớp. **Độ phủ** cho biết đã chạy bao nhiêu yêu cầu. **Codec/schema** cho biết đầu ra có đọc được và đúng hợp đồng hay không. **Nội dung** gồm tính đúng, duy nhất, bám nguồn, lời giải, nhiễu, cách diễn đạt và mức nhận thức. **Hành vi từ chối** gồm từ chối nhầm khi nguồn đủ và phát sinh câu khi nguồn thiếu. Thời gian nạp, thời gian sinh, token, retry và VRAM phụ thuộc hạ tầng và decoder của từng lượt.

| Phép đo | Kết quả |
|---|---|
| Chín phiên bản RAG, 12/11/2026 | Chạy đủ 45/45 ô phiên bản × mức. 34/45 qua codec. Nhận xét sơ bộ ghi 5 PASSED, 2 WARNING, 27 REJECTED, 11 NOT_ASSESSABLE. |
| 23 phiên bản trên 15 ca phân cụm, Colab T4 | Base đạt 10/45 điểm và 3/15 câu đạt đủ ba tiêu chí. `cpt27_smoke_1`, `sft_theory_v2` và `sft_native` cùng đạt 15/45, với số câu đạt cả ba lần lượt là 5, 4 và 4. V4, V6 và V7 đạt 11/45, mỗi bản 3/15 câu đạt đủ. |
| Qwen3-1.7B gốc và Original merged adapter | Điểm rubric trung bình 43,86 và 32,5/100. Đáp án đánh dấu đúng lần lượt 4/11 và 2/11. Số câu dùng được là 2/11 và 1/11. Cả hai bỏ lỡ yêu cầu từ chối trong đối chứng này. |
| Pilot xử lý từ chối trên nguồn Python | Merge gốc chạy đủ 60 ca, từ chối nhầm 25 ca và sinh sai trên 0 ca thiếu. Chosen-only SFT và DPO dừng ở 12/60 và 8/60 vì mỗi bản sinh một câu trên nguồn thiếu, vượt mức cho phép của lượt thử. |

Benchmark phân cụm dùng rubric nhị phân cho đáp án duy nhất, bám nguồn và nhiễu hợp lý, với DeepSeek V4 Pro làm giám khảo trong lượt T4. Phiếu rubric 100 điểm dùng trọng số kiến thức 35%, duy nhất đáp án 15%, bám nguồn 15%, lời giải 15%, nhiễu 10%, rõ ràng 5% và tuân thủ yêu cầu 5%. Đây là các thang điểm khác nhau. Benchmark 15 ca chỉ dùng một tài liệu và toàn ca đủ dữ kiện. Hai nhánh pilot dừng sớm có mẫu số khác nhau. Các giới hạn này ảnh hưởng trực tiếp đến cách dùng điểm để chọn mô hình.

Các lỗi nên tìm khi đọc đầu ra gồm câu thiếu mã hoặc bảng cần để tự giải, đáp án đánh dấu mâu thuẫn với lời giải, hai lựa chọn đồng nghĩa cùng đúng, trích dẫn có thật nhưng không hỗ trợ đáp án, và câu hỏi nhớ kiến thức dù yêu cầu phân tích.

Nguồn gồm [benchmark chín phiên bản](reference/reports/BAO-CAO-RAG-9-PHIEN-BAN-20261112.txt), [benchmark 23 phiên bản](../rag-service/evaluation/reports/clustering-t4-15/README.md), [báo cáo rubric gốc và merge](evaluate/rubric/qwen3-17b-base-vs-original-merged-adapter.md), [teacher-SFT và base](reference/reports/THU-NGHIEM-TEACHER-SFT-VS-BASE-20261112.txt), [kết quả Ollama](../rag-service/evaluation/reports/ollama-quiz-comparison-20261111/summary.csv) và [báo cáo chất lượng và hành vi từ chối](DANH-GIA-CHAT-LUONG-NOI-DUNG-CAU-HOI-AI.md).

## 9. Vận hành, bảo mật và kiểm tra

| Hạng mục | Nơi cấu hình hoặc kiểm tra |
|---|---|
| Kết nối Spring → RAG | `RAG_ENABLED`, `RAG_SERVICE_URL`, `RAG_INTERNAL_API_KEY`, timeout và tùy chọn Cloud Run IAM trong `application.yml`. Dịch vụ Python nhận khóa ở `SPRING_BOOT_INTERNAL_API_KEY`. |
| Gemini và Ollama | RAG đọc biến nhóm `GEMINI_*`, `QUIZ_GEMINI_ENABLED`, `LLM_FALLBACK_ENABLED`, `OLLAMA_*`. Runtime nghiên cứu có thêm cấu hình riêng theo manifest. |
| Embedding và truy xuất | `EMBEDDING_*`, `HYBRID_ENABLED`, `QUERY_REWRITE_ENABLED`, `RERANKER_ENABLED` và `CITATION_*`. Khi đổi cấu hình embedding hoặc extraction, kiểm tra sự tương thích của index và lập lại chỉ mục khi cần. |
| API và worker | Local điển hình dùng FastAPI, worker Celery và Redis. Cấu hình cloud có hướng dùng Pub/Sub, Cloud Tasks và Cloud Scheduler. Thực hiện migration RAG bằng `alembic upgrade head` theo hướng dẫn triển khai. |
| Khóa và quyền | Xác thực request nội bộ bằng khóa hoặc IAM theo profile. RAG nhận định danh người dùng từ Spring và kiểm tra quyền ở tài liệu, snapshot và chunk. Giữ credential Gemini/ADC và nội dung nguồn riêng tư theo quyền truy cập. |
| Hạn mức và phục hồi | Các lớp có rate limit, timeout, retry, circuit breaker và checkpoint. Spring có cấu hình chống lạm dụng theo hạn mức ngày, chi phí và số job đồng thời. |
| Sức khỏe dịch vụ | RAG có `/health/live`, `/health/ready` và metrics. Spring có `/actuator/health/readiness`. Readiness phản ánh khả năng phục vụ của cấu hình đang chạy. |
| Kiểm thử | Kết hợp bộ test `pytest` của RAG, test Spring, kiểm tra giao diện và benchmark cố định. Dùng đầu ra gốc và rubric để đánh giá nội dung sau khi kiểm tra hợp đồng. |

Khi sinh quiz lỗi, kiểm tra tuần tự quyền và trạng thái nguồn, readiness API/worker, nhật ký job, ngữ cảnh đã chọn, trạng thái provider, kết quả từng slot và lỗi schema/citation. Khi so sánh mô hình, cố định snapshot và yêu cầu, ghi revision và decoder, rồi đối chiếu số ca đã chạy, số câu đạt nội dung, lỗi từ chối và thời gian.

Hướng dẫn thực hành gồm [chạy dự án](tutorials/11-cach-chay-du-an.md), [Spring worker local](guides/spring-worker-local.md), [cấu hình mẫu RAG](../rag-service/.env.example), [kiểm thử RAG](../rag-service/README-TESTING.md), [tái lập benchmark](../rag-service/evaluation/README.md), [so sánh trên web](guides/ai/SO-SANH-AI-TREN-WEB.txt) và [triển khai cloud](guides/deploy).
