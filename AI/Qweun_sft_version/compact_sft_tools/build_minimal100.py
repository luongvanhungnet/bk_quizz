"""Frozen 50/20/30 task split with minimal outputs and source snapshots."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys,shutil,zipfile,ast
import fitz
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'rag-service'))
sys.path.insert(0,str(ROOT/'AI/Qweun_sft_version/data_preparation'))
from app.services.minimal_quiz import MINIMAL_INSTRUCTION,parse_minimal
from prepare_sft import encode_example
from minimal_specs import SPECS

DEST=ROOT/'AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def jsonl(path,rows):path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
def source_excerpt(raw):
    # Remove only the isolated trailing printed page number, never inline numeric facts.
    return re.sub(r'\n\s*\d+\s*\Z','',raw).strip()
def clean(text):
    return '\n'.join(re.sub(r'[ \t]+',' ',line).strip() for line in text.splitlines() if line.strip())

def main():
    DEST.mkdir(parents=True,exist_ok=False)
    old=ROOT/'AI/Qweun_sft_version/datasets/compact_quiz_seed50_v3_20261030'
    records=[json.loads(l) for l in (old/'candidates.jsonl').read_text(encoding='utf-8').split('\n') if l.strip()]
    docs={};inventory=[]
    for c in ['IT3190','IT4653','IT3323']:
        path=next(Path('D:/bk_quizz_data/slide_processed/pdf').glob(c+'-*.pdf'))
        docs[c]=fitz.open(path);inventory.append(dict(course=c,path=str(path),sha256=sha(path)))
    allrows=[]
    for n,s in enumerate(records,1):
        assert len(s['sources'])==1
        target=None
        if s['target']['status']=='OK':
            q=s['target']['questions'][0];i=q['answer_index']
            target=dict(question=q['stem'],answer=q['options'][i],distractors=[v for j,v in enumerate(q['options']) if j!=i])
        allrows.append(dict(id=f'MQ100-{n:03d}',split='train',course=s['course'],group=s['source_group'],
            pages=s['sources'][0]['pages'],source_text=s['sources'][0]['text'],goal=s['learning_goal'],
            target=target,proof=s['verification'],previous_id=s['id'],previous_split=s['split']))
    assert len(allrows)==50 and len(SPECS)==50
    for n,s in enumerate(SPECS,51):
        allrows.append(dict(id=f'MQ100-{n:03d}',split=s['split'],course=s['course'],group=s['group'],
            pages=[s['page']],source_text=docs[s['course']][s['page']-1].get_text(sort=True).strip(),
            goal=s['goal'],target=s['target'],proof=s['proof'],previous_id=None))
    groups={};pages={};stems=set();bodysets={};messages={s:[] for s in ['train','validation','test']}
    for row in allrows:
        group=row['group'];split=row['split']
        assert groups.setdefault(group,split)==split
        for p in row['pages']: assert pages.setdefault((row['course'],p),split)==split
        row['quote']=source_excerpt(row['source_text'])
        assert row['quote'] in row['source_text']
        row['input_text']=clean(row['quote'])
        assert len(row['quote'])<=4000
        assert bodysets.setdefault(row['input_text'],split)==split
        content=json.dumps(row['target'],ensure_ascii=False,separators=(',',':'))
        parsed=parse_minimal(content)
        if parsed:
            stem=parsed.question.casefold()
            assert stem not in stems;stems.add(stem)
        chat={'messages':[{'role':'system','content':MINIMAL_INSTRUCTION},
            {'role':'user','content':'Yêu cầu: '+row['goal']+'\nTài liệu:\n'+row['input_text']},
            {'role':'assistant','content':content}]}
        messages[split].append(chat)
        row['source_pdf_sha256']=next(i['sha256'] for i in inventory if i['course']==row['course'])
        row['human_verified']=False;row['expert_verified']=False
    counts=dict(Counter(r['split'] for r in allrows));assert counts=={'train':50,'validation':20,'test':30}
    jsonl(DEST/'samples.jsonl',allrows)
    save(DEST/'split_lock.json',groups);save(DEST/'source_inventory.json',inventory)
    save(DEST/'heldout_specs.json',SPECS)
    tokpath=ROOT/'AI/data_preprocessing/training_evaluations/cpt_27courses_20261023_001/extracted/cpt_27courses_20261023_001/train/adapter'
    pinned=json.loads((old/'exports/codex_reviewed_v2/tokenization_report.json').read_text())['tokenizer_sha256']
    (DEST/'tokenizer').mkdir();(DEST/'tokenized').mkdir()
    for name,wanted in pinned.items():
        assert sha(tokpath/name)==wanted
        shutil.copy2(tokpath/name,DEST/'tokenizer'/name)
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(DEST/'tokenizer'),local_files_only=True)
    tok.chat_template=(DEST/'tokenizer/chat_template.jinja').read_text(encoding='utf-8')
    stats={}
    for split,chats in messages.items():
        rows=[r for r in allrows if r['split']==split]
        tokenized=[encode_example(tok,chat,row['id']) for chat,row in zip(chats,rows,strict=True)]
        assert max(len(r['input_ids']) for r in tokenized)<=4096
        jsonl(DEST/(split+'.messages.jsonl'),chats);jsonl(DEST/'tokenized'/(split+'.jsonl'),tokenized)
        stats[split]=dict(samples=len(rows),positive=sum(r['target'] is not None for r in rows),
            refusal=sum(r['target'] is None for r in rows),max_tokens=max(len(r['input_ids']) for r in tokenized),
            supervised_tokens=sum(sum(t!=-100 for t in r['labels']) for r in tokenized))
    save(DEST/'manifest.json',dict(schema='bkquiz-minimal-v1',counts=counts,stats=stats,
        instruction=MINIMAL_INSTRUCTION,old50_all_training=True,old_test_retired=True,
        split_policy='knowledge-family and source-page disjoint; same three PDFs, not unseen-document holdout',
        review='Codex source-based author review; no independent expert/human verification',
        files_sha256={p.relative_to(DEST).as_posix():sha(p) for p in DEST.rglob('*') if p.is_file()}))
    print(json.dumps(dict(path=str(DEST),stats=stats),ensure_ascii=False))

if __name__=='__main__':main()
