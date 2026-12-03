# Hướng dẫn chạy thủ công các phần còn thiếu trên Google Colab — BKQuiz V0–V7

Tài liệu này hướng dẫn từng bước để hoàn tất thủ công phần huấn luyện, kiểm chứng validation, chạy tập test và tổng hợp bảng so sánh **BKQuiz V0–V7** trên Google Colab (GPU T4) kết hợp máy cá nhân Windows.

> [!IMPORTANT]
> **Không tải `.env` hoặc `DEEPSEEK_API_KEY` lên Google Colab hay Google Drive.** Mọi lệnh gọi DeepSeek (`teacher.py`) chỉ chạy trên máy cá nhân. Không chạy đánh giá trên `test.jsonl` trước khi khóa `selection.json` từ kết quả chấm ẩn tên trên `validation.jsonl`.

---

## 1. Tổng quan hiện trạng: Đã xong vs Còn thiếu

### 1.1. Đã hoàn tất và lưu trên máy cá nhân (`tmp/deepseek-qwen17b-v0-v7-20261125/`) — KHÔNG cần chạy lại

- **Bộ dữ liệu train chung (240 mẫu)**: Đã khóa đủ 5 tệp `train-V1.jsonl` đến `train-V5.jsonl` (40 mẫu cho mỗi mức L1–L5 và 40 mẫu thiếu dữ kiện; `V5` đủ 240 cặp `chosen`/`rejected`). Đối chứng tại `training-audit.json` và `training-manifest.json`.
- **Tập validation & test đã khóa**: `validation.jsonl` (60 mẫu: 50 đủ dữ kiện, 10 thiếu dữ kiện) và `test.jsonl` (120 mẫu: 100 đủ dữ kiện, 20 thiếu dữ kiện).
- **Hiệu chuẩn phần thưởng GRPO**: Đạt `6/6` mẫu kiểm chuẩn (`reward-calibration-summary.json`).
- **Đánh giá V0 (Qwen3-1.7B gốc, revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`)**:
  - Validation (60 mẫu): `V0-validation.jsonl` và `validation-V0-review/summary.json` (`0/50` quiz dùng được, `16/50` từ chối nhầm, `6/10` từ chối đúng, `37/60` JSON hợp lệ, `25/60` schema hợp lệ).
  - Test (120 mẫu): Đã sinh đủ `V0-test.jsonl` (`101.615` bytes). **Không chạy lại V0 trên tập test.**
- **Probe kỹ thuật DPO & GRPO trên T4 (FP32)**:
  - `dpo-fp32` (9 cặp, 2 bước): `48,26s`, peak VRAM `6.054.873.088` bytes (`~5,64 GiB`).
  - `grpo-fp32` (8 mẫu, 8 bước): `575,78s`, peak VRAM `3.456.731.136` bytes (`~3,22 GiB`), thu 8 nhóm thưởng nhưng mới có 2 nhóm có điểm thưởng phân biệt.
- **19 gói ZIP đã xác minh SHA-256** trong `status-local.json`, bao gồm gói tiếp tục **`bkquiz-deepseek-resume.zip`**.

### 1.2. Phần còn thiếu cần chạy thủ công

1. Kiểm tra và tắt phiên T4 cũ/mới nếu đang treo để tránh tốn CCU.
2. Huấn luyện lại **`V1`** với bản sửa `student.py` (đặt khóa `"status"` lên đầu chuỗi JSON mục tiêu) và kiểm chứng trên `validation.jsonl` xem đã hết lỗi từ chối nhầm `49/50` chưa.
3. Huấn luyện và sinh validation cho **`V2`**, **`V3`**, **`V4`** (từ V0).
4. Huấn luyện và sinh validation cho **`V5`** (DPO) và **`V5-control`** (SFT đối chứng trên `chosen`) từ checkpoint `V1` đã vượt cổng validation.
5. Chạy **`V6`** (3–5 vòng Iterative Teacher Feedback phối hợp Colab <-> `teacher.py feedback` local).
6. Chạy **`V7`** (GRPO phối hợp Colab <-> `teacher.py rewards` local, lộ trình `8 -> 64 -> tối đa 240` mẫu).
7. Chấm ẩn tên toàn bộ `validation` trên máy cá nhân để khóa `selection.json`.
8. Sinh tập `test.jsonl` (120 mẫu) cho `V1`–`V7` và `V5-control` trên Colab, tải về chấm ẩn tên và xuất bảng so sánh ghép cặp `V0–V7`.

---

## 2. Bước 0 — Kiểm tra và trả GPU đang treo trước khi làm việc

Phiên T4 cũ từng tự ngắt (`No active sessions`), nhưng khi thử chạy tiếp có thể có một phiên T4 mới đã được cấp trong lúc Edge chờ bấm `Connect to Playwright`.

1. Trên trình duyệt đang mở Google Colab, bấm menu **Runtime** → **Manage sessions**.
2. Kiểm tra danh sách phiên:
   - Nếu thấy phiên `scratchpad` (hoặc tab không còn cần giữ) vẫn hiện trạng thái đang chạy/kết nối, bấm **Terminate** ngay để trả GPU và tiết kiệm CCU.
   - Chỉ mở hoặc giữ **đúng 1 phiên GPU T4** khi bạn bắt đầu Bước 1.

---

## 3. Bước 1 — Khởi tạo phiên Colab T4, gắn Drive và cài môi trường

### 3.1. Chọn đúng tệp ZIP đầu vào

- **BẮT BUỘC DÙNG**: `D:\BKQuiz\tmp\deepseek-qwen17b-v0-v7-20261125\bkquiz-deepseek-resume.zip`
  - Kích thước: `838.271` bytes
  - SHA-256: `84df194768c8916ec4fc3def2961a44b2e5fee725f3c69c3cd7cb8e4d44e9893`
  - Lý do: Gói này đã chứa `student.py` bản mới (`18.476` bytes, có `status_first`, `--precision auto|fp32`, `StopNonfinite`), `core_matrix.py`, `protocol.py`, `setup_environment.py`, `colab_bootstrap.py`, `requirements-colab.txt` (`trl==0.26.2`), `train-V1.jsonl`..`train-V5.jsonl`, `training-manifest.json` và `validation.jsonl`.
- **KHÔNG DÙNG**: `bkquiz-deepseek-training.zip` (`0513d79a...`) vì tệp đó chứa `student.py` cũ (`17.666` bytes) chưa có bản sửa `status_first`.
- **CHƯA UPLOAD `test.jsonl`** ở giai đoạn train/validation.

### 3.2. Mở notebook mới, chọn T4 và tải tệp lên

1. Tạo một notebook mới trong Colab (hoặc dùng một bản sao mới trên Drive cá nhân để dễ lưu).
2. Vào **Runtime** → **Change runtime type** → chọn **T4 GPU** → **Save** → bấm **Connect**.
3. Khuyến nghị tải `bkquiz-deepseek-resume.zip` vào một thư mục trên Google Drive của bạn (ví dụ `MyDrive/BKQuiz_V0_V7/bkquiz-deepseek-resume.zip`) để dùng lại nhanh nếu phiên Colab bị ngắt giữa chừng; hoặc upload trực tiếp vào `/content/bkquiz-deepseek-resume.zip` qua panel **Files** bên trái.

### 3.3. Cell 1 — Gắn Drive, kiểm tra GPU/SHA-256 và cài venv

Chạy cell sau (nếu bạn upload trực tiếp lên `/content/` thay vì Drive, giữ nguyên cơ chế tìm ở cả hai đường dẫn):

```python
from google.colab import drive
from pathlib import Path
from zipfile import ZipFile
import hashlib, shutil, subprocess, sys, torch

drive.mount('/content/drive')

DRIVE_DIR = Path('/content/drive/MyDrive/BKQuiz_V0_V7')
DRIVE_DIR.mkdir(parents=True, exist_ok=True)

ROOT = Path('/content/bkquiz-deepseek')
ROOT.mkdir(parents=True, exist_ok=True)

EXPECTED_SHA = '84df194768c8916ec4fc3def2961a44b2e5fee725f3c69c3cd7cb8e4d44e9893'
candidates = [Path('/content/bkquiz-deepseek-resume.zip'), DRIVE_DIR / 'bkquiz-deepseek-resume.zip']
package = next((p for p in candidates if p.is_file()), None)
assert package is not None, f'Không tìm thấy bkquiz-deepseek-resume.zip ở {candidates}'

actual_sha = hashlib.sha256(package.read_bytes()).hexdigest()
assert actual_sha == EXPECTED_SHA, f'Sai SHA-256: {actual_sha}'
assert torch.cuda.is_available(), 'Runtime hiện tại không có GPU CUDA'

print(subprocess.check_output(
    ['nvidia-smi', '--query-gpu=name,memory.total,memory.free,driver_version', '--format=csv,noheader'],
    text=True
).strip())

with ZipFile(package) as zf:
    zf.extractall(ROOT)

subprocess.run([sys.executable, '-u', 'setup_environment.py'], cwd=ROOT, check=True)
PY = '/content/bkquiz_hf_research_venv_v1/bin/python'
subprocess.run([PY, '-u', 'student.py', 'probe', 'runtime.json'], cwd=ROOT, check=True)
print('READY:', PY)
```

> [!NOTE]
> - Luôn huấn luyện và lưu checkpoint trên ổ SSD cục bộ `/content/bkquiz-deepseek`, sau đó nén/sao lưu sang `DRIVE_DIR` (`/content/drive/MyDrive/BKQuiz_V0_V7`). Không lưu thẳng checkpoint vào Google Drive FUSE trong lúc đang train vì dễ chậm và lỗi đồng bộ.
> - Tệp `core_matrix.py` nằm trong `bkquiz-deepseek-resume.zip` yêu cầu truyền rõ tên phiên bản (`V1`, `V2`, `V3`, `V4`). Không gọi `core_matrix.py` mà bỏ trống tên phiên bản.

---

## 4. Bước 2 — Chạy và kiểm chứng `V1` (Cổng bắt buộc trước khi mở rộng)

Mục tiêu của bước này là xác minh bản sửa `completion_key_order: "status_first"` trong `student.py` đã khắc phục triệt để lỗi `V1` từ chối nhầm `49/50` mẫu đủ dữ kiện ở lượt train trước.

### 4.1. Cell 2 — Huấn luyện `V1` và sinh `V1-validation.jsonl`

`core_matrix.py` sẽ tự động chạy `student.py train sft train-V1.jsonl V1 --epochs 1 --save-steps 30 --precision auto` (60 bước trên 240 mẫu với `batch=1, grad_accum=4`). Nếu gặp `Non-finite`, nó tự chuyển sang thư mục `V1-fp32` với `--precision fp32`, sau đó sinh `V1-validation.jsonl`.

```python
import subprocess

subprocess.run([PY, '-u', 'core_matrix.py', str(ROOT), 'V1'], cwd=ROOT, check=True)
```

*(Tùy chọn)* Nếu muốn kiểm tra thêm `checkpoint-30` ở giữa epoch để phòng overfit khi chọn checkpoint validation:

```python
import json, subprocess

progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
v1_dir = progress['V1']['train_directory']
ckpt30 = ROOT / v1_dir / 'checkpoints' / 'checkpoint-30'
if ckpt30.is_dir():
    subprocess.run(
        [PY, '-u', 'student.py', 'generate', 'V1', 'validation.jsonl', 'V1-ckpt30-validation.jsonl',
         '--adapter', str(ckpt30), '--batch', '12'],
        cwd=ROOT, check=True
    )
```

### 4.2. Cell 3 — Kiểm tra nhanh cổng từ chối nhầm của `V1` ngay trên Colab

Chạy đoạn kiểm tra sau trước khi tiếp tục bất kỳ phiên bản nào khác:

```python
import json, sys
sys.path.insert(0, str(ROOT))
from protocol import check_output, read_rows

cases = {r['id']: r for r in read_rows(ROOT / 'validation.jsonl')}
preds = read_rows(ROOT / 'V1-validation.jsonl')

json_valid = sum(r['json_valid'] for r in preds)
schema_valid = sum(bool(r['quiz']) for r in preds)
pos_ok = sum(1 for r in preds if cases[r['id']]['answerable'] and r['quiz'] and r['quiz']['status'] == 'ok')
false_refusals = sum(1 for r in preds if cases[r['id']]['answerable'] and r['quiz'] and r['quiz']['status'] == 'insufficient')
correct_refusals = sum(1 for r in preds if not cases[r['id']]['answerable'] and r['quiz'] and r['quiz']['status'] == 'insufficient')

print(json.dumps({
    'total': len(preds),
    'json_valid': json_valid,
    'schema_valid': schema_valid,
    'answerable_ok_structure': pos_ok,
    'false_refusals_out_of_50': false_refusals,
    'correct_refusals_out_of_10': correct_refusals,
}, ensure_ascii=False, indent=2))
```

**Điều kiện đi tiếp (Gate):**
- `false_refusals_out_of_50 <= 18` (`V0` là `16`, ngưỡng `PASS_LIMIT = 2` trong `protocol.py`) **và** `answerable_ok_structure > 0`.
- Nếu `V1` vẫn từ chối nhầm gần hết (`false_refusals` cao hoặc `answerable_ok_structure == 0`), **DỪNG LẠI**, sao lưu log sang Drive để chẩn đoán, **không chạy tiếp V2–V7**.

### 4.3. Cell 4 — Sao lưu `V1` sang Google Drive và ghi nhận đường dẫn adapter

```python
import hashlib, json, shutil
from zipfile import ZIP_DEFLATED, ZipFile

progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
V1_DIR = progress['V1']['train_directory']
V1_ADAPTER = ROOT / V1_DIR / 'adapter'

archive = Path('/content/V1-bundle.zip')
with ZipFile(archive, 'w', ZIP_DEFLATED) as zf:
    for p in (ROOT / V1_DIR).rglob('*'):
        if p.is_file():
            zf.write(p, p.relative_to(ROOT))
    for name in ('V1-validation.jsonl', 'V1-validation.spec.json', 'V1-validation.log',
                 'V1-ckpt30-validation.jsonl', 'V1-ckpt30-validation.spec.json',
                 f'{V1_DIR}-train.log', 'matrix-progress.json', 'runtime.json'):
        f = ROOT / name
        if f.is_file():
            zf.write(f, name)

dest = DRIVE_DIR / 'V1-bundle.zip'
shutil.copy2(archive, dest)
print('V1_ADAPTER =', V1_ADAPTER)
print('Backup:', dest, dest.stat().st_size, 'SHA256:', hashlib.sha256(dest.read_bytes()).hexdigest())
```

---

## 5. Bước 3 — Huấn luyện và sinh validation cho `V2`, `V3`, `V4`

Các phiên bản `V2`, `V3`, `V4` đều xuất phát từ `V0` (không dùng `--adapter`) và độc lập với nhau. Khuyến nghị chạy từng phiên bản và sao lưu ngay sang Google Drive sau mỗi bản để phòng Colab hết giờ giữa chừng.

### 5.1. Hàm sao lưu dùng chung trong phiên Colab

Chạy cell helper sau một lần:

```python
import hashlib, json, shutil
from zipfile import ZIP_DEFLATED, ZipFile

def backup_arm(arm_name, extra_dirs=(), extra_files=()):
    out = Path(f'/content/{arm_name}-bundle.zip')
    with ZipFile(out, 'w', ZIP_DEFLATED) as zf:
        for d in extra_dirs:
            dp = ROOT / d
            if dp.is_dir():
                for p in dp.rglob('*'):
                    if p.is_file():
                        zf.write(p, p.relative_to(ROOT))
        for fname in extra_files:
            fp = ROOT / fname
            if fp.is_file():
                zf.write(fp, fname)
    dest = DRIVE_DIR / out.name
    shutil.copy2(out, dest)
    print(dest.name, dest.stat().st_size, 'SHA256:', hashlib.sha256(dest.read_bytes()).hexdigest())
```

### 5.2. Chạy tuần tự `V2`, `V3`, `V4`

Chạy riêng từng cell (hoặc chạy gộp nếu thời gian phiên T4 còn dồi dào):

**Cell `V2`:**
```python
import json, subprocess

subprocess.run([PY, '-u', 'core_matrix.py', str(ROOT), 'V2'], cwd=ROOT, check=True)
progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
v2_dir = progress['V2']['train_directory']
backup_arm('V2', [v2_dir], [f'{v2_dir}-train.log', 'V2-validation.jsonl', 'V2-validation.spec.json', 'V2-validation.log', 'matrix-progress.json'])
```

**Cell `V3`:**
```python
import json, subprocess

subprocess.run([PY, '-u', 'core_matrix.py', str(ROOT), 'V3'], cwd=ROOT, check=True)
progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
v3_dir = progress['V3']['train_directory']
backup_arm('V3', [v3_dir], [f'{v3_dir}-train.log', 'V3-validation.jsonl', 'V3-validation.spec.json', 'V3-validation.log', 'matrix-progress.json'])
```

**Cell `V4`:**
```python
import json, subprocess

subprocess.run([PY, '-u', 'core_matrix.py', str(ROOT), 'V4'], cwd=ROOT, check=True)
progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
v4_dir = progress['V4']['train_directory']
backup_arm('V4', [v4_dir], [f'{v4_dir}-train.log', 'V4-validation.jsonl', 'V4-validation.spec.json', 'V4-validation.log', 'matrix-progress.json'])
```

*(Tùy chọn)* Nếu bạn muốn so sánh cả `checkpoint-30` cho `V2`, `V3`, `V4`, chạy lệnh `student.py generate <V2|V3|V4> validation.jsonl <V?>-ckpt30-validation.jsonl --adapter <dir>/checkpoints/checkpoint-30 --batch 12` trước khi sao lưu.

---

## 6. Bước 4 — Huấn luyện và sinh validation cho `V5` (DPO) và `V5-control`

Cả `V5` và `V5-control` đều bắt đầu từ **`V1_ADAPTER` đã vượt cổng ở Bước 2**.

> [!TIP]
> Nếu bạn chạy bước này trong **một phiên Colab mới**, hãy chạy lại **Cell 1** (Bước 1), sau đó giải nén `V1-bundle.zip` từ Drive vào `ROOT` và gán lại `V1_ADAPTER`:
> ```python
> with ZipFile(DRIVE_DIR / 'V1-bundle.zip') as zf:
>     zf.extractall(ROOT)
> progress = json.loads((ROOT / 'matrix-progress.json').read_text(encoding='utf-8'))
> V1_ADAPTER = ROOT / progress['V1']['train_directory'] / 'adapter'
> ```

### 6.1. Cell chạy `V5` (DPO)

`student.py` tự nạp `V1_ADAPTER` làm bản tham chiếu đóng băng (`ref_adapter_name="reference"`, `precompute_ref_log_probs=True`, `beta=0.1`, `lr=5e-6`, ép `fp32` trên T4):

```python
import subprocess

with (ROOT / 'V5-train.log').open('w', encoding='utf-8') as log:
    subprocess.run(
        [PY, '-u', 'student.py', 'train', 'dpo', 'train-V5.jsonl', 'V5',
         '--adapter', str(V1_ADAPTER), '--epochs', '1', '--save-steps', '30', '--precision', 'fp32'],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
    )

with (ROOT / 'V5-validation.log').open('w', encoding='utf-8') as log:
    subprocess.run(
        [PY, '-u', 'student.py', 'generate', 'V5', 'validation.jsonl', 'V5-validation.jsonl',
         '--adapter', str(ROOT / 'V5' / 'adapter'), '--batch', '12'],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
    )

backup_arm('V5', ['V5'], ['V5-train.log', 'V5-validation.jsonl', 'V5-validation.spec.json', 'V5-validation.log'])
```

### 6.2. Cell chạy đối chứng `V5-control` (SFT tiếp tục trên `chosen`)

`V5-control` dùng cùng `seed=42`, cùng `lr=5e-6`, cùng 1 epoch (60 bước) từ `V1_ADAPTER` để tách riêng tác dụng của DPO khỏi việc train thêm trên tập `chosen`. Nếu chế độ `auto` gặp `Non-finite`, đoạn mã tự chuyển sang `V5-control-fp32`:

```python
import subprocess

v5c_dir = 'V5-control'
with (ROOT / 'V5-control-train.log').open('w', encoding='utf-8') as log:
    rc = subprocess.call(
        [PY, '-u', 'student.py', 'train', 'sft-control', 'train-V5.jsonl', v5c_dir,
         '--adapter', str(V1_ADAPTER), '--epochs', '1', '--save-steps', '30', '--precision', 'auto'],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT
    )

if rc != 0:
    assert 'Non-finite' in (ROOT / 'V5-control-train.log').read_text(encoding='utf-8'), 'V5-control lỗi ngoài Non-finite'
    v5c_dir = 'V5-control-fp32'
    with (ROOT / 'V5-control-fp32-train.log').open('w', encoding='utf-8') as log:
        subprocess.run(
            [PY, '-u', 'student.py', 'train', 'sft-control', 'train-V5.jsonl', v5c_dir,
             '--adapter', str(V1_ADAPTER), '--epochs', '1', '--save-steps', '30', '--precision', 'fp32'],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
        )

with (ROOT / 'V5-control-validation.log').open('w', encoding='utf-8') as log:
    subprocess.run(
        [PY, '-u', 'student.py', 'generate', 'V5-control', 'validation.jsonl', 'V5-control-validation.jsonl',
         '--adapter', str(ROOT / v5c_dir / 'adapter'), '--batch', '12'],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
    )

backup_arm('V5-control', [v5c_dir], ['V5-control-train.log', 'V5-control-fp32-train.log',
                                    'V5-control-validation.jsonl', 'V5-control-validation.spec.json', 'V5-control-validation.log'])
```

---

## 7. Bước 5 — Chạy `V6` (Iterative Teacher Feedback, 3–5 vòng)

Mỗi vòng `r` (`1, 2, 3`, tối đa đến `5`) thực hiện theo chu trình 3 chặng Colab → Local → Colab:

### Chặng A (Colab) — Sinh đầu ra của checkpoint hiện tại trên 240 yêu cầu train

- Vòng 1: `PREV_ADAPTER = V1_ADAPTER`
- Vòng `r >= 2`: `PREV_ADAPTER = ROOT / f'V6-r{r-1}' / 'adapter'` (hoặc `V6-r{r-1}-fp32/adapter`)

```python
import shutil, subprocess

ROUND = 1  # Đổi thành 2, 3, ... theo từng vòng
PREV_ADAPTER = V1_ADAPTER  # Từ vòng 2 trở đi trỏ vào adapter của vòng r-1

gen_name = f'v6-round-{ROUND}-gen.jsonl'
subprocess.run(
    [PY, '-u', 'student.py', 'generate', 'V6', 'train-V1.jsonl', gen_name,
     '--adapter', str(PREV_ADAPTER), '--batch', '12'],
    cwd=ROOT, check=True
)
shutil.copy2(ROOT / gen_name, DRIVE_DIR / gen_name)
print('Đã lưu lên Drive:', DRIVE_DIR / gen_name)
```

Tải tệp `v6-round-{r}-gen.jsonl` từ Drive về `D:\BKQuiz\tmp\deepseek-qwen17b-v0-v7-20261125\`.

### Chặng B (Máy cá nhân — PowerShell tại `D:\BKQuiz`) — Gọi DeepSeek sửa tối đa 80 lỗi + replay

```powershell
cd D:\BKQuiz
python -u AI/qwen3_17b_versions/teacher_distillation/teacher.py feedback tmp/deepseek-qwen17b-v0-v7-20261125 --generations tmp/deepseek-qwen17b-v0-v7-20261125/v6-round-1-gen.jsonl --round 1
```
*(Thay `--generations ... --round 1` bằng số vòng tương ứng `2, 3, ...`)*

Lệnh trên tạo hai tệp tại `tmp/deepseek-qwen17b-v0-v7-20261125/`:
- `v6-round-{r}.repairs.jsonl` (tối đa 80 bản sửa đã qua DeepSeek kiểm tra)
- `v6-round-{r}.jsonl` (trộn các bản sửa mới với lượng mẫu replay cân bằng)

### Chặng C (Colab) — Tiếp tục SFT cho vòng `r` và sinh validation

Đưa `v6-round-{r}.jsonl` lên `DRIVE_DIR` (hoặc `/content/bkquiz-deepseek/`) rồi chạy:

```python
import shutil, subprocess

ROUND = 1  # Đổi theo vòng
PREV_ADAPTER = V1_ADAPTER
train_file = f'v6-round-{ROUND}.jsonl'
if not (ROOT / train_file).is_file():
    shutil.copy2(DRIVE_DIR / train_file, ROOT / train_file)

out_dir = f'V6-r{ROUND}'
with (ROOT / f'{out_dir}-train.log').open('w', encoding='utf-8') as log:
    rc = subprocess.call(
        [PY, '-u', 'student.py', 'train', 'sft', train_file, out_dir,
         '--adapter', str(PREV_ADAPTER), '--epochs', '1', '--save-steps', '20', '--precision', 'auto'],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT
    )

if rc != 0:
    assert 'Non-finite' in (ROOT / f'{out_dir}-train.log').read_text(encoding='utf-8')
    out_dir = f'V6-r{ROUND}-fp32'
    with (ROOT / f'{out_dir}-train.log').open('w', encoding='utf-8') as log:
        subprocess.run(
            [PY, '-u', 'student.py', 'train', 'sft', train_file, out_dir,
             '--adapter', str(PREV_ADAPTER), '--epochs', '1', '--save-steps', '20', '--precision', 'fp32'],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
        )

val_out = f'V6-r{ROUND}-validation.jsonl'
subprocess.run(
    [PY, '-u', 'student.py', 'generate', 'V6', 'validation.jsonl', val_out,
     '--adapter', str(ROOT / out_dir / 'adapter'), '--batch', '12'],
    cwd=ROOT, check=True
)
backup_arm(f'V6-r{ROUND}', [out_dir], [f'{out_dir}-train.log', val_out, f'V6-r{ROUND}-validation.spec.json', train_file])
```

- **Quy tắc vòng 4–5**: Sau vòng 3, tải `V6-r1..r3-validation.jsonl` về chấm ẩn tên (Bước 7). Chỉ chạy vòng 4 và 5 nếu `usable` trên validation còn cải thiện và `false_refusals` nằm trong ngưỡng đã khóa (`<= V0 + 2`).

---

## 8. Bước 6 — Chạy `V7` (GRPO + AI Feedback)

Cơ chế kỹ thuật của `student.py train grpo`:
- Tại mỗi bước tối ưu, Colab sinh 4 ứng viên cho 1 prompt và ghi `reward-request-<hash>.json` vào thư mục `--bridge`.
- Colab chờ tệp `reward-result-<hash>.json` tối đa **180 giây** (`time.monotonic() + 180` trong `student.py`).
- Máy cá nhân chạy `teacher.py rewards` để đọc request, gọi `deepseek-flash` (không bao giờ gửi `test`), và ghi response có hash tương ứng.

### 8.1. Cách nối thư mục bridge thủ công giữa Windows và Colab

Nếu máy Windows có **Google Drive for Desktop** (ví dụ đồng bộ `MyDrive/BKQuiz_V0_V7/grpo_bridge` tại `G:\My Drive\BKQuiz_V0_V7\grpo_bridge`):

1. **Trên máy cá nhân (PowerShell tại `D:\BKQuiz`)** — chạy trước và giữ terminal mở suốt phiên GRPO:
   ```powershell
   cd D:\BKQuiz
   New-Item -ItemType Directory -Force "G:\My Drive\BKQuiz_V0_V7\grpo_bridge" | Out-Null
   python -u AI/qwen3_17b_versions/teacher_distillation/teacher.py rewards tmp/deepseek-qwen17b-v0-v7-20261125 --bridge "G:\My Drive\BKQuiz_V0_V7\grpo_bridge" --seconds 7200
   ```
   *(Nếu thời gian đồng bộ Drive FUSE qua đám mây vượt quá ngưỡng 180 giây/batch và làm Colab báo `TimeoutError: No DeepSeek reward receipt`, dừng mở rộng V7 và ghi nhận giới hạn kết nối thay vì chép `.env` lên Colab.)*

2. **Trên Colab — Chặng 1: Thử 8 yêu cầu từ `V1_ADAPTER` đã duyệt**
   ```python
   import subprocess

   BRIDGE_DIR = DRIVE_DIR / 'grpo_bridge'
   BRIDGE_DIR.mkdir(parents=True, exist_ok=True)

   with (ROOT / 'V7-8-train.log').open('w', encoding='utf-8') as log:
       subprocess.run(
           [PY, '-u', 'student.py', 'train', 'grpo', 'train-V1.jsonl', 'V7-8',
            '--adapter', str(V1_ADAPTER), '--limit', '8', '--steps', '8', '--save-steps', '4',
            '--bridge', str(BRIDGE_DIR), '--precision', 'fp32'],
           cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
       )

   subprocess.run(
       [PY, '-u', 'student.py', 'generate', 'V7', 'validation.jsonl', 'V7-8-validation.jsonl',
        '--adapter', str(ROOT / 'V7-8' / 'adapter'), '--batch', '12'],
       cwd=ROOT, check=True
   )
   backup_arm('V7-8', ['V7-8'], ['V7-8-train.log', 'V7-8-validation.jsonl', 'V7-8-validation.spec.json'])
   ```

### 8.2. Kiểm tra cổng trước khi mở rộng `8 -> 64 -> 240`

Trước khi tăng lên `64` hay `240` bước, kiểm tra `V7-8/reward-evidence/*.json` và `V7-8-train.log`:
- Ở probe cũ trên T4 (`fp32`), 8 bước mất `575,78` giây (`~72s/bước`), nhưng chỉ 2/8 nhóm có điểm thưởng phân biệt (zero-variance ở 6 nhóm còn lại). Cần tính toán tổng thời gian chạy nếu mở lên `64` bước (`~75–80 phút` chưa tính độ trễ đồng bộ Drive) hoặc `240` bước (có thể cần chia nhiều lần tiếp tục qua `--steps` và checkpoint).
- Nếu 8 bước ổn định, không timeout, có tỷ lệ nhóm phân biệt điểm tốt và `V7-8-validation.jsonl` không suy giảm, chạy tiếp `V7-64` (`--limit 64 --steps 64 --save-steps 16`) rồi đánh giá validation:
  - **Quy tắc dừng bắt buộc**: Nếu `reward` tăng trong khi số quiz dùng được trên validation giảm (hoặc `false_refusals` vượt ngưỡng), **dừng ngay**, không mở rộng lên `240`.

---

## 9. Bước 7 — Chấm ẩn tên validation và khóa `selection.json` (Trên máy cá nhân)

Bắt buộc hoàn tất bước này **trước khi chạy bất kỳ mô hình nào (trừ V0 đã chạy) trên `test.jsonl`**.

1. **Tải toàn bộ kết quả về `D:\BKQuiz\tmp\deepseek-qwen17b-v0-v7-20261125\`**:
   - Giải nén các `*-bundle.zip` từ Drive vào thư mục riêng hoặc copy toàn bộ `*-validation.jsonl` vào `tmp/deepseek-qwen17b-v0-v7-20261125/`.
   - Ghi nhận sẵn `V0-validation.jsonl` đã có trong thư mục này.

2. **Tạo `val-generations.json`** tại `tmp/deepseek-qwen17b-v0-v7-20261125/val-generations.json` liệt kê tất cả ứng viên cần chấm (bắt buộc có `"V0"` và `"V1"`):
   ```json
   {
     "V0": "tmp/deepseek-qwen17b-v0-v7-20261125/V0-validation.jsonl",
     "V1": "tmp/deepseek-qwen17b-v0-v7-20261125/V1-validation.jsonl",
     "V1-ckpt30": "tmp/deepseek-qwen17b-v0-v7-20261125/V1-ckpt30-validation.jsonl",
     "V2": "tmp/deepseek-qwen17b-v0-v7-20261125/V2-validation.jsonl",
     "V3": "tmp/deepseek-qwen17b-v0-v7-20261125/V3-validation.jsonl",
     "V4": "tmp/deepseek-qwen17b-v0-v7-20261125/V4-validation.jsonl",
     "V5": "tmp/deepseek-qwen17b-v0-v7-20261125/V5-validation.jsonl",
     "V5-control": "tmp/deepseek-qwen17b-v0-v7-20261125/V5-control-validation.jsonl",
     "V6-r1": "tmp/deepseek-qwen17b-v0-v7-20261125/V6-r1-validation.jsonl",
     "V6-r2": "tmp/deepseek-qwen17b-v0-v7-20261125/V6-r2-validation.jsonl",
     "V6-r3": "tmp/deepseek-qwen17b-v0-v7-20261125/V6-r3-validation.jsonl",
     "V7-8": "tmp/deepseek-qwen17b-v0-v7-20261125/V7-8-validation.jsonl"
   }
   ```
   *(Chỉ giữ các khóa mà bạn đã có tệp `*-validation.jsonl` tương ứng.)*

3. **Tạo gói chấm ẩn tên trên validation**:
   ```powershell
   cd D:\BKQuiz
   python -u AI/qwen3_17b_versions/teacher_distillation/review.py prepare tmp/deepseek-qwen17b-v0-v7-20261125/validation.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/val-generations.json tmp/deepseek-qwen17b-v0-v7-20261125/validation-all-review
   ```

4. **Chấm ẩn tên `review-packet.jsonl` → `reviews.jsonl`**:
   - Đọc từng dòng trong `validation-all-review/review-packet.jsonl` (chỉ chứa `key`, `source`, `goal`, `quiz` — không chứa tên phiên bản).
   - Chấm theo 6 tiêu chí boolean (`correct`, `unique`, `grounded`, `self_contained`, `difficulty`, `distractors`) và ghi `reason` không rỗng vào `validation-all-review/reviews.jsonl` theo định dạng mỗi dòng:
     ```json
     {"key":"<key>","correct":true,"unique":true,"grounded":true,"self_contained":true,"difficulty":true,"distractors":true,"reason":"Lý do ngắn đối chiếu nguồn"}
     ```

5. **Tạo `checkpoints.json` với đường dẫn Linux trên Colab**:

   > [!WARNING]
   > Khi chạy `test.jsonl`, `student.py generate` trên Colab kiểm tra chính xác `selected["adapter"] == str(args.adapter.resolve())`. Vì Colab chạy Linux, đường dẫn adapter trong `checkpoints.json` **bắt buộc viết theo đường dẫn Linux tuyệt đối trên Colab** (ví dụ `"/content/bkquiz-deepseek/V1/adapter"`), tuyệt đối **không** điền đường dẫn Windows `D:\...`.

   Ví dụ `tmp/deepseek-qwen17b-v0-v7-20261125/checkpoints.json`:
   ```json
   {
     "V1": {
       "V1": "/content/bkquiz-deepseek/V1/adapter",
       "V1-ckpt30": "/content/bkquiz-deepseek/V1/checkpoints/checkpoint-30"
     },
     "V2": {"V2": "/content/bkquiz-deepseek/V2/adapter"},
     "V3": {"V3": "/content/bkquiz-deepseek/V3/adapter"},
     "V4": {"V4": "/content/bkquiz-deepseek/V4/adapter"},
     "V5": {"V5": "/content/bkquiz-deepseek/V5/adapter"},
     "V5-control": {"V5-control": "/content/bkquiz-deepseek/V5-control/adapter"},
     "V6": {
       "V6-r1": "/content/bkquiz-deepseek/V6-r1/adapter",
       "V6-r2": "/content/bkquiz-deepseek/V6-r2/adapter",
       "V6-r3": "/content/bkquiz-deepseek/V6-r3/adapter"
     },
     "V7": {
       "V7-8": "/content/bkquiz-deepseek/V7-8/adapter"
     }
   }
   ```
   *(Nếu một phiên bản fallback sang `*-fp32`, sửa tên thư mục trong đường dẫn cho khớp, ví dụ `/content/bkquiz-deepseek/V2-fp32/adapter`.)*

6. **Chạy `review.py score --checkpoints` để khóa `selection.json`**:
   ```powershell
   cd D:\BKQuiz
   python -u AI/qwen3_17b_versions/teacher_distillation/review.py score tmp/deepseek-qwen17b-v0-v7-20261125/validation-all-review/review-key.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/validation-all-review/reviews.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/validation-all-review --checkpoints tmp/deepseek-qwen17b-v0-v7-20261125/checkpoints.json
   ```
   Kiểm tra hai tệp sinh ra: `validation-all-review/summary.json` và `validation-all-review/selection.json` (xem cờ `validation_false_refusal_gate_passed` của từng phiên bản).

---

## 10. Bước 8 — Chạy benchmark trên `test.jsonl` (120 mẫu) trên Colab

1. Đưa hai tệp sau từ máy cá nhân lên `DRIVE_DIR` (và copy vào `/content/bkquiz-deepseek/`):
   - `tmp/deepseek-qwen17b-v0-v7-20261125/test.jsonl` (SHA-256 `6e714edc71f60df1fe785129147bfe0c23b27c568bec2737efa9c1943942cedc`)
   - `tmp/deepseek-qwen17b-v0-v7-20261125/validation-all-review/selection.json`
2. Nếu đây là phiên Colab mới, chạy **Cell 1** (Bước 1) rồi giải nén lại các adapter đã được chọn từ các `*-bundle.zip` trên Drive vào đúng đường dẫn trong `selection.json` (ví dụ `/content/bkquiz-deepseek/V1/adapter`, ...).
3. Chạy sinh test cho từng phiên bản trong `selection.json` (nhắc lại: **`V0-test.jsonl` đã có sẵn**, không chạy lại `V0`; chỉ giữ đầu ra lần đầu, không repair/retry):

```python
import hashlib, json, shutil, subprocess

TEST_SHA = '6e714edc71f60df1fe785129147bfe0c23b27c568bec2737efa9c1943942cedc'
for fname in ('test.jsonl', 'selection.json'):
    if not (ROOT / fname).is_file():
        shutil.copy2(DRIVE_DIR / fname, ROOT / fname)
assert hashlib.sha256((ROOT / 'test.jsonl').read_bytes()).hexdigest() == TEST_SHA

# Giải nén các gói bundle trên Drive nếu phiên hiện tại chưa có adapter
for bundle in sorted(DRIVE_DIR.glob('*-bundle.zip')):
    with ZipFile(bundle) as zf:
        zf.extractall(ROOT)

selection = json.loads((ROOT / 'selection.json').read_text(encoding='utf-8'))
for variant, info in selection.items():
    out_file = f'{variant}-test.jsonl'
    if (ROOT / out_file).is_file():
        print('Đã có sẵn, bỏ qua:', out_file)
        continue
    adapter = info['adapter']
    assert Path(adapter).is_dir(), f'Thiếu adapter đúng đường dẫn cho {variant}: {adapter}'
    with (ROOT / f'{variant}-test.log').open('w', encoding='utf-8') as log:
        subprocess.run(
            [PY, '-u', 'student.py', 'generate', variant, 'test.jsonl', out_file,
             '--adapter', adapter, '--selection', 'selection.json', '--batch', '12'],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True
        )
    for ext in (f'{variant}-test.jsonl', f'{variant}-test.spec.json', f'{variant}-test.log'):
        shutil.copy2(ROOT / ext, DRIVE_DIR / ext)
    print('Hoàn tất và đã sao lưu test cho:', variant)
```

---

## 11. Bước 9 — Chấm ẩn tên tập test và xuất bảng so sánh V0–V7 (Trên máy cá nhân)

1. Tải toàn bộ `*-test.jsonl`, `*-test.spec.json`, `*-test.log` từ `DRIVE_DIR` về `D:\BKQuiz\tmp\deepseek-qwen17b-v0-v7-20261125\`.
2. Tạo `tmp/deepseek-qwen17b-v0-v7-20261125/test-generations.json` gồm `V0` (`V0-test.jsonl` đã có sẵn) và tất cả các phiên bản vừa chạy (`V1`–`V7`, `V5-control`).
3. Tạo gói chấm ẩn tên trên test:
   ```powershell
   cd D:\BKQuiz
   python -u AI/qwen3_17b_versions/teacher_distillation/review.py prepare tmp/deepseek-qwen17b-v0-v7-20261125/test.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/test-generations.json tmp/deepseek-qwen17b-v0-v7-20261125/test-final-review
   ```
4. Thực hiện chấm ẩn tên toàn bộ `test-final-review/review-packet.jsonl` → `test-final-review/reviews.jsonl` (6 tiêu chí boolean + `reason` đối chiếu nguồn).
5. Tổng hợp điểm và tính khoảng tin cậy ghép cặp theo cụm 14 tài liệu test:
   ```powershell
   cd D:\BKQuiz
   python -u AI/qwen3_17b_versions/teacher_distillation/review.py score tmp/deepseek-qwen17b-v0-v7-20261125/test-final-review/review-key.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/test-final-review/reviews.jsonl tmp/deepseek-qwen17b-v0-v7-20261125/test-final-review
   ```
6. Đọc kết quả bàn giao tại `test-final-review/`:
   - `summary.json`: tỷ lệ `usable` (trên 100 mẫu đủ dữ kiện), `false_refusals`, `correct_refusals` (trên 20 mẫu thiếu dữ kiện), `json_valid`, `schema_valid`, `per_level_usable`, tốc độ `tokens_per_second`, `peak_allocated_bytes`.
   - `paired-comparison.json`: chênh lệch ghép cặp `V1` so với `V0` và `V2`–`V7` so với `V1`, kèm `cluster_bootstrap_95_ci`. *(Lưu ý: chỉ số `V5-control` xem trong `summary.json` và tự đối chiếu trực tiếp với `V5` vì `paired-comparison.json` tự động liệt kê `V1..V7`.)*
   - `case-scores.jsonl`: bảng chấm chi tiết từng mẫu.

---

## 12. Bước 10 — Xác minh sao lưu, trả GPU Colab và xử lý sự cố thường gặp

### 12.1. Checklist xác minh trước khi tắt runtime Colab

Chỉ giải phóng runtime khi đã kiểm tra đủ:
- Toàn bộ `*-bundle.zip`, `*-test.jsonl`, `*-test.spec.json`, `*-test.log`, `training.json`, `environment.json` đã có trên Drive và được tải về máy cá nhân, đối chiếu SHA-256 khớp.

Chạy cell cuối để ngắt phiên sạch:

```python
local_archive_verified = True  # Chỉ đổi True sau khi đã kiểm tra bản lưu ngoài Colab
assert local_archive_verified
from google.colab import runtime
runtime.unassign()
```

Sau khi chạy xong, vào lại **Runtime** → **Manage sessions** kiểm tra chắc chắn hiển thị **No active sessions**.

### 12.2. Xử lý sự cố thường gặp

| Hiện tượng / Lỗi | Nguyên nhân từ mã nguồn | Cách xử lý |
|---|---|---|
| `core_matrix.py` báo lỗi khi gọi không đối số | `core_matrix.py` trong `bkquiz-deepseek-resume.zip` khai báo `nargs="*"` kèm `choices` | Luôn truyền tên phiên bản tường minh: `core_matrix.py /content/bkquiz-deepseek V1` (hoặc `V2`, `V3`, `V4`). |
| `ArithmeticError: Non-finite loss/grad_norm` | Mixed precision FP16 bị tràn số trên T4 | `core_matrix.py` tự chuyển sang `*-fp32`; khi gọi `student.py train` trực tiếp, đổi thư mục đích sang `*-fp32` và thêm `--precision fp32`. |
| `FileExistsError: Training was already completed...` hoặc `Training inputs changed` | `student.py` không cho ghi đè lên thư mục đích đã có `train-spec.json`/`training.json` | Nếu muốn train lại với tham số/code khác, dùng tên thư mục đầu ra mới; nếu chỉ resume giữa chừng cùng `spec`, giữ nguyên thư mục cũ (chưa có `training.json`). |
| `ValueError: Test requires a frozen validation checkpoint selection` | Đường dẫn `--adapter` truyền trên Colab khác chuỗi `"adapter"` trong `selection.json`, hoặc thiếu `validation_review_sha256` | Kiểm tra `checkpoints.json` trước khi chạy `review.py score --checkpoints` dùng đường dẫn Linux `/content/bkquiz-deepseek/.../adapter` khớp tuyệt đối với nơi giải nén adapter trên Colab. |
| `TimeoutError: No DeepSeek reward receipt` khi chạy V7 | Bridge chờ tối đa 180 giây nhưng máy cá nhân chưa chạy `teacher.py rewards` hoặc Drive đồng bộ quá chậm | Bật `teacher.py rewards` trên máy cá nhân trước khi chạy cell GRPO; nếu đồng bộ Drive không kịp 180 giây, dừng mở rộng V7 và ghi nhận giới hạn hạ tầng. |
| Phiên Colab bị ngắt giữa chừng khi train | Hết thời lượng phiên hoặc mất kết nối | Mở phiên mới, chạy Cell 1, giải nén `*-bundle.zip` gần nhất từ Drive, tiếp tục từ phiên bản chưa có `training.json` (từng nhánh được thiết kế độc lập sau khi có `V1_ADAPTER`). |
