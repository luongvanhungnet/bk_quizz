"""CPU-only replay of valid Vietnamese JSON token paths through the grammar."""
import json
import sys
from pathlib import Path
import torch
from transformers import AutoTokenizer

ROOT = Path('/content/bkquiz_repair200_20261031')
sys.path.insert(0, str(ROOT))
from minimal_codec import MinimalQuestion
from constrained import tokenizer_data, Prefix

tok = AutoTokenizer.from_pretrained(str(ROOT/'tokenizer'), local_files_only=True)
data = tokenizer_data(tok)
schema = {'anyOf': [MinimalQuestion.model_json_schema(), {'type': 'null'}]}
prompt = tok.apply_chat_template([{'role': 'user', 'content': 'Tạo quiz.'}],
    tokenize=True, add_generation_prompt=True, enable_thinking=False)
reports = []
for answer in ['Đúng', 'Đỉnh ngăn xếp', 'Tập con', '0', 'Sai', 'Hàm khả vi']:
    target = json.dumps(dict(question='Câu hỏi?', answer=answer, distractors=['B', 'C', 'D']),
                        ensure_ascii=False, separators=(',', ':'))
    tokens = tok.encode(target, add_special_tokens=False)
    prefix = Prefix(data, schema)
    current = list(prompt)
    blocked = None
    for index, token in enumerate(tokens):
        allowed = prefix(0, torch.tensor(current))
        if token not in allowed:
            blocked = dict(index=index, token=token, token_text=tok.decode([token]),
                           decoded_prefix=tok.decode(current[len(prompt):]),
                           eos_allowed=tok.eos_token_id in allowed, allowed_count=len(allowed))
            break
        current.append(token)
    report = dict(answer=answer, blocked=blocked, all_valid_tokens_allowed=blocked is None)
    reports.append(report)
    print(json.dumps(report, ensure_ascii=False), flush=True)
(ROOT/'grammar_unicode_report.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding='utf-8')
