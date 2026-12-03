"""
build_test_comparison_html.py
Biên dịch kết quả kiểm thử (Test) của hai phiên bản SFT (Compact50 và Minimal100) so với Base.
In NGUYÊN VĂN câu trả lời thô (raw output) của AI (kể cả lỗi cú pháp, lặp từ, cắt token) vào bảng HTML.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional


def esc(text: Any) -> str:
    """Escape HTML an toàn."""
    if text is None:
        return ""
    return html.escape(str(text))


def format_json_pretty(raw: str) -> str:
    """Cố gắng format JSON cho dễ đọc; nếu lỗi parse thì giữ nguyên văn raw."""
    try:
        parsed = json.loads(raw)
        return html.escape(json.dumps(parsed, ensure_ascii=False, indent=2))
    except Exception:
        return html.escape(raw)


def build_test_comparison_html() -> None:
    root = Path(__file__).resolve().parents[1]

    # --- ĐỢT 1: COMPACT SFT ---
    compact_candidates_path = root / "AI/Qweun_sft_version/datasets/compact_quiz_seed50_v3_20261030/candidates.jsonl"
    compact_eval_path = root / "AI/Qweun_sft_version/training_runs/compact_seed50_base_sft_20261030/returned/automatic_evaluation.json"

    compact_candidates = [
        json.loads(line) for line in compact_candidates_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    compact_test_specs = {c["id"]: c for c in compact_candidates if c.get("split") == "test"}
    compact_eval: Dict[str, Any] = json.loads(compact_eval_path.read_text(encoding="utf-8"))

    compact_base_results = {r["id"]: r for r in compact_eval.get("base", {}).get("results", [])}
    compact_sft_results = {r["id"]: r for r in compact_eval.get("sft", {}).get("results", [])}

    # --- ĐỢT 2: MINIMAL100 SFT ---
    minimal_samples_path = root / "AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031/samples.jsonl"
    minimal_eval_path = root / "AI/Qweun_sft_version/training_runs/minimal100_base_sft_20261031/returned/automatic_evaluation.json"
    minimal_reviews_path = root / "AI/Qweun_sft_version/training_runs/minimal100_base_sft_20261031/semantic_review.json"

    minimal_samples = [
        json.loads(line) for line in minimal_samples_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    minimal_test_specs = {s["id"]: s for s in minimal_samples if s.get("split") == "test"}
    minimal_eval: Dict[str, Any] = json.loads(minimal_eval_path.read_text(encoding="utf-8"))
    minimal_reviews: List[Dict[str, Any]] = json.loads(minimal_reviews_path.read_text(encoding="utf-8"))

    min_rev_map: Dict[tuple[str, str], str] = {}
    for r in minimal_reviews:
        min_rev_map[(r.get("id", ""), r.get("variant", ""))] = f"[{r.get('verdict', '')}] {r.get('note', '')}"

    minimal_base_results = {r["id"]: r for r in minimal_eval.get("base", {}).get("results", [])}
    minimal_sft_results = {r["id"]: r for r in minimal_eval.get("sft", {}).get("results", [])}

    html_parts = [
        """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BKQuiz — Kết Quả Kiểm Thử Thực Tế: Base vs. SFT (In Nguyên Văn Câu Trả Lời Của AI)</title>
<style>
  :root {
    --primary: #2563eb;
    --primary-light: #eff6ff;
    --success: #16a34a;
    --success-light: #f0fdf4;
    --danger: #dc2626;
    --danger-light: #fef2f2;
    --warning: #d97706;
    --warning-light: #fffbeb;
    --border: #e2e8f0;
    --text: #0f172a;
    --text-muted: #64748b;
    --bg: #f8fafc;
    --card: #ffffff;
    --raw-bg: #1e293b;
    --raw-text: #f1f5f9;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--text);
    background-color: var(--bg);
    line-height: 1.5;
    padding: 24px;
  }
  .header {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  }
  .header h1 { font-size: 24px; font-weight: 800; color: #0f172a; margin-bottom: 8px; }
  .header p { color: var(--text-muted); font-size: 14px; }
  .notice {
    background: #eff6ff;
    border-left: 4px solid var(--primary);
    padding: 12px 16px;
    border-radius: 4px;
    margin-top: 14px;
    font-size: 13px;
    color: #1e3a8a;
  }

  .stats-summary {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 16px;
    margin-top: 16px;
  }
  .stat-box {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
  }
  .stat-box h3 { font-size: 13px; text-transform: uppercase; color: var(--text-muted); font-weight: 700; margin-bottom: 4px; }
  .stat-box .metric { font-size: 20px; font-weight: 800; color: #1e40af; }
  .stat-box .desc { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

  /* Navigation Tabs */
  .nav-tabs {
    display: flex;
    gap: 8px;
    margin: 24px 0 16px 0;
    border-bottom: 2px solid var(--border);
  }
  .nav-tab-btn {
    padding: 12px 24px;
    border: none;
    background: none;
    font-size: 15px;
    font-weight: 700;
    color: var(--text-muted);
    cursor: pointer;
    border-bottom: 3px solid transparent;
    margin-bottom: -2px;
    transition: all 0.2s;
  }
  .nav-tab-btn.active {
    color: var(--primary);
    border-bottom-color: var(--primary);
    background: #ffffff;
    border-radius: 8px 8px 0 0;
  }

  /* Toolbar */
  .toolbar {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    justify-content: space-between;
    align-items: center;
  }
  .filter-btns { display: flex; gap: 8px; }
  .filter-btn {
    padding: 6px 14px;
    border: 1px solid var(--border);
    background: #ffffff;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  .filter-btn.active {
    background: var(--primary);
    color: #ffffff;
    border-color: var(--primary);
  }
  .search-input {
    padding: 6px 14px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 13px;
    width: 280px;
  }

  /* Table styling */
  .table-wrapper {
    background: var(--card);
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
  }
  th {
    background: #f1f5f9;
    padding: 14px 16px;
    font-weight: 700;
    color: #334155;
    border-bottom: 2px solid var(--border);
    text-align: left;
    white-space: nowrap;
    position: sticky;
    top: 0;
    z-index: 10;
  }
  td {
    padding: 16px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  tr:nth-child(even) { background-color: #fafbfc; }
  tr:hover { background-color: #f1f5f9; }

  /* Badges */
  .badge {
    display: inline-block;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.3px;
  }
  .badge-success { background: var(--success-light); color: var(--success); border: 1px solid #bbf7d0; }
  .badge-danger { background: var(--danger-light); color: var(--danger); border: 1px solid #fecaca; }
  .badge-warning { background: var(--warning-light); color: var(--warning); border: 1px solid #fed7aa; }
  .badge-gray { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }

  /* Info containers */
  .info-meta { font-size: 12px; color: var(--text-muted); margin-bottom: 4px; }
  .goal-title { font-weight: 700; color: #1e3a8a; margin-bottom: 6px; font-size: 13px; }
  .context-pre {
    max-height: 140px;
    overflow-y: auto;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 10px;
    font-size: 12px;
    color: #334155;
    white-space: pre-wrap;
    word-break: break-word;
    font-family: inherit;
  }

  /* Target box */
  .target-box {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 6px;
    padding: 10px;
    font-size: 12px;
  }
  .target-box b { color: #166534; display: block; margin-bottom: 4px; }
  .target-opt { margin-left: 12px; margin-bottom: 2px; }
  .target-opt-correct { font-weight: 700; color: #15803d; }

  /* Raw Output Box */
  .raw-output-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    margin-bottom: 12px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  }
  .raw-output-card.fail {
    border-color: #fca5a5;
    background: #fffcfc;
  }
  .raw-output-card.pass {
    border-color: #86efac;
    background: #fcfdfc;
  }
  .raw-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    padding-bottom: 6px;
    border-bottom: 1px dashed var(--border);
  }
  .raw-header .title { font-weight: 800; font-size: 13px; }
  .raw-header .metrics { font-size: 11px; color: var(--text-muted); }
  .raw-code {
    background: var(--raw-bg);
    color: var(--raw-text);
    padding: 10px 12px;
    border-radius: 6px;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 11.5px;
    line-height: 1.45;
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 220px;
    overflow-y: auto;
  }
  .raw-error {
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: #991b1b;
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 11px;
    margin-top: 6px;
    font-family: "Cascadia Code", "Consolas", monospace;
    white-space: pre-wrap;
  }
  .review-note {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    color: #334155;
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 11.5px;
    margin-top: 6px;
  }
  .review-note b { color: #0f172a; }
</style>
</head>
<body>

<div class="header">
  <h1>BKQuiz — Kết Quả Kiểm Thử Thực Tế (Raw Outputs)</h1>
  <p>Đối chiếu chi tiết từng câu hỏi kiểm thử giữa <b>Qwen3-1.7B Base</b> và <b>Mô hình sau SFT</b>. Toàn bộ câu trả lời của AI được <b>in nguyên văn 100%</b>, bao gồm cả các lỗi cú pháp, lặp từ, hoặc bị cắt token.</p>
  <div class="notice">
    💡 <b>Ghi chú về kiểm thử khách quan:</b> Cả Base và SFT đều chạy trên cùng các input giữ riêng, cùng greedy decoding, không dùng grammar sửa lỗi, không retry. Bất kỳ lỗi cú pháp hoặc phương án trùng nhau nào đều được giữ nguyên văn để đánh giá đúng năng lực thực tế.
  </div>

  <div class="stats-summary">
    <div class="stat-box">
      <h3>Đợt 1: Compact SFT Pilot</h3>
      <div class="metric">5 mẫu kiểm thử</div>
      <div class="desc">JSON hợp lệ: Base 5/5 (100%) vs SFT 4/5 (80%)<br>Đạt Compact Codec: Base 3/5 vs SFT 2/5</div>
    </div>
    <div class="stat-box">
      <h3>Đợt 2: Minimal100 SFT</h3>
      <div class="metric">30 mẫu kiểm thử</div>
      <div class="desc">JSON hợp lệ: Base 20/30 (66.7%) vs SFT 28/30 (93.3%)<br>Đạt Minimal Contract: Base 13/30 vs SFT 11/30</div>
    </div>
    <div class="stat-box">
      <h3>Chế độ sinh</h3>
      <div class="metric">Raw Greedy Decoding</div>
      <div class="desc">Không sửa JSON, không grammar can thiệp, không retry</div>
    </div>
  </div>
</div>

<div class="nav-tabs">
  <button class="nav-tab-btn active" onclick="switchNavTab('compact')">Đợt 1: Compact SFT Pilot (5 mẫu)</button>
  <button class="nav-tab-btn" onclick="switchNavTab('minimal')">Đợt 2: Minimal100 SFT (30 mẫu)</button>
</div>

<!-- ========================= COMPACT SFT TEST RUN ========================= -->
<div id="section-compact" class="section-content">
  <div class="toolbar">
    <div class="filter-btns">
      <span>Lọc:</span>
      <button class="filter-btn active" onclick="filterResults('compact', 'ALL', this)">Tất cả (5)</button>
      <button class="filter-btn" onclick="filterResults('compact', 'SFT_PASS', this)">SFT Đạt (2)</button>
      <button class="filter-btn" onclick="filterResults('compact', 'SFT_FAIL', this)">SFT Lỗi (3)</button>
    </div>
    <input type="text" class="search-input" placeholder="Tìm kiếm theo ID hoặc từ khóa..." oninput="searchInTable('compact', this.value)">
  </div>

  <div class="table-wrapper">
    <table id="table-compact">
      <thead>
        <tr>
          <th style="width: 80px;">STT / ID</th>
          <th style="width: 280px;">Ngữ cảnh nguồn & Mục tiêu</th>
          <th style="width: 250px;">Đáp án chuẩn (Target)</th>
          <th style="width: 440px;">Kết quả Base Model (Nguyên văn)</th>
          <th style="width: 440px;">Kết quả Compact SFT (Nguyên văn)</th>
        </tr>
      </thead>
      <tbody>
"""
    ]

    # Render Compact Test Rows
    for i, (cid, spec) in enumerate(compact_test_specs.items(), start=1):
        b_res = compact_base_results.get(cid, {})
        s_res = compact_sft_results.get(cid, {})

        b_pass = b_res.get("compact_valid", False)
        s_pass = s_res.get("compact_valid", False)

        b_raw = b_res.get("raw", "")
        s_raw = s_res.get("raw", "")

        b_err = b_res.get("error")
        s_err = s_res.get("error")

        b_status_badge = '<span class="badge badge-success">✓ ĐẠT COMPACT</span>' if b_pass else '<span class="badge badge-danger">✗ LỖI CODEC</span>'
        s_status_badge = '<span class="badge badge-success">✓ ĐẠT COMPACT</span>' if s_pass else '<span class="badge badge-danger">✗ LỖI CODEC</span>'

        filter_status = "SFT_PASS" if s_pass else "SFT_FAIL"

        # Context & Goal
        course = spec.get("course", "")
        group = spec.get("source_group", "") or spec.get("group", "")
        goal = spec.get("learning_goal", "") or spec.get("goal", "")
        evidence_list = spec.get("evidence", [])
        evidence_text = "\n".join(f"[{e.get('id', '')}] {e.get('quote', '')}" for e in evidence_list)

        # Target formatting
        target = spec.get("target", {})
        if target.get("status") == "INSUFFICIENT_EVIDENCE":
            target_html = f"""
            <div class="target-box" style="background: #fff7ed; border-color: #ffedd5;">
              <b style="color: #c2410c;">TỪ CHỐI / THIẾU DỮ KIỆN (NULL)</b>
              <div style="font-size: 11px; color: #7c2d12;">{esc(target.get("reason", ""))}</div>
            </div>
            """
        else:
            q = target.get("questions", [{}])[0]
            opts = q.get("options", [])
            ans_idx = q.get("answer_index", 0)
            opt_lines = "".join(
                f'<div class="target-opt {"target-opt-correct" if j == ans_idx else ""}">'
                f'{"✓ " if j == ans_idx else "• "}{esc(opt)}</div>'
                for j, opt in enumerate(opts)
            )
            target_html = f"""
            <div class="target-box">
              <b>{esc(q.get("stem", ""))}</b>
              {opt_lines}
            </div>
            """

        row_html = f"""
        <tr data-status="{filter_status}">
          <td>
            <b style="font-size: 14px;">#{i}</b><br>
            <span style="font-family: monospace; font-size: 12px; font-weight: 700;">{cid}</span><br>
            <span class="badge badge-gray">{esc(course)}</span>
          </td>
          <td>
            <div class="info-meta">Chủ đề: <b>{esc(group)}</b></div>
            <div class="goal-title">{esc(goal)}</div>
            <div class="context-pre">{esc(evidence_text)}</div>
          </td>
          <td>{target_html}</td>
          <td>
            <div class="raw-output-card {'pass' if b_pass else 'fail'}">
              <div class="raw-header">
                <span class="title">Base Qwen3-1.7B</span>
                <span class="metrics">{b_res.get('seconds', 0):.2f}s · {b_res.get('new_tokens', 0)} tok</span>
              </div>
              <div style="margin-bottom: 6px;">Trạng thái: {b_status_badge}</div>
              <pre class="raw-code">{esc(b_raw)}</pre>
              {f'<div class="raw-error"><b>Lỗi Codec:</b> {esc(b_err)}</div>' if b_err else ''}
            </div>
          </td>
          <td>
            <div class="raw-output-card {'pass' if s_pass else 'fail'}">
              <div class="raw-header">
                <span class="title">Compact SFT Pilot</span>
                <span class="metrics">{s_res.get('seconds', 0):.2f}s · {s_res.get('new_tokens', 0)} tok</span>
              </div>
              <div style="margin-bottom: 6px;">Trạng thái: {s_status_badge}</div>
              <pre class="raw-code">{esc(s_raw)}</pre>
              {f'<div class="raw-error"><b>Lỗi Codec:</b> {esc(s_err)}</div>' if s_err else ''}
            </div>
          </td>
        </tr>
        """
        html_parts.append(row_html)

    html_parts.append("""
      </tbody>
    </table>
  </div>
</div>

<!-- ========================= MINIMAL100 SFT TEST RUN ========================= -->
<div id="section-minimal" class="section-content" style="display: none;">
  <div class="toolbar">
    <div class="filter-btns">
      <span>Lọc:</span>
      <button class="filter-btn active" onclick="filterResults('minimal', 'ALL', this)">Tất cả (30)</button>
      <button class="filter-btn" onclick="filterResults('minimal', 'SFT_PASS', this)">SFT Đạt Hợp Đồng (11)</button>
      <button class="filter-btn" onclick="filterResults('minimal', 'SFT_FAIL', this)">SFT Lỗi Hợp Đồng (19)</button>
      <button class="filter-btn" onclick="filterResults('minimal', 'REFUSAL_CASE', this)">Nhóm Thiếu Dữ Kiện (6)</button>
    </div>
    <input type="text" class="search-input" placeholder="Tìm kiếm theo ID hoặc từ khóa..." oninput="searchInTable('minimal', this.value)">
  </div>

  <div class="table-wrapper">
    <table id="table-minimal">
      <thead>
        <tr>
          <th style="width: 80px;">STT / ID</th>
          <th style="width: 280px;">Ngữ cảnh nguồn & Mục tiêu</th>
          <th style="width: 250px;">Đáp án chuẩn (Target)</th>
          <th style="width: 440px;">Kết quả Base Model (Nguyên văn)</th>
          <th style="width: 440px;">Kết quả Minimal100 SFT (Nguyên văn)</th>
        </tr>
      </thead>
      <tbody>
""")

    # Render Minimal Test Rows (30 samples: MQ100-071 to MQ100-100)
    for i, (mid, spec) in enumerate(minimal_test_specs.items(), start=1):
        b_res = minimal_base_results.get(mid, {})
        s_res = minimal_sft_results.get(mid, {})

        b_pass = b_res.get("contract_valid", False)
        s_pass = s_res.get("contract_valid", False)

        b_raw = b_res.get("raw", "")
        s_raw = s_res.get("raw", "")

        b_err = b_res.get("error")
        s_err = s_res.get("error")

        b_rev = min_rev_map.get((mid, "base"), "")
        s_rev = min_rev_map.get((mid, "sft"), "")

        is_refusal = spec.get("target") is None

        b_badge = '<span class="badge badge-success">✓ ĐẠT MINIMAL</span>' if b_pass else '<span class="badge badge-danger">✗ LỖI HỢP ĐỒNG</span>'
        s_badge = '<span class="badge badge-success">✓ ĐẠT MINIMAL</span>' if s_pass else '<span class="badge badge-danger">✗ LỖI HỢP ĐỒNG</span>'

        filter_status = "REFUSAL_CASE" if is_refusal else ("SFT_PASS" if s_pass else "SFT_FAIL")

        # Context & Goal
        course = spec.get("course", "")
        group = spec.get("group", "")
        pages = ", ".join(str(p) for p in spec.get("pages", []))
        goal = spec.get("goal", "")
        src_text = spec.get("source_text", "") or spec.get("input_text", "")

        # Target formatting
        target = spec.get("target")
        if target is None:
            target_html = """
            <div class="target-box" style="background: #fff7ed; border-color: #ffedd5;">
              <b style="color: #c2410c;">TỪ CHỐI / THIẾU DỮ KIỆN (NULL)</b>
              <div style="font-size: 11px; color: #7c2d12;">Kỳ vọng mô hình xuất chính xác chuỗi: <code>null</code></div>
            </div>
            """
        else:
            q_text = target.get("question", "")
            ans = target.get("answer", "")
            distractors = target.get("distractors", [])
            opt_lines = (
                f'<div class="target-opt target-opt-correct">✓ {esc(ans)}</div>'
                + "".join(f'<div class="target-opt">• {esc(d)}</div>' for d in distractors)
            )
            target_html = f"""
            <div class="target-box">
              <b>{esc(q_text)}</b>
              {opt_lines}
            </div>
            """

        row_html = f"""
        <tr data-status="{filter_status}">
          <td>
            <b style="font-size: 14px;">#{i}</b><br>
            <span style="font-family: monospace; font-size: 12px; font-weight: 700;">{mid}</span><br>
            <span class="badge badge-gray">{esc(course)}</span><br>
            <span style="font-size: 10px; color: var(--text-muted);">Trang {esc(pages)}</span>
          </td>
          <td>
            <div class="info-meta">Chủ đề: <b>{esc(group)}</b></div>
            <div class="goal-title">{esc(goal)}</div>
            <div class="context-pre">{esc(src_text)}</div>
          </td>
          <td>{target_html}</td>
          <td>
            <div class="raw-output-card {'pass' if b_pass else 'fail'}">
              <div class="raw-header">
                <span class="title">Base Qwen3-1.7B</span>
                <span class="metrics">{b_res.get('seconds', 0):.2f}s · {b_res.get('new_tokens', 0)} tok</span>
              </div>
              <div style="margin-bottom: 6px;">Trạng thái: {b_badge}</div>
              <pre class="raw-code">{esc(b_raw)}</pre>
              {f'<div class="raw-error"><b>Lỗi Parser/Schema:</b> {esc(b_err)}</div>' if b_err else ''}
              {f'<div class="review-note"><b>Đánh giá:</b> {esc(b_rev)}</div>' if b_rev else ''}
            </div>
          </td>
          <td>
            <div class="raw-output-card {'pass' if s_pass else 'fail'}">
              <div class="raw-header">
                <span class="title">Minimal100 SFT</span>
                <span class="metrics">{s_res.get('seconds', 0):.2f}s · {s_res.get('new_tokens', 0)} tok</span>
              </div>
              <div style="margin-bottom: 6px;">Trạng thái: {s_badge}</div>
              <pre class="raw-code">{esc(s_raw)}</pre>
              {f'<div class="raw-error"><b>Lỗi Parser/Schema:</b> {esc(s_err)}</div>' if s_err else ''}
              {f'<div class="review-note"><b>Đánh giá:</b> {esc(s_rev)}</div>' if s_rev else ''}
            </div>
          </td>
        </tr>
        """
        html_parts.append(row_html)

    html_parts.append("""
      </tbody>
    </table>
  </div>
</div>

<script>
function switchNavTab(tab) {
  document.querySelectorAll('.nav-tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.section-content').forEach(s => s.style.display = 'none');
  if (tab === 'compact') {
    document.querySelectorAll('.nav-tab-btn')[0].classList.add('active');
    document.getElementById('section-compact').style.display = 'block';
  } else {
    document.querySelectorAll('.nav-tab-btn')[1].classList.add('active');
    document.getElementById('section-minimal').style.display = 'block';
  }
}

function filterResults(prefix, filter, btn) {
  const container = btn.parentElement;
  container.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  const rows = document.querySelectorAll('#table-' + prefix + ' tbody tr');
  rows.forEach(r => {
    const status = r.getAttribute('data-status');
    if (filter === 'ALL' || status === filter) {
      r.style.display = '';
    } else {
      r.style.display = 'none';
    }
  });
}

function searchInTable(prefix, query) {
  const q = query.toLowerCase().trim();
  const rows = document.querySelectorAll('#table-' + prefix + ' tbody tr');
  rows.forEach(r => {
    if (!q) {
      r.style.display = '';
      return;
    }
    const text = r.textContent.toLowerCase();
    if (text.includes(q)) {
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

    out_file = root / "docs/reference/reports/KET-QUA-TEST-HAI-PHIEN-BAN-SFT-VS-BASE.html"
    out_file.write_text("\n".join(html_parts), encoding="utf-8")
    print(f"Đã tạo thành công file: {out_file}")

    copy_file = root / "AI/Qweun_sft_version/training_runs/KET-QUA-TEST-HAI-PHIEN-BAN-SFT-VS-BASE.html"
    copy_file.write_text("\n".join(html_parts), encoding="utf-8")
    print(f"Đã sao chép vào: {copy_file}")


if __name__ == "__main__":
    build_test_comparison_html()
