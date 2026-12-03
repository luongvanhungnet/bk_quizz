"""Build an owner-checked, idempotent SQL import from the complete artifact inventory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from import_quiz_research import OWNER,EMAIL,sql,stable,parse_output

def model_id(model,path):
    p=path.lower()
    if 'base.generations.json' in p or '/base.json' in p:
        return 'qwen3-8b-base' if 'qwen8b' in p else 'base'
    if 'teacher-codex-sft' in p and 'sft.generations' in p:return 'teacher_codex_sft_v1'
    aliases={'repair200':'sft_repair200','minimal100':'sft_minimal100','compact_seed50':'sft_compact50','theory_v2':'sft_theory_v2','sft_theory':'sft_theory_v2','Qwen/Qwen3-1.7B':'base'}
    return aliases.get(model,model)[:160]

def main():
 p=argparse.ArgumentParser();p.add_argument('--inventory',type=Path,required=True);a=p.parse_args()
 db=sqlite3.connect(a.inventory/'inventory.sqlite');db.row_factory=sqlite3.Row
 topic=stable(OWNER+':all-research-quiz-results');target=a.inventory/'import.sql';counts={'outputs':0,'native_questions':0,'display_questions':0,'invalid_outputs':0}
 with target.open('w',encoding='utf8',newline='\n') as f:
  def emit(s):f.write(s+'\n')
  emit('BEGIN;')
  emit("DO $$ BEGIN IF NOT EXISTS(SELECT 1 FROM users WHERE id="+sql(OWNER)+"::uuid AND email="+sql(EMAIL)+" AND deleted_at IS NULL) THEN RAISE EXCEPTION 'Target owner/email mismatch'; END IF; END $$;")
  emit('INSERT INTO topics(id,owner_id,title,description,visibility,status) VALUES('+','.join(sql(x) for x in [topic,OWNER,'Nghiên cứu AI — Toàn bộ kết quả sinh quiz','Kết quả Colab và local; bao gồm đầu ra lỗi, từ chối và quiz chưa được duyệt.','PRIVATE','DRAFT'])+') ON CONFLICT(id) DO NOTHING;')
  for r in db.execute('SELECT * FROM records ORDER BY model,identity,hash'):
   first=db.execute('SELECT path FROM aliases WHERE hash=? ORDER BY path LIMIT 1',(r['hash'],)).fetchone()
   origin=first[0] if first else 'unknown artifact';model=model_id(r['model'],origin)
   display,valid,status,error=parse_output(r['raw']);quiz=stable(OWNER+':quiz:'+r['hash']);outid=stable(OWNER+':output:'+r['hash'])
   title=(model+' · '+r['identity'])[:190]
   description='Bản nhập nghiên cứu. Đáp án theo AI, chưa xác minh nội dung. Xem đầu ra gốc và mọi lỗi trong Kết quả sinh quiz.'
   warning='[{"code":"RESEARCH_OUTPUT_UNREVIEWED","message":"Kết quả nghiên cứu chưa được duyệt về nội dung và độ nhận thức."}]'
   emit('INSERT INTO quizzes(id,topic_id,owner_id,title,description,status,visibility,generation_mode,difficulty,cognitive_mode,duration_minutes,ai_validation_status,ai_validation_warnings,error_code,error_message) VALUES('+','.join(sql(x) for x in [quiz,topic,OWNER,title,description,'DRAFT' if valid else 'FAILED','PRIVATE','AI','MIXED','BALANCED'])+",30,'WARNING',"+sql(warning)+'::jsonb,'+(sql('RESEARCH_OUTPUT_INVALID') if not valid else 'NULL')+','+(sql(error or 'Đầu ra không tạo được câu đúng cấu trúc; vẫn giữ nguyên để xem.') if not valid else 'NULL')+') ON CONFLICT(id) DO NOTHING;')
   metadata={'record_id':r['identity'],'import_context':json.loads(r['context']),'topic_id':topic,'artifact_alias_count':db.execute('SELECT count(*) FROM aliases WHERE hash=?',(r['hash'],)).fetchone()[0],'raw_provenance':'structured_saved_output' if 'structured generated output' in r['context'] else 'saved_model_return','native_question_count':min(100,len(valid)),'all_display_question_count':len(display),'semantic_verified':False}
   emit('INSERT INTO quiz_generation_outputs(id,owner_id,quiz_id,model_id,title,origin,raw_text,parsed_questions,parse_status,error_message,metadata,evidence_sha256) VALUES('+','.join(sql(x) for x in [outid,OWNER,quiz,model,title,origin,r['raw']])+','+sql(json.dumps(display,ensure_ascii=False))+'::jsonb,'+sql(status)+','+(sql(error) if error else 'NULL')+','+sql(json.dumps(metadata,ensure_ascii=False))+'::jsonb,'+sql(r['hash'])+') ON CONFLICT(owner_id,evidence_sha256) DO NOTHING;')
   for i,q in enumerate(valid[:100]):
    qid=stable(quiz+':question:'+str(i));level=q.get('cognitiveLevel');level=level if level in ['L1','L2','L3','L4','L5'] else 'L3';difficulty='EASY' if level=='L1' else 'HARD' if level in ['L4','L5'] else 'MEDIUM'
    explanation=q['explanation'] if isinstance(q['explanation'],str) else json.dumps(q['explanation'],ensure_ascii=False)
    emit('INSERT INTO questions(id,quiz_id,type,prompt,explanation,position,difficulty,cognitive_level,ai_validation_status,validation_warnings) VALUES('+','.join(sql(x) for x in [qid,quiz,'SINGLE_CHOICE',q['prompt'],explanation])+','+str(i)+','+sql(difficulty)+','+sql(level)+",'WARNING',"+sql(warning)+'::jsonb) ON CONFLICT(id) DO NOTHING;')
    for j,o in enumerate(q['options']):emit('INSERT INTO question_options(id,question_id,option_text,is_correct,position) VALUES('+','.join([sql(stable(qid+':option:'+str(j))),sql(qid),sql(o['text']),'true' if o['correct'] else 'false',str(j)])+') ON CONFLICT(id) DO NOTHING;')
   for alias in db.execute('SELECT * FROM aliases WHERE hash=?',(r['hash'],)):
    emit('INSERT INTO quiz_generation_artifact_sources(owner_id,artifact_path,record_pointer,output_id,file_sha256) VALUES('+','.join(sql(x) for x in [OWNER,alias['path'],alias['pointer'],outid,alias['file_sha']])+') ON CONFLICT(owner_id,artifact_path,record_pointer) DO UPDATE SET output_id=excluded.output_id,file_sha256=excluded.file_sha256;')
   counts['outputs']+=1;counts['native_questions']+=min(100,len(valid));counts['display_questions']+=len(display);counts['invalid_outputs']+=not bool(valid)
  emit('COMMIT;')
 (a.inventory/'import-summary.json').write_text(json.dumps({**counts,'topic_id':topic,'owner_id':OWNER},indent=2),encoding='utf8');print(json.dumps(counts))
if __name__=='__main__':main()
