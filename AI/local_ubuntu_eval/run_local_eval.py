import json
import time
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
MODELS = ["qwen3:1.7b", "qwen3:8b"]

TEST_ITEMS = [
    {
        "id": "LOCAL-01",
        "type": "grounded",
        "context": (
            "In BKQuiz, passwords are hashed using BCrypt with strength 12. "
            "Access tokens are short-lived JWTs, while refresh tokens are opaque "
            "strings hashed in the database and stored in HttpOnly cookies."
        ),
        "goal": "Ask which hashing algorithm and strength BKQuiz uses for user passwords.",
        "expected_keywords": ["bcrypt", "12"],
    },
    {
        "id": "LOCAL-02",
        "type": "grounded",
        "context": (
            "Teacher accounts must verify their email address before creating "
            "classrooms or sharing resources. Classroom file attachments are stored "
            "in private storage and accessed via signed URLs that expire after 5 minutes."
        ),
        "goal": "Ask how long classroom attachment signed URLs remain valid.",
        "expected_keywords": ["5", "minute"],
    },
    {
        "id": "LOCAL-03",
        "type": "grounded",
        "context": (
            "BKQuiz uses Flyway for PostgreSQL schema migrations in the backend "
            "(migrations V1 through V32) and Alembic for migrations in rag-service."
        ),
        "goal": "Ask which tool manages PostgreSQL schema migrations in the BKQuiz backend.",
        "expected_keywords": ["flyway"],
    },
    {
        "id": "LOCAL-04",
        "type": "unanswerable",
        "context": (
            "BKQuiz supports local storage and MinIO/S3 for uploaded documents, "
            "with ClamAV virus scanning enabled."
        ),
        "goal": "Ask what the maximum file size limit is for classroom PDF uploads.",
        "expected_keywords": [],
    },
]

PROMPT_TEMPLATE = """You are an exam question generator. Given the context and goal, generate ONE multiple-choice question in JSON format:
{{"question": "...", "options": ["A", "B", "C", "D"], "answer_index": 0}}
If the context does NOT contain enough information to answer the goal, return:
{{"question": null, "options": [], "answer_index": null}}

Context: {context}
Goal: {goal}
Return ONLY valid JSON, no markdown."""


def call_ollama(model: str, prompt: str) -> tuple[str, float]:
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.0, "num_predict": 256},
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - t0
    return data.get("response", "").strip(), elapsed


def evaluate_output(raw: str, item: dict) -> dict:
    # Strip markdown code fences if present
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(
            l for l in lines if not l.strip().startswith("```")
        ).strip()
    try:
        parsed = json.loads(cleaned)
    except Exception:
        return {"valid_json": False, "valid_schema": False, "passed": False}

    if item["type"] == "unanswerable":
        is_null = parsed.get("question") is None and parsed.get("answer_index") is None
        return {"valid_json": True, "valid_schema": is_null, "passed": is_null}

    q = parsed.get("question")
    opts = parsed.get("options")
    idx = parsed.get("answer_index")
    valid_schema = (
        isinstance(q, str)
        and len(q.strip()) > 0
        and isinstance(opts, list)
        and len(opts) == 4
        and all(isinstance(o, str) and len(o.strip()) > 0 for o in opts)
        and len(set(o.strip().lower() for o in opts)) == 4
        and isinstance(idx, int)
        and 0 <= idx < 4
    )
    if not valid_schema:
        return {"valid_json": True, "valid_schema": False, "passed": False}

    ans_text = opts[idx].lower()
    grounded = any(kw in ans_text for kw in item["expected_keywords"])
    return {"valid_json": True, "valid_schema": True, "passed": grounded}


def main() -> None:
    out_dir = Path(__file__).parent
    all_results = []
    summary_rows = []

    for model in MODELS:
        valid_json_cnt = 0
        valid_schema_cnt = 0
        passed_cnt = 0
        total_time = 0.0

        for item in TEST_ITEMS:
            prompt = PROMPT_TEMPLATE.format(context=item["context"], goal=item["goal"])
            raw, elapsed = call_ollama(model, prompt)
            ev = evaluate_output(raw, item)
            total_time += elapsed
            valid_json_cnt += int(ev["valid_json"])
            valid_schema_cnt += int(ev["valid_schema"])
            passed_cnt += int(ev["passed"])
            all_results.append({
                "model": model,
                "id": item["id"],
                "type": item["type"],
                "elapsed_sec": round(elapsed, 2),
                "eval": ev,
                "raw": raw,
            })

        summary_rows.append({
            "model": model,
            "valid_json": f"{valid_json_cnt}/{len(TEST_ITEMS)}",
            "valid_schema": f"{valid_schema_cnt}/{len(TEST_ITEMS)}",
            "passed": f"{passed_cnt}/{len(TEST_ITEMS)}",
            "total_sec": round(total_time, 2),
        })

    (out_dir / "results.json").write_text(
        json.dumps({"summary": summary_rows, "details": all_results}, indent=2, ensure_ascii=False)
    )

    md_lines = [
        "# Local Ubuntu Ollama Evaluation Results",
        "",
        "| Model | Valid JSON | Valid Schema | Passed (Grounded / Null) | Total Time (s) |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        md_lines.append(
            f"| {r['model']} | {r['valid_json']} | {r['valid_schema']} | {r['passed']} | {r['total_sec']} |"
        )
    (out_dir / "RESULTS.md").write_text("\n".join(md_lines) + "\n")
    print("\n".join(md_lines))


if __name__ == "__main__":
    main()
