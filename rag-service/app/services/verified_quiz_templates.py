"""Parameterized numerical quizzes. Exact arithmetic owns facts and options."""

import hashlib
import json
import random
from dataclasses import dataclass
from fractions import Fraction


class VerificationError(ValueError):
    pass


def number(value: Fraction | int) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


@dataclass(frozen=True)
class VerifiedProblem:
    identity: str
    kind: str
    parameters: dict
    source_id: str
    evidence_quote: str


def solve(kind: str, p: dict) -> Fraction:
    if kind == "nearest":
        x, a, b = (Fraction(p[k]) for k in ("x", "a", "b"))
        if a == b or abs(x - a) == abs(x - b):
            raise VerificationError("Tie or coincident centroids; unique answer not established")
        return a if abs(x - a) < abs(x - b) else b
    if kind == "online":
        w, x, rate = (Fraction(p[k]) for k in ("w", "x", "rate"))
        if not 0 < rate < 1 or w == x:
            raise VerificationError("Use a nontrivial update with rate strictly between 0 and 1")
        return w + rate * (x - w)
    if kind == "assign_update":
        chosen = solve("nearest", p)
        return solve("online", {"w": str(chosen), "x": p["x"], "rate": p["rate"]})
    raise VerificationError("Unknown mathematical rule")


def wording(problem: VerifiedProblem, style: int = 0) -> str:
    if type(style) is not int or style not in (0, 1, 2):
        raise VerificationError("Only reviewed wording styles 0, 1, 2 are allowed")
    p = problem.parameters
    if problem.kind == "nearest":
        base = (
            f"Xét K-means một chiều, điểm $x={p['x']}$ và hai tâm hiện tại "
            f"$a={p['a']}$, $b={p['b']}$. Dùng khoảng cách Euclid."
        )
        asks = [
            "Điểm này được gán vào cụm có tâm bằng bao nhiêu?",
            "Theo quy tắc tâm gần nhất, hãy chọn giá trị tâm của cụm nhận điểm này.",
            "Trong bước gán, giá trị tâm nào xác định cụm nhận điểm đã cho?",
        ]
    elif problem.kind == "online":
        base = (
            f"Online K-means có tâm gần nhất $w={p['w']}$, điểm mới $x={p['x']}$ "
            f"và tốc độ học $g={p['rate']}$. Cập nhật $w'=w+g(x-w)$."
        )
        asks = [
            "Tâm mới bằng bao nhiêu?",
            "Sau đúng một lần cập nhật, giá trị tâm là bao nhiêu?",
            "Hãy xác định giá trị tâm sau khi nhận điểm mới này.",
        ]
    elif problem.kind == "assign_update":
        base = (
            f"Online K-means một chiều có hai tâm $a={p['a']}$, $b={p['b']}$, "
            f"điểm mới $x={p['x']}$ và $g={p['rate']}$. Chọn tâm gần nhất theo Euclid, "
            "rồi chỉ cập nhật tâm đó bằng $w'=w+g(x-w)$."
        )
        asks = [
            "Giá trị mới của tâm được chọn bằng bao nhiêu?",
            "Sau bước chọn và cập nhật, tâm được cập nhật có giá trị nào?",
            "Hãy tính giá trị sau cập nhật của tâm nhận điểm mới.",
        ]
    else:
        raise VerificationError("Unknown template")
    return base + " " + asks[style]


def candidate_errors(problem: VerifiedProblem) -> list[tuple[str, Fraction]]:
    p = problem.parameters
    if problem.kind == "nearest":
        x, a, b = (Fraction(p[k]) for k in ("x", "a", "b"))
        correct = solve(problem.kind, p)
        return [
            ("choose_farther_centroid", b if correct == a else a),
            ("confuse_distance_with_centroid", min(abs(x - a), abs(x - b))),
            ("average_centroids", (a + b) / 2),
            ("copy_observation", x),
        ]
    w = solve("nearest", p) if problem.kind == "assign_update" else Fraction(p["w"])
    x, rate = Fraction(p["x"]), Fraction(p["rate"])
    return [
        ("omit_old_centroid", rate * (x - w)),
        ("wrong_update_sign", w - rate * (x - w)),
        ("omit_learning_rate", x),
        ("no_update", w),
        ("add_instead_of_subtract", w + rate * (x + w)),
    ]


def option_values(problem: VerifiedProblem) -> tuple[list[Fraction], list[str]]:
    correct = solve(problem.kind, problem.parameters)
    values, errors = [correct], []
    for error, value in candidate_errors(problem):
        if value not in values:
            values.append(value)
            errors.append(error)
        if len(values) == 4:
            return values, errors
    raise VerificationError("Not enough distinct misconception-based options; resample parameters")


def explanation(problem: VerifiedProblem) -> str:
    p = problem.parameters
    if problem.kind == "nearest":
        x, a, b = (Fraction(p[k]) for k in ("x", "a", "b"))
        return (
            f"Hai khoảng cách lần lượt là ${number(abs(x - a))}$ và ${number(abs(x - b))}$. "
            f"Chọn tâm ${number(solve('nearest', p))}$ vì có khoảng cách nhỏ hơn."
        )
    w = solve("nearest", p) if problem.kind == "assign_update" else Fraction(p["w"])
    prefix = f"Tâm gần nhất là ${number(w)}$. " if problem.kind == "assign_update" else ""
    return (
        prefix + f"Thay vào công thức: $w'={number(w)}+({p['rate']})"
        f"({p['x']}-({number(w)}))={number(solve(problem.kind, p))}$."
    )


def render(problem: VerifiedProblem, style: int = 0) -> dict:
    values, _ = option_values(problem)
    rng = random.Random(problem.identity)
    options = [{"text": f"${number(v)}$", "correct": i == 0} for i, v in enumerate(values)]
    rng.shuffle(options)
    citation = {"sourceId": problem.source_id, "evidenceQuote": problem.evidence_quote}
    return {
        "type": "SINGLE_CHOICE",
        "difficulty": "MEDIUM",
        "cognitiveLevel": "L3",
        "prompt": wording(problem, style),
        "explanation": explanation(problem),
        "options": options,
        "acceptedAnswers": [],
        "questionCitations": [citation],
        "answerCitations": [citation],
        "explanationCitations": [citation],
    }


def verify(problem: VerifiedProblem, question: dict) -> dict:
    """Recompute the answer and exact reviewed wording; never trust a correct flag."""
    expected = solve(problem.kind, problem.parameters)
    if question.get("prompt") not in {wording(problem, s) for s in range(3)}:
        raise VerificationError("Unreviewed wording or changed numerical conditions")
    if question.get("explanation") != explanation(problem):
        raise VerificationError("Explanation drift")
    opts = question.get("options", [])
    if len(opts) != 4 or len({o.get("text") for o in opts}) != 4:
        raise VerificationError("Need four distinct options")
    values = []
    for o in opts:
        text = o.get("text", "")
        if not isinstance(text, str) or not text.startswith("$") or not text.endswith("$"):
            raise VerificationError("Expected one exact numerical value per option")
        try:
            values.append(Fraction(text[1:-1]))
        except (ValueError, ZeroDivisionError) as e:
            raise VerificationError("Invalid numerical option") from e
        if type(o.get("correct")) is not bool:
            raise VerificationError("Expected boolean correctness flag")
    if len(set(values)) != 4 or sum(v == expected for v in values) != 1:
        raise VerificationError("Options are mathematically ambiguous or lack the true solution")
    if set(values) != set(option_values(problem)[0]):
        raise VerificationError("Distractors no longer correspond to the approved misconception rules")
    if any(o["correct"] != (v == expected) for o, v in zip(opts, values)):
        raise VerificationError("Correct flag contradicts the independent solver")
    evidence = [{"sourceId": problem.source_id, "evidenceQuote": problem.evidence_quote}]
    if any(question.get(k) != evidence for k in ("questionCitations", "answerCitations", "explanationCitations")):
        raise VerificationError("Citation changed")
    if (
        question.get("type") != "SINGLE_CHOICE"
        or question.get("acceptedAnswers") != []
        or question.get("cognitiveLevel") != "L3"
        or question.get("difficulty") != "MEDIUM"
    ):
        raise VerificationError("Unsupported question contract or cognitive claim")
    return {
        "mathematically_verified": True,
        "unique_correct_answer": True,
        "solver_answer": number(expected),
        "wording_from_reviewed_set": True,
        "cognitive_level_expert_verified": False,
    }


def generate(count: int, seed: int, evidence: dict) -> list[VerifiedProblem]:
    if not 1 <= count <= 300:
        raise VerificationError("Count must be 1..300")
    rng = random.Random(seed)
    problems = []
    seen = set()
    kinds = ("nearest", "online", "assign_update")
    for attempt in range(count * 100):
        kind = kinds[len(problems) % 3]
        if kind == "online":
            p = {"w": rng.randint(-12, 15), "x": rng.randint(-12, 15), "rate": rng.choice(["1/4", "1/2", "3/4"])}
        else:
            a, b = sorted(rng.sample(range(-15, 20), 2))
            p = {"a": a, "b": b, "x": rng.randint(-15, 20)}
            if kind == "assign_update":
                p["rate"] = rng.choice(["1/4", "1/2", "3/4"])
        signature = json.dumps([kind, p], sort_keys=True)
        if signature in seen:
            continue
        e = evidence["nearest" if kind == "nearest" else "online"]
        identity = hashlib.sha256(signature.encode()).hexdigest()[:16]
        problem = VerifiedProblem(identity, kind, p, e["source_id"], e["quote"])
        try:
            option_values(problem)
        except VerificationError:
            continue
        seen.add(signature)
        problems.append(problem)
        if len(problems) == count:
            return problems
    raise VerificationError("Cannot meet requested count with distinct valid parameters")
