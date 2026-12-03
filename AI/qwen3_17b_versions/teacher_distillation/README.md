# Thí nghiệm DeepSeek Qwen3-1.7B cho BKQuiz

Thí nghiệm dùng `Qwen/Qwen3-1.7B` revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`. Nguồn cho lượt này là tài liệu Python công khai ở tag `v3.13.5`. Tập yêu cầu được tách theo tài liệu, đóng băng bằng manifest và lưu có kèm giấy phép nguồn. Tập test có 100 yêu cầu đủ dữ kiện và 20 yêu cầu thiếu dữ kiện. Bộ train dùng chung có mục tiêu 40 yêu cầu cho mỗi mức L1–L5 và 40 yêu cầu thiếu dữ kiện.

## Các bước chạy

1. `source_snapshot.py` lưu nguồn, tập yêu cầu và pilot. `teacher.py pilot` tạo 12 nhãn đầu tiên bằng cấu hình DeepSeek từ `.env` local. `teacher.py calibrate` thử phần thưởng trên đáp án sai, trùng lựa chọn và từ chối nhầm. Pilot và bộ hiệu chuẩn có artifact riêng.
2. `bundle.py` tạo ZIP và notebook Colab theo từng giai đoạn. Danh sách file trong gói được khai báo cụ thể. Notebook dùng chung bootstrap của BKQuiz và giữ Torch CUDA của runtime. Cell cuối trả runtime sau xác minh bản lưu local.
3. `student.py generate V0` sinh đề trên tập ứng viên train để thu lỗi thực. Tập ứng viên có thể mở rộng riêng nếu lọc nội dung chưa đủ từng nhóm. `teacher.py build --generations` đọc một hoặc nhiều tệp đầu ra V0, thu nhãn giáo viên và tạo đúng năm tệp train V1–V5 khi đủ mọi nhóm. `--partial` lưu tiến độ chấm để tiếp tục lượt sau.
4. `student.py train sft` huấn luyện V1, V2, V3 và V4 từ checkpoint gốc. `student.py train dpo` nạp V1 đóng băng làm tham chiếu cho V5. `student.py train sft-control` chạy đối chứng cho V5 trên các phản hồi `chosen`. Dùng cùng seed và số bước cập nhật khi so V5 với đối chứng.
5. Với V6, sinh phản hồi trên các yêu cầu train của policy hiện tại. `teacher.py feedback --round` chuẩn bị tối đa 80 bản sửa và một lượng mẫu phát lại tương đương. Huấn luyện tiếp bằng `student.py train sft --adapter` và lưu từng vòng. Sau vòng 3, chỉ tiếp tục nếu validation cải thiện mà tỷ lệ từ chối sai nằm trong giới hạn.
6. Với V7, `student.py train grpo --bridge` sinh nhóm bốn phản hồi và chờ điểm trước khi cập nhật. `teacher.py rewards` nhận yêu cầu trên thư mục trao đổi riêng phía local và trả điểm có hash tương ứng. Chạy thử 8 yêu cầu để đo tín hiệu và thời gian khứ hồi, sau đó mở đến 64 rồi 240 nếu tốc độ và độ ổn định phù hợp. Dừng nếu phần thưởng tăng còn tỷ lệ quiz dùng được trên validation giảm.
7. `review.py prepare` tạo tập chấm ẩn tên model. `review.py score --checkpoints` chọn theo số quiz dùng được, từ chối đúng và từ chối sai, với mức tăng tối đa hai lượt từ chối nhầm trên 50 yêu cầu đủ dữ kiện ở validation. `student.py generate` yêu cầu bản chọn checkpoint trước khi chạy test cho V1–V7. `review.py score` tổng hợp so sánh ghép cặp theo tài liệu và giữ riêng số lỗi định dạng với lỗi nội dung.

Các lệnh local nhận thư mục lượt chạy làm đối số. Dùng `--help` để xem đối số của từng bước. Khóa DeepSeek nằm trong `.env` local. Mọi lệnh gọi DeepSeek kiểm tra trường `split` trước khi gửi yêu cầu. Tập test dùng đối chiếu nguồn và chấm ẩn tên model.

Kết quả hoàn chỉnh gồm adapter, checkpoint của các vòng V6, cấu hình và log phần thưởng V7, đầu ra thô, bảng chấm theo yêu cầu, thống kê ghép cặp và báo cáo về chi phí. Phiên GPU được giải phóng sau khi xác minh bản lưu bên ngoài runtime.

## Kiểm tra local

```powershell
python -m unittest discover -s AI/qwen3_17b_versions/teacher_distillation -v
```
