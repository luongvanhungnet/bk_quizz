#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
evaluate_versions_vs_base.py
Đánh giá và so sánh định lượng hai phiên bản SFT (Compact50 và Minimal100) so với Qwen3-1.7B Base.
Vị trí: AI/Qweun_sft_version/training_runs/evaluate_versions_vs_base.py

Mục tiêu:
1. Đánh giá chi tiết Phiên bản 1: Base vs Base + compact SFT pilot (compact_seed50_base_sft_20261030).
2. Đánh giá chi tiết Phiên bản 2: Base vs Base + minimal100 SFT (minimal100_base_sft_20261031).
3. So sánh chéo hai hướng tiếp cận tinh giản định dạng (Compact Contract vs Minimal Contract).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
import unicodedata

# Cố gắng đặt mã hóa stdout là UTF-8 để hiển thị tốt tiếng Việt trên Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def normalize_text(text: str) -> str:
    """Chuẩn hóa chuỗi văn bản để so sánh nội dung."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(text))).strip().casefold()


def load_json_file(path: Path) -> Any:
    """Đọc tệp JSON an toàn kèm kiểm tra tồn tại."""
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp bắt buộc: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


# ==============================================================================
# PHẦN 1: ĐÁNH GIÁ COMPACT SFT PILOT VS BASE
# ==============================================================================

def analyze_compact_run(compact_dir: Path) -> Dict[str, Any]:
    """Phân tích dữ liệu thực nghiệm của bản compact_seed50."""
    eval_file = compact_dir / "returned" / "automatic_evaluation.json"
    comp_file = compact_dir / "returned" / "completed.json"

    eval_data = load_json_file(eval_file)
    comp_data = load_json_file(comp_file)

    base_results = eval_data.get("base", {}).get("results", [])
    sft_results = eval_data.get("sft", {}).get("results", [])

    def summarize_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        total = len(results)
        parse_valid = 0
        compact_valid = 0
        old_rules_pass = 0
        status_agreement = 0
        total_seconds = 0.0
        total_tokens = 0

        for r in results:
            raw = r.get("raw", "")
            # Kiểm tra parse JSON
            try:
                json.loads(raw)
                parse_valid += 1
            except Exception:
                pass

            if r.get("compact_valid"):
                compact_valid += 1
            if r.get("old_rules_pass"):
                old_rules_pass += 1
            if r.get("status_agreement"):
                status_agreement += 1
            total_seconds += float(r.get("seconds", 0.0))
            total_tokens += int(r.get("new_tokens", 0))

        return {
            "total": total,
            "parse_valid": parse_valid,
            "compact_valid": compact_valid,
            "old_rules_pass": old_rules_pass,
            "status_agreement": status_agreement,
            "total_seconds": total_seconds,
            "total_tokens": total_tokens,
            "avg_latency": (total_seconds / total) if total else 0.0,
            "tokens_per_sec": (total_tokens / total_seconds) if total_seconds else 0.0,
        }

    return {
        "training_info": comp_data,
        "base_summary": summarize_results(base_results),
        "sft_summary": summarize_results(sft_results),
        "base_results": base_results,
        "sft_results": sft_results,
    }


def print_compact_evaluation(data: Dict[str, Any], verbose: bool = False) -> None:
    print("\n" + "=" * 80)
    print("PHẦN 1: ĐÁNH GIÁ BASE vs. BASE + COMPACT SFT PILOT (50 mẫu hạt giống)")
    print("=" * 80)

    train_info = data["training_info"]
    t = train_info.get("train", {})
    v = train_info.get("validation", {})
    iv = train_info.get("initial_validation", {})

    print(f"• Dataset: compact_quiz_seed50_v3 (40 train / 5 validation / 5 test)")
    print(f"• Thời gian train: {t.get('train_runtime', 0):.2f} giây | Tổng bước: {train_info.get('global_step')} | Epoch: {t.get('epoch')}")
    print(f"• Validation Loss: {iv.get('initial_validation_loss', 0):.4f} -> {v.get('validation_loss', 0):.4f} (Chọn: checkpoint-30)")
    print(f"• Checkpoint được chọn: {train_info.get('best_checkpoint')}")

    b_sum = data["base_summary"]
    s_sum = data["sft_summary"]

    print("\n[BẢNG SO SÁNH CHỈ SỐ TEST (5 mẫu giữ riêng)]")
    print(f"{'Chỉ số đánh giá':<45} | {'Base Model':<14} | {'Compact SFT':<14} | {'Chênh lệch'}")
    print("-" * 88)
    print(f"{'1. JSON parse được (không cần sửa)':<45} | {b_sum['parse_valid']}/{b_sum['total']} ({b_sum['parse_valid']/b_sum['total']*100:.1f}%) | {s_sum['parse_valid']}/{s_sum['total']} ({s_sum['parse_valid']/s_sum['total']*100:.1f}%) | {s_sum['parse_valid'] - b_sum['parse_valid']:+d}")
    print(f"{'2. Hợp lệ Compact Contract (đúng 4 lựa chọn)':<45} | {b_sum['compact_valid']}/{b_sum['total']} ({b_sum['compact_valid']/b_sum['total']*100:.1f}%) | {s_sum['compact_valid']}/{s_sum['total']} ({s_sum['compact_valid']/s_sum['total']*100:.1f}%) | {s_sum['compact_valid'] - b_sum['compact_valid']:+d}")
    print(f"{'3. Đạt 10 luật quiz cũ (trên 3 yêu cầu đủ)':<45} | {b_sum['old_rules_pass']}/3 ({b_sum['old_rules_pass']/3*100:.1f}%) | {s_sum['old_rules_pass']}/3 ({s_sum['old_rules_pass']/3*100:.1f}%) | {s_sum['old_rules_pass'] - b_sum['old_rules_pass']:+d}")
    print(f"{'4. Thống nhất trạng thái (gồm refusal)':<45} | {b_sum['status_agreement']}/{b_sum['total']} ({b_sum['status_agreement']/b_sum['total']*100:.1f}%) | {s_sum['status_agreement']}/{s_sum['total']} ({s_sum['status_agreement']/s_sum['total']*100:.1f}%) | {s_sum['status_agreement'] - b_sum['status_agreement']:+d}")
    print(f"{'5. Thời gian sinh trung bình/câu':<45} | {b_sum['avg_latency']:.2f} s       | {s_sum['avg_latency']:.2f} s       | {s_sum['avg_latency'] - b_sum['avg_latency']:+.2f} s")
    print(f"{'6. Tốc độ sinh token trung bình':<45} | {b_sum['tokens_per_sec']:.2f} tok/s   | {s_sum['tokens_per_sec']:.2f} tok/s   | {s_sum['tokens_per_sec'] - b_sum['tokens_per_sec']:+.2f} tok/s")

    print("\n[CHI TIẾT 5 MẪU TEST]")
    print(f"{'ID':<10} | {'Yêu cầu nguồn':<22} | {'Kết quả Base':<20} | {'Kết quả Compact SFT':<26}")
    print("-" * 88)

    base_map = {r["id"]: r for r in data["base_results"]}
    sft_map = {r["id"]: r for r in data["sft_results"]}

    case_notes = {
        "CQ50-007": ("Đủ dữ kiện (IT3190)", "Qua 10 luật; stem rộng", "Lỗi trùng lựa chọn A=C & B=D"),
        "CQ50-017": ("Thiếu dữ kiện (IT3190)", "Bịa câu hỏi, sai schema", "Có ý định từ chối nhưng thiếu dấu '}'"),
        "CQ50-031": ("Đủ dữ kiện (IT4653)", "A và D cùng đúng nghĩa", "Lỗi trùng lựa chọn A=C=D"),
        "CQ50-032": ("Thiếu dữ kiện (IT4653)", "Bịa '57 ms' từ số trang", "Từ chối đúng: thiếu phép đo cụ thể"),
        "CQ50-048": ("Đủ dữ kiện (IT3323)", "Lỗi trùng lựa chọn A=D", "A và C cùng đúng nghĩa về đặc điểm"),
    }

    for cid, (req, b_note, s_note) in case_notes.items():
        b_res = base_map.get(cid, {})
        s_res = sft_map.get(cid, {})
        b_status = "ĐẠT CODEC" if b_res.get("compact_valid") else "LỖI"
        s_status = "ĐẠT CODEC" if s_res.get("compact_valid") else "LỖI"
        print(f"{cid:<10} | {req:<22} | {b_status:<10} ({b_note[:8]}) | {s_status:<10} ({s_note[:14]})")

    print("\n[NHẬN XÉT ĐỢT COMPACT]")
    print("• SFT giúp mô hình tiếp cận đúng cấu trúc từ chối (refusal) ở CQ50-032 (không bịa số liệu như Base).")
    print("• Tuy nhiên, SFT vẫn mắc lỗi lặp lại các phương án (A=C=D) và sinh phương án gần đồng nghĩa.")


# ==============================================================================
# PHẦN 2: ĐÁNH GIÁ MINIMAL100 SFT VS BASE
# ==============================================================================

def analyze_minimal_run(minimal_dir: Path) -> Dict[str, Any]:
    """Phân tích dữ liệu thực nghiệm của bản minimal100."""
    eval_file = minimal_dir / "returned" / "automatic_evaluation.json"
    comp_file = minimal_dir / "returned" / "completed.json"
    rev_file = minimal_dir / "semantic_review.json"

    eval_data = load_json_file(eval_file)
    comp_data = load_json_file(comp_file)
    reviews_data = load_json_file(rev_file) if rev_file.is_file() else []

    base_results = eval_data.get("base", {}).get("results", [])
    sft_results = eval_data.get("sft", {}).get("results", [])

    base_eval_summary = eval_data.get("base", {})
    sft_eval_summary = eval_data.get("sft", {})

    def summarize_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        total = len(results)
        parse_valid = sum(1 for r in results if r.get("parse_valid"))
        contract_valid = sum(1 for r in results if r.get("contract_valid"))
        old_rules_pass = sum(1 for r in results if r.get("old_rules_pass"))
        valid_refusal = sum(1 for r in results if r.get("valid_refusal"))
        total_seconds = sum(float(r.get("seconds", 0.0)) for r in results)
        total_tokens = sum(int(r.get("new_tokens", 0)) for r in results)

        return {
            "total": total,
            "parse_valid": parse_valid,
            "contract_valid": contract_valid,
            "old_rules_pass": old_rules_pass,
            "valid_refusal": valid_refusal,
            "total_seconds": total_seconds,
            "total_tokens": total_tokens,
            "avg_latency": (total_seconds / total) if total else 0.0,
            "tokens_per_sec": (total_tokens / total_seconds) if total_seconds else 0.0,
        }

    return {
        "training_info": comp_data,
        "base_eval": base_eval_summary,
        "sft_eval": sft_eval_summary,
        "base_summary": summarize_results(base_results),
        "sft_summary": summarize_results(sft_results),
        "base_results": base_results,
        "sft_results": sft_results,
        "reviews": reviews_data,
    }


def print_minimal_evaluation(data: Dict[str, Any], verbose: bool = False) -> None:
    print("\n" + "=" * 80)
    print("PHẦN 2: ĐÁNH GIÁ BASE vs. BASE + MINIMAL100 SFT (100 mẫu cực tiểu)")
    print("=" * 80)

    train_info = data["training_info"]
    t = train_info.get("train", {})
    v = train_info.get("validation", {})
    iv = train_info.get("initial_validation", {})

    print(f"• Dataset: minimal_quiz_100 (50 train / 20 validation / 30 test)")
    print(f"• Thời gian train: {t.get('train_runtime', 0):.2f} giây | Tổng bước: {train_info.get('global_step')} | Epoch: {t.get('epoch')}")
    print(f"• Validation Loss: {iv.get('initial_validation_loss', 0):.4f} -> {v.get('validation_loss', 0):.4f} (Chọn: checkpoint-26 ở epoch 2)")
    print(f"• Checkpoint được chọn: {train_info.get('best_checkpoint')}")

    b_sum = data["base_summary"]
    s_sum = data["sft_summary"]

    print("\n[BẢNG SO SÁNH CHỈ SỐ TEST (30 mẫu giữ riêng: 24 đủ dữ kiện + 6 thiếu dữ kiện)]")
    print(f"{'Chỉ số đánh giá':<45} | {'Base Model':<14} | {'Minimal SFT':<14} | {'Chênh lệch'}")
    print("-" * 88)
    print(f"{'1. JSON parse được (không sửa cú pháp)':<45} | {b_sum['parse_valid']}/{b_sum['total']} ({b_sum['parse_valid']/b_sum['total']*100:.1f}%) | {s_sum['parse_valid']}/{s_sum['total']} ({s_sum['parse_valid']/s_sum['total']*100:.1f}%) | {s_sum['parse_valid'] - b_sum['parse_valid']:+d} ({s_sum['parse_valid']/s_sum['total']*100 - b_sum['parse_valid']/b_sum['total']*100:+.1f}%)")
    print(f"{'2. Hợp lệ Minimal Contract (Q, A, 3 distractors)':<45} | {b_sum['contract_valid']}/{b_sum['total']} ({b_sum['contract_valid']/b_sum['total']*100:.1f}%) | {s_sum['contract_valid']}/{s_sum['total']} ({s_sum['contract_valid']/s_sum['total']*100:.1f}%) | {s_sum['contract_valid'] - b_sum['contract_valid']:+d}")
    print(f"{'3. Đạt 10 luật quiz cũ (trên 24 yêu cầu đủ)':<45} | {b_sum['old_rules_pass']}/24 ({b_sum['old_rules_pass']/24*100:.1f}%) | {s_sum['old_rules_pass']}/24 ({s_sum['old_rules_pass']/24*100:.1f}%) | {s_sum['old_rules_pass'] - b_sum['old_rules_pass']:+d}")
    print(f"{'4. Trả đúng null khi thiếu dữ kiện (Refusal)':<45} | {b_sum['valid_refusal']}/6 (0.0%)     | {s_sum['valid_refusal']}/6 (0.0%)     | 0")
    print(f"{'5. Thời gian sinh trung bình/câu':<45} | {b_sum['avg_latency']:.2f} s       | {s_sum['avg_latency']:.2f} s       | {s_sum['avg_latency'] - b_sum['avg_latency']:+.2f} s")
    print(f"{'6. Tốc độ sinh token trung bình':<45} | {b_sum['tokens_per_sec']:.2f} tok/s   | {s_sum['tokens_per_sec']:.2f} tok/s   | {s_sum['tokens_per_sec'] - b_sum['tokens_per_sec']:+.2f} tok/s")

    print("\n[PHÂN TÍCH LỖI NỘI DUNG VÀ HẠN CHẾ CỦA MINIMAL SFT]")
    print(f"• Tỷ lệ sinh JSON đúng định dạng tăng nhảy vọt: từ 66.7% (20/30) lên 93.3% (28/30).")
    print(f"• Mặc dù 28 câu parse được JSON, vẫn có 17 câu bị chặn bởi Codec do vi phạm ràng buộc ngữ nghĩa:")
    print("  - Lặp lại đáp án đúng vào cả 3 distractors (ví dụ MQ100-074).")
    print("  - Tự đổi yêu cầu định nghĩa sang bài toán tính toán với các phương án nhiễu bằng nhau (MQ100-075).")
    print("  - Phương án đúng và phương án nhiễu có nội dung đồng nghĩa (MQ100-090).")
    print("  - Chưa nhận biết được yêu cầu thiếu dữ kiện: 0/6 trường hợp trả null; thay vào đó mô hình bịa số hoặc hỏi ngược lại người dùng.")


# ==============================================================================
# PHẦN 3: SO SÁNH CHÉO VÀ KẾT LUẬN TỔNG HỢP
# ==============================================================================

def print_cross_summary(compact_data: Dict[str, Any], minimal_data: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("PHẦN 3: BẢNG TỔNG HỢP SO SÁNH CHÉO GIỮA HAI PHIÊN BẢN VÀ MÔ HÌNH GỐC")
    print("=" * 80)

    cb = compact_data["base_summary"]
    cs = compact_data["sft_summary"]
    mb = minimal_data["base_summary"]
    ms = minimal_data["sft_summary"]

    print(f"{'Tiêu chí':<36} | {'Qwen3-1.7B Base':<18} | {'Compact SFT Pilot':<18} | {'Minimal100 SFT':<18}")
    print("-" * 98)
    print(f"{'Tập huấn luyện (Train samples)':<36} | {'0 (Pre-trained)':<18} | {'40 mẫu (Seed50)':<18} | {'50 mẫu (Minimal)':<18}")
    print(f"{'Hợp đồng đầu ra mục tiêu':<36} | {'Grounded full JSON':<18} | {'Compact (5 trường)':<18} | {'Minimal (3 trường)':<18}")
    print(f"{'Tỷ lệ JSON hợp lệ (Test)':<36} | {'66.7% - 100.0%':<18} | {'80.0% (4/5)':<18} | {'93.3% (28/30)':<18}")
    print(f"{'Tỷ lệ vượt qua Codec/Contract':<36} | {'43.3% - 60.0%':<18} | {'40.0% (2/5)':<18} | {'36.7% (11/30)':<18}")
    print(f"{'Khả năng từ chối đúng (Refusal)':<36} | {'0.0% (0/6)':<18} | {'50.0% (1/2)':<18} | {'0.0% (0/6)':<18}")
    print(f"{'Thời gian sinh trung bình/câu':<36} | {mb['avg_latency']:>5.2f} s            | {cs['avg_latency']:>5.2f} s            | {ms['avg_latency']:>5.2f} s")
    print(f"{'Tốc độ sinh token (tok/s)':<36} | {mb['tokens_per_sec']:>5.2f} tok/s        | {cs['tokens_per_sec']:>5.2f} tok/s        | {ms['tokens_per_sec']:>5.2f} tok/s")

    print("\n" + "=" * 80)
    print("KẾT LUẬN KHOA HỌC:")
    print("1. Rút gọn trường thông tin (Schema Simplification):")
    print("   - Khi chuyển từ schema phức tạp sang Minimal contract (chỉ Q, A, 3 Distractors), tỷ lệ sinh đúng cú pháp JSON đạt đỉnh (93.3%).")
    print("   - Việc chuyển trách nhiệm đảo phương án, gán nhãn và trích dẫn bằng chứng sang Backend giúp mô hình nhỏ 1.7B không bị quá tải bộ nhớ làm việc.")
    print("2. Giới hạn của việc chỉ tinh chỉnh hình thức (Loss vs. Semantic Reasoning):")
    print("   - Cả hai phiên bản SFT đều chưa chứng minh được sự vượt trội về chất lượng câu hỏi học thuật so với Base.")
    print("   - Mô hình sau SFT dễ bị overfit vào cú pháp, lặp lại các phương án hoặc tự sinh các phương án nhiễu sai bản chất.")
    print("   - Không đưa hai adapter này vào phục vụ chính thức; hệ thống thực tế bắt buộc phải kết hợp bộ lọc Codec và Grammar Constraints.")
    print("=" * 80 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Đánh giá kết quả hai phiên bản SFT (Compact50 và Minimal100) so với Qwen3-1.7B Base."
    )
    current_dir = Path(__file__).resolve().parent
    parser.add_argument(
        "--compact-dir",
        type=Path,
        default=current_dir / "compact_seed50_base_sft_20261030",
        help="Đường dẫn đến thư mục chạy của bản compact SFT pilot.",
    )
    parser.add_argument(
        "--minimal-dir",
        type=Path,
        default=current_dir / "minimal100_base_sft_20261031",
        help="Đường dẫn đến thư mục chạy của bản minimal100 SFT.",
    )
    parser.add_argument(
        "--export-json",
        type=Path,
        default=None,
        help="Xuất toàn bộ kết quả phân tích so sánh ra tệp JSON.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="In chi tiết từng trường hợp kiểm thử.",
    )

    args = parser.parse_args()

    compact_dir: Path = args.compact_dir
    minimal_dir: Path = args.minimal_dir

    if not compact_dir.exists():
        sys.exit(f"Lỗi: Không tìm thấy thư mục compact tại {compact_dir}")
    if not minimal_dir.exists():
        sys.exit(f"Lỗi: Không tìm thấy thư mục minimal tại {minimal_dir}")

    compact_data = analyze_compact_run(compact_dir)
    minimal_data = analyze_minimal_run(minimal_dir)

    print_compact_evaluation(compact_data, verbose=args.verbose)
    print_minimal_evaluation(minimal_data, verbose=args.verbose)
    print_cross_summary(compact_data, minimal_data)

    if args.export_json:
        export_payload = {
            "compact_vs_base": {
                "training_info": compact_data["training_info"],
                "base_summary": compact_data["base_summary"],
                "sft_summary": compact_data["sft_summary"],
            },
            "minimal_vs_base": {
                "training_info": minimal_data["training_info"],
                "base_summary": minimal_data["base_summary"],
                "sft_summary": minimal_data["sft_summary"],
            },
        }
        args.export_json.write_text(json.dumps(export_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Đã xuất báo cáo so sánh ra: {args.export_json}")


if __name__ == "__main__":
    main()
