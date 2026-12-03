"""Solver-based tests runnable without starting the RAG application."""

import copy
import unittest
from fractions import Fraction

from app.services.verified_quiz_templates import (
    VerificationError,
    generate,
    render,
    solve,
    verify,
)

EVIDENCE = {k: {"source_id": k, "quote": "Reviewed mathematical rule."} for k in ("nearest", "online")}


class VerifiedTemplatesTests(unittest.TestCase):
    def test_known_solutions_and_tie_rejection(self):
        self.assertEqual(solve("nearest", {"x": -3, "a": -5, "b": 4}), -5)
        self.assertEqual(solve("online", {"w": 4, "x": 10, "rate": "1/4"}), Fraction(11, 2))
        self.assertEqual(solve("assign_update", {"a": -5, "b": 4, "x": -3, "rate": "1/2"}), -4)
        with self.assertRaises(VerificationError):
            solve("nearest", {"x": 5, "a": 0, "b": 10})

    def test_300_cases_all_styles_and_independent_invariants(self):
        problems = generate(300, 42, EVIDENCE)
        self.assertEqual(len({p.identity for p in problems}), 300)
        for p in problems:
            for s in range(3):
                self.assertTrue(verify(p, render(p, s))["mathematically_verified"])
            if p.kind == "nearest":
                v = solve(p.kind, p.parameters)
                x = p.parameters["x"]
                self.assertLess(
                    abs(x - v), abs(x - (p.parameters["b"] if v == p.parameters["a"] else p.parameters["a"]))
                )
            else:
                w = solve("nearest", p.parameters) if p.kind == "assign_update" else Fraction(p.parameters["w"])
                x = Fraction(p.parameters["x"])
                result = solve(p.kind, p.parameters)
                self.assertTrue(min(w, x) < result < max(w, x))

    def test_tampering_is_rejected(self):
        p = generate(1, 42, EVIDENCE)[0]
        q = render(p)
        for change in ("flag", "equivalent_option", "prompt", "explanation", "citation", "arbitrary_distractor"):
            damaged = copy.deepcopy(q)
            if change == "flag":
                damaged["options"][0]["correct"] = not damaged["options"][0]["correct"]
            if change == "equivalent_option":
                damaged["options"][1]["text"] = damaged["options"][0]["text"]
            if change == "prompt":
                damaged["prompt"] += " Dùng khoảng cách khác."
            if change == "explanation":
                damaged["explanation"] = "Kết quả khác."
            if change == "citation":
                damaged["answerCitations"] = []
            if change == "arbitrary_distractor":
                next(o for o in damaged["options"] if not o["correct"])["text"] = "$99999$"
            with self.assertRaises(VerificationError):
                verify(p, damaged)

    def test_fractions_cannot_hide_duplicate_option_values(self):
        p = generate(2, 42, EVIDENCE)[1]
        q = render(p)
        v = Fraction(q["options"][0]["text"][1:-1])
        q["options"][1]["text"] = f"${v.numerator * 2}/{v.denominator * 2}$"
        with self.assertRaises(VerificationError):
            verify(p, q)

    def test_deterministic_sampling_and_bounds(self):
        self.assertEqual(generate(12, 9, EVIDENCE), generate(12, 9, EVIDENCE))
        with self.assertRaises(VerificationError):
            generate(0, 42, EVIDENCE)


if __name__ == "__main__":
    unittest.main()
