"""Discover every local PEFT checkpoint and export unique Qwen3 adapters for CPU serving."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import runpy
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from import_quiz_research import SKIP_DIRS,sql

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
 registry=json.loads((ROOT/'AI/qwen3_17b_versions/registry.json').read_text())
 known={v.get('adapter_sha256'):v for v in registry['variants'] if v.get('adapter_sha256')}
 grouped={}
 for root,dirs,files in os.walk(ROOT):
  dirs[:]=[d for d in dirs if d not in SKIP_DIRS and not (Path(root)/d).resolve().is_relative_to(out.resolve())]
  if 'adapter_config.json' in files and ('adapter_model.safetensors' in files or 'adapter_model.bin' in files):
   folder=Path(root);weights=folder/('adapter_model.safetensors' if 'adapter_model.safetensors' in files else 'adapter_model.bin')
   with weights.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
   grouped.setdefault(sha,[]).append(folder)
 catalog=[{'id':'base','label':'Qwen3-1.7B base','base':'Qwen/Qwen3-1.7B','description':'Model gốc Qwen3-1.7B, không CPT/SFT của BKQuiz.','runtime':'ollama:qwen3:1.7b','status':'AVAILABLE','sha':None,'aliases':[]},
 {'id':'cpt_it3170','label':'CPT IT3170 · Qwen3-1.7B','base':'Qwen/Qwen3-1.7B','description':'Continued pretraining trên IT3170; bản đã gộp và lượng tử hóa Q4_K_M. Không phải adapter SFT.','runtime':'ollama:qwen3-it3170-cpt:1.7b','status':'AVAILABLE','sha':None,'aliases':[]}]
 tools=ROOT/'AI/Qwen_cpt_version/local_qwen3/tools/b6500/llama.cpp-b6500'
 sys.path.insert(0,str(tools));base=ROOT/'AI/Qwen_cpt_version/local_qwen3/models/merged_hf_fp16'
 for sha,folders in grouped.items():
  folder=folders[0];config=json.loads((folder/'adapter_config.json').read_text());v=known.get(sha,{})
  relative=folder.relative_to(ROOT).as_posix();lower=' '.join(str(x).lower() for x in folders)
  stage='CPT + SFT' if 'cpt_sft' in lower or 'cpt27_sft' in lower else 'CPT' if ('/cpt_' in lower or 'cpt_27' in lower) and 'sft_only' not in lower else 'SFT'
  identity=v.get('id','adapter-'+sha[:20]);label=v.get('label',stage+' · '+relative[-100:])
  description=f"{stage}; base {config.get('base_model_name_or_path','không rõ')}; PEFT {config.get('peft_type','?')}, rank {config.get('r','?')}, alpha {config.get('lora_alpha','?')}. "
  description+='Weights '+sha+'. Hồ sơ: '+relative+'. '
  if not v:description+='Phân loại CPT/SFT theo tên thư mục; dữ liệu/lịch train chưa được xác minh độc lập.'
  target=out/(sha+'.gguf');error=None
  if config.get('base_model_name_or_path')!='Qwen/Qwen3-1.7B':error='Chưa có base GGUF tương ứng trên máy.'
  elif not target.exists():
   try:
    previous=sys.argv;sys.argv=[str(tools/'convert_lora_to_gguf.py'),'--base',str(base),'--outfile',str(target),str(folder)]
    with (out/(sha+'.conversion.log')).open('w',encoding='utf8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):runpy.run_path(str(tools/'convert_lora_to_gguf.py'),run_name='__main__')
   except (Exception,SystemExit) as e:error=str(e)
   finally:sys.argv=previous
  if error:description+=' Lỗi phục vụ: '+error
  catalog.append({'id':identity,'label':label,'base':config.get('base_model_name_or_path','unknown'),'description':description,'runtime':'llamacpp:'+str(target) if not error else None,'status':'AVAILABLE' if not error and target.exists() else 'EXPORT_FAILED','sha':sha,'aliases':[x.relative_to(ROOT).as_posix() for x in folders]})
  (out/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8');print(identity,catalog[-1]['status'],flush=True)
 statements=['BEGIN;']
 for m in catalog:
  statements.append('INSERT INTO quiz_model_catalog(id,label,base_model,training_description,runtime_model,runtime_status,artifact_sha256,provenance) VALUES ('+','.join(sql(v) if v is not None else 'NULL' for v in [m['id'],m['label'],m['base'],m['description'],m['runtime'],m['status'],m['sha']])+','+sql(json.dumps({'aliases':m['aliases']}))+'::jsonb) ON CONFLICT(id) DO UPDATE SET label=excluded.label,training_description=excluded.training_description,runtime_model=excluded.runtime_model,runtime_status=excluded.runtime_status,artifact_sha256=excluded.artifact_sha256,provenance=excluded.provenance,updated_at=now();')
 statements.append('COMMIT;');(out/'catalog.sql').write_text('\n'.join(statements),encoding='utf8')
 print(json.dumps({'models':len(catalog),'unique_adapters':len(grouped),'adapter_paths':sum(map(len,grouped.values()))}),flush=True)
if __name__=='__main__':main()
