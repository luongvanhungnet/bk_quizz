# Đánh giá 23 model sinh quiz phân cụm trên Colab T4

Đã xác minh và chấm **23/23 model**. Mỗi model dùng 15 ca, gồm ba ca đầu ở từng mức L1–L5. Mỗi lượt sinh gồm ba lô 5 ca trên Tesla T4. Prompt chỉ nhận yêu cầu và ngữ cảnh. Câu mẫu, lời giải và trích dẫn được giữ cho khâu chấm. [Tập test](../../datasets/clustering-quiz-test.jsonl)

DeepSeek V4 Pro chấm phiếu ẩn tên model. Mỗi tiêu chí đạt cộng 1 điểm. Mỗi model đạt tối đa 45 điểm. Điểm/giây dùng tổng giây sinh của ba lô. Với các adapter PEFT, thời gian nạp đo phần gắn lên base đã nạp sẵn. Thời gian nạp, làm nóng và chấm được ghi ngoài mẫu số. [Phương pháp chấm](../../../../docs/reference/ai/danh-gia-quiz-rag-clustering.md)

| Model | Ca chấm | Duy nhất đáp án | Có căn cứ | Nhiễu hợp lý | Quiz đạt 3/3 | Tổng điểm | Nạp (giây) | Sinh (giây) | Điểm/giây |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [cpt27_smoke_1](cpt27_smoke_1.json) | 15/15 | 5 | 5 | 5 | 5 | 15/45 | 0,87 | 113,43 | 0,132 |
| [sft_theory_v2](sft_theory_v2.json) | 15/15 | 5 | 6 | 4 | 4 | 15/45 | 0,58 | 129,74 | 0,116 |
| [sft_native](sft_native.json) | 15/15 | 5 | 6 | 4 | 4 | 15/45 | 0,92 | 136,79 | 0,110 |
| [cpt27_smoke_2](cpt27_smoke_2.json) | 15/15 | 5 | 5 | 3 | 3 | 13/45 | 0,44 | 89,10 | 0,146 |
| [Distillation_v6](Distillation_v6.json) | 15/15 | 3 | 5 | 3 | 3 | 11/45 | 1,61 | 31,86 | 0,345 |
| [Distillation_v4](Distillation_v4.json) | 15/15 | 3 | 5 | 3 | 3 | 11/45 | 1,62 | 32,97 | 0,334 |
| [Distillation_v7](Distillation_v7.json) | 15/15 | 3 | 5 | 3 | 3 | 11/45 | 1,61 | 34,54 | 0,318 |
| [base](base.json) | 15/15 | 3 | 4 | 3 | 3 | 10/45 | 23,37 | 50,87 | 0,197 |
| [sft_minimal100](sft_minimal100.json) | 15/15 | 3 | 5 | 2 | 2 | 10/45 | 0,76 | 102,84 | 0,097 |
| [sft_repair200](sft_repair200.json) | 15/15 | 3 | 4 | 3 | 3 | 10/45 | 0,55 | 127,50 | 0,078 |
| [Distillation_v5](Distillation_v5.json) | 15/15 | 2 | 4 | 2 | 2 | 8/45 | 1,44 | 35,95 | 0,223 |
| [Distillation_v0](Distillation_v0.json) | 15/15 | 2 | 4 | 2 | 2 | 8/45 | 75,28 | 48,01 | 0,167 |
| [repair200_lr5e5_step50](repair200_lr5e5_step50.json) | 15/15 | 2 | 3 | 2 | 2 | 7/45 | 0,60 | 88,28 | 0,079 |
| [repair200_lr2e5_step50](repair200_lr2e5_step50.json) | 15/15 | 2 | 4 | 1 | 1 | 7/45 | 0,72 | 112,87 | 0,062 |
| [cpt_it3170](cpt_it3170.json) | 15/15 | 1 | 4 | 1 | 0 | 6/45 | 3,84 | 20,50 | 0,293 |
| [repair200_lr2e5_step25](repair200_lr2e5_step25.json) | 15/15 | 1 | 3 | 1 | 1 | 5/45 | 0,55 | 102,25 | 0,049 |
| [sft_compact50](sft_compact50.json) | 15/15 | 2 | 3 | 0 | 0 | 5/45 | 0,87 | 104,43 | 0,048 |
| [Distillation_v1](Distillation_v1.json) | 15/15 | 1 | 2 | 1 | 1 | 4/45 | 1,81 | 30,21 | 0,132 |
| [Distillation_v3](Distillation_v3.json) | 15/15 | 1 | 2 | 1 | 1 | 4/45 | 1,62 | 32,58 | 0,123 |
| [Distillation_v2](Distillation_v2.json) | 15/15 | 1 | 2 | 0 | 0 | 3/45 | 1,62 | 31,99 | 0,094 |
| [cpt27_step_375](cpt27_step_375.json) | 15/15 | 0 | 2 | 0 | 0 | 2/45 | 0,44 | 82,05 | 0,024 |
| [cpt27_sft_native](cpt27_sft_native.json) | 15/15 | 1 | 1 | 0 | 0 | 2/45 | 0,66 | 97,82 | 0,020 |
| [cpt27](cpt27.json) | 15/15 | 0 | 2 | 0 | 0 | 2/45 | 2,36 | 285,79 | 0,007 |

`cpt27_smoke_1`, `sft_theory_v2` và `sft_native` đồng hạng về tổng điểm (15/45). `Distillation_v6` có điểm/giây cao nhất (0,345).

## Điểm theo mức

| Model | L1 | L2 | L3 | L4 | L5 |
|---|---:|---:|---:|---:|---:|
| `base` | 7/9 | 0/9 | 0/9 | 0/9 | 3/9 |
| `cpt_it3170` | 2/9 | 2/9 | 1/9 | 0/9 | 1/9 |
| `cpt27` | 1/9 | 0/9 | 1/9 | 0/9 | 0/9 |
| `sft_native` | 9/9 | 0/9 | 1/9 | 0/9 | 5/9 |
| `cpt27_sft_native` | 2/9 | 0/9 | 0/9 | 0/9 | 0/9 |
| `sft_theory_v2` | 8/9 | 0/9 | 1/9 | 0/9 | 6/9 |
| `sft_compact50` | 3/9 | 0/9 | 2/9 | 0/9 | 0/9 |
| `sft_minimal100` | 5/9 | 3/9 | 1/9 | 1/9 | 0/9 |
| `sft_repair200` | 3/9 | 0/9 | 1/9 | 0/9 | 6/9 |
| `cpt27_smoke_1` | 9/9 | 0/9 | 0/9 | 0/9 | 6/9 |
| `repair200_lr2e5_step50` | 3/9 | 0/9 | 1/9 | 0/9 | 3/9 |
| `cpt27_smoke_2` | 8/9 | 0/9 | 0/9 | 0/9 | 5/9 |
| `cpt27_step_375` | 1/9 | 0/9 | 1/9 | 0/9 | 0/9 |
| `repair200_lr2e5_step25` | 3/9 | 1/9 | 1/9 | 0/9 | 0/9 |
| `repair200_lr5e5_step50` | 3/9 | 0/9 | 0/9 | 0/9 | 4/9 |
| `Distillation_v0` | 6/9 | 0/9 | 1/9 | 0/9 | 1/9 |
| `Distillation_v1` | 3/9 | 0/9 | 1/9 | 0/9 | 0/9 |
| `Distillation_v2` | 2/9 | 0/9 | 1/9 | 0/9 | 0/9 |
| `Distillation_v3` | 3/9 | 0/9 | 1/9 | 0/9 | 0/9 |
| `Distillation_v4` | 3/9 | 3/9 | 1/9 | 0/9 | 4/9 |
| `Distillation_v5` | 3/9 | 3/9 | 1/9 | 0/9 | 1/9 |
| `Distillation_v6` | 6/9 | 3/9 | 1/9 | 0/9 | 1/9 |
| `Distillation_v7` | 6/9 | 3/9 | 1/9 | 0/9 | 1/9 |

`base` chạy FP16. Nhóm adapter chính/checkpoint dùng Transformers/PEFT FP16. Nhóm GGUF dùng llama.cpp CUDA. Số đo điểm/giây phản ánh cả trọng số và runtime thực thi. `base` và `cpt27` được lấy từ lần chạy T4 trước khi phiên Colab được cấp lại. Hai lần chạy dùng cùng 15 mã ca, prompt, kích thước lô và giới hạn 384 token đầu ra.

- [Điểm và lý do theo từng ca](rubric-scores.json)

## Hoàn tất phiên chạy

Đã lưu đủ 345 đầu ra và 345 phiếu chấm. Tổng thời gian sinh đã đo là **1.922,35 giây**. Nhóm GGUF chạy bằng bản dựng CUDA 12.8 của llama.cpp b12751. [Bản phát hành llama.cpp b12751](https://github.com/ggml-org/llama.cpp/releases/tag/b12751)

Runtime T4 của notebook đã được ngắt và xóa sau khi tiến trình kết thúc với mã 0 và toàn bộ đầu ra đã được xác minh trên máy cục bộ. Colab hiển thị nút **Reconnect** sau khi xóa.
