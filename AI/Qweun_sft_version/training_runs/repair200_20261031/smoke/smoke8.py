"""Small authorized base+SFT experiment; frozen validation selects checkpoint."""
import gc
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parent
REVISION = '70d244cc86ccca08cf5af4e1e306ecf908b1ad5e'
MODEL = 'Qwen/Qwen3-1.7B'


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').split('\n') if line.strip()]


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def main():
    os.environ['WANDB_DISABLED'] = 'true'
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments, set_seed
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA GPU required; CPU training disabled')
    for name, digest in json.loads((ROOT/'bundle_hashes.json').read_text()).items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Bundle integrity mismatch: '+name)
    output = ROOT/'results'
    if output.exists():
        raise ValueError('Preserve existing run; choose a fresh experiment directory')
    output.mkdir()
    splits = {s: read_rows(ROOT/'data'/'tokenized'/f'{s}.jsonl') for s in ('train','validation','test')}
    assert {s:len(r) for s,r in splits.items()} == {'train':8,'validation':8,'test':8}
    for rows in splits.values():
        for row in rows:
            assert len(row['input_ids']) == len(row['labels']) <= 4096
            assert any(x != -100 for x in row['labels'])
    bf16 = torch.cuda.is_bf16_supported()
    dtype = torch.bfloat16 if bf16 else torch.float16
    config = dict(model=MODEL, revision=REVISION, seed=42, epochs=12, learning_rate=2e-4,
                  batch_size=1, gradient_accumulation_steps=1, lora_rank=16, lora_alpha=32,
                  pilot_samples=8, test_for_selection=False, cpt_weights_loaded=False,
                  human_verified=False, expert_verified=False, generation_grammar=False)
    config.update(dataset_sha256=hashlib.sha256((ROOT/'data/manifest.json').read_bytes()).hexdigest(),runtime_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),max_new_tokens=384,contract='minimal-v1')
    save(output/'config.json',config)
    save(output/'environment.json',dict(gpu=torch.cuda.get_device_name(0),torch=torch.__version__,
         packages={n:importlib.metadata.version(n) for n in ('transformers','peft','accelerate','bitsandbytes')}))
    set_seed(42)
    tokenizer = AutoTokenizer.from_pretrained(str(ROOT/'tokenizer'),local_files_only=True,trust_remote_code=False)
    tokenizer.chat_template=(ROOT/'tokenizer'/'chat_template.jinja').read_text(encoding='utf-8')
    if tokenizer.pad_token_id is None: tokenizer.pad_token = tokenizer.eos_token
    # Revalidate the frozen labels against the exact pinned tokenizer before training.
    messages={s:read_rows(ROOT/'data'/f'{s}.messages.jsonl') for s in splits}
    for split in splits:
        for row, msg in zip(splits[split],messages[split]):
            ids=tokenizer.apply_chat_template(msg['messages'],tokenize=True,enable_thinking=False)
            assert ids == row['input_ids'], 'Tokenizer/template drift'
            prefix=tokenizer.apply_chat_template(msg['messages'][:-1],tokenize=True,
                add_generation_prompt=True,enable_thinking=False)
            start=len(prefix);end=ids.index(tokenizer.eos_token_id,start)+1
            assert ids[:start] == prefix
            assert row['labels'] == [-100]*start+ids[start:end]+[-100]*(len(ids)-end)
    model = AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',
          bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype),torch_dtype=dtype,
        device_map={'':0},attn_implementation='sdpa')

    def generate(label):
        model.eval();model.config.use_cache=True
        results=[]
        for row, msg in zip(splits['test'],messages['test']):
            inputs=tokenizer.apply_chat_template(msg['messages'][:-1],tokenize=True,
                add_generation_prompt=True,enable_thinking=False,return_tensors='pt').to('cuda')
            start=time.monotonic()
            with torch.inference_mode():
                tokens=model.generate(inputs,attention_mask=torch.ones_like(inputs),do_sample=False,
                    max_new_tokens=384,pad_token_id=tokenizer.pad_token_id)
            result=dict(id=row['id'],raw=tokenizer.decode(tokens[0,inputs.shape[-1]:],skip_special_tokens=True),
                        seconds=time.monotonic()-start,new_tokens=int(tokens.shape[-1]-inputs.shape[-1]))
            results.append(result)
            save(output/f'{label}.generations.json',results)
            print(json.dumps(dict(event='generation',model=label,id=row['id']),ensure_ascii=False),flush=True)
        model.config.use_cache=False

    # These test outputs are not inspected by any training or checkpoint decision.
    # Initial generation intentionally skipped; train loss measured before/after.
    model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=True,
        gradient_checkpointing_kwargs={'use_reentrant':False})
    model=get_peft_model(model,LoraConfig(r=16,lora_alpha=32,lora_dropout=.05,bias='none',
        task_type='CAUSAL_LM',target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']))
    model.print_trainable_parameters()

    def collate(rows):
        length=max(len(r['input_ids']) for r in rows)
        return {key:torch.tensor([r[key]+[pad]*(length-len(r[key])) for r in rows],dtype=torch.long)
                for key,pad in [('input_ids',tokenizer.pad_token_id),('attention_mask',0),('labels',-100)]}
    settings=TrainingArguments(output_dir=str(output/'checkpoints'),num_train_epochs=12,
        per_device_train_batch_size=1,per_device_eval_batch_size=1,gradient_accumulation_steps=1,
        learning_rate=2e-4,weight_decay=.01,warmup_ratio=.05,lr_scheduler_type='constant_with_warmup',
        fp16=not bf16,bf16=bf16,gradient_checkpointing=True,
        gradient_checkpointing_kwargs={'use_reentrant':False},optim='adamw_torch',
        logging_steps=1,eval_strategy='no',save_strategy='no',save_total_limit=2,
        load_best_model_at_end=False,metric_for_best_model='eval_loss',greater_is_better=False,
        seed=42,data_seed=42,report_to=[],remove_unused_columns=False,label_names=['labels'])
    clean=lambda rows:[{k:r[k] for k in ('input_ids','attention_mask','labels')} for r in rows]
    trainer=Trainer(model=model,args=settings,train_dataset=clean(splits['train']),
        eval_dataset=clean(splits['validation']),data_collator=collate,processing_class=tokenizer)
    initial=trainer.evaluate(metric_key_prefix='initial_validation')
    save(output/'initial_validation.json',initial)
    result=trainer.train()
    assert math.isfinite(result.training_loss)
    trainer.save_model(str(output/'adapter')); tokenizer.save_pretrained(output/'adapter')
    trainer.save_state()
    validation=trainer.evaluate(metric_key_prefix='validation')
    test=trainer.evaluate(eval_dataset=clean(splits['test']),metric_key_prefix='test')
    generate('sft')
    save(output/'completed.json',dict(status='completed_memorization_diagnostic_only',train=result.metrics,
         initial_validation=initial,validation=validation,test=test,global_step=trainer.state.global_step,
         best_checkpoint=trainer.state.best_model_checkpoint,semantic_improvement_measured=False,
         training_variant='smoke8_same_examples_not_heldout',test_used_for_selection=False))
    import zipfile
    bundle=ROOT/'smoke8_results.zip'
    with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in output.rglob('*'):
            if path.is_file() and 'checkpoints' not in path.parts:
                archive.write(path,path.relative_to(output))
    print('PILOT_COMPLETED',str(bundle),hashlib.sha256(bundle.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
