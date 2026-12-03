"""Bounded, file-based HF/PEFT inference for an interactive Colab research session."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import time

MODEL = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_bundle(root):
    root = Path(root).resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest["base_model"] != MODEL or manifest["revision"] != REVISION:
        raise ValueError("Unexpected model lineage")
    for name, digest in manifest["files"].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file() or sha(path) != digest:
            raise ValueError("Bundle integrity failure: " + name)
    return manifest


def read_request(path, manifest):
    request = json.loads(Path(path).read_text(encoding="utf-8"))
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", request["request_id"]):
        raise ValueError("Invalid request ID")
    if request["variant"] not in manifest["included_variants"]:
        raise ValueError("Variant is not included in this research bundle")
    if not isinstance(request["messages"], list) or not request["messages"]:
        raise ValueError("Messages are required")
    if not isinstance(request.get("max_new_tokens"), int) or not 1 <= request["max_new_tokens"] <= 512:
        raise ValueError("Research probe output cap must be 1..512 tokens")
    for message in request["messages"]:
        if message.get("role") not in ("system", "user", "assistant") or not isinstance(message.get("content"), str):
            raise ValueError("Invalid chat message")
    return request


def execute(root, request_path, output_root):
    root = Path(root).resolve()
    manifest = verify_bundle(root)
    request = read_request(request_path, manifest)
    output_root = Path(output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    output = output_root / (request["request_id"] + ".json")
    if output.exists():
        raise ValueError("Result already exists; preserve it and choose a new request ID")

    import torch
    from peft import PeftModel, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed

    if not torch.cuda.is_available():
        raise RuntimeError("This research worker requires a connected CUDA GPU")
    set_seed(42)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    rendered = tokenizer.apply_chat_template(request["messages"], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=False)
    inputs = tokenizer(rendered, return_tensors="pt", add_special_tokens=False)
    if inputs.input_ids.shape[-1] > 2048:
        raise ValueError("Research context cap exceeded; truncation is disabled")
    started = time.perf_counter()
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=REVISION, trust_remote_code=False, use_safetensors=True,
        torch_dtype=torch.float16, device_map={"": 0}, attn_implementation="sdpa",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16),
    )
    # Match the project's pinned NF4 preparation; no optimizer or training call.
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
    adapter = None
    if request["variant"] != "base":
        adapter = root / "adapters" / request["variant"]
        model = PeftModel.from_pretrained(model, str(adapter), is_trainable=False)
    model.eval()
    model.requires_grad_(False)
    model.config.use_cache = True
    inputs = inputs.to("cuda:0")
    torch.cuda.synchronize()
    load_seconds = time.perf_counter() - started
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    with torch.inference_mode():
        generated = model.generate(**inputs, do_sample=False, num_beams=1,
            max_new_tokens=request["max_new_tokens"], repetition_penalty=1.05,
            pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id)
    torch.cuda.synchronize()
    seconds = time.perf_counter() - started
    ids = generated[0, inputs.input_ids.shape[-1]:].tolist()
    raw = tokenizer.decode(ids, skip_special_tokens=True)
    valid, error = False, None
    try:
        if request.get("contract") == "minimal-v1":
            from minimal_quiz import parse_minimal
            parse_minimal(raw)
        else:
            json.loads(raw)
        valid = True
    except Exception as exception:
        error = str(exception)[:600]
    result = {
        "request_id": request["request_id"], "variant": request["variant"],
        "base_model": MODEL, "revision": REVISION, "quantization": "NF4",
        "request_sha256": sha(request_path), "bundle_manifest_sha256": sha(root / "manifest.json"),
        "adapter_sha256": sha(adapter / "adapter_model.safetensors") if adapter else None,
        "adapter_config_sha256": sha(adapter / "adapter_config.json") if adapter else None,
        "gpu": torch.cuda.get_device_name(0), "load_seconds": load_seconds,
        "generation_seconds": seconds, "input_tokens": inputs.input_ids.shape[-1],
        "generated_tokens": len(ids), "tokens_per_second": len(ids) / seconds,
        "peak_allocated_vram_bytes": torch.cuda.max_memory_allocated(),
        "raw": raw, "generated_token_ids": ids, "contract_valid": valid, "validation_error": error,
        "hit_token_cap": len(ids) >= request["max_new_tokens"] and ids[-1] != tokenizer.eos_token_id,
        "packages": {p: importlib.metadata.version(p) for p in
                     ("torch", "transformers", "peft", "accelerate", "bitsandbytes")},
        "research_only": True, "training_performed": False, "production_approved": False,
        "semantic_quality_verified": False,
    }
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(output)
    print(json.dumps({k: result[k] for k in ("request_id", "variant", "gpu", "contract_valid",
          "generation_seconds", "generated_tokens", "hit_token_cap")}, ensure_ascii=False), flush=True)
    print("RESULT_FILE", output, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--request", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    manifest = verify_bundle(args.root)
    if args.check:
        print(json.dumps({"integrity": "PASS", "variants": manifest["included_variants"]}))
    else:
        if args.request is None or args.output is None:
            parser.error("--request and --output are required for inference")
        execute(args.root, args.request, args.output)
