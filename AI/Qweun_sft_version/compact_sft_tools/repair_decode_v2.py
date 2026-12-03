"""Fresh-checkpoint validation and final test with explicit Unicode grammar, batch 4."""
import argparse
import gc
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import zipfile

ROOT = Path('/content/bkquiz_repair200_20261031')
OUT = ROOT/'redecode_v2'
sys.path.insert(0, str(ROOT))


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(name, paths):
    path=OUT/name
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as archive:
        for item in paths:
            archive.write(item,item.relative_to(OUT))
    print('RESULT_BUNDLE',path.name,sha(path),flush=True)


def main(stage):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM,BitsAndBytesConfig,set_seed
    from peft import PeftModel
    from lmformatenforcer import JsonSchemaParser,TokenEnforcer
    from lmformatenforcer.characterlevelparser import CharacterLevelParserConfig
    from constrained import tokenizer_data
    from minimal_codec import MinimalQuestion,parse_minimal
    assert torch.cuda.is_available()
    for name,digest in read(ROOT/'bundle_hashes.json').items():
        assert sha(ROOT/name)==digest,name
    tok=AutoTokenizer.from_pretrained(str(ROOT/'tokenizer'),local_files_only=True)
    tok.chat_template=(ROOT/'tokenizer/chat_template.jinja').read_text(encoding='utf-8')
    tok.padding_side='left'
    data=tokenizer_data(tok)
    schema={'anyOf':[MinimalQuestion.model_json_schema(),{'type':'null'}]}
    def enforcer():
        # Config must reach nested schema parsers at construction time.
        return TokenEnforcer(data,JsonSchemaParser(schema,
            config=CharacterLevelParserConfig(alphabet=data.tokenizer_alphabet)))
    # Check every reference at character/schema level. LMFE may exclude compound
    # boundary tokens while allowing the same JSON via smaller token sequences.
    checked=0
    for split in ['train','validation','test']:
        for line in (ROOT/'data'/f'{split}.messages.jsonl').read_text(encoding='utf-8').splitlines():
            chat=json.loads(line)['messages']
            target=chat[-1]['content']
            parse_minimal(target)
            parser=JsonSchemaParser(schema,config=CharacterLevelParserConfig(alphabet=data.tokenizer_alphabet))
            for char in target:
                assert char in parser.get_allowed_characters(),(split,target,char)
                parser=parser.add_character(char)
            assert parser.can_end()
            checked+=1
    assert checked==250
    for answer in ['Đúng','Đỉnh ngăn xếp','Tập con','0','Sai','Hàm khả vi']:
        target=json.dumps(dict(question='Câu hỏi?',answer=answer,distractors=['B','C','D']),ensure_ascii=False,separators=(',',':'))
        checker=enforcer();current=[151644,872,198]
        for token in tok.encode(target,add_special_tokens=False):
            allowed=checker.get_allowed_tokens(current).allowed_tokens
            assert tok.eos_token_id not in allowed and token in allowed,(answer,token)
            current.append(token)
        assert tok.eos_token_id in checker.get_allowed_tokens(current).allowed_tokens
    print('REFERENCE_SCHEMA_250_AND_UNICODE_TOKENS_OK',flush=True)
    complete=read(ROOT/'results/validation_completed.json')
    for name,digest in complete['candidates'].items():
        assert sha(ROOT/name)==digest,name
    OUT.mkdir(exist_ok=True)
    config=dict(parent_runtime_sha256=sha(ROOT/'repair_runtime.py'),runtime_sha256=sha(Path(__file__)),
        dataset_manifest_sha256=sha(ROOT/'data/manifest.json'),batch_size=4,explicit_unicode_alphabet=True,
        checkpoint_inference='fresh base plus saved adapter; nonquantized modules use base fp16 on T4',
        max_new_tokens=384,repetition_penalty=1.05,do_sample=False,seed=42,
        test_used_for_selection=False,reason='Default nested JSON parser blocked valid Vietnamese token paths; corrected before test')
    save(OUT/'results/decode_config.json',config)
    dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    def base():
        set_seed(42)
        return AutoModelForCausalLM.from_pretrained('Qwen/Qwen3-1.7B',
            revision='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e',trust_remote_code=False,
            device_map={'':0},torch_dtype=dtype,attn_implementation='sdpa',
            quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',
                bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype))
    def generate(model,split,path,guided,repair):
        chats=[json.loads(l)['messages'][:-1] for l in (ROOT/'data'/f'{split}.messages.jsonl').read_text(encoding='utf-8').splitlines()]
        records=[json.loads(l) for l in (ROOT/'data/tokenized'/f'{split}.jsonl').read_text(encoding='utf-8').splitlines()]
        results=[dict(id=r['id'],attempts=[],guided=guided) for r in records]
        pending=list(range(len(chats)));model.eval();model.config.use_cache=True
        eos=model.generation_config.eos_token_id
        eos_tokens=set(eos if isinstance(eos,list) else [eos])
        for attempt in range(2 if repair else 1):
            retry=[]
            for start in range(0,len(pending),4):
                indices=pending[start:start+4]
                texts=[tok.apply_chat_template(chats[i],tokenize=False,add_generation_prompt=True,enable_thinking=False) for i in indices]
                inputs=tok(texts,return_tensors='pt',padding=True,add_special_tokens=False).to('cuda')
                parsers=[enforcer() for _ in indices]
                def prefix(batch_id,sent):
                    return parsers[batch_id].get_allowed_tokens(sent.tolist()).allowed_tokens
                extra={'prefix_allowed_tokens_fn':prefix} if guided else {}
                begin=time.monotonic()
                with torch.inference_mode():
                    sequences=model.generate(**inputs,do_sample=False,max_new_tokens=384,
                        repetition_penalty=1.05,pad_token_id=tok.pad_token_id,**extra)
                elapsed=time.monotonic()-begin
                for offset,index in enumerate(indices):
                    tail=sequences[offset,inputs['input_ids'].shape[-1]:].tolist()
                    stop=next((j+1 for j,t in enumerate(tail) if t in eos_tokens),len(tail))
                    raw=tok.decode(tail[:stop],skip_special_tokens=True);error=None
                    try:parse_minimal(raw)
                    except (ValueError,TypeError) as e:error=str(e).split('For further')[0][:500]
                    results[index]['attempts'].append(dict(raw=raw,error=error,new_tokens=stop,
                        seconds=elapsed/len(indices),batch_seconds=elapsed,batch_size=len(indices)))
                    results[index]['raw']=raw
                    if error is not None and attempt==0 and repair:
                        chats[index]+=[{'role':'assistant','content':raw},{'role':'user','content':
                            'Đầu ra bị lỗi: '+error+'. Hãy tạo lại đúng yêu cầu ban đầu, các đáp án phải khác nhau.'}]
                        retry.append(index)
                # Preserve only complete records, including first attempts during repair.
                save(path,[r for r in results if r['attempts']])
                print('GENERATED_BATCH',path.name,attempt,[results[i]['id'] for i in indices],flush=True)
            pending=retry
            if not pending:break
        assert len(results)==len(records) and all(r['attempts'] for r in results)
        save(path,results)
    if stage=='validation':
        if (OUT/'results/validation_completed.json').exists():
            raise ValueError('Preserve completed corrected validation')
        for adapter in sorted(complete['candidates']):
            checkpoint=Path(adapter).parent;step=checkpoint.name.split('-')[-1]
            path=OUT/checkpoint.parent/f'validation-step-{step}.json'
            if path.exists():raise ValueError('Preserve existing corrected output')
            model=PeftModel.from_pretrained(base(),str(ROOT/checkpoint),is_trainable=False)
            generate(model,'validation',path,guided=True,repair=False)
            del model;gc.collect();torch.cuda.empty_cache()
        files=[p for p in (OUT/'results').rglob('*.json')]
        save(OUT/'results/validation_completed.json',dict(status='corrected_validation_awaiting_source_review',
            candidates=complete['candidates'],validation_files={p.relative_to(OUT).as_posix():sha(p) for p in files},
            test_executed=False,parent_validation_sha256=sha(ROOT/'results/validation_completed.json')))
        pack('repair200_v2_validation.zip',[*files,OUT/'results/validation_completed.json'])
    else:
        selected=read(OUT/'selection.json');checkpoint=(ROOT/selected['checkpoint']).resolve()
        assert checkpoint.is_relative_to((ROOT/'results').resolve())
        assert sha(checkpoint/'adapter_model.safetensors')==selected['adapter_sha256']
        assert selected['test_used_for_selection'] is False
        final=OUT/'results/final';final.mkdir(exist_ok=False)
        save(final/'selection.json',selected)
        for label in ['base','sft']:
            model=base()
            if label=='sft':model=PeftModel.from_pretrained(model,str(checkpoint),is_trainable=False)
            for guided in [False,True]:
                path=final/f'{label}-{"guided" if guided else "raw"}.json'
                generate(model,'test',path,guided=guided,repair=guided)
            if label=='sft':
                model.save_pretrained(final/'adapter');tok.save_pretrained(final/'adapter')
            del model;gc.collect();torch.cuda.empty_cache()
        save(final/'completed.json',dict(status='selected_model_tested',selection=selected,
            test_used_for_selection=False,adapter_sha256=sha(final/'adapter/adapter_model.safetensors')))
        pack('repair200_v2_final.zip',[p for p in final.rglob('*') if p.is_file()]+
            [OUT/'results/decode_config.json',OUT/'results/validation_completed.json'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['validation','test'],required=True)
    main(parser.parse_args().stage)
