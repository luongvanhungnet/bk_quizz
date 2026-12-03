# Thử Graph Maker với nguồn BKQuiz

Pilot: `D:/BKQuiz/AI/graph_rag_runs/graphmaker_qwen8b_20261102`.

Thực thi `knowledge-graph-maker==0.2.1` (wheel PyPI khóa SHA), dùng `GraphMaker.from_document` và client Transformers local Qwen3-8B NF4 trên Colab T4. Không cần Neo4j server, API key hoặc dịch vụ LLM trả phí. Không thay RAG/serving model.

`prepare_pilot.py` đóng gói sáu snapshot trang PDF theo trang, nguồn gốc và notebook. Chỉ đưa nguồn vào LLM, không đưa câu hỏi/đáp án tham chiếu. Mỗi chunk tối đa bốn quan hệ có quote. Quote được lấy lại từ native source sau khi căn chỉnh NFD/khoảng trắng; đây chỉ là kiểm tra chuỗi, không phải xác nhận ngữ nghĩa.

```powershell
& D:/BKQuiz/rag-service/.venv/Scripts/python.exe -m unittest discover -s D:/BKQuiz/AI/graph_rag_tools -v
& D:/BKQuiz/rag-service/.venv/Scripts/python.exe D:/BKQuiz/AI/graph_rag_tools/review_export.py --mode prepare
# Điền supported/reason trong reviews.json sau khi đối chiếu từng quan hệ với nguồn.
& D:/BKQuiz/rag-service/.venv/Scripts/python.exe D:/BKQuiz/AI/graph_rag_tools/review_export.py --mode finalize
```

Không ghi đè input đã khóa hoặc reviews có sẵn. Để tạo thử nghiệm mới, đổi RUN sang thư mục phiên bản mới. Notebook có setup, chạy nền, xem log và đóng gói ZIP; tải ZIP từ Files rồi kiểm tra SHA trước khi giải nén vào `returned/`.

Graph Maker phụ thuộc cũ: `neomodel==5.3.0` / Neo4j 5.19.0 để giữ API `install_labels`; neomodel 7 không tương thích với import của thư viện. Cài wheel với `--no-deps` để không ép NumPy 1.26 trên Python 3.13 hoặc kéo toàn bộ JupyterLab. Có cảnh báo metadata dependency cũ đối với các SDK API không dùng và NumPy; không tuyên bố pip check sạch. Gói lưu pip-freeze, log setup/repair và phiên bản thực thi. Lượt chạy thật phải import và trích xuất thành công; test local chỉ kiểm tra kiểm soát bằng chứng.

Kết quả review của Codex không thay xác minh chuyên gia, không đo recall quan hệ hoặc lợi ích đối với retrieval/quiz. Giữ nguồn gốc khi đưa văn bản quan hệ vào RAG. Không coi quan hệ suy đoán là kiến thức đã được kiểm chứng.

## Đối chứng sinh quiz

`prepare_quiz_ablation.py` đóng băng 24 yêu cầu (18 có căn cứ, 6 thiếu dữ kiện) trên sáu trang cũ và bốn ngữ cảnh: text, graph_auto, graph_reviewed, text_graph_auto. Không cấp đáp án mẫu. Model sinh quiz là Qwen3-1.7B với adapter SFT checkpoint-25 đã chọn trong LATEST_MINIMAL_SFT; khác model trích graph 8B. Adapter này không nạp CPT. Prompt minimal-v1, chat template và decoding theo lần đánh giá SFT đã khóa; không dùng kết quả đối chứng để sửa prompt hoặc chọn checkpoint.

Chạy notebook tại `D:/BKQuiz/AI/graph_rag_runs/quiz_ablation_sft17b_20261102/quiz_ablation_colab.ipynb`, tải ZIP kết quả và đối chiếu SHA. Dùng `evaluate_quiz_ablation.py --mode prepare` để tạo packet che điều kiện và key model, rồi điền scope_correct, correct_choices (mọi lựa chọn đúng theo nguồn), wrong_options_plausible và reason trước khi mở mapping riêng. `--mode finalize` xác minh input/output, chấm cặp, tính kiểm định theo sáu cụm trang và xuất báo cáo.

Đây là phân tích pilot trên trang đã xem, không phải preregistration độc lập hoặc tài liệu chưa thấy. Nhánh chính graph_reviewed có thêm công duyệt Codex, nên phải đọc cùng nhánh tự động; không chọn nhánh tốt nhất để tuyên bố hơn hẳn. Bốn điều kiện chạy chung batch mỗi mục tiêu, thời gian batch không phải latency riêng của từng điều kiện. Chưa đo lời giải/citation vì hợp đồng minimal không sinh các trường đó.

Kết quả đối chứng ngày 2026-11-02: đủ 96 đầu ra. Text / graph_auto / graph_reviewed cùng đạt 1/18; text + graph đạt 3/18 nhưng p cụm trang = 0,50. Chưa chứng minh cải thiện. Đọc `AI/graph_rag_runs/quiz_ablation_sft17b_20261102/REPORT.md`; con trỏ `AI/LATEST_QUIZ_GRAPH_ABLATION.json`.


## Multi-Examiner áp dụng cho BKQuiz

`prepare_multi_examiner.py` khóa 33 mục tiêu và gói đầu vào; `multi_examiner_runtime.py` chạy bốn vai trò chung Qwen3-8B, công cụ graph/Bloom và TF-IDF trên ba PDF chuyên ngành tải thật, tối đa một vòng sửa. `evaluate_multi_examiner.py --mode prepare` tạo packet che nhãn/key; chấm nguồn và actual Bloom trước khi `--mode finalize`. Giữ riêng kết quả trước/sau gate để không giấu mất coverage hoặc coi host null là LLM từ chối.

Lượt thật ở `AI/graph_rag_runs/multi_examiner_qwen8b_20261102`: 224 model calls, 132 đầu ra, không chạm trần token. Baseline nguồn gốc / enriched / multi-agent lần lượt 15/18, 8/18, 9/18; HOTS đạt cả nội dung và thao tác 1/6, 0/6, 0/6. Chưa chứng minh cải thiện; đã tải và kiểm tra SHA rồi chạy `runtime.unassign()`, không giữ GPU trong khi chấm local. Xem REPORT.md và AI/LATEST_MULTI_EXAMINER.json. Đây là bản áp dụng nhỏ dựa trên mô tả tác giả, không tái lập code/bộ dữ liệu/đánh giá 30 giáo viên của bài báo.
