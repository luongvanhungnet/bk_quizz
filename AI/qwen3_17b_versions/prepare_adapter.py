"""Plan or export one verified Qwen3-1.7B adapter; no training is performed."""
import argparse
import gc
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = Path(__file__).with_name("registry.json")
BASE = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def plan(variant_id, output_root, registry_path=REGISTRY, project_root=ROOT):
    registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))
    if registry["base_model"] != BASE:
        raise ValueError("Registry must describe Qwen3-1.7B only")
    variant = next((v for v in registry["variants"] if v["id"] == variant_id), None)
    if variant is None:
        raise ValueError(f"Unknown variant: {variant_id}")
    if variant["base_model"] != BASE or not variant.get("adapter_directory"):
        raise ValueError("Choose one of the seven adapter variants, not base/CPT IT3170")
    adapter = (project_root / variant["adapter_directory"]).resolve()
    config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    if config.get("base_model_name_or_path") != BASE:
        raise ValueError("Adapter has a different base model")
    if sha(adapter / "adapter_config.json") != variant["adapter_config_sha256"]:
        raise ValueError("Adapter configuration differs from registered artifact")
    if sha(adapter / "adapter_model.safetensors") != variant["adapter_sha256"]:
        raise ValueError("Adapter weights differ from registered artifact")
    output = Path(output_root).resolve() / variant_id
    if output.exists():
        raise ValueError(f"Output already exists: {output}; choose a new output root")
    return {
        "variant": variant_id, "base_model": BASE, "base_revision": REVISION,
        "adapter": str(adapter), "adapter_sha256": variant["adapter_sha256"],
        "adapter_config_sha256": variant["adapter_config_sha256"],
        "output": str(output), "ollama_tag": f"bkquiz-qwen3-17b-{variant_id}:q4km",
        "contract": variant["inference_contract"], "training": False,
    }


def api(path):
    with urllib.request.urlopen("http://127.0.0.1:11434" + path, timeout=10) as response:
        return json.load(response)


def execute(item, output_root, device):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable; use a suitable export machine or --device cpu")
    tags = api("/api/tags")["models"]
    if any(v["name"] == item["ollama_tag"] for v in tags):
        raise ValueError("Target Ollama tag already exists; refusing to overwrite")
    root = Path(output_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(root).free < 20 * 1024**3:
        raise RuntimeError("Need at least 20 GiB free for this export's temporary files")
    output = Path(item["output"])
    output.mkdir()
    merged_path = output / "merged-hf"
    # Always use the original pinned base, never a previously CPT-merged model.
    # A CPT+SFT adapter already contains both updates and is loaded exactly once.
    cache = root / "hf-cache"
    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=REVISION, cache_dir=cache,
                                             trust_remote_code=False)
    base = AutoModelForCausalLM.from_pretrained(
        BASE, revision=REVISION, cache_dir=cache, torch_dtype=torch.float16,
        device_map={"": device}, low_cpu_mem_usage=True, trust_remote_code=False,
        use_safetensors=True,
    )
    adapted = PeftModel.from_pretrained(base, item["adapter"], is_trainable=False)
    merged = adapted.merge_and_unload(safe_merge=True)
    merged.save_pretrained(merged_path, safe_serialization=True, max_shard_size="2GB")
    tokenizer.save_pretrained(merged_path)
    del merged, adapted, base
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    tools = ROOT / "AI/Qwen_cpt_version/local_qwen3"
    gguf = output / "model-Q4_K_M.gguf"
    env = dict(os.environ, OLLAMA_HOST="127.0.0.1:11434")
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    # Explicit unique --out avoids the legacy converter's CPT IT3170 default path.
    subprocess.run([sys.executable, str(tools / "convert_local.py"), "--model-path",
                    str(merged_path), "--out", str(gguf)], check=True, env=env)
    subprocess.run([sys.executable, str(tools / "import_ollama.py"), "--model-path",
                    str(gguf), "--name", item["ollama_tag"], "--work", str(output / "import")],
                   check=True, env=env)
    imported = next(v for v in api("/api/tags")["models"] if v["name"] == item["ollama_tag"])
    if imported["details"].get("quantization_level") != "Q4_K_M":
        raise ValueError("Imported quantization differs from Q4_K_M")
    evidence = dict(item, gguf_sha256=sha(gguf), ollama_digest=imported["digest"], device=device)
    (output / "export-evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    # Keep a reversible registry backup, and update only the exported entry.
    original = REGISTRY.read_text(encoding="utf-8")
    registry = json.loads(original)
    variant = next(v for v in registry["variants"] if v["id"] == item["variant"])
    if variant["adapter_sha256"] != item["adapter_sha256"]:
        raise ValueError("Registry changed during export")
    variant.update(ollama_tag=item["ollama_tag"], ollama_digest=imported["digest"],
                   quantization="Q4_K_M", runtime_status="ollama_ready",
                   export_evidence=str(output / "export-evidence.json"))
    REGISTRY.with_name("registry.before-" + uuid.uuid4().hex + ".json").write_text(original, encoding="utf-8")
    temporary = REGISTRY.with_name("registry." + uuid.uuid4().hex + ".tmp")
    temporary.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(REGISTRY)
    print("READY", item["variant"], item["ollama_tag"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--execute", action="store_true", help="Download pinned base, merge, convert, import, register")
    args = parser.parse_args()
    item = plan(args.variant, args.output_root)
    print(json.dumps(item, ensure_ascii=False, indent=2), flush=True)
    if args.execute:
        execute(item, args.output_root, args.device)
    else:
        print("PLAN ONLY: no download, merge, import or registry change. Add --execute to prepare.")


if __name__ == "__main__":
    main()
