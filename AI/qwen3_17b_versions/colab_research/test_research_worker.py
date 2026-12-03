import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from research_worker import MODEL, REVISION, read_request, verify_bundle


class ResearchInputTests(unittest.TestCase):
    def test_bundle_tampering_is_rejected_before_model_import(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "worker.txt").write_bytes(b"original")
            (root / "manifest.json").write_text(json.dumps({
                "base_model": MODEL, "revision": REVISION, "included_variants": ["base"],
                "files": {"worker.txt": hashlib.sha256(b"original").hexdigest()},
            }))
            self.assertEqual(verify_bundle(root)["base_model"], MODEL)
            (root / "worker.txt").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                verify_bundle(root)

    def test_requests_cannot_select_unpacked_models_or_unbounded_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            request = {"request_id": "probe-1", "variant": "base", "max_new_tokens": 64,
                       "messages": [{"role": "user", "content": "Probe"}]}
            manifest = {"included_variants": ["base", "sft_repair200"]}
            path.write_text(json.dumps(request))
            self.assertEqual(read_request(path, manifest)["variant"], "base")
            for field, value in (("variant", "qwen3-8b"), ("max_new_tokens", 10000),
                                 ("request_id", "../outside")):
                path.write_text(json.dumps({**request, field: value}))
                with self.assertRaises(ValueError):
                    read_request(path, manifest)


if __name__ == "__main__":
    unittest.main()
