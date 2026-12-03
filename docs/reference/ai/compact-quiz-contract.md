# Hợp đồng quiz gọn cho Qwen local

Luồng Qwen/Ollama nhận snapshot nguồn qua `QuizLLMCommand.source_texts`. RAG service tạo thẻ EVIDENCE, yêu cầu model sinh hợp đồng gọn với JSON Schema, rồi dựng `GroundedQuizOutput` hiện có. REST API với Spring/frontend không đổi. Gemini và luồng sửa citation hiện có vẫn dùng hợp đồng chuẩn.

## Đầu ra từ model

```json
{
  "status": "OK",
  "questions": [{
    "stem": "Học có giám sát sử dụng dữ liệu nào?",
    "options": ["Có nhãn", "Không có nhãn", "Không có dữ liệu", "Chỉ có dữ liệu ngẫu nhiên"],
    "answer_index": 0,
    "explanation": "Mỗi quan sát có giá trị đầu ra mong muốn.",
    "evidence_ids": ["E1"]
  }],
  "reason": null
}
```

- Grammar giới hạn 4 chuỗi lựa chọn, `answer_index` số nguyên 0–3 và enum ID bằng chứng có trong context thực gửi.
- Server kiểm tra lại kiểu, số lượng, lựa chọn không trống/không trùng sau chuẩn hóa NFKC + khoảng trắng + casefold, và ID bằng chứng.
- Khi có questionPlan, model vẫn trả planSlotId, cognitiveLevel và complexityProfile; grammar giới hạn slot còn thiếu và các kiểm tra tư duy hiện có tiếp tục chạy. Difficulty cuối cùng được dịch vụ tính theo kế hoạch.
- Server tạo lớp `questions`, `type=SINGLE_CHOICE`, một `correct=true`, `acceptedAnswers=[]` và ba nhóm citation từ evidence snapshot. Model không tạo các trường cố định này.
- Mỗi thẻ là một chuỗi con nguyên văn tối đa 700 ký tự; không chuẩn hóa nội dung trích dẫn. ID chỉ có hiệu lực trong request/phần hiện tại; context có ngân sách và chỉ những thẻ đã gửi mới được dùng khi dựng citation.
- Nếu một câu trong phần bị lỗi, giữ câu hợp lệ và dùng cơ chế retry slot còn thiếu hiện có. Không tự sửa lựa chọn hoặc tự chọn đáp án khác.

## Thiếu nội dung

```json
{"status":"INSUFFICIENT_EVIDENCE","questions":[],"reason":"Nguồn chỉ có tiêu đề."}
```

Khi tất cả thẻ không có nội dung hữu ích hoặc model báo thiếu bằng chứng, trả lỗi không retry `RAG_DOCUMENT_TEXT_INSUFFICIENT` (HTTP 422); frontend đã có hướng dẫn chọn/bổ sung tài liệu. Không chuyển lỗi này thành quiz rỗng hoặc tự sinh bù.

Selector loại các đoạn ngắn chỉ có tiêu đề/nhãn và footer số trước khi cộng số ký tự hoặc mở rộng đoạn lân cận. Bộ lọc là heuristic văn bản, chưa chứng minh tính liên quan hay mức đầy đủ về kiến thức. Không dùng nó thay OCR/VLM cho hình/công thức.

## Kiểm thử

```powershell
cd D:\BKQuiz\rag-service
Remove-Item Env:GEMINI_API_KEY -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m pytest -q
```

Fixture API dùng FAISS tạm thay vì kế thừa Qdrant development có dimension khác embedding giả lập. Kiểm thử production settings vẫn giữ cấu hình Qdrant riêng.

Các kiểm thử mới gồm: dựng đúng đáp án và trích dẫn nguyên văn, chặn index ngoài miền/boolean giả integer, chặn lựa chọn trùng, ID không gửi hoặc sai part, schema bounds, thiếu dữ liệu không retry, giữ câu hợp lệ trong phần có câu lỗi, và nhiều trang tiêu đề không được cộng thành đủ dữ liệu.

## Kiểm tra với model thật

Artifact: `AI/qwen_quiz_evaluation/runs/2026-10-30-compact-smoke/results.json`.
Dùng Qwen3-1.7B base qua Ollama local, không gọi Gemini:

- IT3323-1: JSON do server dựng đạt toàn bộ 10 luật cũ, câu hỏi và giải thích đã đọc đối chiếu nguồn.
- IT3190-1: model vẫn lặp phương án; dịch vụ chặn thay vì đưa ra quiz.
- IT4653-3: chỉ có hai tiêu đề; chặn trước khi gọi model.

Đây là smoke test 3 trường hợp, không phải benchmark 9 câu mới và không chứng minh model đạt chất lượng kiến thức nói chung. Chọn bằng chứng có thật không chứng minh bằng chứng hỗ trợ đáp án. Cần đánh giá nội dung riêng và dữ liệu SFT được duyệt theo hợp đồng mới trước khi kết luận cải thiện model.
