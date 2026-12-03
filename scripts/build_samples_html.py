"""
build_samples_html.py
Biên dịch toàn bộ mẫu Train, Validation, Test của hai phiên bản Compact50 và Minimal100
thành file HTML độc lập có bảng tương tác, bộ lọc và so sánh trực quan kết quả sinh thực tế.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
from typing import Any, Dict, List


def escape(text: Any) -> str:
    if text is None:
        return ""
    return html.escape(str(text))


def format_options_html(options: List[Dict[str, Any]]) -> str:
    """Định dạng danh sách 4 phương án lựa chọn với màu nổi bật cho đáp án đúng."""
    items = []
    letters = ["A", "B", "C", "D"]
    for i, opt in enumerate(options):
        letter = letters[i] if i < len(letters) else str(i + 1)
        text = opt.get("text", "")
        correct = opt.get("correct", False)
        if correct:
            items.append(
                f'<div class="opt opt-correct"><b>{letter}.</b> {escape(text)} '
                f'<span class="badge badge-correct">✓ Đáp án đúng</span></div>'
            )
        else:
            items.append(
                f'<div class="opt opt-wrong"><b>{letter}.</b> {escape(text)}</div>'
            )
    return "".join(items)


def build_html() -> None:
    root = Path(__file__).resolve().parents[1]

    # File paths
    compact_candidates_path = root / "AI/Qweun_sft_version/datasets/compact_quiz_seed50_v3_20261030/candidates.jsonl"
    compact_eval_path = root / "AI/Qweun_sft_version/training_runs/compact_seed50_base_sft_20261030/returned/automatic_evaluation.json"

    minimal_samples_path = root / "AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031/samples.jsonl"
    minimal_eval_path = root / "AI/Qweun_sft_version/training_runs/minimal100_base_sft_20261031/returned/automatic_evaluation.json"
    minimal_reviews_path = root / "AI/Qweun_sft_version/training_runs/minimal100_base_sft_20261031/semantic_review.json"

    compact_samples: List[Dict[str, Any]] = [
        json.loads(line) for line in compact_candidates_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    compact_eval: Dict[str, Any] = json.loads(compact_eval_path.read_text(encoding="utf-8"))

    minimal_samples: List[Dict[str, Any]] = [
        json.loads(line) for line in minimal_samples_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    minimal_eval: Dict[str, Any] = json.loads(minimal_eval_path.read_text(encoding="utf-8"))
    minimal_reviews: List[Dict[str, Any]] = json.loads(minimal_reviews_path.read_text(encoding="utf-8"))

    # Map reviews for minimal
    min_rev_map: Dict[Tuple[str, str], str] = {}
    for r in minimal_reviews:
        key = (r.get("id", ""), r.get("variant", ""))
        note = r.get("note", "")
        verdict = r.get("verdict", "")
        min_rev_map[key] = f"[{verdict}] {note}"

    # Map compact eval
    compact_base_map = {r["id"]: r for r in compact_eval.get("base", {}).get("results", [])}
    compact_sft_map = {r["id"]: r for r in compact_eval.get("sft", {}).get("results", [])}

    # Map minimal eval
    minimal_base_map = {r["id"]: r for r in minimal_eval.get("base", {}).get("results", [])}
    minimal_sft_map = {r["id"]: r for r in minimal_eval.get("sft", {}).get("results", [])}

    # HTML Header
    html_parts = [
        """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BKQuiz — Bảng Mẫu Huấn Luyện (Train) và Kiểm Thử (Test) Compact & Minimal</title>
<style>
  :root {
    --primary: #1e40af;
    --primary-light: #eff6ff;
    --success: #15803d;
    --success-light: #f0fdf4;
    --danger: #b91c1c;
    --danger-light: #fef2f2;
    --warning: #b45309;
    --warning-light: #fffbeb;
    --border: #e2e8f0;
    --text: #0f172a;
    --text-muted: #64748b;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--text);
    background-color: #f8fafc;
    line-height: 1.5;
    padding: 24px;
  }
  .header {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  }
  .header h1 { font-size: 24px; font-weight: 800; color: #0f172a; margin-bottom: 8px; }
  .header p { color: var(--text-muted); font-size: 14px; }
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 16px;
    margin-top: 16px;
  }
  .stat-card {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
  }
  .stat-card h3 { font-size: 13px; text-transform: uppercase; color: var(--text-muted); font-weight: 700; margin-bottom: 6px; }
  .stat-card .val { font-size: 22px; font-weight: 800; color: var(--primary); }
  .stat-card .sub { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

  /* Tabs */
  .tabs { display: flex; gap: 8px; margin-bottom: 16px; border-bottom: 2px solid var(--border); padding-bottom: 4px; }
  .tab-btn {
    padding: 10px 20px;
    border-radius: 8px 8px 0 0;
    border: none;
    background: none;
    font-size: 15px;
    font-weight: 700;
    color: var(--text-muted);
    cursor: pointer;
    transition: all 0.2s;
  }
  .tab-btn.active {
    color: var(--primary);
    background: #ffffff;
    border: 1px solid var(--border);
    border-bottom: 2px solid #ffffff;
    margin-bottom: -6px;
  }

  /* Filters */
  .toolbar {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
  }
  .filter-group { display: flex; gap: 6px; align-items: center; }
  .filter-btn {
    padding: 6px 14px;
    border: 1px solid var(--border);
    background: #ffffff;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    color: var(--text);
  }
  .filter-btn.active {
    background: var(--primary);
    color: #ffffff;
    border-color: var(--primary);
  }
  .search-box {
    padding: 6px 12px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 13px;
    width: 260px;
  }

  /* Table */
  .table-container {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow-x: auto;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    margin-bottom: 32px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
    text-align: left;
  }
  th {
    background: #f1f5f9;
    padding: 12px 16px;
    font-weight: 700;
    color: #334155;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
    position: sticky;
    top: 0;
  }
  td {
    padding: 14px 16px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  tr:hover { background-color: #f8fafc; }

  /* Badges */
  .badge {
    display: inline-block;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
  }
  .badge-train { background: var(--success-light); color: var(--success); border: 1px solid #bbf7d0; }
  .badge-test { background: var(--danger-light); color: var(--danger); border: 1px solid #fecaca; }
  .badge-val { background: var(--warning-light); color: var(--warning); border: 1px solid #fde68a; }
  .badge-null { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }
  .badge-pass { background: #dcfce7; color: #166534; font-weight: 700; }
  .badge-fail { background: #fee2e2; color: #991b1b; font-weight: 700; }

  /* Quiz format */
  .quiz-stem { font-weight: 700; font-size: 14px; margin-bottom: 8px; color: #0f172a; }
  .opt-list { display: flex; flex-direction: column; gap: 4px; margin-bottom: 8px; }
  .opt { padding: 4px 8px; border-radius: 4px; background: #f8fafc; border: 1px solid #f1f5f9; }
  .opt-correct { background: #f0fdf4; border-color: #bbf7d0; font-weight: 600; color: #166534; }
  .badge-correct { float: right; font-size: 10px; background: #22c55e; color: #ffffff; padding: 1px 6px; border-radius: 4px; }
  .quiz-meta { font-size: 12px; color: var(--text-muted); margin-top: 6px; }
  .context-box {
    max-height: 120px;
    overflow-y: auto;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px;
    font-size: 12px;
    color: #334155;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .test-comparison-box {
    background: #fafafa;
    border: 1px solid #e5e5e5;
    border-radius: 6px;
    padding: 8px;
    font-size: 12px;
    margin-top: 4px;
  }
  .test-comparison-box b { display: block; margin-bottom: 2px; }
  .hidden-row { display: none !important; }
</style>
</head>
<body>

<div class="header">
  <h1>BKQuiz — Bảng Tổng Hợp Mẫu Train & Mẫu Test</h1>
  <p>Toàn bộ 50 mẫu của đợt <b>Compact SFT Pilot</b> và 100 mẫu của đợt <b>Minimal100 SFT</b>, hiển thị chi tiết ngữ cảnh slide nguồn, câu hỏi mục tiêu và kết quả chạy đối đầu Base vs. SFT.</p>
  <div class="stats-grid">
    <div class="stat-card">
      <h3>Compact SFT Pilot (Seed50)</h3>
      <div class="val">50 mẫu</div>
      <div class="sub">40 Train · 5 Validation · 5 Test (CQ50-007..048)</div>
    </div>
    <div class="stat-card">
      <h3>Minimal100 SFT</h3>
      <div class="val">100 mẫu</div>
      <div class="sub">50 Train · 20 Validation · 30 Test (MQ100-071..100)</div>
    </div>
    <div class="stat-card">
      <h3>Tài liệu nguồn</h3>
      <div class="val">3 Học phần</div>
      <div class="sub">IT3190 (Học máy) · IT4653 (Học sâu) · IT3323 (CT Dịch)</div>
    </div>
  </div>
</div>

<div class="tabs">
  <button class="tab-btn active" onclick="switchTab('compact')">1. Compact SFT Pilot (50 mẫu)</button>
  <button class="tab-btn" onclick="switchTab('minimal')">2. Minimal100 SFT (100 mẫu)</button>
</div>

<!-- ================= COMPACT TAB ================= -->
<div id="tab-compact" class="tab-content">
  <div class="toolbar">
    <div class="filter-group">
      <span>Lọc phân tách:</span>
      <button class="filter-btn active" onclick="filterSplit('compact', 'ALL', this)">Tất cả (50)</button>
      <button class="filter-btn" onclick="filterSplit('compact', 'TRAIN', this)">Train (40)</button>
      <button class="filter-btn" onclick="filterSplit('compact', 'TEST', this)">Test (5)</button>
      <button class="filter-btn" onclick="filterSplit('compact', 'VALIDATION', this)">Validation (5)</button>
    </div>
    <input type="text" class="search-box" placeholder="Tìm ID, môn, câu hỏi..." oninput="searchTable('compact', this.value)">
  </div>

  <div class="table-container">
    <table id="table-compact">
      <thead>
        <tr>
          <th style="width: 100px;">ID & Split</th>
          <th style="width: 150px;">Môn / Nhóm</th>
          <th style="width: 320px;">Ngữ cảnh nguồn & Mục tiêu</th>
          <th>Mẫu đích (Target Quiz / JSON)</th>
          <th style="width: 300px;">Đối đầu thực tế trên tập Test</th>
        </tr>
      </thead>
      <tbody>
"""
    ]

    # Render Compact Rows
    for s in compact_samples:
        sid = s.get("id", "")
        split = s.get("split", "train").upper()
        badge_cls = "badge-train" if split == "TRAIN" else ("badge-test" if split == "TEST" else "badge-val")
        course = s.get("course", "")
        group = s.get("source_group", "") or s.get("group", "")
        goal = s.get("learning_goal", "") or s.get("goal", "")

        # Evidence
        evidence_text = ""
        if isinstance(s.get("evidence"), list):
            evidence_text = "\n\n".join(
                f"[{e.get('id', '')}] {e.get('quote', '')}" for e in s.get("evidence", [])
            )
        elif s.get("input_message"):
            evidence_text = s.get("input_message", "")

        # Target parsing
        target = s.get("target", {})
        status = target.get("status", "")
        target_html = ""
        if status == "INSUFFICIENT_EVIDENCE":
            target_html = f"""
            <div>
              <span class="badge badge-null">TỪ CHỐI / THIẾU DỮ KIỆN (NULL)</span>
              <p class="quiz-meta" style="margin-top: 6px;"><b>Lý do từ chối:</b> {escape(target.get("reason", ""))}</p>
            </div>
            """
        else:
            q_list = target.get("questions", [])
            q = q_list[0] if q_list else {}
            stem = q.get("stem", "")
            opts = q.get("options", [])
            ans_idx = q.get("answer_index", 0)
            parsed_opts = [{"text": text, "correct": (i == ans_idx)} for i, text in enumerate(opts)]

            target_html = f"""
            <div class="quiz-stem">{escape(stem)}</div>
            <div class="opt-list">{format_options_html(parsed_opts)}</div>
            <div class="quiz-meta"><b>Giải thích:</b> {escape(q.get("explanation", ""))}</div>
            """

        # Comparison info (for test)
        comp_html = '<span style="color: #94a3b8;">— (Mẫu huấn luyện)</span>'
        if split == "TEST":
            b_res = compact_base_map.get(sid, {})
            s_res = compact_sft_map.get(sid, {})

            b_pass = b_res.get("compact_valid", False)
            s_pass = s_res.get("compact_valid", False)

            b_badge = '<span class="badge badge-pass">ĐẠT CODEC</span>' if b_pass else '<span class="badge badge-fail">LỖI CODEC</span>'
            s_badge = '<span class="badge badge-pass">ĐẠT CODEC</span>' if s_pass else '<span class="badge badge-fail">LỖI CODEC</span>'

            comp_html = f"""
            <div class="test-comparison-box">
              <b>Base Model ({b_res.get("seconds", 0):.1f}s): {b_badge}</b>
              <div style="font-size: 11px; color: #475569; word-break: break-all;">{escape(b_res.get("raw", "")[:120])}...</div>
            </div>
            <div class="test-comparison-box" style="margin-top: 6px;">
              <b>Compact SFT ({s_res.get("seconds", 0):.1f}s): {s_badge}</b>
              <div style="font-size: 11px; color: #475569; word-break: break-all;">{escape(s_res.get("raw", "")[:120])}...</div>
            </div>
            """

        row_html = f"""
        <tr data-split="{split}">
          <td>
            <b>{sid}</b><br>
            <span class="badge {badge_cls}">{split}</span>
          </td>
          <td>
            <b>{escape(course)}</b><br>
            <span style="color: var(--text-muted); font-size: 11px;">{escape(group)}</span>
          </td>
          <td>
            <div style="font-weight: 600; color: var(--primary); margin-bottom: 4px;">{escape(goal)}</div>
            <div class="context-box">{escape(evidence_text[:400])}{'...' if len(evidence_text) > 400 else ''}</div>
          </td>
          <td>{target_html}</td>
          <td>{comp_html}</td>
        </tr>
        """
        html_parts.append(row_html)

    html_parts.append("""
      </tbody>
    </table>
  </div>
</div>

<!-- ================= MINIMAL TAB ================= -->
<div id="tab-minimal" class="tab-content" style="display: none;">
  <div class="toolbar">
    <div class="filter-group">
      <span>Lọc phân tách:</span>
      <button class="filter-btn active" onclick="filterSplit('minimal', 'ALL', this)">Tất cả (100)</button>
      <button class="filter-btn" onclick="filterSplit('minimal', 'TRAIN', this)">Train (50)</button>
      <button class="filter-btn" onclick="filterSplit('minimal', 'TEST', this)">Test (30)</button>
      <button class="filter-btn" onclick="filterSplit('minimal', 'VALIDATION', this)">Validation (20)</button>
    </div>
    <input type="text" class="search-box" placeholder="Tìm ID, môn, câu hỏi..." oninput="searchTable('minimal', this.value)">
  </div>

  <div class="table-container">
    <table id="table-minimal">
      <thead>
        <tr>
          <th style="width: 100px;">ID & Split</th>
          <th style="width: 150px;">Môn / Nhóm</th>
          <th style="width: 320px;">Ngữ cảnh nguồn & Mục tiêu</th>
          <th>Mẫu đích (Minimal Contract: Q, A, Distractors)</th>
          <th style="width: 320px;">Đối đầu thực tế trên tập Test</th>
        </tr>
      </thead>
      <tbody>
""")

    # Render Minimal Rows
    for s in minimal_samples:
        sid = s.get("id", "")
        split = s.get("split", "train").upper()
        badge_cls = "badge-train" if split == "TRAIN" else ("badge-test" if split == "TEST" else "badge-val")
        course = s.get("course", "")
        group = s.get("group", "")
        pages = ", ".join(str(p) for p in s.get("pages", []))
        goal = s.get("goal", "")
        src_text = s.get("source_text", "") or s.get("input_text", "")

        # Target
        target = s.get("target")
        target_html = ""
        if target is None:
            target_html = """
            <div>
              <span class="badge badge-null">TỪ CHỐI / THIẾU DỮ KIỆN (NULL)</span>
              <p class="quiz-meta" style="margin-top: 6px;">Yêu cầu cố tình hỏi kiến thức không có trong bài để rèn luyện mô hình trả về <code>null</code>.</p>
            </div>
            """
        else:
            q_text = target.get("question", "")
            ans = target.get("answer", "")
            distractors = target.get("distractors", [])
            opts = [{"text": ans, "correct": True}] + [{"text": d, "correct": False} for d in distractors]

            target_html = f"""
            <div class="quiz-stem">{escape(q_text)}</div>
            <div class="opt-list">{format_options_html(opts)}</div>
            <div class="quiz-meta"><b>Căn cứ nguồn:</b> <i>"{escape(s.get('quote', ''))}"</i></div>
            """

        # Comparison info
        comp_html = '<span style="color: #94a3b8;">— (Mẫu huấn luyện)</span>'
        if split == "TEST":
            b_res = minimal_base_map.get(sid, {})
            s_res = minimal_sft_map.get(sid, {})

            b_pass = b_res.get("contract_valid", False)
            s_pass = s_res.get("contract_valid", False)

            b_badge = '<span class="badge badge-pass">ĐẠT MINIMAL</span>' if b_pass else '<span class="badge badge-fail">LỖI HỢP ĐỒNG</span>'
            s_badge = '<span class="badge badge-pass">ĐẠT MINIMAL</span>' if s_pass else '<span class="badge badge-fail">LỖI HỢP ĐỒNG</span>'

            b_rev = min_rev_map.get((sid, "base"), "")
            s_rev = min_rev_map.get((sid, "sft"), "")

            comp_html = f"""
            <div class="test-comparison-box">
              <b>Base ({b_res.get("seconds", 0):.1f}s): {b_badge}</b>
              <div style="font-size: 11px; color: #475569; word-break: break-all;">{escape(b_res.get("raw", "")[:110])}...</div>
              {f'<div style="font-size: 10px; color: #b91c1c; margin-top: 2px;">{escape(b_rev[:90])}</div>' if b_rev else ''}
            </div>
            <div class="test-comparison-box" style="margin-top: 6px;">
              <b>Minimal SFT ({s_res.get("seconds", 0):.1f}s): {s_badge}</b>
              <div style="font-size: 11px; color: #475569; word-break: break-all;">{escape(s_res.get("raw", "")[:110])}...</div>
              {f'<div style="font-size: 10px; color: #b91c1c; margin-top: 2px;">{escape(s_rev[:90])}</div>' if s_rev else ''}
            </div>
            """

        row_html = f"""
        <tr data-split="{split}">
          <td>
            <b>{sid}</b><br>
            <span class="badge {badge_cls}">{split}</span>
          </td>
          <td>
            <b>{escape(course)}</b><br>
            <span style="color: var(--text-muted); font-size: 11px;">{escape(group)}</span><br>
            <span style="color: var(--text-muted); font-size: 10px;">Trang: {escape(pages)}</span>
          </td>
          <td>
            <div style="font-weight: 600; color: var(--primary); margin-bottom: 4px;">{escape(goal)}</div>
            <div class="context-box">{escape(src_text[:400])}{'...' if len(src_text) > 400 else ''}</div>
          </td>
          <td>{target_html}</td>
          <td>{comp_html}</td>
        </tr>
        """
        html_parts.append(row_html)

    html_parts.append("""
      </tbody>
    </table>
  </div>
</div>

<script>
function switchTab(name) {
  document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(c => c.style.display = 'none');
  if (name === 'compact') {
    document.querySelectorAll('.tab-btn')[0].classList.add('active');
    document.getElementById('tab-compact').style.display = 'block';
  } else {
    document.querySelectorAll('.tab-btn')[1].classList.add('active');
    document.getElementById('tab-minimal').style.display = 'block';
  }
}

function filterSplit(tablePrefix, split, btn) {
  const container = btn.parentElement;
  container.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  const rows = document.querySelectorAll('#table-' + tablePrefix + ' tbody tr');
  rows.forEach(r => {
    const rowSplit = r.getAttribute('data-split');
    if (split === 'ALL' || rowSplit === split) {
      r.classList.remove('hidden-row');
    } else {
      r.classList.add('hidden-row');
    }
  });
}

function searchTable(tablePrefix, text) {
  const query = text.toLowerCase().trim();
  const rows = document.querySelectorAll('#table-' + tablePrefix + ' tbody tr');
  rows.forEach(r => {
    if (!query) {
      r.style.display = '';
      return;
    }
    const content = r.textContent.toLowerCase();
    if (content.includes(query)) {
      r.style.display = '';
    } else {
      r.style.display = 'none';
    }
  });
}
</script>

</body>
</html>
""")

    out_file = root / "docs/reference/reports/MAU-TRAIN-TEST-COMPACT-MINIMAL.html"
    out_file.write_text("\n".join(html_parts), encoding="utf-8")
    print(f"Đã tạo thành công tệp HTML tại: {out_file}")

    # Copy to training_runs for convenience
    copy_path = root / "AI/Qweun_sft_version/training_runs/MAU-TRAIN-TEST-COMPACT-MINIMAL.html"
    copy_path.write_text("\n".join(html_parts), encoding="utf-8")
    print(f"Đã sao chép vào thư mục training_runs: {copy_path}")


if __name__ == "__main__":
    build_html()
