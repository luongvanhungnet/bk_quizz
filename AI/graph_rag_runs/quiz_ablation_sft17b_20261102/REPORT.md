# Graph Maker có cải thiện chất lượng MCQ?

Đối chứng cùng Qwen3-1.7B + adapter SFT checkpoint-25 đã chọn, 24 mục tiêu khóa trước khi sinh; không cấp đáp án. Bốn điều kiện cùng prompt/chat template, greedy, NF4 FP16, LMFE, 384 token, không retry. 18 mục tiêu có căn cứ ở nguồn đầy đủ và 6 mục tiêu thiếu số liệu. Mỗi điều kiện đều gọi LLM cho mọi mục tiêu.

| Ngữ cảnh | MCQ đạt 4 tiêu chí /18 | Đúng cốt lõi /18 | Null đúng /6 | Không xuất trên yêu cầu có căn cứ /18 | JSON/schema hợp lệ /24 |
|---|---:|---:|---:|---:|---:|
| text | 1 | 2 | 0 | 13 | 8 |
| graph_auto | 1 | 3 | 0 | 13 | 7 |
| graph_reviewed | 1 | 3 | 0 | 12 | 7 |
| text_graph_auto | 3 | 5 | 0 | 9 | 10 |

text = native text gốc chuẩn hóa khoảng trắng. graph_auto = 23 quan hệ khớp quote, chưa lọc ngữ nghĩa. graph_reviewed = 19 quan hệ do Codex đối chiếu/lọc. text_graph_auto = văn bản gốc cộng quan hệ tự động. Không coi phần duyệt Codex là khả năng tự động của Graph Maker.

## So sánh cặp với text

| Điều kiện | Sai→đúng | Đúng→sai | Chênh lệch điểm % | McNemar p (mô tả) | p theo 6 trang | p nhạy cảm theo 3 PDF |
|---|---:|---:|---:|---:|---:|---:|
| graph_auto | 1 | 1 | 0.0 | 1.0000 | 1.0000 | 1.0000 |
| graph_reviewed | 1 | 1 | 0.0 | 1.0000 | 1.0000 | 1.0000 |
| text_graph_auto | 2 | 0 | 11.1 | 0.5000 | 0.5000 | 0.5000 |

So sánh chính được khóa là graph_reviewed với text; hai điều kiện còn lại là thăm dò, không chọn nhánh tốt nhất rồi gọi là kiểm định chính. Các mục tiêu cùng trang tương quan, vì vậy p McNemar chỉ mô tả; phép sign-flip dùng sáu trang làm cụm.

Độ nhạy theo ba PDF được bổ sung sau khi bắt đầu sinh nhưng trước khi mở mapping điều kiện. Ba PDF là quá ít để đạt p hai phía dưới 0,05 bằng phép sign-flip này (nhỏ nhất 0,25). Pilot không chứng minh được lợi ích tổng quát giữa các tài liệu bằng kiểm định đó. Giữ nguyên kế hoạch chính và không tăng cỡ mẫu bằng cách đếm lại các câu cùng nguồn.

Kết quả chưa đủ để chứng minh cải thiện ở so sánh chính trên pilot.

Tổng thời gian generate cho cả 96 đầu ra: 1581.6 giây, chưa tính tải/nạp model và 250,6 giây trích graph trước đó. Bốn điều kiện chạy chung batch mỗi mục tiêu, không suy diễn latency riêng mỗi nhánh từ thời gian batch. Chi phí token được lưu ở EVALUATION.json.

## Giới hạn và cách chấm

Packet che tên điều kiện và key đáp án model, đảo lựa chọn và gộp đầu ra giống nhau để chấm nhất quán. Reviewer Codex đã biết bối cảnh dự án nên không tuyên bố chấm mù tuyệt đối hoặc có chuyên gia độc lập. Reviewer chọn mọi lựa chọn có căn cứ trong nguồn; chỉ đạt khi đúng mục tiêu, đúng duy nhất key model và nhiễu hợp lý. Null ở mục tiêu có căn cứ trong nguồn gốc là thất bại coverage đầu-cuối; có thể là từ chối hợp lý sau khi graph đã làm mất thông tin.

- six reused/previously inspected pages, not unseen-document test
- goals authored after graph inspection but frozen before generation; not independent preregistration
- graph_reviewed includes Codex curation; graph_auto has quote-match filter only
- graph-only can omit facts: non-emission is end-to-end coverage loss, not necessarily bad model refusal
- MCQ content and missing-data handling only; generated explanations/citations not assessed
- six page clusters are small and correlated; no broad superiority claim

Không có đối chứng bản tóm tắt văn xuôi giữ cùng tập facts, nên chưa tách lợi ích cấu trúc graph khỏi chọn lọc/làm sạch nguồn. SFT này chưa được huấn luyện riêng cho định dạng quan hệ; khác biệt có thể bao gồm tác động đổi định dạng đầu vào.

Không đánh giá giải thích/citation do hợp đồng minimal-v1 không sinh các trường đó; không tự động thay model hoặc RAG phục vụ. Muốn kết luận rộng hơn cần tài liệu mới, nhiều cụm trang hơn và reviewer chuyên môn độc lập.

[Kế hoạch đã khóa](ANALYSIS_PLAN.json) · [Packet chấm nguồn](blind_packet.json) · [Đối chiếu từng cặp](paired_decisions.json) · [Số liệu](EVALUATION.json) · [Notebook](quiz_ablation_colab.ipynb)

## Đọc kết quả thực tế

Không chứng minh được cải thiện với graph thay văn bản: cả text, graph_auto và graph_reviewed đều đạt 1/18 (5,6%). So sánh chính graph_reviewed có 1 câu sai→đúng (AB-21) và 1 câu đúng→sai (AB-18), chênh lệch ròng 0; p cụm trang = 1,00. Không kết luận hai cách tương đương từ một pilot nhỏ.

Nhánh thăm dò text_graph_auto đạt 3/18 (16,7%), tăng 2 câu và 11,1 điểm phần trăm so với text, p cụm trang = 0,50. Đây là tín hiệu quan sát, chưa là bằng chứng tăng chất lượng chắc chắn. Không nên dùng mức tăng tương đối 200% khi mẫu chỉ từ 1 lên 3 câu.

Cả bốn điều kiện đều trả null đúng 0/6 ở yêu cầu thiếu số liệu. Chất lượng tuyệt đối còn rất thấp, chưa phù hợp đưa quiz thẳng cho sinh viên. Phần lớn lỗi nằm ở hợp đồng đầu ra/nhiễu lặp: syntax JSON hợp lệ không đồng nghĩa hợp đồng và nội dung đạt. Cấu hình chung giữ nguyên 384 token; 18/96 đầu ra chạm trần. Không chữa lỗi hoặc sinh lại giữa thử nghiệm.

### Ba ví dụ đối chiếu có cả lợi và hại

| Mục tiêu | Nguồn | text | graph_reviewed | text_graph_auto |
|---|---|---|---|---|
| AB-01: tiên nghiệm trước dữ liệu | IT3190, PDF trang 274 | Lạc sang công thức likelihood sai, nhiễu cộng/trừ số tùy ý | Key P(theta) đúng nhưng stem rộng, P(D) cũng là tiên nghiệm theo nguồn, có thêm lựa chọn hợp lý | P(theta) là tiên nghiệm của theta; nhiễu nhầm vai trò Bayes; đạt |
| AB-18: địa chỉ DL | IT3323, PDF trang 288 | Caller frame base address, ba trường RV/SL/RA phân biệt; đạt (rất dễ vì có nhãn) | Lặp ba lần cùng nhiễu địa chỉ frame bao ngoài; hợp đồng không đạt | Caller frame base address, ba nhiễu phân biệt; đạt |
| AB-21: trường RV | IT3323, PDF trang 290 | Đáp án và cả ba nhiễu đều là giá trị trả về; không đạt | Giá trị trả về, nhiễu lệnh tiếp theo/biến phi cục bộ/ngữ cảnh; đạt | Cùng nội dung đạt như graph_reviewed |

Toàn bộ đầu ra và quyết định, gồm cả câu thất bại, có trong [all_96_outputs.csv](all_96_outputs.csv). Ví dụ nguyên văn nằm trong `returned/results/AB-01.json`, `AB-18.json`, `AB-21.json`; các nhãn chỉ được mở sau khi chấm nguồn xong.

### Chi phí và bước tiếp theo

Input token tổng bốn nhánh lần lượt 6.601 / 5.937 / 5.417 / 9.833. Graph đã duyệt giảm khoảng 17,9% token đầu vào so với text, nhưng sinh 4.856 thay vì 3.181 token đầu ra; nhánh ghép tăng đầu vào khoảng 49%. Không coi rút ngắn đầu vào là bằng chứng chất lượng hoặc tốc độ tốt hơn. Graph có thêm chi phí trích xuất 250,6 giây và duyệt.

Ưu tiên sửa model/hợp đồng đầu ra và năng lực từ chối thiếu dữ kiện trước. Nếu thử tiếp hướng graph, giữ văn bản gốc kèm quan hệ có nguồn, thêm đối chứng tóm tắt văn xuôi giữ cùng facts, rồi đánh giá trên các tài liệu mới với nhiều cụm PDF và giáo viên chấm độc lập. Giữ nguyên một bộ kiểm thử cuối không dùng để sửa prompt/chọn checkpoint. Chưa thay RAG hay model phục vụ từ kết quả này.

64/96 đầu ra không đạt hợp đồng: 46 trường hợp lựa chọn trùng/rỗng và 18 chuỗi JSON chưa kết thúc (đồng thời chạm trần token). Chi tiết trong [contract_error_counts.json](contract_error_counts.json). Không đánh đồng các trường hợp lỗi này với model trả null.

![Bằng chứng kết quả Colab](evidence/colab-results.jpg)
