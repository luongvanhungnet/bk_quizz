# Minimal SFT: 50 train / 20 validation / 30 test — 31/10/2026

Đã giảm hợp đồng, train thật trên Colab T4, lấy adapter về và đánh giá cùng 30 input cho base/SFT. **JSON sinh ra tốt hơn nhưng chưa chứng minh chất lượng quiz tăng. Không thay model đang phục vụ.**

## Phần đã giảm

Model chỉ trả `question`, `answer`, `distractors` (ba chuỗi); thiếu dữ kiện trả `null`. Bỏ explanation, evidence_ids, answer_index, status, reason và mọi metadata trình bày khỏi target model. Backend tự trộn đáp án/nhiễu, đảo vị trí, gắn correct và trích dẫn.

Mỗi input có một đoạn nguồn và một mục tiêu, không có ID nguồn mà model phải tự chọn. Bỏ số trang in riêng cuối slide và khoảng trắng thừa. Quote backend vẫn là substring nguyên văn của snapshot trước chuẩn hóa. Giải thích canonical trong thử nghiệm là căn cứ nguồn, **không phải lời giải suy luận do model sinh**. Đây là phần khả năng chủ ý bỏ để giảm độ phức tạp.

Codec nằm tại `rag-service/app/services/minimal_quiz.py`. Đã dùng trong thử nghiệm và chấm luật; chưa chuyển provider đang phục vụ sang hợp đồng này.

## Dataset và kiểm chứng

Dataset: `AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031`.

| Tập | Mẫu | Quiz | Thiếu dữ kiện |
|---|---:|---:|---:|
| Train | 50 | 43 | 7 |
| Validation | 20 | 16 | 4 |
| Test | 30 | 24 | 6 |

Toàn bộ 50 mẫu trước đây đã được quan sát chuyển thành train; test cũ không còn là test độc lập. 20 validation và 30 test được soạn mới, khóa theo nhóm kiến thức và trang nguồn khác train. Validation: k-NN, dropout, mã trung gian. Test: cây quyết định/entropy, autoencoder, phân tích cú pháp tiền định. Vẫn dùng ba PDF IT3190/IT4653/IT3323; đây không phải đo giáo trình chưa thấy.

100 source snapshots đã đối chiếu lại với trang PDF gốc và SHA-256. Không có cùng trang nguồn, group hoặc context giống hệt đi qua hai split. Nhiều ví dụ cùng nhóm/trang trong một split nên 30 mẫu không phải 30 nguồn độc lập. Các nhóm khác nhau vẫn có khái niệm chung; kiểm tra nhóm/trang không chứng minh hoàn toàn không trùng ý nghĩa.

Reviewer là Codex, không có phê duyệt người/chuyên gia độc lập. Metadata và source proof ở `samples.jsonl`; manifest khóa nội dung. Một dòng trên slide Information Gain p225 mô tả gain là “thông tin bị mất”, trong khi phần đầu nói giảm entropy. Case MQ100-077 được đánh dấu nguồn có vấn đề trong đánh giá nội dung, không âm thầm sửa source/test sau khi xem output.

Train dài nhất 427 token, validation 442, test 351; không cắt input hoặc target. Loss chỉ trên assistant content + EOS. Tokenizer pin đủ bảy asset và cả 100 mẫu/labels được xác minh lại trong Colab. Chỉ dẫn system mới khoảng một đoạn ngắn, không còn danh sách schema/citation/cognitive rules dài.

## Huấn luyện thực tế

- Qwen/Qwen3-1.7B revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`, fresh base + LoRA SFT, không nạp CPT hoặc adapter cũ.
- Tesla T4; CUDA torch 2.11.0+cu130; transformers 4.57.6, peft 0.18.1, bitsandbytes 0.49.1.
- NF4 4 bit, r=16, alpha=32, dropout=0,05; batch 1, tích lũy 4, lr=1e-4, seed 42; 3 epoch, 39 optimizer steps.
- Train 288,52 giây. 392 tensor adapter đều hữu hạn; cả 196 tensor LoRA B khác 0 so với khởi tạo fresh B=0.
- Validation loss trước train 3,3078; epoch 1/2/3: **1,5657 / 1,3459 / 1,3610**. Chọn **checkpoint-26 (epoch 2)** bằng validation loss, không chọn theo test.
- Test teacher-forced loss của checkpoint đã chọn: 1,4971. Không so loss này trực tiếp với target/schema cũ vì chuỗi mục tiêu và tập dữ liệu đã đổi.

## Đánh giá base và SFT

Cùng 30 input giữ riêng, cùng pinned tokenizer/template, thinking=false, greedy decoding, max_new_tokens=384. Không grammar, không sửa JSON, không retry cho cả hai. Test targets không dùng để sinh đầu ra hoặc chọn checkpoint. Không xem các generations test để đổi lịch train trong lượt này.

Đánh giá qua parser/codec minimal thật, dựng canonical quiz và áp dụng **10 luật cũ giữ nguyên**. Trường correct, citation và explanation do backend dựng nên việc qua những luật này không phải bằng chứng model đã học được kiểm chứng nội dung. Refusal chấm riêng, không coi null là quiz thất bại.

| Chỉ số | Base | SFT |
|---|---:|---:|
| JSON parse được, không sửa | 20/30 | **28/30** |
| Qua hợp đồng minimal, gồm ràng buộc lựa chọn khác nhau | 13/30 | 11/30 |
| Quiz qua 10 luật cũ trong 24 yêu cầu đủ dữ kiện | 10/24 | 10/24 |
| Trả null đúng trong 6 yêu cầu thiếu dữ kiện | 0/6 | 0/6 |
| Chạm giới hạn 384 token | 0/30 | 2/30 |

Ở SFT, 17 output parse được vẫn bị codec chặn; 2 output lặp dài tới giới hạn token và JSON không hoàn chỉnh. Base có 10 JSON lỗi, chủ yếu dấu phân cách/kết thúc, cùng 7 output parse được nhưng sai hợp đồng. Không thêm dấu đóng, không bỏ dấu chấm phẩy để nâng điểm.

## Kiểm tra nội dung

Đã đối chiếu toàn bộ 60 output với snapshot nguồn và yêu cầu. Chi tiết theo từng ID, raw output và nguồn nằm trong `SEMANTIC_REVIEW.md`; verdict có người đọc được và không giả là oracle chuyên gia.

Các lỗi chính sau SFT:

- **MQ100-074:** lặp đáp án đúng ở cả ba distractor; model vừa chép kết luận vào stem vừa lặp lựa chọn.
- **MQ100-075:** tự đổi yêu cầu định nghĩa entropy thành phép tính; distractor `0.5` lặp, và `1`/`1.0` cùng giá trị.
- **MQ100-087:** “phân bố xác suất” đi cùng các lựa chọn “rời”/“rời rạc”, tạo trùng ý và phương án con không sai rõ ràng.
- **MQ100-090:** đáp án “từ gốc xuống các nút cấp dưới” và một distractor “từ gốc đến các nút cấp dưới” cùng nghĩa, dù qua kiểm tra khác chuỗi.
- **MQ100-096:** câu về danh sách thành phần có thể có nội dung phù hợp nguồn, nhưng input yêu cầu kiểm tra loại văn phạm LL(1); model đổi mục tiêu.
- **MQ100-078/079/088/089/099/100:** không trả null khi thiếu dữ kiện; có bịa số, lặp vô hạn hoặc biến yêu cầu thành câu hỏi về việc thiếu thông tin.

MQ100-073 của SFT là ví dụ rõ ràng và đúng nguồn về nút lá biểu diễn lớp. Điều này không đủ để kết luận cải thiện chung. Một số output base đúng kiến thức nhưng stem chỉ chép câu lệnh “Kiểm tra...” và distractor là các mảnh văn bản không phải đáp án hợp lý.

## Kết luận

Giảm số trường giúp model học cú pháp JSON tốt hơn ở lượt này, nhưng không giải quyết được đáp án nhiễu, tính duy nhất, bám mục tiêu và từ chối. Bộ 50 mẫu train vẫn nhỏ; nguyên nhân cụ thể cần ablation riêng, không thể quy toàn bộ lỗi cho một yếu tố từ lượt chạy này. Không triển khai adapter này cho serving.

Bước tiếp theo phù hợp là cải thiện dữ liệu train theo các nhóm lỗi, đặc biệt distractor khác nghĩa nhưng cùng loại câu trả lời, input mục tiêu tự nhiên và refusal/null đa dạng. Có thể kiểm tra grammar để giảm lỗi cú pháp; grammar không tự chứng minh phương án đúng/sai. Giữ bộ test đã quan sát như benchmark chẩn đoán, khóa test mới trước vòng chọn cấu hình tiếp theo. Không tự động thực hiện thêm lượt train trong báo cáo này.

## Artifact

- Input ZIP: `D:/BKQuiz/tmp/minimal100-colab-20261031.zip`, SHA-256 `06e1ea7ea5e2982502a2fef2027da0976e1b2de7ad9228d81b950ea78b686dec`.
- Result ZIP: `minimal100_results.zip`, SHA-256 `1244354d5df499fd814859b923035ea07df84728a7d854092545572497585c1b`, khớp dòng Colab PILOT_COMPLETED.
- Diagnostics ZIP: `minimal100_diagnostics.zip`, SHA-256 `c562177be8671218c63eac5601f40296ca1488363077ad6dc2af832be33a73be`, khớp output Colab; có setup/training logs và trainer_state đầy đủ.
- Adapter SHA-256: `3a7bd5b4a5b9fafc530df09e44ead1acf0c6305f4d6cb417f4294d60c3334157`.
- `returned/automatic_evaluation.json`: chấm parser/codec và luật cũ; `returned/{base,sft}.generations.json`: 60 raw outputs.
- `diagnostics/results/checkpoints/trainer_state.json`: loss theo epoch và bằng chứng chọn checkpoint-26.
- 20 test Python đã qua; evaluator được thử bằng reference fixture ở thư mục tạm, không nhầm với output model thật.
