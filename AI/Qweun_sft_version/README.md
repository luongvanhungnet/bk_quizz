# SFT Qwen3 cho BKQuiz

Phương pháp 2 — sinh câu hỏi → giải thích/kiểm chứng → ba distractor → kiểm tra cuối: [thiết kế và cách chạy](../../docs/architecture/ai/mcq-three-stage.md), [notebook T4](training_runs/mcq_three_stage_qwen8b_20261101/mcq_three_stage_colab.ipynb). Đối chứng một lần gọi nhận cùng nguồn, mục tiêu và đáp án kiểm chứng; sáu trường hợp thiếu seed bị host chặn trước LLM.

[Kết quả phương pháp 2](training_runs/mcq_three_stage_qwen8b_20261101/REPORT.md): hoàn tất 30 đầu vào. Trên 24 câu cùng được cung cấp đáp án kiểm chứng, đối chứng đạt 14/24 MCQ, ba bước đạt 11/24; cả 22 lời giải xuất được chưa giải thích đáp án. Chưa chứng minh cải thiện; sáu thiếu seed là host gate, không phải khả năng từ chối của model. `LATEST_MCQ_THREE_STAGE.json` trỏ tới báo cáo.

Thử nghiệm Qwen3-8B tự phản biện và sửa hai vòng trên Colab T4: [thiết kế và cách chạy](../../docs/architecture/ai/self-refine-qwen8b.md), [notebook](training_runs/self_refine_qwen8b_20261101/self_refine_colab.ipynb). Trạng thái thực thi nằm trong `training_runs/self_refine_qwen8b_20261101/STATE.json`; không tự động thay model phục vụ.

[Kết quả Self-Refinement đã hoàn tất](training_runs/self_refine_qwen8b_20261101/REPORT.md): đủ 30 đầu vào, JSON hợp lệ 28 → 30/30; nội dung vẫn 16/24 quiz và từ chối đúng 0/6 qua hai vòng. Chưa chứng minh cải thiện nội dung; thời gian generate tăng khoảng 7,2 lần. `LATEST_SELF_REFINE.json` trỏ tới báo cáo này.

Thử nghiệm cải thiện 200 train / 20 validation / 30 test: [thiết kế và giới hạn](../../docs/architecture/ai/repair200-experiment.md). Dữ liệu khóa tại `datasets/minimal_repair200_v2_20261031`; bằng chứng và kết quả tại `training_runs/repair200_20261031`. Không tự động thay model phục vụ.

[Kết quả đã hoàn tất](training_runs/repair200_20261031/recovery_20261101/REPORT.md): base đạt 9/24 quiz theo bốn tiêu chí nội dung, SFT đạt 3/24; chưa chứng minh cải thiện. `LATEST_MINIMAL_SFT.json` và `LATEST_REPAIR_SFT.json` trỏ tới kết quả mới, không phải quyết định đưa model vào phục vụ.

Pipeline quiz gọn do Codex soạn: [compact_sft_tools/README.md](compact_sft_tools/README.md). Bản pilot hiện tại và trạng thái xuất nằm trong `LATEST_COMPACT_SFT.json`; đây là nhánh dữ liệu mới, không thay các release SFT cũ.


[Báo cáo lịch sử tiền xử lý SFT](BAO_CAO_LICH_SU_TIEN_XU_LY_SFT.md), cập nhật ngày 28/10/2026: tổng hợp từng phiên bản, các nhánh thử nghiệm, số liệu và thay đổi đến SFT-v2 curated.

Bản native chỉ giữ trang đã hoàn tất: **361 câu từ 181 trang đã hoàn tất**, loại toàn bộ trang còn cần LLM/VLM/duyệt. Input có sẵn adapter CPT27 và tokenizer; notebook SFT không có bước sinh dữ liệu. Xem [hướng dẫn](datasets/sft_completed_native_20261025/HUONG_DAN_COLAB.md), [notebook Colab](https://colab.research.google.com/drive/1Xg2pD1lRbMSlzQoh6MgiOtm3tnSct6W7) và [thư mục Drive](https://drive.google.com/drive/folders/1diXskMkNTK2yAIKUsAusawSJGH8OTmFi). Gói chia 281train/40validation/40test, tiếp tục chính adapter Qwen3-1.7B CPT27.

Pipeline mới **lý thuyết → câu hỏi mới + lời giải sư phạm bằng Qwen2.5-7B-Instruct** nằm trong [pedagogy_tools/README.md](pedagogy_tools/README.md). Web duyệt: http://127.0.0.1:8765/sft/pedagogy/ . Teacher giữ riêng với student Qwen3-1.7B + CPT27; chỉ các kết quả được người dùng chấp nhận mới xuất SFT.

Bộ xử lý đề thi ngày 24/10/2026 nằm trong `data_preparation/`; dữ liệu, nguồn gốc và báo cáo nằm trong `datasets/sft_exams_20261024/`.

Đọc `datasets/sft_exams_20261024/DATASET_CARD.md` trước khi sử dụng. Tập chính chuyển Q&A tham chiếu có đáp án thành quiz JSON có trích dẫn; `rationale_core/` là tập pilot nhỏ có giải thích. `document_holdout/` giữ cách chia độc lập theo PDF. Câu thiếu đáp án, phụ thuộc hình, lỗi PDF hoặc nhãn sai đã phát hiện được lưu riêng.

Đích tương thích là Qwen3 1.7B tiếp nối adapter CPT 27 môn; đây là bước chuẩn bị dữ liệu, chưa chạy SFT hoặc thay model đang phục vụ. Dữ liệu tự động dựa trên khóa đáp án nguồn chưa được chuyên gia xác minh toàn bộ. Xem `MODEL_PROVENANCE.json`, `validation_report.json` và `audit/` trong release để phân biệt kiểm tra kỹ thuật, đối chiếu mẫu và xác minh kiến thức.
