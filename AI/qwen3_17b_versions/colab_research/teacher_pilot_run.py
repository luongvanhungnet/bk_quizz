"""One frozen teacher-SFT vs base experiment. Never selects on test generations."""
import gc
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import time

def save(p,value):
    p=Path(p);p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')

def read(p):
    return [json.loads(s) for s in Path(p).read_text(encoding='utf8').splitlines() if s.strip()]

def main(root):
    os.environ['WANDB_DISABLED']='true'
    import torch
    import torch.nn.functional as F
    from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig,Trainer,TrainingArguments,set_seed
    from peft import LoraConfig,get_peft_model,prepare_model_for_kbit_training,PeftModel
    root=Path(root);out=root/'results';out.mkdir(exist_ok=False)
    config=json.loads((root/'config.json').read_text())
    for name,digest in json.loads((root/'bundle_hashes.json').read_text()).items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    assert torch.cuda.is_available(),'CUDA required; no silent CPU fallback'
    rows={s:read(root/f'{s}.jsonl') for s in ('train','validation','test')}
    assert {s:len(r) for s,r in rows.items()}=={'train':48,'validation':12,'test':24}
    save(out/'environment.json',{'gpu':torch.cuda.get_device_name(0),'torch':torch.__version__,'packages':{n:importlib.metadata.version(n) for n in ('transformers','peft','accelerate','bitsandbytes')},'config':config})
    tokenizer=AutoTokenizer.from_pretrained(config['base_model'],revision=config['revision'],trust_remote_code=False)
    tokenizer.pad_token=tokenizer.eos_token;tokenizer.padding_side='left'
    tokenizer.save_pretrained(out/'tokenizer')
    def load():
        model=AutoModelForCausalLM.from_pretrained(config['base_model'],revision=config['revision'],trust_remote_code=False,
           quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.float16),torch_dtype=torch.float16,device_map={'':0},attn_implementation='sdpa')
        return prepare_model_for_kbit_training(model,use_gradient_checkpointing=False)
    set_seed(config['seed']);model=load()
    def generate(label):
        model.eval();model.config.use_cache=True;model.gradient_checkpointing_disable()
        all_results=[]
        for begin in range(0,len(rows['test']),config['generation_batch_size']):
            batch=rows['test'][begin:begin+config['generation_batch_size']]
            texts=[tokenizer.apply_chat_template(r['messages'],tokenize=False,add_generation_prompt=True,enable_thinking=False) for r in batch]
            inputs=tokenizer(texts,return_tensors='pt',padding=True,add_special_tokens=False).to('cuda')
            torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();start=time.monotonic()
            with torch.inference_mode():
                generated=model.generate(**inputs,do_sample=False,num_beams=1,max_new_tokens=config['max_new_tokens'],max_time=150,repetition_penalty=1.05,pad_token_id=tokenizer.pad_token_id,eos_token_id=tokenizer.eos_token_id,logits_to_keep=1)
            torch.cuda.synchronize();elapsed=time.monotonic()-start
            for r,tokens in zip(batch,generated[:,inputs.input_ids.shape[1]:]):
                seq=tokens.tolist();n=seq.index(tokenizer.eos_token_id)+1 if tokenizer.eos_token_id in seq else len(seq)
                all_results.append({'id':r['id'],'level':r['level'],'expected_refusal':r['target'] is None,'raw':tokenizer.decode(seq[:n],skip_special_tokens=True),'new_tokens':n,'batch_seconds':elapsed,'batch_size':len(batch),'peak_allocated_bytes':torch.cuda.max_memory_allocated(),'hit_token_cap':n>=config['max_new_tokens']})
            save(out/f'{label}.generations.json',all_results)
            print(json.dumps({'event':'generated','model':label,'completed':len(all_results),'batch_seconds':elapsed}),flush=True)
            del inputs,generated
        model.config.use_cache=False
    # Base outputs are frozen before training; the training process never reads them.
    frozen_base=root/'base-frozen.json'
    if frozen_base.exists():
        frozen=json.loads(frozen_base.read_text())
        assert len(frozen)==24 and {r['id'] for r in frozen}=={r['id'] for r in rows['test']}
        save(out/'base.generations.json',frozen)
        print('REUSED_FROZEN_BASE',hashlib.sha256(frozen_base.read_bytes()).hexdigest(),flush=True)
    else:
        generate('base')
    data={}
    for split in ('train','validation'):
        data[split]=[]
        for r in rows[split]:
            target=json.dumps(r['target'],ensure_ascii=False,separators=(',',':'))
            full=r['messages']+[{'role':'assistant','content':target}]
            ids=tokenizer.apply_chat_template(full,tokenize=True,enable_thinking=False)
            prefix=tokenizer.apply_chat_template(r['messages'],tokenize=True,add_generation_prompt=True,enable_thinking=False)
            assert ids[:len(prefix)]==prefix
            assert len(ids)<=config['max_length'],(r['id'],len(ids))
            end=ids.index(tokenizer.eos_token_id,len(prefix))+1
            data[split].append({'input_ids':ids,'attention_mask':[1]*len(ids),'labels':[-100]*len(prefix)+ids[len(prefix):end]+[-100]*(len(ids)-end)})
    save(out/'tokenization.json',{s:{'samples':len(rs),'max_length':max(len(r['input_ids']) for r in rs),'supervised_tokens':sum(sum(t!=-100 for t in r['labels']) for r in rs)} for s,rs in data.items()})
    set_seed(config['seed'])
    model=get_peft_model(model,LoraConfig(r=config['lora_rank'],lora_alpha=config['lora_alpha'],lora_dropout=.05,bias='none',task_type='CAUSAL_LM',target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']))
    model.enable_input_require_grads();model.config.use_cache=False
    def collate(batch):
        size=max(len(r['input_ids']) for r in batch)
        return {k:torch.tensor([r[k]+[pad]*(size-len(r[k])) for r in batch],dtype=torch.long) for k,pad in [('input_ids',tokenizer.pad_token_id),('attention_mask',0),('labels',-100)]}
    class SampleBalancedTrainer(Trainer):
        def compute_loss(self,model,inputs,return_outputs=False,num_items_in_batch=None):
            labels=inputs.pop('labels');output=model(**inputs,use_cache=False)
            losses=F.cross_entropy(output.logits[:,:-1,:].float().transpose(1,2),labels[:,1:],ignore_index=-100,reduction='none')
            mask=labels[:,1:]!=-100
            loss=(losses.sum(dim=1)/mask.sum(dim=1).clamp_min(1)).mean()
            return (loss,output) if return_outputs else loss
    args=TrainingArguments(output_dir=str(out/'checkpoints'),num_train_epochs=config['epochs'],per_device_train_batch_size=1,per_device_eval_batch_size=1,gradient_accumulation_steps=config['gradient_accumulation_steps'],learning_rate=config['learning_rate'],weight_decay=.01,warmup_ratio=.1,lr_scheduler_type='cosine',fp16=True,bf16=False,gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},optim='adamw_torch',logging_steps=1,eval_strategy='epoch',save_strategy='epoch',save_total_limit=2,load_best_model_at_end=True,metric_for_best_model='eval_loss',greater_is_better=False,seed=config['seed'],data_seed=config['seed'],report_to=[],remove_unused_columns=False,label_names=['labels'],prediction_loss_only=True)
    trainer=SampleBalancedTrainer(model=model,args=args,train_dataset=data['train'],eval_dataset=data['validation'],data_collator=collate,processing_class=tokenizer)
    # This custom mean-per-sample loss does not use num_items_in_batch.
    # Tell Trainer to divide by gradient accumulation steps exactly once.
    trainer.model_accepts_loss_kwargs=False
    initial=trainer.evaluate();save(out/'initial_validation.json',initial)
    print('TRAIN_START',flush=True);start=time.monotonic();result=trainer.train()
    assert math.isfinite(result.training_loss)
    trainer.save_model(str(out/'adapter'));trainer.save_state()
    save(out/'training.json',{'seconds':time.monotonic()-start,'metrics':result.metrics,'best_checkpoint':trainer.state.best_model_checkpoint,'best_validation_loss':trainer.state.best_metric,'test_used_for_selection':False,'sample_balanced_loss':True})
    # Reload the selected adapter into a fresh identically prepared quantized base.
    del trainer,model;gc.collect();torch.cuda.empty_cache()
    model=load();model=PeftModel.from_pretrained(model,str(out/'adapter'),is_trainable=False)
    generate('sft')
    save(out/'completed.json',{'status':'completed','test_cases':24,'comparison':'same frozen inputs, greedy raw decoding, no grammar/repair/retry','semantic_quality_verified':False,'teacher_model_id_verified':False})
    print('PILOT_COMPLETED',flush=True)

if __name__=='__main__':
    import sys
    main(sys.argv[1])
