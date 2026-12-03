import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "template_runner", Path(__file__).resolve().parents[1] / "scripts/run_verified_templates.py"
)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerTests(unittest.TestCase):
    def test_local_endpoint_cannot_be_changed_to_cloud_or_userinfo_host(self):
        runner.validate_endpoint("http://127.0.0.1:11436")
        for url in [
            "https://example.org:443",
            "http://localhost:8000@evil.example",
            "http://127.0.0.1:1234/api",
            "http://localhost:1234?target=cloud",
        ]:
            with self.assertRaises(ValueError):
                runner.validate_endpoint(url)

    def test_source_gate_rejects_changed_reviewed_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            snapshot = root / "snapshot.json"
            rules = root / "rules.json"
            content = {"document_id": "doc", "chunks": [{"index": 9, "id": "source", "text": "Reviewed rule"}]}
            snapshot.write_text(json.dumps(content), encoding="utf8")
            policy = {
                "snapshot_sha256": hashlib.sha256(snapshot.read_bytes()).hexdigest(),
                "document_id": "doc",
                "rules": {
                    "nearest": {
                        "chunk_index": 9,
                        "source_id": "source",
                        "text_sha256": hashlib.sha256(b"Reviewed rule").hexdigest(),
                    }
                },
            }
            rules.write_text(json.dumps(policy), encoding="utf8")
            self.assertEqual(runner.load_evidence(snapshot, rules)[0]["nearest"]["quote"], "Reviewed rule")
            content["chunks"][0]["text"] = "Changed formula"
            snapshot.write_text(json.dumps(content), encoding="utf8")
            with self.assertRaises(ValueError):
                runner.load_evidence(snapshot, rules)


if __name__ == "__main__":
    unittest.main()
