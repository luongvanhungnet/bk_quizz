"""Test whether explicit tokenizer alphabet fixes nested-parser Unicode replay."""
import json
import sys
from pathlib import Path
import torch
from transformers import AutoTokenizer
from lmformatenforcer import JsonSchemaParser, TokenEnforcer
from lmformatenforcer.characterlevelparser import CharacterLevelParserConfig
ROOT = Path('/content/bkquiz_repair200_20261031')
sys.path.insert(0, str(ROOT))
from minimal_codec import MinimalQuestion
from constrained import tokenizer_data
tok = AutoTokenizer.from_pretrained(str(ROOT/'tokenizer'), local_files_only=True)
data = tokenizer_data(tok)
schema = {'anyOf': [MinimalQuestion.model_json_schema(), {'type': 'null'}]}
prompt = tok.apply_chat_template([{'role':'user','content':'Tạo quiz.'}], tokenize=True,
    add_generation_prompt=True, enable_thinking=False)
results=[]
for explicit in [False, True]:
    for answer in ['Đúng','Đỉnh ngăn xếp','Tập con','0','Sai','Hàm khả vi']:
        config=CharacterLevelParserConfig(alphabet=data.tokenizer_alphabet) if explicit else None
        parser=JsonSchemaParser(schema, config=config)
        enforcer=TokenEnforcer(data,parser)
        target=json.dumps(dict(question='Câu hỏi?',answer=answer,distractors=['B','C','D']),ensure_ascii=False,separators=(',',':'))
        current=list(prompt);blocked=None
        for index,token in enumerate(tok.encode(target,add_special_tokens=False)):
            allowed=enforcer.get_allowed_tokens(current).allowed_tokens
            if token not in allowed:
                blocked=dict(index=index,token=token,prefix=tok.decode(current[len(prompt):]),eos_allowed=tok.eos_token_id in allowed)
                break
            current.append(token)
        result=dict(explicit_alphabet=explicit,answer=answer,blocked=blocked,passed=blocked is None)
        results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
(ROOT/'grammar_config_report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
