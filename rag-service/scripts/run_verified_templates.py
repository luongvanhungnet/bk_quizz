"""Local-only numerical quiz experiment. No training or external cloud services."""

import argparse
import hashlib
import html
import json
import sys
import time
import urllib.request
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "rag-service"))
from app.services.verified_quiz_templates import generate, option_values, render, solve, verify, wording


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def load_evidence(snapshot, rules_path):
    raw = snapshot.read_bytes()
    data = json.loads(raw)
    policy = json.loads(rules_path.read_text(encoding="utf8"))
    if hashlib.sha256(raw).hexdigest() != policy["snapshot_sha256"] or data["document_id"] != policy["document_id"]:
        raise ValueError("Source changed; review the mathematical rules before updating the policy hashes")
    result = {}
    for kind, rule in policy["rules"].items():
        chunk = next(c for c in data["chunks"] if c["index"] == rule["chunk_index"])
        if (
            chunk["id"] != rule["source_id"]
            or hashlib.sha256(chunk["text"].encode()).hexdigest() != rule["text_sha256"]
        ):
            raise ValueError("Reviewed source rule changed")
        result[kind] = {"source_id": chunk["id"], "quote": chunk["text"]}
    return result, policy


def validate_endpoint(endpoint):
    parsed = urlsplit(endpoint)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in ("127.0.0.1", "localhost")
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path
        or parsed.query
        or parsed.fragment
        or parsed.port is None
    ):
        raise ValueError("This experiment only uses a local Ollama endpoint")


def call_ollama(endpoint, model, messages, tokens=160):
    validate_endpoint(endpoint)
    body = {
        "model": model,
        "messages": messages,
        "stream": False,
        "think": False,
        "format": "json",
        "keep_alive": "5m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": 2048, "num_predict": tokens},
    }
    req = urllib.request.Request(
        endpoint + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=240) as response:
        result = json.load(response)
    return {
        "raw": result["message"]["content"],
        "seconds": time.perf_counter() - start,
        "model": result.get("model"),
        "eval_count": result.get("eval_count"),
        "done_reason": result.get("done_reason"),
        "load_duration_ns": result.get("load_duration"),
    }


def preview(out, rows, summary):
    cards = []
    for i, row in enumerate(rows, 1):
        q = row["question"]

        def esc(s):
            return html.escape(s.replace("$", ""))

        choices = "".join(f"<li>{esc(o['text'])}</li>" for o in q["options"])
        correct = next(o["text"] for o in q["options"] if o["correct"])
        cards.append(
            f"<article><small>{i} · {row['problem']['kind']} · L3 đề xuất</small>"
            f'<h3>{esc(q["prompt"])}</h3><ol type="A">{choices}</ol>'
            f"<details><summary>Xem đáp án và phép kiểm chứng</summary><p>Đáp án: {esc(correct)}</p>"
            f"<p>{esc(q['explanation'])}</p><p>Đã tính lại đáp án và kiểm tra bốn giá trị khác nhau.</p>"
            f"<details><summary>Nguồn công thức</summary><p>{esc(row['problem']['evidence_quote'])}</p></details></details></article>"
        )
    page = (
        '<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>BKQuiz · Quiz có bộ giải kiểm chứng</title><style>body{font:16px system-ui;max-width:960px;margin:30px auto;padding:0 16px;background:#f8fafc;color:#172033}article,header{background:white;border:1px solid #ddd;border-radius:12px;padding:20px;margin:16px 0}h3{font-size:17px;line-height:1.6}li{padding:6px}summary{cursor:pointer;color:#a61b1b}small{color:#546174}pre{white-space:pre-wrap}</style>"
        f"<header><h1>BKQuiz · Sinh quiz bằng mẫu và bộ giải</h1><p>{len(rows)} câu, chạy hoàn toàn local. "
        "Code quyết định dữ kiện, đáp án và nhiễu. Mức L3 chưa có chuyên gia xác nhận.</p>"
        '<p><a href="questions.json">JSON quiz</a> · <a href="summary.json">Số liệu đối chứng</a> · <a href="evidence.json">Bằng chứng</a></p>'
        f"<pre>{html.escape(json.dumps(summary, ensure_ascii=False, indent=2))}</pre></header>"
        + "".join(cards)
        + "</html>"
    )
    (out / "preview.html").write_text(page, encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot", type=Path, default=REPO / "tmp/rag-benchmark-20261112/snapshot.json")
    p.add_argument("--rules", type=Path, default=REPO / "AI/qwen3_17b_versions/verified_templates/source_rules.json")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--count", type=int, default=30)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument(
        "--compare-base", type=int, default=0, help="0 disables inference; otherwise N matched arithmetic probes"
    )
    p.add_argument("--qwen-style", action="store_true", help="Let Qwen choose one of three reviewed wording IDs")
    p.add_argument("--endpoint", default="http://127.0.0.1:11436")
    p.add_argument("--model", default="qwen3:1.7b")
    args = p.parse_args()
    validate_endpoint(args.endpoint)
    if not 0 <= args.compare_base <= args.count:
        p.error("--compare-base must be 0..count")
    evidence, policy = load_evidence(args.snapshot, args.rules)
    if args.output.exists():
        raise ValueError("Choose a new output directory; preserve previous evidence")
    args.output.mkdir(parents=True)
    problems = generate(args.count, args.seed, evidence)
    style, style_evidence, identity = 0, None, None
    if args.qwen_style or args.compare_base:
        registry = json.loads((REPO / "AI/qwen3_17b_versions/registry.json").read_text(encoding="utf8"))
        expected = next(v for v in registry["variants"] if v["id"] == "base")
        if args.model != expected["ollama_tag"]:
            raise ValueError("Comparison requires registered Qwen3-1.7B base")
        with urllib.request.urlopen(args.endpoint + "/api/tags", timeout=5) as response:
            tags = json.load(response)
        installed = next(m for m in tags["models"] if m["name"] == args.model)
        if installed["digest"] != expected["ollama_digest"]:
            raise ValueError("Base model digest mismatch")
        with urllib.request.urlopen(args.endpoint + "/api/version", timeout=5) as response:
            version = json.load(response)
        identity = {
            "endpoint": args.endpoint,
            "model": args.model,
            "digest": installed["digest"],
            "ollama_version": version["version"],
        }
    if args.qwen_style:
        try:
            style_evidence = call_ollama(
                args.endpoint,
                args.model,
                [
                    {
                        "role": "user",
                        "content": 'Chọn style diễn đạt trắc nghiệm tiếng Việt: 0=hỏi trực tiếp, 1=theo quy tắc, 2=xác định sau thao tác. Chỉ trả JSON {"style":0} hoặc 1 hoặc 2 trong trường style. Không thêm trường.',
                    }
                ],
                tokens=40,
            )
            data = json.loads(style_evidence["raw"])
            if set(data) != {"style"} or type(data["style"]) is not int or data["style"] not in range(3):
                raise ValueError("Unapproved wording ID")
            style = data["style"]
            style_evidence["accepted"] = True
        except Exception as e:
            style_evidence = {**(style_evidence or {}), "accepted": False, "error": str(e), "fallback_style": 0}
    rows = []
    start = time.perf_counter()
    for problem in problems:
        q = render(problem, style)
        proof = verify(problem, q)
        _, errors = option_values(problem)
        rows.append({"problem": asdict(problem), "question": q, "verification": proof, "misconceptions": errors})
    deterministic_seconds = time.perf_counter() - start
    summary = {
        "scope": "numerical template experiment, not unrestricted quiz quality",
        "local_only": True,
        "source_sha256": policy["snapshot_sha256"],
        "count": len(rows),
        "verified": len(rows),
        "deterministic_seconds": deterministic_seconds,
        "level": "L3 proposed; no L4/L5 claim",
        "model_identity": identity,
        "qwen_style": style_evidence,
        "baseline_probes_requested": args.compare_base,
        "baseline_probes_completed": 0,
        "baseline_numeric_contract_pass": 0,
        "baseline_solver_answer_correct": 0,
    }
    baseline = []
    save(args.output / "questions.json", {"questions": [r["question"] for r in rows]})
    save(args.output / "evidence.json", rows)
    save(args.output / "summary.json", summary)
    preview(args.output, rows, summary)
    for problem in problems[: args.compare_base]:
        prompt = (
            wording(problem, 0)
            + '\nTrả JSON {"answer":"giá trị số hoặc phân số", "distractors":["số sai 1","số sai 2","số sai 3"]}. Tự tính đúng đáp án và ba giá trị sai khác nhau. Không thêm giải thích.'
        )
        result = {"problem_id": problem.identity, "parameters": problem.parameters, "prompt": prompt}
        try:
            result.update(call_ollama(args.endpoint, args.model, [{"role": "user", "content": prompt}]))
            data = json.loads(result["raw"])
            if (
                set(data) != {"answer", "distractors"}
                or not isinstance(data["answer"], str)
                or not isinstance(data["distractors"], list)
                or len(data["distractors"]) != 3
                or not all(isinstance(x, str) for x in data["distractors"])
            ):
                raise ValueError("Wrong numerical schema")
            values = [Fraction(s.strip()) for s in [data["answer"], *data["distractors"]]]
            expected = solve(problem.kind, problem.parameters)
            result["answer_correct"] = values[0] == expected
            result["numeric_contract_pass"] = (
                values[0] == expected and len(set(values)) == 4 and all(v != expected for v in values[1:])
            )
            summary["baseline_solver_answer_correct"] += result["answer_correct"]
            summary["baseline_numeric_contract_pass"] += result["numeric_contract_pass"]
        except Exception as e:
            result.update(error=str(e), numeric_contract_pass=False)
        baseline.append(result)
        summary["baseline_probes_completed"] = len(baseline)
        save(args.output / "baseline.json", baseline)
        save(args.output / "summary.json", summary)
        preview(args.output, rows, summary)
        print(
            json.dumps({"baseline_completed": len(baseline), "pass": result.get("numeric_contract_pass", False)}),
            flush=True,
        )
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
