import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from prepare_adapter import BASE, plan


class ExportPlanTest(unittest.TestCase):
    def test_plan_verifies_lineage_and_weights_without_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            adapter = root / "adapter"
            adapter.mkdir()
            (adapter / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": BASE}))
            (adapter / "adapter_model.safetensors").write_bytes(b"test weights")
            registry = root / "registry.json"
            registry.write_text(json.dumps({"base_model": BASE, "variants": [{
                "id": "test_sft", "base_model": BASE, "adapter_directory": "adapter",
                "adapter_sha256": hashlib.sha256(b"test weights").hexdigest(), "inference_contract": "minimal-v1",
                "adapter_config_sha256": hashlib.sha256((adapter / "adapter_config.json").read_bytes()).hexdigest(),
            }]}))
            result = plan("test_sft", root / "outputs", registry, root)
            self.assertEqual(result["ollama_tag"], "bkquiz-qwen3-17b-test_sft:q4km")
            self.assertFalse((root / "outputs").exists())
            (adapter / "adapter_model.safetensors").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "weights differ"):
                plan("test_sft", root / "outputs", registry, root)
            (adapter / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": "Qwen/Qwen3-8B"}))
            with self.assertRaisesRegex(ValueError, "different base"):
                plan("test_sft", root / "outputs", registry, root)


if __name__ == "__main__":
    unittest.main()
