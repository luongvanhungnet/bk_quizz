"""Bounded batched matrix with native C++ JSON decoding; separate protocol from LMFE runs."""
import argparse
import gc
import hashlib
import importlib.metadata
import json
from pathlib import Path
import time
import traceback
from benchmark_matrix import MODEL, REVISION, LEVELS, build_messages, codec, canonical_quiz, sha, save

def shorten(schema, kind):
    schema=json.loads(json.dumps(schema))
    def visit(node):
        if isinstance(node,dict):
            if 'maxLength' in node: node['maxLength']=min(node['maxLength'],400)
            for value in node.values(): visit(value)
        elif isinstance(node,list):
            for value in node: visit(value)
    visit(schema)
    if kind=='minimal':
        schema['properties']['answer']['maxLength']=240
        schema['properties']['distractors']['items']['maxLength']=240
    elif kind=='compact':
        q=schema['properties']['questions']['items']['properties']
        q['options']['items']['maxLength']=240
        q['evidence_ids']['maxItems']=3
    return schema

def execute(root,drive_adapter,only=None):
    import torch
    import xgrammar as xgr
    from xgrammar.contrib.hf import LogitsProcessor
    from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig,set_seed
    from peft import PeftModel,prepare_model_for_kbit_training
    assert torch.cuda.is_available()
    root=Path(root);manifest=json.loads((root/'manifest.json').read_text())
    for name,digest in manifest['files'].items():
        assert sha(root/name)==digest, name
    snapshot=json.loads((root/'snapshot.json').read_text(encoding='utf-8'))
    out=root/'outputs';out.mkdir(exist_ok=True)
    tokenizer=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    tokenizer.padding_side='left'
    if tokenizer.pad_token_id is None:tokenizer.pad_token=tokenizer.eos_token
    variants=[v for v in manifest['variants'] if only is None or v['id']==only]
    for variant in variants:
        name=variant['id'];model=None
        try:
            begin=time.perf_counter()
            model=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,
                torch_dtype=torch.float16,device_map={'':0},attn_implementation='sdpa',
                quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.float16))
            model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=False)
            adapter=None
            if name!='base':
                adapter=Path(drive_adapter) if name=='cpt_it3170' else root/'adapters'/name
                config=json.loads((adapter/'adapter_config.json').read_text())
                assert config['base_model_name_or_path']==MODEL
                if name!='cpt_it3170':assert sha(adapter/'adapter_model.safetensors')==variant['adapter_sha256']
                model=PeftModel.from_pretrained(model,str(adapter),is_trainable=False)
            model.eval();model.requires_grad_(False);model.config.use_cache=True
            loaded=time.perf_counter()-begin
            compiler=xgr.GrammarCompiler(xgr.TokenizerInfo.from_huggingface(tokenizer,vocab_size=model.config.vocab_size))
            pending=[];attempts={}
            for level in LEVELS:
                identity=manifest['benchmark_id']+'-'+name+'-'+level
                if not (out/(identity+'.json')).exists():pending.append(level);attempts[level]=[]
            for attempt in range(1,4):
                if not pending:break
                levels=list(pending);messages=[];schemas=[];requests=[]
                for level in levels:
                    feedback='' if not attempts[level] else 'Sửa lỗi cấu trúc trước đó: '+attempts[level][-1].get('validation_error','')
                    msg,schema=build_messages(snapshot,name,level,feedback)
                    schema=shorten(schema,codec(name))
                    msg[0]['content']=msg[0]['content'].split('schema sau: ')[0]+'schema sau: '+json.dumps(schema,ensure_ascii=False,separators=(',',':'))
                    msg[1]['content']+='\nKhông chèn A/B/C/D hoặc đáp án đúng vào câu hỏi. Các lựa chọn chứa đầy đủ nội dung, không chỉ chữ cái. Viết ngắn gọn, không lặp câu.'
                    messages.append(msg);schemas.append(schema)
                    requests.append({'request_id':manifest['benchmark_id']+'-'+name+'-'+level,'variant':name,'cognitive_level':level,'difficulty':LEVELS[level][0],'messages':msg})
                rendered=[tokenizer.apply_chat_template(msg,tokenize=False,add_generation_prompt=True,enable_thinking=False) for msg in messages]
                inputs=tokenizer(rendered,return_tensors='pt',padding=True,add_special_tokens=False).to('cuda:0')
                width=inputs.input_ids.shape[-1];assert width<=8192
                grammar=[compiler.compile_json_schema(json.dumps(schema,ensure_ascii=False)) for schema in schemas]
                print('BATCH_START',name,levels,'attempt',attempt,flush=True)
                set_seed(42);torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();start=time.perf_counter()
                with torch.inference_mode():
                    generated=model.generate(**inputs,do_sample=False,num_beams=1,max_new_tokens=1400,max_time=150,
                        repetition_penalty=1.05,logits_processor=[LogitsProcessor(grammar)],
                        pad_token_id=tokenizer.pad_token_id,eos_token_id=tokenizer.eos_token_id,logits_to_keep=1)
                torch.cuda.synchronize();elapsed=time.perf_counter()-start;peak=torch.cuda.max_memory_allocated()
                next_pending=[]
                for index,level in enumerate(levels):
                    ids=generated[index,width:].tolist()
                    if tokenizer.eos_token_id in ids:ids=ids[:ids.index(tokenizer.eos_token_id)+1]
                    raw=tokenizer.decode(ids,skip_special_tokens=True);normalized=None
                    record={'attempt':attempt,'raw':raw,'batch_seconds':elapsed,'generation_seconds':elapsed,'batch_size':len(levels),
                        'generated_tokens':len(ids),'input_tokens':int(inputs.attention_mask[index].sum()),
                        'generated_token_ids':ids,'peak_allocated_vram_bytes':peak,
                        'hit_token_cap':len(ids)>=1400 and ids[-1]!=tokenizer.eos_token_id,
                        'hit_time_cap':ids[-1]!=tokenizer.eos_token_id and elapsed>=150}
                    try:normalized=canonical_quiz(raw,codec(name));record['contract_valid']=True
                    except Exception as error:record.update(contract_valid=False,validation_error=str(error))
                    attempts[level].append(record)
                    if not normalized and attempt<3:next_pending.append(level);continue
                    request=requests[index]
                    result={**record,'request_id':request['request_id'],'variant':name,'base_model':MODEL,'revision':REVISION,
                        'benchmark_id':manifest['benchmark_id'],'snapshot_sha256':sha(root/'snapshot.json'),
                        'source_document_id':snapshot['document_id'],'source_owner_id':snapshot['owner_id'],
                        'source_name':snapshot['name'],'source_chunk_count':len(snapshot['chunks']),
                        'retrieved_evidence_ids':[line.split()[1] for line in messages[index][1]['content'].splitlines() if line.startswith('EVIDENCE S')],
                        'cognitive_level':level,'difficulty':LEVELS[level][0],'level_is_requested_not_independently_verified':True,
                        'retrieval_mode':'frozen_task_context_v2','decoder':'xgrammar-0.2.8','quantization':'NF4',
                        'gpu':torch.cuda.get_device_name(0),'load_seconds':loaded,'normalized_quiz':normalized,
                        'request_sha256':hashlib.sha256(json.dumps(request,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
                        'tokens_per_second':len(ids)/elapsed,'throughput_is_per_sequence_over_batch_wall_time':True,
                        'attempts':attempts[level],'semantic_quality_verified':False,'research_only':True,'training_performed':False,
                        'production_approved':False,'packages':{p:importlib.metadata.version(p) for p in ('torch','transformers','peft','bitsandbytes','xgrammar')}}
                    if adapter:result.update(adapter_sha256=sha(adapter/'adapter_model.safetensors'),adapter_config_sha256=sha(adapter/'adapter_config.json'))
                    save(out/(request['request_id']+'.json'),{'result':result,'request':request})
                    print('COMPLETED',request['request_id'],record['contract_valid'],round(elapsed,2),'batch',len(levels),flush=True)
                pending=next_pending
                rows=[json.loads(p.read_text()) for p in out.glob('*.json') if p.name not in ('progress.json','summary.json') and not p.name.endswith('-error.json')]
                save(out/'progress.json',{'completed':len(rows),'expected':45,'last_variant':name,'valid':sum(r['result']['contract_valid'] for r in rows)})
        except Exception:
            save(out/(name+'-error.json'),{'variant':name,'error':traceback.format_exc()})
            print('VARIANT_FAILED',name,traceback.format_exc(),flush=True)
        finally:
            del model;gc.collect();torch.cuda.empty_cache()
    rows=[json.loads(p.read_text()) for p in out.glob('*.json') if p.name not in ('progress.json','summary.json') and not p.name.endswith('-error.json')]
    save(out/'summary.json',{'benchmark_id':manifest['benchmark_id'],'expected':45,'completed':len(rows),
        'valid':sum(r['result']['contract_valid'] for r in rows),'semantic_quality_verified':False})
    print('BENCHMARK_FINISHED',len(rows),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--drive-adapter',required=True);p.add_argument('--only')
    a=p.parse_args();execute(a.root,a.drive_adapter,a.only)
