"""Colab student runner for generation, SFT, DPO and on-policy GRPO."""

import argparse
import gc
from hashlib import file_digest
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import subprocess
import time

from protocol import (BASE, REVISION, SEED, check_output, digest, dumps, messages, read_json,
                      read_rows, strict_json, write_json, write_rows)


MAX_LENGTH = 2048
VERSION_NAMES = {f"V{index}" for index in range(8)}
LORA_TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
COMPLETION_FIELDS = ("status", "question", "answer", "distractors", "explanation", "evidence", "rationale")


def environment():
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("A CUDA runtime is required")
    return {
        "gpu": torch.cuda.get_device_name(), "vram_bytes": torch.cuda.get_device_properties(0).total_memory,
        "cuda": torch.version.cuda, "bf16": torch.cuda.is_bf16_supported(including_emulation=False),
        "versions": {name: version(name) for name in ("torch", "transformers", "peft", "bitsandbytes", "accelerate", "trl")},
        "base": BASE, "revision": REVISION,
        "nvidia_smi": subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version",
                                               "--format=csv,noheader"], text=True).strip(),
    }


def open_model(adapter=None, *, train=False, train_adapter="default", full_precision=False):
    import torch
    from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed

    set_seed(SEED)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported(including_emulation=False) else torch.float16
    if full_precision:
        dtype = torch.float32
    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=REVISION, trust_remote_code=False)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        BASE, revision=REVISION, trust_remote_code=False, device_map={"": 0}, torch_dtype=dtype,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                              bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype),
        attn_implementation="sdpa",
    )
    if train:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
    if adapter:
        model = PeftModel.from_pretrained(model, adapter, adapter_name=train_adapter, is_trainable=train)
    elif train:
        model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
                                                 task_type="CAUSAL_LM", target_modules=LORA_TARGETS))
    if train:
        model.enable_input_require_grads()
    model.config.use_cache = not train
    return model, tokenizer, dtype


def prompt_text(tokenizer, row):
    return tokenizer.apply_chat_template(messages(row), tokenize=False, add_generation_prompt=True, enable_thinking=False)


def adapter_hash(path):
    if path is None:
        return None
    with (path / "adapter_model.safetensors").open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def generate(model, tokenizer, rows, output, *, batch=4, tokens=512, sample=False, seed=SEED, adapter_sha256=None):
    import torch
    from transformers import set_seed

    existing = read_rows(output) if output.exists() else []
    spec = {"cases": digest(rows), "batch": batch, "max_new_tokens": tokens, "sample": sample, "seed": seed,
            "adapter_sha256": adapter_sha256, "base": BASE, "revision": REVISION}
    spec_path = output.with_suffix(".spec.json")
    if spec_path.exists() and read_json(spec_path) != spec:
        raise ValueError(f"Generation request changed for {output}")
    if [r["id"] for r in existing] != [r["id"] for r in rows[:len(existing)]]:
        raise ValueError("Existing results differ from the ordered input manifest")
    write_json(spec_path, spec)
    model.eval()
    model.gradient_checkpointing_disable()
    model.config.use_cache = True
    for begin in range(len(existing), len(rows), batch):
        selected = rows[begin:begin + batch]
        set_seed(seed + begin)
        inputs = tokenizer([prompt_text(tokenizer, row) for row in selected], padding=True, return_tensors="pt",
                           add_special_tokens=False).to("cuda")
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        started = time.monotonic()
        options = {"temperature": 0.75, "top_p": 0.92} if sample else {"temperature": None, "top_p": None, "top_k": None}
        with torch.inference_mode():
            outputs = model.generate(**inputs, do_sample=sample, max_new_tokens=tokens, max_time=150,
                                     pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id,
                                     repetition_penalty=1.05, logits_to_keep=1, **options)[:, inputs.input_ids.shape[1]:]
        torch.cuda.synchronize()
        elapsed = time.monotonic() - started
        peak = torch.cuda.max_memory_allocated()
        for row, output_ids in zip(selected, outputs):
            sequence = output_ids.tolist()
            eos = tokenizer.eos_token_id
            completed = eos in sequence
            if completed:
                sequence = sequence[:sequence.index(eos) + 1]
            raw = tokenizer.decode(sequence, skip_special_tokens=True)
            check = check_output(raw, row)
            existing.append({"id": row["id"], "raw": raw, "new_tokens": len(sequence), "elapsed_batch_seconds": elapsed,
                             "batch_start": begin, "batch_size": len(selected), "peak_allocated_bytes": peak,
                             "eos": completed, "token_cap": len(sequence) >= tokens, **check})
        write_rows(output, existing)
        print(dumps({"output": output.name, "done": len(existing), "total": len(rows), "batch_seconds": round(elapsed, 2)}), flush=True)
        del inputs, outputs
    return existing


def completion_text(value):
    if isinstance(value, str):
        value = strict_json(value)
    if not isinstance(value, dict) or set(value) - set(COMPLETION_FIELDS) or "status" not in value:
        raise ValueError("Training completion does not match the quiz task")
    ordered = {field: value[field] for field in COMPLETION_FIELDS if field in value}
    return json.dumps(ordered, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def encode_sft(tokenizer, rows, chosen_only=False):
    output = []
    for row in rows:
        target = completion_text(row["target"]["chosen"] if chosen_only else row["target"])
        prefix = tokenizer(prompt_text(tokenizer, row), add_special_tokens=False)["input_ids"]
        completion = tokenizer(target + tokenizer.eos_token, add_special_tokens=False)["input_ids"]
        ids = prefix + completion
        if len(ids) > MAX_LENGTH or not completion:
            raise ValueError(f"Training sequence out of range: {row['id']} ({len(ids)} tokens)")
        output.append({"input_ids": ids, "attention_mask": [1] * len(ids), "labels": [-100] * len(prefix) + completion})
    return output


def training_rows(path, limit=None):
    rows = read_rows(path)
    if not rows or any(row["split"] != "train" for row in rows):
        raise ValueError("Only nonempty train manifests can enter training")
    if limit is None:
        return rows
    # Round-robin selection keeps small probes from containing only one class.
    groups = [[row for row in rows if (row["level"] if row["answerable"] else 0) == group] for group in range(6)]
    return [group[index] for index in range(max(map(len, groups))) for group in groups if index < len(group)][:limit]


def train(args):
    import torch
    from datasets import Dataset
    from transformers import Trainer, TrainerCallback, TrainingArguments
    from transformers.trainer_utils import get_last_checkpoint

    class StopNonfinite(TrainerCallback):
        def on_log(self, _args, _state, _control, logs=None, **_kwargs):
            for key in ("loss", "grad_norm", "reward", "kl"):
                if key in (logs or {}) and not math.isfinite(float(logs[key])):
                    raise ArithmeticError(f"Non-finite {key}; inspect the last checkpoint")

    root = args.output
    root.mkdir(parents=True, exist_ok=True)
    rows = training_rows(args.cases, args.limit)
    if args.kind in {"dpo", "grpo", "sft-control"} and not args.adapter:
        raise ValueError(f"{args.kind} requires the approved V1 checkpoint")
    if args.kind == "grpo" and (not args.bridge or not args.bridge.is_dir()):
        raise ValueError("GRPO requires a reachable private reward bridge directory")
    runtime = environment()
    full_precision = args.precision == "fp32" or (
        args.precision == "auto" and not runtime["bf16"] and args.kind in {"dpo", "grpo"}
    )
    spec = {"kind": args.kind, "input_sha256": digest(rows), "adapter": str(args.adapter) if args.adapter else None,
            "input_adapter_sha256": adapter_hash(args.adapter),
            "precision": "fp32" if full_precision else ("bf16" if runtime["bf16"] else "fp16"),
            "completion_key_order": "status_first",
            "epochs": args.epochs, "max_steps": args.steps, "seed": SEED,
            "learning_rate": {"dpo": 5e-6, "grpo": 1e-6, "sft-control": 5e-6}.get(args.kind, 2e-5)}
    spec_path = root / "train-spec.json"
    if spec_path.exists() and read_json(spec_path) != spec:
        raise ValueError("Training inputs changed. Use a separate output directory.")
    if (root / "training.json").exists():
        raise FileExistsError("Training was already completed at this destination")
    write_json(spec_path, spec)
    write_json(root / "environment.json", runtime)
    model, tokenizer, dtype = open_model(args.adapter, train=True, full_precision=full_precision)
    common = dict(output_dir=str(root / "checkpoints"), num_train_epochs=args.epochs, max_steps=args.steps,
                  per_device_train_batch_size=1, gradient_accumulation_steps=4, learning_rate=spec["learning_rate"],
                  gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False},
                  bf16=dtype == torch.bfloat16, fp16=dtype == torch.float16,
                  max_grad_norm=1.0, logging_steps=1, logging_nan_inf_filter=False,
                  save_strategy="steps", save_steps=args.save_steps, save_total_limit=None,
                  report_to=[], seed=SEED, data_seed=SEED, optim="adamw_torch", disable_tqdm=True)
    if args.kind == "dpo":
        from trl import DPOConfig, DPOTrainer

        model.load_adapter(args.adapter, adapter_name="reference", is_trainable=False)
        model.set_adapter("default")
        data = Dataset.from_list([{"prompt": prompt_text(tokenizer, row),
                                  "chosen": completion_text(row["target"]["chosen"]),
                                  "rejected": row["target"]["rejected"]} for row in rows])
        config = DPOConfig(**common, max_length=MAX_LENGTH, max_prompt_length=1152, beta=0.1,
                           model_adapter_name="default", ref_adapter_name="reference", precompute_ref_log_probs=True)
        trainer = DPOTrainer(model=model, processing_class=tokenizer, args=config, train_dataset=data, callbacks=[StopNonfinite()])
    elif args.kind == "grpo":
        from trl import GRPOConfig, GRPOTrainer

        data = Dataset.from_list([{"prompt": prompt_text(tokenizer, row), "case_id": row["id"]} for row in rows])
        config = GRPOConfig(**common, num_generations=4, max_prompt_length=1152, max_completion_length=384,
                            generation_batch_size=4, temperature=0.8, top_p=0.92, beta=0.0,
                            use_vllm=False, mask_truncated_completions=True, loss_type="grpo",
                            remove_unused_columns=False)
        reward = reward_for_batch(args.bridge, {row["id"]: row for row in rows}, root)
        trainer = GRPOTrainer(model=model, processing_class=tokenizer, args=config, train_dataset=data,
                              reward_funcs=reward, callbacks=[StopNonfinite()])
    else:
        data = encode_sft(tokenizer, rows, chosen_only=args.kind == "sft-control")

        def collate(batch):
            size = max(len(item["input_ids"]) for item in batch)
            return {key: torch.tensor([item[key] + [pad] * (size - len(item[key])) for item in batch])
                    for key, pad in (("input_ids", tokenizer.pad_token_id), ("attention_mask", 0), ("labels", -100))}

        trainer = Trainer(model=model, processing_class=tokenizer, args=TrainingArguments(**common),
                          train_dataset=data, data_collator=collate, callbacks=[StopNonfinite()])
    if full_precision:
        for parameter in trainer.model.parameters():
            if parameter.requires_grad and parameter.dtype != torch.float32:
                parameter.data = parameter.data.float()
    resume = get_last_checkpoint(common["output_dir"]) if Path(common["output_dir"]).is_dir() else None
    torch.cuda.reset_peak_memory_stats()
    started = time.monotonic()
    result = trainer.train(resume_from_checkpoint=resume)
    if not math.isfinite(result.training_loss):
        raise ArithmeticError("Training finished with a non-finite loss")
    trainer.model.save_pretrained(root / "adapter", selected_adapters=["default"])
    trainer.save_state()
    tokenizer.save_pretrained(root / "tokenizer")
    write_json(root / "training.json", {"metrics": result.metrics, "seconds": time.monotonic() - started,
                                       "adapter_sha256": adapter_hash(root / "adapter"),
                                       "peak_allocated_bytes": torch.cuda.max_memory_allocated(), "spec": spec,
                                       "rows": len(rows), "checkpoints": sorted(p.name for p in (root / "checkpoints").glob("checkpoint-*"))})


def reward_for_batch(bridge, cases, root):
    def bkquiz_reward(completions, case_id, trainer_state, **_kwargs):
        rewards = []
        for start in range(0, len(completions), 4):
            items = completions[start:start + 4]
            identities = case_id[start:start + 4]
            if len(items) != 4 or len(set(identities)) != 1:
                raise ValueError("GRPO must send four ordered completions for one prompt")
            request = {"step": trainer_state.global_step, "case": cases[identities[0]], "completions": items}
            key = digest(request)
            receipt = bridge / f"reward-result-{key}.json"
            write_json(bridge / f"reward-request-{key}.json", request)
            deadline = time.monotonic() + 180
            while not receipt.exists() and time.monotonic() < deadline:
                time.sleep(2)
            if not receipt.exists():
                raise TimeoutError(f"No DeepSeek reward receipt for {key[:12]}")
            result = read_json(receipt)
            if (result["request_sha256"] != key or len(result["rewards"]) != 4 or
                    any(type(score) not in (float, int) or not -1 <= score <= 1 for score in result["rewards"])):
                raise ValueError("Reward receipt hash, length or range mismatch")
            write_json(root / "reward-evidence" / f"{key}.json", {"request": request, "result": result})
            rewards.extend(result["rewards"])
        return rewards

    return bkquiz_reward


def run_generation(args):
    rows = read_rows(args.cases)
    if (args.variant == "V0") != (args.adapter is None):
        raise ValueError("V0 uses the unadapted base. All other versions require an adapter.")
    if any(row["split"] == "test" for row in rows) and args.variant != "V0":
        selection = read_json(args.selection) if args.selection else {}
        selected = selection.get(args.variant, {})
        adapter_path = args.adapter.resolve() if args.adapter else None
        if selected.get("adapter") != str(adapter_path) or not selected.get("validation_review_sha256"):
            raise ValueError("Test requires a frozen validation checkpoint selection")
    if args.limit:
        rows = rows[:args.limit]
    model, tokenizer, _ = open_model(args.adapter)
    generate(model, tokenizer, rows, args.output, batch=args.batch, tokens=args.tokens, sample=args.sample,
             seed=args.seed, adapter_sha256=adapter_hash(args.adapter))
    del model
    gc.collect()


if __name__ == "__main__":
    os.environ["WANDB_DISABLED"] = "true"
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    probe = commands.add_parser("probe")
    probe.add_argument("output", type=Path)
    generation = commands.add_parser("generate")
    generation.add_argument("variant", choices=sorted(VERSION_NAMES | {"V5-control"}))
    generation.add_argument("cases", type=Path)
    generation.add_argument("output", type=Path)
    generation.add_argument("--selection", type=Path)
    generation.add_argument("--batch", default=4, type=int)
    generation.add_argument("--tokens", default=512, type=int)
    generation.add_argument("--sample", action="store_true")
    generation.add_argument("--seed", default=SEED, type=int)
    training = commands.add_parser("train")
    training.add_argument("kind", choices=("sft", "sft-control", "dpo", "grpo"))
    training.add_argument("cases", type=Path)
    training.add_argument("output", type=Path)
    training.add_argument("--steps", default=-1, type=int)
    training.add_argument("--epochs", default=2.0, type=float)
    training.add_argument("--save-steps", default=20, type=int)
    training.add_argument("--bridge", type=Path)
    training.add_argument("--precision", choices=("auto", "fp32"), default="auto")
    for command in (generation, training):
        command.add_argument("--adapter", type=Path)
        command.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.command == "probe":
        result = environment()
        write_json(args.output, result)
        print(dumps(result), flush=True)
    elif args.command == "generate":
        run_generation(args)
    else:
        train(args)
