import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from protocol import check_output, digest, dumps, read_rows, write_json, write_rows
from review import choose, paired_interval, prepare, score
from student import completion_text, reward_for_batch
from teacher import score_rollout_request


def case(split="train", answerable=True):
    return {"id": "real-source", "split": split, "goal": "Hỏi về đáp án", "level": 1, "document": "api",
            "source": "The function returns a new list and leaves the input unchanged.", "answerable": answerable}


def quiz():
    return {"status": "ok", "question": "Kết quả có kiểu gì?", "answer": "Danh sách",
            "distractors": ["Tập hợp", "Bộ dữ liệu", "Từ điển"], "explanation": "Nguồn nêu rằng hàm trả danh sách mới.",
            "evidence": "The function returns a new list"}


class ProtocolTests(unittest.TestCase):
    def test_strict_json_and_forms(self):
        self.assertIsNotNone(check_output(dumps(quiz()), case())["quiz"])
        self.assertFalse(check_output('{"status":"ok","status":"insufficient"}', case())["json_valid"])
        varied = {**quiz(), "distractors": [" danh SÁCH ", "Bộ dữ liệu", "Từ điển"]}
        self.assertIsNone(check_output(dumps(varied), case())["quiz"])
        self.assertIsNone(check_output(dumps({**quiz(), "evidence": "It returns a new list."}), case())["quiz"])

    def test_sft_completions_share_status_prefix(self):
        self.assertTrue(completion_text(dumps(quiz())).startswith('{"status":"ok",'))
        self.assertTrue(completion_text({"status": "insufficient"}).startswith('{"status":"insufficient"'))

    def test_teacher_does_not_receive_test_case(self):
        with self.assertRaisesRegex(ValueError, "received test case"):
            score_rollout_request(None, {"case": case("test"), "completions": []})

    def test_reward_bridge_preserves_hash_order_and_hard_penalties(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            row = case(answerable=False)
            raw = ['{"status":"insufficient"}', dumps(quiz()), '{}', '{']
            request = {"case": row, "step": 3, "completions": raw}
            result = score_rollout_request(None, request)
            self.assertEqual(result["rewards"], [1, -1, -1, -1])
            key = digest(request)
            write_json(root / f"reward-result-{key}.json", result)
            function = reward_for_batch(root, {row["id"]: row}, root)
            self.assertEqual(function(raw, [row["id"]] * 4, SimpleNamespace(global_step=3)), [1, -1, -1, -1])
            self.assertTrue((root / "reward-evidence" / f"{key}.json").is_file())


class ReviewTests(unittest.TestCase):
    def test_packet_requires_semantic_review_for_a_valid_quiz(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_rows(root / "test.jsonl", [case("test")])
            write_rows(root / "prediction.jsonl", [{"id": "real-source", "raw": dumps(quiz())}])
            prepare(root / "test.jsonl", {"V0": root / "prediction.jsonl"}, root)
            packet = read_rows(root / "review-packet.jsonl")
            self.assertNotIn("name", packet[0])
            key = packet[0]["key"]
            write_rows(root / "reviews.jsonl", [])
            with self.assertRaisesRegex(ValueError, "one blind review"):
                score(root / "review-key.jsonl", root / "reviews.jsonl")
            write_rows(root / "reviews.jsonl", [{"key": key, "correct": True, "unique": True, "grounded": True,
                                                 "self_contained": True, "difficulty": False, "distractors": True,
                                                 "reason": "Không đúng mức yêu cầu"}])
            self.assertFalse(score(root / "review-key.jsonl", root / "reviews.jsonl")[0]["usable"])

    def test_selection_and_paired_quality(self):
        baseline = {"usable": 10, "correct_refusals": 4, "false_refusals": 1, "answerable": 50, "total": 60}
        summaries = {"V0": baseline, "a": {**baseline, "usable": 11},
                     "b": {**baseline, "usable": 20, "false_refusals": 4}}
        self.assertEqual(choose(summaries, "V1", ["a", "b"]), "a")
        self.assertEqual(choose(summaries, "V1", ["b"]), "b")
        reference = [{"id": str(i), "answerable": True, "document": str(i), "usable": False} for i in range(6)]
        candidate = [{**row, "usable": True} for row in reference]
        self.assertEqual(paired_interval(reference, candidate)["cluster_bootstrap_95_ci"], [1, 1])


if __name__ == "__main__":
    unittest.main()
