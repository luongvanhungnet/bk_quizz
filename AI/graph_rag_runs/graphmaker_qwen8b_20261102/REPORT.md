# Graph Maker — chạy thử trên Colab T4

Đã chạy knowledge-graph-maker 0.2.1 với Qwen/Qwen3-8B NF4 trên T4: 6 trang PDF, 3448 ký tự nguồn, 24 quan hệ thô; 23 khớp trích dẫn, 19 quan hệ được giữ sau đối chiếu nguồn của Codex. Chưa xác minh chuyên gia.

6 lần gọi, 250.6 giây generate, 2442 token sinh, 0 đầu ra chạm trần. Không tính tải/nạp model.

## Nguồn

- Nhập môn học máy và khai phá dữ liệu: trang PDF 274, SHA PDF 32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e.
- Nhập môn học máy và khai phá dữ liệu: trang PDF 278, SHA PDF 32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e.
- Học sâu và ứng dụng: trang PDF 480, SHA PDF c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925.
- Học sâu và ứng dụng: trang PDF 483, SHA PDF c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925.
- Xây dựng chương trình dịch: trang PDF 288, SHA PDF 0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4.
- Xây dựng chương trình dịch: trang PDF 290, SHA PDF 0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4.

## Cách đọc kết quả

[Văn bản quan hệ kèm trích nguồn](export/VAN_BAN_QUAN_HE.md) · [Ngữ cảnh quan hệ gọn](export/relational_context.txt) · [CSV](export/relations.csv) · [JSONL](export/relations_reviewed.jsonl) · [GraphML](export/knowledge_graph.graphml) · [Nguồn gốc](export/sources.json) · [Quyết định duyệt](reviews.json) · [Notebook](graphmaker_colab.ipynb)

Dùng GraphMaker.from_document thật với một client Transformers local; không gọi API OpenAI/Groq/Ollama hoặc tạo quan hệ thủ công. Bổ sung evidence_quote ngoài schema thư viện và giữ sidecar; backend căn chỉnh NFD/khoảng trắng rồi lấy đúng chuỗi con gốc. Mọi quan hệ thô, prompt và kết quả chấm đều được giữ. Không sử dụng mục tiêu quiz, đáp án hay distractor làm đầu vào.

## Các quan hệ không xuất

- KG-C03-R02: gán cách dùng cửa sổ cố định trong ví dụ ngữ cảnh cho toàn bộ ngữ nghĩa phân tán, quá rộng so với nguồn.
- KG-C04-R01: đổi hướng vai trò; nguồn tính xác suất từ độ tương đồng vector, không nêu tính quan hệ từ xác suất.
- KG-C04-R03: thay quan hệ biểu diễn từ bằng vector thành mô tả từ như một thành phần, không giữ đúng ý chính.
- KG-C03-R03: ý nghĩa có căn cứ nhưng quote không khớp native text.
- KG-C03-R04: lặp ý của KG-C03-R01.

## Môi trường

Import ban đầu không tương thích neomodel 7; đã khóa neomodel 5.3.0 / Neo4j 5.19.0 và kiểm tra import + chạy thật thành công. Cài wheel Graph Maker không kéo toàn bộ dependency cũ để giữ CUDA/Python 3.13. Vẫn có cảnh báo metadata dependency cũ; không coi môi trường là pip-check sạch. Chi tiết ở returned/setup.log, returned/repair.log và returned/pip-freeze.txt.

## Giới hạn

Đây là pilot 6 trang đã chọn từ snapshot native text của ba slide, mỗi trang là một chunk theo ngữ nghĩa; chưa chạy toàn bộ tài liệu dài và chưa thử chunk xuyên trang. Mỗi chunk bị giới hạn tối đa bốn quan hệ, nên không phải bản chuyển đổi đầy đủ hoặc không mất thông tin. Công thức/hình từ PDF có thể thiếu hoặc lỗi. Khớp quote không chứng minh entailment; review Codex cũng không thay chuyên gia. GraphML chỉ chuẩn hóa chữ/khoảng trắng trong từng môn, chưa hợp nhất alias theo ngữ nghĩa.

Bản ngữ cảnh quan hệ có 2821 ký tự (nguồn native 3448). Đây không phải phép nén không mất dữ liệu. Model thường viết relationship thành câu dài và lặp tên thực thể; ontology/predicate chưa được chuẩn hóa tốt. Bản xuất giữ nguyên câu quan hệ của model, không sửa thành các fact mới bằng tay. Đã loại 1 quan hệ lặp nghĩa theo review riêng.

Văn bản quan hệ gọn bỏ quote khỏi ngữ cảnh để dễ dùng; khi sinh quiz cần truy xuất lại sources.json/JSONL để kiểm chứng và trích dẫn. Chưa đo retrieval, chất lượng quiz hoặc lợi ích so với RAG văn bản; không tự động đưa dữ liệu này vào RAG đang phục vụ.

Thư viện được chọn cho tác vụ text-to-graph là [Knowledge Graph Maker](https://github.com/rahulnyk/knowledge_graph_maker), theo hướng dẫn của [Graph Maker](https://github.com/rahulnyk/graph_maker). Không chạy AutoRAG hoặc coi đây là so sánh hai thư viện.
