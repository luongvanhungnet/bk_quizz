# Multi-Examiner áp dụng cho BKQuiz — phép thử Colab

Bản áp dụng bốn vai trò Identificador/Explorador/Fabricator/Revisor, cùng Qwen3-8B NF4 FP16 greedy, thinking tắt. Không nạp SFT/CPT hoặc cấp đáp án mẫu. 24 mục tiêu cũ (18 có căn cứ, 6 thiếu số liệu) và 9 mục tiêu mới (6 Analyze/Evaluate, 3 chọn thiết kế). Có tối đa một vòng sửa; không retry để chọn câu tốt nhất.

| Phiên bản | MCQ cũ đạt /18 | HOTS đạt MCQ /6 | HOTS đạt cả thao tác /6 | Chọn thiết kế đạt /3 | LLM null đúng /6 | Xuất MCQ /33 |
|---|---:|---:|---:|---:|---:|---:|
| direct_source | 15 | 3 | 1 | 0 | 0 | 33 |
| enriched_one_shot | 8 | 2 | 0 | 0 | 0 | 33 |
| multi_candidate | 9 | 2 | 0 | 0 | 2 | 31 |
| multi_accepted | 8 | 0 | 0 | 0 | — (có host gate) | 20 |

direct_source = một lần gọi, chỉ nguồn gốc. enriched_one_shot = một lần gọi với graph/Bloom/tìm kiếm chuyên ngành. multi_candidate = kết quả sau chuỗi agent và tối đa một lần sửa. multi_accepted = áp dụng gate của Revisor; đọc cùng coverage và false accept/reject, không coi mọi null do host là model từ chối đúng.

## So sánh cặp cùng model, nguồn và mục tiêu

| So sánh | Sai→đúng | Đúng→sai | Chênh lệch điểm % | p theo 6 trang | p nhạy cảm theo 3 PDF |
|---|---:|---:|---:|---:|---:|
| enriched_one_shot__vs__direct_source | 1 | 8 | -38.9 | 0.2500 | 0.2500 |
| multi_candidate__vs__direct_source | 1 | 7 | -33.3 | 0.2500 | 0.2500 |
| multi_candidate__vs__enriched_one_shot | 1 | 0 | 5.6 | 1.0000 | 1.0000 |

Chưa đủ bằng chứng chứng minh cải thiện ở so sánh chính.
Không chọn nhánh tốt nhất sau khi xem kết quả để thay so sánh chính. Ba cụm PDF quá ít để phép sign-flip hai phía đạt p < 0,05 (nhỏ nhất 0,25). Đây không phải kiểm định hiệu quả trên giáo viên hoặc học sinh.

## Chi phí và critic

Toàn bộ 224 lần gọi generate: 2025.0 giây. Riêng chuỗi multi-agent: 158 lần gọi, 1405.5 giây; chưa tính tải model/cài môi trường và tìm kiếm CPU.
Revisor chấp nhận 21/33; sửa 13 trường hợp; false accept trên yêu cầu có căn cứ 10; loại nhầm câu đạt 3. Nhãn critic không được dùng làm nhãn đánh giá chất lượng.

| Công đoạn | Calls | Giây generate | Token sinh | Chạm trần |
|---|---:|---:|---:|---:|
| direct_source | 33 | 279.1 | 2514 | 0 |
| enriched_one_shot | 33 | 340.4 | 2355 | 0 |
| identificador | 33 | 127.1 | 1142 | 0 |
| explorador | 33 | 290.9 | 1965 | 0 |
| fabricator | 33 | 351.6 | 2406 | 0 |
| revisor | 33 | 338.5 | 2998 | 0 |
| revision | 13 | 154.6 | 959 | 0 |
| revisor_final | 13 | 142.8 | 1272 | 0 |

## So sánh lịch sử (không phải đối chứng cùng điều kiện)

| Lượt trước | Kết quả ghi nhận | Giới hạn so với lượt này |
|---|---|---|
| Graph ablation SFT 1.7B | text/graph_auto/graph_reviewed: 1/18; text+graph: 3/18 | Cùng 24 mục tiêu/nguồn legacy, khác model và decoding LMFE |
| Qwen3-8B Self-Refinement | nháp 16/24; sau hai vòng 16/24; null 0/6 | 30 mục tiêu cũ khác danh sách này; không cấp đáp án |
| Qwen3-8B MCQ ba công đoạn | control 14/24; ba bước 11/24 | Được cấp đáp án kiểm chứng; 6 thiếu seed bị host chặn, không phải LLM từ chối |

Không suy ra tăng do phương pháp Multi-Examiner từ chênh lệch với model 1.7B hoặc các lượt có đáp án mẫu. Kết luận phương pháp dựa trên các so sánh cặp mới cùng 8B ở trên.

## Cách áp dụng và giới hạn

Tham khảo mô tả bốn vai trò trong [bản tác giả](https://www.preprints.org/manuscript/202503.1067), liên kết tới [bản Applied Sciences](https://doi.org/10.3390/app15105719). Trang/PDF nhà xuất bản trả 403/429 khi kiểm tra; không tuyên bố tái lập đúng code/prompts/bộ dữ liệu bản cuối. Bản BKQuiz dùng graph 19 cạnh đã được Codex duyệt từ lần trích thật trước, Bloom KB nhỏ tự biên soạn và TF-IDF trên PDF chuyên ngành tải thật trong Colab. Đây là tìm kiếm trên corpus giới hạn, không phải search engine mở.

Câu được chấm theo nguồn gốc với nhãn/key được ẩn và lựa chọn đảo; reviewer vẫn là Codex đã biết dự án, không có chuyên gia độc lập. Chấm mọi lựa chọn có thể đúng, kể cả đồng nghĩa/bao hàm. Chất lượng MCQ, actual Bloom và key đúng là các tiêu chí riêng. Các câu chọn thiết kế có sẵn không chứng minh Bloom Create hoặc sáng tạo của người học.

Không tái lập thang Likert sáu chiều hoặc đánh giá của 30 giáo viên trong bài báo. Chưa đo độ đa dạng ngân hàng câu hỏi qua nhiều seeds hoặc hiệu quả học tập; không dùng pilot để khẳng định các chỉ số đó.

- Six reused pages, three source PDFs, small diagnostic sample; not an unseen-document benchmark.
- Goals created after inspecting prior experiment failures and graph; frozen before this generation, not independent preregistration.
- All four agents share one model; critic judgments are not independent evaluation labels.
- Graph includes prior Codex source review; Bloom cards and broad knowledge-type tags are engineering choices.
- Full system vs direct comparison changes knowledge/tools/prompts/call budget together; does not isolate graph-only effect.
- Enriched vs multi uses the same allowable evidence pool, but dynamic retrieval/agent strategy may choose different passages.
- Minimal MCQ contract has no generated explanation/citation fields; these are not measured.
- Actual learner HOTS gains or actual creation cannot be established from MCQ generation alone.

Runtime đã được giải phóng trước khi chấm local: True. Không thay model phục vụ hoặc RAG.

[Dữ liệu và thống kê](EVALUATION.json) · [Tất cả 132 đầu ra](all_132_outputs.csv) · [Packet chấm nguồn](blind_packet.json) · [Quyết định từng cặp](paired_decisions.json) · [Kế hoạch khóa trước](ANALYSIS_PLAN.json)

## Diễn giải kết quả và ví dụ

Trên mục tiêu cũ, baseline chỉ nguồn gốc đạt 15/18 (83,3%); thêm ngữ cảnh một lần gọi đạt 8/18 (44,4%); multi-agent đạt 9/18 (50,0%). Multi-agent sửa được 1 câu mà baseline sai (AB-10) nhưng làm mất 7 câu baseline đạt: giảm ròng 6 câu, tương đương 33,3 điểm phần trăm. p theo cụm trang = 0,25: đây là mức giảm quan sát trên pilot, chưa là bằng chứng tổng quát rằng mọi hệ thống theo bài báo đều kém hơn.

So với nhánh thêm ngữ cảnh cùng kho bằng chứng, multi-agent chỉ hơn 1/18 câu (AB-11), p cụm trang = 1,00. Không chứng minh được lợi ích của chuỗi agent. Phép so sánh này còn khác truy vấn động và chiến lược, nên không cô lập duy nhất số agent.

Trên sáu mục tiêu Analyze/Evaluate, baseline có 3/6 MCQ đạt chất lượng, nhưng chỉ 1/6 đạt cả thao tác nhận thức; multi-agent có 2/6 MCQ đạt, 0/6 đạt cả thao tác. Ba mục tiêu chọn thiết kế đạt 0/3 ở mọi nhánh; không có bằng chứng Bloom Create thực sự. Một số nhãn Bloom có tính đánh giá chủ quan: cần giáo viên chấm lại packet trước khi dùng làm kết luận nghiên cứu.

Điểm tích cực riêng: multi-agent trả null đúng 2/6 trường hợp thiếu dữ liệu (AB-08: số đỉnh bệnh viện; AB-12: số từ cửa sổ); baseline/enriched đều 0/6. Đây là null do model sinh, không phải host chặn trước. Sau gate có 4/6 kết quả null, nhưng không được gọi là 4/6 model tự từ chối.

Cả bốn nhánh đạt hợp đồng minimal 33/33; không có lần generate chạm trần token. Lỗi chủ yếu ở mục tiêu, nhiễu, thiếu thành phần của đáp án và mức nhận thức, không phải JSON hỏng. Bộ dữ liệu/mục tiêu này nhỏ và đã được xem; không dùng để tuyên bố độ chính xác tổng quát.

| Ví dụ | Baseline | Multi-agent | Nhận xét |
|---|---|---|---|
| AB-10, ngữ cảnh từ | Đáp án đúng nhưng có nhiễu gần đồng nghĩa với nó | Chọn cửa sổ cố định, ba lựa chọn phạm vi khác nhau | Một trường hợp cải thiện |
| AB-18, DL | Hỏi rõ DL, caller frame base address là duy nhất | Bỏ DL khỏi stem, hỏi chung địa chỉ trong frame | Caller-base, enclosing-base và return address đều có thể đúng; giảm chất lượng |
| HOT-05, kế hoạch Word2vec | Đáp án có cả context vectors, xác suất điều kiện và tinh chỉnh để cực đại hóa | Chỉ giữ corpus và tính xác suất | Tính xác suất không đồng nghĩa tối ưu; thiếu điều kiện quan trọng |
| HOT-08, trở về từ hàm | Chọn đúng cặp DL/RA nhưng chưa là so sánh kế hoạch có lập luận | Chọn DL/RA nhưng nhiễu còn trộn cặp và trường đơn | Đúng một phần kiến thức chưa chứng minh Evaluate |
| HOT-09, chọn thiết kế frame | Dùng nhãn create_proxy/design1/design2/design3 thay cho thiết kế | Chọn RA đơn lẻ cho yêu cầu bốn chức năng | Cả hai đều không cung cấp thiết kế đầy đủ dù JSON hợp lệ |

Xem nguyên văn trong all_132_outputs.csv và returned/results/*.json, không chỉ các ví dụ trên.

### Chi phí và khả năng dùng công cụ

Baseline 33 calls / 279,1 giây generate; enriched 33 calls / 340,4 giây; multi-agent 158 calls / 1.405,5 giây (khoảng 5,0 lần baseline). Tổng cả thí nghiệm 224 calls / 2.025,0 giây, chưa tính tải model/cài môi trường. Một lần Identificador và một lần Explorador có lỗi schema/ID nên dùng fallback đã khai báo; không giả định mọi lời gọi công cụ đều thành công về ngữ nghĩa.

Revisor chấp nhận 21/33 kết quả, trong đó xuất 20 MCQ nhưng chỉ 8 MCQ đạt (precision 40%). Có 10 false accept trên các mục tiêu có căn cứ và loại nhầm 3 MCQ đạt. Không dùng nhãn PASS của chính model làm ground truth. Danh sách đầy đủ nằm ở EVALUATION.json; false accept yêu cầu HOTS có 3 trường hợp.

### Quyết định sau phép thử

Chưa đưa bản Multi-Examiner này vào RAG/serving. Trong phạm vi pilot, giữ baseline Qwen3-8B chỉ nguồn làm mốc tốt hơn. Nếu thử tiếp, cần rút ngắn và chuẩn hóa facts trong graph, tránh các nhãn nội bộ/source ID trong câu trả lời, tạo phương án là quy trình/thiết kế đầy đủ, và kiểm chứng riêng vai trò critic. Chạy trên tài liệu mới với giáo viên đánh giá; không sửa prompt rồi tiếp tục dùng chính bộ này làm test độc lập.

Đây là bản áp dụng nhỏ với KG và Bloom KB tự xây, ba tài liệu tìm kiếm giới hạn và bốn vai trò cùng một model. Kết quả không phủ định kết quả giáo viên của bài báo, cũng không chứng minh graph nói chung vô ích.

![Đã chạy runtime.unassign sau khi tải và kiểm tra kết quả](evidence/runtime-released.jpg)

Đã mở Manage sessions sau runtime.unassign: Colab hiển thị **No active sessions**.

![Lượt chạy hoàn tất, runtime đã ngắt](evidence/colab-completed.jpg)

![Không còn phiên hoạt động](evidence/no-active-sessions.jpg)
