"""Inventory project research artifacts, preserve every discovered model return, import idempotently."""
import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import unicodedata
import uuid
import zipfile
import csv

ROOT=Path(__file__).resolve().parents[1]
OWNER='f2b6f4c3-0460-4123-98b4-191b308915be'
EMAIL='luongvanhungnet1@gmail.com'
NAMESPACE=uuid.UUID('91f62ef1-5200-4dc3-a378-e6599edbe51d')
SKIP_DIRS={'.git','node_modules','.venv','venv','__pycache__','target','dist','.playwright-mcp','.pytest_cache','.mypy_cache','.ruff_cache'}
TEXT_EXT={'.json','.jsonl','.ipynb','.txt','.log','.csv','.md'}
RAW_KEYS=('raw','raw_output','raw_response','output_text','generated_text','response_text','completion','model_output','prediction','response','output')

def digest(b):return hashlib.sha256(b).hexdigest()
def stable(s):return str(uuid.uuid5(NAMESPACE,s))
def norm(s):return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',str(s))).strip().casefold()
def sql(s):return "'"+str(s).replace('\x00','').replace("'","''")+"'"

def canonical_question(q):
    if not isinstance(q,dict):return None
    prompt=q.get('prompt',q.get('question',q.get('stem',q.get('q'))))
    if not isinstance(prompt,str) or not prompt.strip():return None
    options=q.get('options',q.get('choices',q.get('o',[])))
    answer=q.get('answer',q.get('correct_answer'))
    answer_index=q.get('answer_index',q.get('correct_index'))
    if not options and isinstance(q.get('distractors'),list):options=[{'text':answer,'correct':True}]+[{'text':v,'correct':False} for v in q['distractors']]
    if isinstance(options,dict):options=[{'text':v,'correct':str(k)==str(answer)} for k,v in options.items()]
    parsed=[]
    if isinstance(options,list):
        for i,o in enumerate(options):
            if isinstance(o,dict):
                text=o.get('text',o.get('option',o.get('content','')));correct=o.get('correct',o.get('is_correct'))
            else:
                text=o;correct=(i==answer_index) if type(answer_index) is int else (text==answer) if isinstance(answer,str) else None
            parsed.append({'text':text if isinstance(text,str) else json.dumps(text,ensure_ascii=False),'correct':correct if isinstance(correct,bool) else None})
    return {'prompt':prompt,'options':parsed,'explanation':q.get('explanation',q.get('e','')) or '',
            'cognitiveLevel':q.get('cognitiveLevel',q.get('cognitive_level')),'difficulty':q.get('difficulty')}

def parse_output(raw):
    status='VALID';error=None
    try:obj=json.loads(raw)
    except Exception as e:
        error=str(e);status='INVALID_FORMAT';obj=None
        # Display recovery never rewrites the raw or marks malformed output valid.
        stripped=re.sub(r'^```(?:json)?\s*|\s*```$','',raw.strip(),flags=re.I)
        try:obj=json.loads(stripped);status='RECOVERED_PREVIEW'
        except Exception:pass
    if obj is None:
        return [],[],('REFUSAL' if raw.strip()=='null' else status),error
    candidates=obj.get('questions',[obj]) if isinstance(obj,dict) else obj if isinstance(obj,list) else []
    if not isinstance(candidates,list):candidates=[]
    display=[q for v in candidates if (q:=canonical_question(v))]
    valid=[]
    for q in display:
        opts=q['options']
        if len(q['prompt'])<=10000 and len(opts)==4 and len({norm(o['text']) for o in opts})==4 and all(0<len(o['text'].strip())<=2000 for o in opts) and sum(o['correct'] is True for o in opts)==1 and all(isinstance(o['correct'],bool) for o in opts):valid.append(q)
    if not display:return [],[],'NON_QUIZ_OUTPUT',error or 'AI returned no recognizable question; original output preserved.'
    if len(valid)!=len(display) and status=='VALID':status='INVALID_QUESTIONS';error='Missing, duplicate or ambiguous options; preview retains returned fields.'
    return display,valid,status,error

def infer_model(path, obj):
    for k in ('variant','model','model_name','model_id','base_model'):
        if isinstance(obj.get(k),str) and obj[k]:return obj[k][:160]
    text=path.lower()
    for k in ('sft_repair200','repair200','sft_minimal100','minimal100','sft_compact50','compact_seed50','cpt27_sft_native','sft_native','cpt_it3170','cpt27','teacher-codex','sft_theory','theory_v2','qwen8b','qwen7b'):
        if k in text:return k
    if '/sft.' in text or '/sft/' in text:return 'sft-unresolved'
    if '/base.' in text or '/base/' in text:return 'base-unresolved'
    return 'unknown-research-model'

def is_context_only(path,obj):
    lower=path.lower()
    if any(w in lower for w in ('vlm_observations','ocr_','graph-kg','chunks.json','sources.json','snapshot.json')):return True
    return isinstance(obj,dict) and 'relations' in obj and not any(k in obj for k in ('quiz','questions'))

def extract(obj,path,pointer='$',parent=None):
    if isinstance(obj,list):
        for i,v in enumerate(obj):yield from extract(v,path,f'{pointer}[{i}]',parent)
        return
    if not isinstance(obj,dict):return
    if '/tests/' in path.lower() or '/llama.cpp-' in path.lower() or '/llama-cpp-eval/' in path.lower():return
    if is_context_only(path,obj):return
    model=infer_model(path,{**(parent or {}),**obj})
    rawkey=next((k for k in RAW_KEYS if k in obj),None)
    # Structured generated quiz output, including local solver artifacts.
    generated_context=any(w in path.lower() for w in ('result','return','output','generation','baseline','probe','call','evaluation','verified-template'))
    is_quiz=canonical_question(obj) is not None
    if rawkey is not None:
        raw=obj[rawkey] if isinstance(obj[rawkey],str) else json.dumps(obj[rawkey],ensure_ascii=False)
        yield {'model':model,'raw':raw,'identity':str(obj.get('request_id',obj.get('id',obj.get('key',pointer)))),
               'context':{k:obj[k] for k in ('id','request_id','method','variant','model','cognitive_level','stage','round','attempt','error','validation_error') if k in obj},'pointer':pointer+'.'+rawkey}
    elif 'teacher' in obj and 'target' in obj:
        yield {'model':'codex-session-teacher','raw':json.dumps(obj['target'],ensure_ascii=False),'identity':str(obj.get('id',pointer)),'context':{'role':'teacher training example'},'pointer':pointer+'.target'}
    elif generated_context and (is_quiz or isinstance(obj.get('questions'),list)):
        yield {'model':model,'raw':json.dumps(obj,ensure_ascii=False),'identity':str(obj.get('id',pointer)),'context':{'role':'structured generated output'},'pointer':pointer}
        return
    for k,v in obj.items():
        if k in RAW_KEYS or k in {'input_ids','labels','source','source_text','messages','metadata','reference','gold','target','proof','tokenizer','expected','snapshot'}:continue
        # Parsed mirrors are not additional generations. Retry/critic raw fields remain included.
        if rawkey and k in {'quiz','normalized_quiz','parsed','question','questions'}:continue
        if isinstance(v,str) and k.endswith(('.json','.jsonl')):
            try:yield from extract(json.loads(v),path+'!/'+k,pointer+'.'+k,parent)
            except Exception:pass
        else:yield from extract(v,path,pointer+'.'+k,{**(parent or {}),**{key:obj[key] for key in ('variant','model','base_model') if key in obj}})

def main():
    a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(out/'inventory.sqlite');db.execute('CREATE TABLE IF NOT EXISTS records (hash TEXT PRIMARY KEY,model TEXT,raw TEXT,identity TEXT,context TEXT)');db.execute('CREATE TABLE IF NOT EXISTS aliases (path TEXT,pointer TEXT,hash TEXT,file_sha TEXT,PRIMARY KEY(path,pointer))')
    manifest=(out/'manifest.jsonl').open('w',encoding='utf8');counts=Counter()
    def log(path,status,**kw):
        counts[status]+=1;manifest.write(json.dumps({'path':path,'status':status,**kw},ensure_ascii=False)+'\n')
    def process(raw,path,ext):
        filehash=digest(raw);total=0
        try:
            text=raw.decode('utf-8-sig')
            if ext=='.jsonl':objs=((json.loads(s),f'line:{i}') for i,s in enumerate(text.split('\n'),1) if s.strip())
            elif ext=='.csv':objs=((row,f'row:{i}') for i,row in enumerate(csv.DictReader(io.StringIO(text)),1))
            elif ext=='.ipynb':
                notebook=json.loads(text);collected=[]
                for ci,cell in enumerate(notebook.get('cells',[])):
                    for oi,output in enumerate(cell.get('outputs',[])):
                        value=output.get('text',output.get('data',{}).get('text/plain',''));value=''.join(value) if isinstance(value,list) else value
                        if isinstance(value,str) and any(k in value for k in ('"question"','"questions"','"distractors"','"raw"')):
                            try:collected.append((json.JSONDecoder().raw_decode(value,value.index('{'))[0],f'cell:{ci}/output:{oi}'))
                            except Exception:collected.append(({'raw':value,'id':f'cell-{ci}-output-{oi}'},f'cell:{ci}/output:{oi}'))
                objs=collected
            else:objs=[(json.loads(text),'$')]
            for obj,ptr in objs:
                for r in extract(obj,path,ptr):
                    key=digest(json.dumps([r['model'],r['identity'],r['raw'],r['context']],ensure_ascii=False,sort_keys=True).encode())
                    db.execute('INSERT OR IGNORE INTO records VALUES(?,?,?,?,?)',(key,r['model'],r['raw'],r['identity'],json.dumps(r['context'],ensure_ascii=False)))
                    db.execute('INSERT OR REPLACE INTO aliases VALUES(?,?,?,?)',(path,r['pointer'],key,filehash));total+=1
            log(path,'OUTPUTS_FOUND' if total else 'NO_GENERATED_QUIZ_OUTPUT',records=total,sha256=filehash)
        except Exception as e:
            if ext in {'.txt','.log'} and any(k in text for k in ('"question"','"questions"','"distractors"','"raw"')):
                r={'model':infer_model(path,{}),'identity':path,'raw':text,'context':{'role':'unparsed result text'}}
                key=digest(json.dumps(r,ensure_ascii=False,sort_keys=True).encode());db.execute('INSERT OR IGNORE INTO records VALUES(?,?,?,?,?)',(key,r['model'],text,path,json.dumps(r['context'])))
                db.execute('INSERT OR REPLACE INTO aliases VALUES(?,?,?,?)',(path,'$text',key,filehash));log(path,'UNPARSED_OUTPUT_TEXT_PRESERVED',sha256=filehash)
            else:log(path,'PARSE_ERROR',error=str(e),sha256=filehash,records_before_error=total)
    def visit_zip(z,path,depth=0):
        for info in z.infolist():
            if info.is_dir():continue
            name=path+'!/'+info.filename;ext=Path(info.filename).suffix.lower()
            if ext in {'.json','.jsonl','.ipynb','.csv'} and not any(p in info.filename.replace('\\','/').split('/') for p in ('tokenizer','node_modules','.venv')):
                process(z.read(info),name,ext)
            elif ext in {'.txt','.log'} and any(k in info.filename.lower() for k in ('generation','response','prediction','raw_output','quiz_output')):process(z.read(info),name,ext)
            elif ext=='.zip':
                try:
                    with zipfile.ZipFile(io.BytesIO(z.read(info))) as nested:visit_zip(nested,name,depth+1)
                except Exception as e:log(name,'ARCHIVE_ERROR',error=str(e))
            else:log(name,'NON_RESULT_ARCHIVE_MEMBER',bytes=info.file_size)
    for root,dirs,files in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d not in SKIP_DIRS and not d.startswith('whole-project-quiz-import') and not (Path(root)/d).resolve().is_relative_to(out)]
        for f in files:
            p=Path(root)/f;relative=p.relative_to(ROOT).as_posix();ext=p.suffix.lower()
            if f.startswith('.env') or 'auth.json'==f:log(relative,'CONFIG_OR_SECRET_EXCLUDED');continue
            if ext in {'.json','.jsonl','.ipynb','.csv'}:
                try:process(p.read_bytes(),relative,ext)
                except Exception as e:log(relative,'READ_ERROR',error=str(e))
            elif ext in {'.txt','.log'} and any(k in f.lower() for k in ('generation','response','prediction','raw_output','quiz_output')):
                process(p.read_bytes(),relative,ext)
            elif ext=='.zip':
                try:
                    with zipfile.ZipFile(p) as z:visit_zip(z,relative)
                    log(relative,'ARCHIVE_ENUMERATED')
                except Exception as e:log(relative,'ARCHIVE_ERROR',error=str(e))
            else:log(relative,'NON_RESULT_FILE',bytes=p.stat().st_size)
        db.commit()
    manifest.close();db.commit()
    result={'owner':OWNER,'email':EMAIL,'counts':dict(counts),'unique_outputs':db.execute('SELECT count(*) FROM records').fetchone()[0],'aliases':db.execute('SELECT count(*) FROM aliases').fetchone()[0]}
    (out/'scan-summary.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
