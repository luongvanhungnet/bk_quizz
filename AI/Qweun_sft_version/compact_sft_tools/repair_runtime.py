"""Two-LR experiment. Validation outputs are returned before a separate test stage."""
import argparse,gc,hashlib,importlib.metadata,json,math,os,re,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODEL='Qwen/Qwen3-1.7B';REV='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e'
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def rows(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').split('\n') if l.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bundle(name,paths):
    out=ROOT/name
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            if p.is_file():z.write(p,p.relative_to(ROOT))
    print('RESULT_BUNDLE',name,sha(out),flush=True)

def main(stage):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM,BitsAndBytesConfig,Trainer,TrainingArguments,TrainerCallback,set_seed
    from peft import get_peft_model,LoraConfig,prepare_model_for_kbit_training,PeftModel
    from minimal_codec import parse_minimal,MinimalQuestion,normalize
    from constrained import tokenizer_data,Prefix
    from lmformatenforcer import JsonSchemaParser
    assert torch.cuda.is_available()
    for name,h in read(ROOT/'bundle_hashes.json').items():assert sha(ROOT/name)==h,name
    tok=AutoTokenizer.from_pretrained(str(ROOT/'tokenizer'),local_files_only=True)
    tok.chat_template=(ROOT/'tokenizer/chat_template.jinja').read_text(encoding='utf-8')
    chats={s:rows(ROOT/'data'/f'{s}.messages.jsonl') for s in ['train','validation','test']}
    data={s:rows(ROOT/'data/tokenized'/f'{s}.jsonl') for s in chats}
    assert {s:len(r) for s,r in data.items()}=={'train':200,'validation':20,'test':30}
    for split in data:
        for r,c in zip(data[split],chats[split],strict=True):
            ids=tok.apply_chat_template(c['messages'],tokenize=True,enable_thinking=False)
            prefix=tok.apply_chat_template(c['messages'][:-1],tokenize=True,add_generation_prompt=True,enable_thinking=False)
            start=len(prefix);end=ids.index(tok.eos_token_id,start)+1
            assert ids==r['input_ids'] and ids[:start]==prefix and len(ids)<=1536
            assert r['labels']==[-100]*start+ids[start:end]+[-100]*(len(ids)-end)
    schema={'anyOf':[MinimalQuestion.model_json_schema(),{'type':'null'}]}
    for fixture in ['null','{"question":"Hỏi?","answer":"A","distractors":["B","C","D"]}']:
        parser=JsonSchemaParser(schema)
        for ch in fixture:parser=parser.add_character(ch)
        assert parser.can_end()
    print('PREFLIGHT_OK',flush=True)
    token_data=tokenizer_data(tok)
    bf16=torch.cuda.is_bf16_supported();dtype=torch.bfloat16 if bf16 else torch.float16
    output=ROOT/'results';output.mkdir(exist_ok=True)
    environment=dict(gpu=torch.cuda.get_device_name(0),torch=torch.__version__,packages={n:importlib.metadata.version(n) for n in ['transformers','peft','bitsandbytes','lm-format-enforcer']})
    save(output/'environment.json',environment)
    config=dict(model=MODEL,revision=REV,lrs=[2e-5,5e-5],epochs=2,batch=2,accumulation=4,rank=16,alpha=32,
                seed=42,max_new_tokens=384,selection='manual source-based validation review; test after locked selection',
                dataset_sha256=sha(ROOT/'data/manifest.json'),runtime_sha256=sha(Path(__file__)),cpt_weights_loaded=False)
    save(output/'config.json',config)
    def base():
        set_seed(42)
        return AutoModelForCausalLM.from_pretrained(MODEL,revision=REV,trust_remote_code=False,device_map={'':0},
            torch_dtype=dtype,attn_implementation='sdpa',quantization_config=BitsAndBytesConfig(load_in_4bit=True,
                bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype))
    def generate(model,split,path,guided=True,repair=False):
        prior_mode=model.training;model.eval();model.config.use_cache=True;out=[]
        for row,chat in zip(data[split],chats[split],strict=True):
            messages=chat['messages'][:-1];attempts=[]
            for attempt in range(2 if repair else 1):
                ids=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=False,return_tensors='pt').to('cuda')
                begin=time.monotonic();extra={'prefix_allowed_tokens_fn':Prefix(token_data,schema)} if guided else {}
                with torch.inference_mode():
                    seq=model.generate(ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=384,
                        pad_token_id=tok.pad_token_id,repetition_penalty=1.05,**extra)
                text=tok.decode(seq[0,ids.shape[-1]:],skip_special_tokens=True);error=None
                try:parse_minimal(text)
                except (ValueError,TypeError) as e:error=str(e).split('For further')[0][:500]
                attempts.append(dict(raw=text,error=error,seconds=time.monotonic()-begin,new_tokens=int(seq.shape[-1]-ids.shape[-1])))
                if error is None:break
                messages=messages+[{'role':'assistant','content':text},{'role':'user','content':'Đầu ra bị lỗi: '+error+'. Hãy tạo lại đúng yêu cầu ban đầu, các đáp án phải khác nhau.'}]
            out.append(dict(id=row['id'],attempts=attempts,raw=attempts[-1]['raw'],guided=guided))
            save(path,out)
            print('GENERATED',path.name,row['id'],flush=True)
        model.config.use_cache=False;model.train(prior_mode)
        return out
    def collate(rs):
        n=max(len(r['input_ids']) for r in rs)
        return {k:torch.tensor([r[k]+[pad]*(n-len(r[k])) for r in rs],dtype=torch.long) for k,pad in [('input_ids',tok.pad_token_id),('attention_mask',0),('labels',-100)]}
    clean=lambda rs:[{k:r[k] for k in ['input_ids','attention_mask','labels']} for r in rs]
    if stage=='train':
        if (output/'validation_completed.json').exists():raise ValueError('Validation stage already completed; preserve run')
        for label,lr in [('lr2e5',2e-5),('lr5e5',5e-5)]:
            folder=output/label
            if folder.exists():raise ValueError('Nonempty candidate exists; use a new experiment')
            model=base();model.config.use_cache=False
            model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False})
            model=get_peft_model(model,LoraConfig(r=16,lora_alpha=32,lora_dropout=.05,bias='none',task_type='CAUSAL_LM',
                target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']))
            class ValidationGeneration(TrainerCallback):
                def on_evaluate(self,args,state,control,model=None,**kwargs):
                    if state.global_step:
                        generate(model,'validation',folder/f'validation-step-{state.global_step}.json',guided=True)
            settings=TrainingArguments(output_dir=str(folder),per_device_train_batch_size=2,per_device_eval_batch_size=1,
                gradient_accumulation_steps=4,num_train_epochs=2,learning_rate=lr,warmup_ratio=.1,lr_scheduler_type='cosine',
                weight_decay=.01,fp16=not bf16,bf16=bf16,gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
                logging_steps=1,save_strategy='epoch',eval_strategy='epoch',save_total_limit=2,load_best_model_at_end=False,
                report_to=[],seed=42,data_seed=42,remove_unused_columns=False,label_names=['labels'],optim='adamw_torch')
            trainer=Trainer(model=model,args=settings,train_dataset=clean(data['train']),eval_dataset=clean(data['validation']),
                data_collator=collate,processing_class=tok,callbacks=[ValidationGeneration()])
            result=trainer.train();assert math.isfinite(result.training_loss)
            trainer.save_state();save(folder/'training_complete.json',dict(metrics=result.metrics,steps=trainer.state.global_step))
            del trainer,model;gc.collect();torch.cuda.empty_cache()
        files=[p for p in output.rglob('*') if p.is_file() and p.suffix=='.json' and not any(x.startswith('checkpoint-') for x in p.parts)]
        candidates={str(p.relative_to(ROOT)):sha(p) for p in output.glob('*/checkpoint-*/adapter_model.safetensors')}
        save(output/'validation_completed.json',dict(status='awaiting_validation_review_before_test',candidates=candidates,
            validation_files={str(p.relative_to(ROOT)):sha(p) for p in files},test_executed=False))
        bundle('repair200_validation.zip',[*files,output/'validation_completed.json'])
    elif stage=='test':
        selected=read(ROOT/'selection.json');checkpoint=(ROOT/selected['checkpoint']).resolve()
        assert checkpoint.is_relative_to(output.resolve())
        assert sha(checkpoint/'adapter_model.safetensors')==selected['adapter_sha256']
        assert selected['test_used_for_selection'] is False
        final=output/'final';final.mkdir(exist_ok=False)
        save(final/'selection.json',selected)
        model=base()
        for guided in [False,True]:generate(model,'test',final/('base-guided.json' if guided else 'base-raw.json'),guided=guided,repair=guided)
        del model;gc.collect();torch.cuda.empty_cache()
        model=PeftModel.from_pretrained(base(),str(checkpoint),is_trainable=False)
        for guided in [False,True]:generate(model,'test',final/('sft-guided.json' if guided else 'sft-raw.json'),guided=guided,repair=guided)
        model.save_pretrained(final/'adapter');tok.save_pretrained(final/'adapter')
        save(final/'completed.json',dict(status='selected_model_tested',test_used_for_selection=False,
            adapter_sha256=sha(final/'adapter/adapter_model.safetensors'),selection=selected))
        keep=[p for p in final.rglob('*') if p.is_file()]+[output/'config.json',output/'environment.json',output/'validation_completed.json']
        bundle('repair200_final.zip',keep)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['train','test'],required=True);main(p.parse_args().stage)
