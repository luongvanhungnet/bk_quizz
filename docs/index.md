# Tài liệu BKQuiz

## Tutorials

Hướng dẫn theo từng bước để bắt đầu với dự án.

- [Cách chạy dự án BKQuiz](tutorials/11-cach-chay-du-an.md)

## Guides

### Vận hành local và xử lý dữ liệu

- [Chạy Spring worker local](guides/spring-worker-local.md)
- [Chuyển JSONL và CSV thành XLSX](guides/convert-to-xlsx.md)

### Triển khai cloud

- [Kiểm kê hiện trạng trước khi chuyển lên cloud](guides/deploy/00-current-state.md)
- [01. Spring Boot trên Cloud Run với Neon PostgreSQL](guides/deploy/01-spring-cloud-run-neon.md)
- [02. Cloudflare R2](guides/deploy/02-cloudflare-r2-storage.md)
- [03. Chuyển database RAG sang Neon PostgreSQL](guides/deploy/03-rag-neon-postgresql.md)
- [04. Chuyển FAISS sang Qdrant](guides/deploy/04-qdrant-vector-store.md)
- [05. FastAPI và RAG trên Cloud Run](guides/deploy/05-rag-fastapi-cloud-run.md)
- [06. Pub/Sub, Cloud Tasks và Cloud Scheduler](guides/deploy/06-pubsub-cloud-tasks-scheduler.md)
- [07. Chuyển Redis coordination sang Upstash](guides/deploy/07-upstash-redis.md)
- [08. Chuyển realtime từ STOMP sang Ably](guides/deploy/08-ably-realtime.md)
- [09. IAM và hardening production cho RAG](guides/deploy/09-production-hardening.md)
- [10. CI/CD release bằng GitHub Actions](guides/deploy/10-cicd-release.md)
- [Cấu hình Resend cho email xác thực](guides/deploy/resend-email.md)
- [Customer pilot acceptance](guides/deploy/customer-pilot-acceptance.md)

### Nghiên cứu và so sánh AI

- [Chạy so sánh chín phiên bản Qwen3-1.7B](guides/ai/CHAY-SO-SANH-9-PHIEN-BAN-QWEN3-17B.txt)
- [Chạy Hugging Face và PEFT trên Colab](guides/ai/COLAB-HF-PEFT-NGHIEN-CUU.txt)
- [Hướng dẫn vận hành V0–V7 trên Colab](guides/ai/HUONG-DAN-CHAY-THU-CONG-COLAB-BKQUIZ-V0-V7.md)
- [So sánh Ollama local](guides/ai/ollama-local-comparison.txt)
- [Sinh quiz local bằng mẫu và bộ giải kiểm chứng](guides/ai/SINH-QUIZ-MAU-KIEM-CHUNG-LOCAL.txt)
- [Xem kết quả so sánh AI trên BKQuiz](guides/ai/SO-SANH-AI-TREN-WEB.txt)

## Reference

### Lệnh và hợp đồng

- [Tra cứu lệnh PowerShell cho BKQuiz](reference/BAO-CAO-TOAN-BO-LENH-TERMINAL-POWERSHELL.txt)
- [Hợp đồng quiz compact](reference/ai/compact-quiz-contract.md)
- [Hợp đồng quiz minimal](reference/ai/minimal-quiz-contract.md)
- [Prompt dùng để so sánh Ollama](reference/ai/ollama-comparison-prompt.txt)

### Báo cáo và bằng chứng đã lưu

- [Đánh giá chất lượng nội dung câu hỏi AI và trang xem dữ liệu](DANH-GIA-CHAT-LUONG-NOI-DUNG-CAU-HOI-AI.md)

- [Kiểm tra backend với PostgreSQL local](reference/reports/backend-local-postgres-validation-2026-10-29.md)
- [Kiểm tra khả năng vận hành khi bỏ Docker](reference/reports/docker-removal-readiness-2026-10-29.md)
- [Dữ liệu và huấn luyện CPT/SFT cho Qwen3](reference/reports/BAO-CAO-TRAIN-CAC-PHIEN-BAN-QWEN3.txt)
- [Kết quả so sánh chín phiên bản trên RAG](reference/reports/BAO-CAO-RAG-9-PHIEN-BAN-20261112.txt)
- [Thử nghiệm teacher-SFT so với Qwen gốc](reference/reports/THU-NGHIEM-TEACHER-SFT-VS-BASE-20261112.txt)
- [Thay đổi triển khai thí nghiệm V0–V7](reference/reports/THAY-DOI-TRIEN-KHAI-BKQUIZ-V0-V7-20261125.txt)
- [Kết quả test hai bản SFT so với Qwen gốc](reference/reports/KET-QUA-TEST-HAI-PHIEN-BAN-SFT-VS-BASE.html)
- [Mẫu train và test cho compact và minimal](reference/reports/MAU-TRAIN-TEST-COMPACT-MINIMAL.html)

## Architecture

### Quản trị và bảo mật

- [Thiết kế dashboard quản trị và phân tích](architecture/admin-dashboard-and-analytics.md)
- [Kiến trúc bảo mật quản trị](architecture/admin-security-architecture.md)
- [Thiết kế chống lạm dụng và điểm uy tín tài khoản](architecture/anti-abuse-and-reputation.md)

### Thiết kế thí nghiệm AI

- [Pipeline sinh MCQ theo ba công đoạn](architecture/ai/mcq-three-stage.md)
- [Thiết kế thí nghiệm Repair200](architecture/ai/repair200-experiment.md)
- [Thiết kế self-refinement cho Qwen3-8B](architecture/ai/self-refine-qwen8b.md)
