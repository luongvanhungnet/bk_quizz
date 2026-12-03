"""Reload the diagnostic adapter into a fresh base, using test-stage inference dtypes."""
import hashlib
import json
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel


def main():
    root = Path('/content/quiz_smoke8_v2_20261031')
    adapter = root / 'results/adapter'
    tok = AutoTokenizer.from_pretrained(str(root / 'tokenizer'), local_files_only=True)
    tok.chat_template = (root / 'tokenizer/chat_template.jinja').read_text(encoding='utf-8')
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    base = AutoModelForCausalLM.from_pretrained('Qwen/Qwen3-1.7B',
        revision='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e', trust_remote_code=False,
        device_map={'': 0}, torch_dtype=dtype, attn_implementation='sdpa',
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype))
    model = PeftModel.from_pretrained(base, str(adapter), is_trainable=False).eval()
    model.config.use_cache = True
    examples = [json.loads(l) for l in (root / 'data/train.messages.jsonl').read_text(encoding='utf-8').splitlines()]
    checks = []
    for index, example in enumerate(examples):
        messages = example['messages']
        ids = tok.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True,
            enable_thinking=False, return_tensors='pt').to('cuda')
        with torch.inference_mode():
            tokens = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=False,
                max_new_tokens=384, pad_token_id=tok.pad_token_id)
        raw = tok.decode(tokens[0, ids.shape[-1]:], skip_special_tokens=True)
        try:
            exact = json.loads(raw) == json.loads(messages[-1]['content'])
        except ValueError:
            exact = False
        checks.append(dict(index=index, raw=raw, expected=messages[-1]['content'], exact=exact))
        print('RELOAD_CHECK', index, exact, flush=True)
    report = dict(total=len(checks), exact=sum(c['exact'] for c in checks), heldout=False,
        adapter_sha256=hashlib.sha256((adapter / 'adapter_model.safetensors').read_bytes()).hexdigest(),
        fresh_base_reloaded=True, checks=checks)
    path = root / 'smoke_reload_report.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('RELOAD_REPORT', path, report['exact'], report['total'], flush=True)
    if report['exact'] != 8 or report['total'] != 8:
        raise RuntimeError('Reload memorization gate did not reach 8/8; investigate before final test')


if __name__ == '__main__':
    main()
