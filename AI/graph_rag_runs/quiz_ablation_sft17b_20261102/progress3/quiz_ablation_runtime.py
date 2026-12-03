"""Paired four-context ablation with the frozen selected SFT adapter."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import random
import time

from minimal_codec import MINIMAL_INSTRUCTION,MinimalQuestion,parse_minimal

ARMS=['text','graph_auto','graph_reviewed','text_graph_auto']
MODEL='Qwen/Qwen3-1.7B'
REVISION='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e'
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix('.partial')
    q.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8');q.replace(p)

def messages(goal,context):
    return [dict(role='system',content=MINIMAL_INSTRUCTION),dict(role='user',content=f'Hãy soạn một câu trắc nghiệm đáp ứng yêu cầu: {goal}\nTài liệu:\n{context}')]

def main(root):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM,BitsAndBytesConfig,set_seed
    from peft import PeftModel
    from constrained import tokenizer_data,batched_prefix
    root=Path(root);out=root/'results';out.mkdir(exist_ok=True)
    manifest=read(root/'manifest.json')
    for name,digest in manifest['files'].items():assert sha(root/name)==digest,name
    assert torch.cuda.is_available() and 'T4' in torch.cuda.get_device_name(0)
    set_seed(42);tok=AutoTokenizer.from_pretrained(root/'tokenizer',local_files_only=True)
    tok.chat_template=(root/'tokenizer/chat_template.jinja').read_text(encoding='utf8');tok.padding_side='left'
    data=tokenizer_data(tok)
    schema={'anyOf':[MinimalQuestion.model_json_schema(),{'type':'null'}]}
    base=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,torch_dtype=torch.float16,device_map={'':0},
        trust_remote_code=False,attn_implementation='sdpa',quantization_config=BitsAndBytesConfig(load_in_4bit=True,
        bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.float16))
    model=PeftModel.from_pretrained(base,root/'adapter',is_trainable=False);model.eval();model.config.use_cache=True
    config=dict(model=MODEL,revision=REVISION,adapter_sha256=sha(root/'adapter/adapter_model.safetensors'),cpt_weights_loaded=False,
        manifest_sha256=sha(root/'manifest.json'),runtime_sha256=sha(__file__),chat_template_sha256=sha(root/'tokenizer/chat_template.jinja'),
        instruction=MINIMAL_INSTRUCTION,batch=4,max_new_tokens=384,repetition_penalty=1.05,do_sample=False,thinking=False,
        quantization='NF4 double quant FP16',guided=True,seed=42,retries=0,answer_seeds_supplied=False,
        gpu=torch.cuda.get_device_name(0),torch=torch.__version__,packages={n:importlib.metadata.version(n) for n in ['transformers','peft','accelerate','bitsandbytes','lm-format-enforcer']})
    if (out/'config.json').exists():assert read(out/'config.json')==config
    else:save(out/'config.json',config)
    tasks=read(root/'tasks.json');contexts=read(root/'contexts.json');assert len(tasks)==24
    eos=model.generation_config.eos_token_id;eos=set(eos if isinstance(eos,list) else [eos])
    for index,task in enumerate(tasks):
        dest=out/(task['id']+'.json')
        if dest.exists():continue
        arms=ARMS.copy();random.Random(701+index).shuffle(arms)
        chats=[messages(task['goal'],contexts[task['chunk_id']][a]) for a in arms]
        rendered=[tok.apply_chat_template(c,tokenize=False,add_generation_prompt=True,enable_thinking=False) for c in chats]
        lengths=[len(tok(s,add_special_tokens=False)['input_ids']) for s in rendered]
        assert max(lengths)<=4096,'No truncation permitted'
        inputs=tok(rendered,return_tensors='pt',padding=True,add_special_tokens=False).to('cuda')
        started=time.monotonic()
        with torch.inference_mode():seqs=model.generate(**inputs,do_sample=False,max_new_tokens=384,repetition_penalty=1.05,
            pad_token_id=tok.pad_token_id,prefix_allowed_tokens_fn=batched_prefix(data,[schema]*4))
        elapsed=time.monotonic()-started;record=dict(id=task['id'],chunk_id=task['chunk_id'],batch_seconds=elapsed,arm_order=arms,outputs={})
        for i,arm in enumerate(arms):
            ids=seqs[i,inputs['input_ids'].shape[-1]:].tolist();stop=next((j+1 for j,t in enumerate(ids) if t in eos),len(ids))
            raw=tok.decode(ids[:stop],skip_special_tokens=True);error=None
            try:parse_minimal(raw)
            except (ValueError,TypeError) as e:error=str(e)[:400]
            record['outputs'][arm]=dict(raw=raw,input_tokens=lengths[i],new_tokens=stop,hit_token_cap=stop>=384,error=error,
                prompt_sha256=hashlib.sha256(rendered[i].encode()).hexdigest(),context_sha256=hashlib.sha256(contexts[task['chunk_id']][arm].encode()).hexdigest())
        save(dest,record);print('CASE_COMPLETE',task['id'],index+1,'/24',flush=True)
    records=[read(out/(t['id']+'.json')) for t in tasks];assert len(records)==24
    for arm in ARMS:save(out/(arm+'.json'),[dict(id=r['id'],raw=r['outputs'][arm]['raw']) for r in records])
    save(out/'completed.json',dict(tasks=24,outputs=96,config_sha256=sha(out/'config.json'),
        variant_sha256={a:sha(out/(a+'.json')) for a in ARMS},status='generated_awaiting_source_review'))
    print('ABLATION_COMPLETE 96',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);main(p.parse_args().root)
