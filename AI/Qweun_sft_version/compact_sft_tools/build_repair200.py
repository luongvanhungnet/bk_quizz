"""200 reviewed training tasks; new held-out groups locked before model use."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys,shutil,unicodedata
import fitz
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'rag-service'))
sys.path.insert(0,str(ROOT/'AI/Qweun_sft_version/data_preparation'))
from app.services.minimal_quiz import MINIMAL_INSTRUCTION,parse_minimal
from prepare_sft import encode_example
from build_minimal100 import source_excerpt,clean
from repair_specs import TRAIN,HELD
from source_spans import original_span
DEST=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda s:re.sub(r'\s+',' ',s).strip()
def rows(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').split('\n') if l.strip()]
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def jsonl(p,rs):p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rs),encoding='utf-8')
def main():
    if DEST.exists():assert not any(DEST.iterdir()),'Refuse to overwrite existing dataset'
    DEST.mkdir(exist_ok=True,parents=True)
    old=ROOT/'AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031'
    inventory=json.loads((old/'source_inventory.json').read_text(encoding='utf-8'))
    docs={i['course']:fitz.open(i['path']) for i in inventory}
    assert all(sha(Path(i['path']))==i['sha256'] for i in inventory)
    allrows=[]
    for r in rows(old/'samples.jsonl'):
        if r['id'] in ['MQ100-077','MQ100-079']:continue
        x=dict(r,split='train',previous_id=r['id'],review_origin='codex',group='retired-'+r['group'])
        x.pop('id');allrows.append(x)
    # Reuse actual source-checked quiz references; retain their per-distractor proofs.
    pool=rows(ROOT/'AI/Qweun_sft_version/sft_v2_releases/theory_v2_curated_20261025/training_input/data/train.samples.jsonl')
    pool=[r for r in pool if r['course'] in docs and r['reference']['type']=='SINGLE_CHOICE']
    assert len(pool)==34
    for r in pool:
        q=r['reference'];good=[o['text'] for o in q['options'] if o['correct']];bad=[o['text'] for o in q['options'] if not o['correct']]
        assert len(good)==1 and len(bad)==3
        actual=[dict(e,text=original_span(docs[r['course']],e['page'],e['text'])) for e in r['evidence']]
        text='\n\n'.join(e['text'].strip() for e in actual)
        allrows.append(dict(split='train',course=r['course'],group='retired-curated-'+r['course'],pages=sorted({e['page'] for e in r['evidence']}),
            source_text=text,quote=text,input_text=clean(text),goal='Tạo trắc nghiệm dựa trên câu hỏi: '+q['prompt'],
            target=dict(question=q['prompt'],answer=good[0],distractors=bad),proof=r['reference'],previous_id=r['id'],
            source_fragments=actual,review_origin='codex-source-contrast-reference',human_verified=False,expert_verified=False))
    for s in TRAIN+HELD:
        split=s.get('split','train');text=docs[s['course']][s['page']-1].get_text(sort=True).strip()
        target=None if 'target' in s else {k:s[k] for k in ['question','answer','distractors']}
        quote=source_excerpt(text)
        allrows.append(dict(split=split,course=s['course'],group=s['group'],pages=[s['page']],source_text=text,quote=quote,input_text=clean(quote),
            goal=s.get('goal','Soạn câu hỏi về nội dung: '+s.get('question','')),target=target,
            proof=s.get('proof',{'supported_answer':s.get('answer'),'distractors':s.get('distractors'),
                'scope':s.get('question'),'review':'Codex read source and checked alternatives under this stem; not an expert proof'}),
            review_origin='codex',human_verified=False,expert_verified=False))
    # Paired hard refusals: same source as each new DL fact, missing concrete inputs.
    missing_goals=[
        ('Tính chính xác gradient của trọng số w ở bước học hiện tại khi chưa có trọng số và dữ liệu đầu vào.','Thiếu mạng/trọng số, hàm loss và dữ liệu tại bước hiện tại.'),
        ('Cho biết vector đầu ra chính xác của mạng cho ảnh X chưa được cung cấp.','Thiếu ảnh X và trọng số của mạng.'),
        ('Cho biết độ chính xác đo được của mô hình trong bài trên bộ ảnh bệnh viện X chưa cung cấp.','Không có bộ ảnh bệnh viện, dự đoán và nhãn chuẩn để đo.'),
        ('Cho biết seed và các giá trị khởi tạo trọng số thực tế của lần chạy chưa được cung cấp.','Nguồn không cung cấp seed hay trạng thái trọng số của lần chạy.'),
        ('Tính số phép toán chính xác của phiên bản tùy biến khi chưa có cấu hình các lớp.','Không có cấu hình mạng tùy biến để tính số phép toán.'),
        ('Cho biết tọa độ pixel lớn nhất của bản đồ kích hoạt chưa được cung cấp.','Không có ảnh, trọng số hoặc bản đồ kích hoạt cụ thể.'),
        ('Cho biết nhãn dự đoán chính xác cho ảnh đầu vào chưa được cung cấp.','Không có ảnh và mô hình đã huấn luyện để suy ra nhãn.'),
        ('Tính thời gian suy diễn tính bằng mili giây của bản triển khai khi chưa biết thiết bị và phép đo.','Không có thiết bị, triển khai và phép đo thời gian.')]
    for i,s in enumerate(TRAIN):
        text=docs[s['course']][s['page']-1].get_text(sort=True).strip();quote=source_excerpt(text);goal,reason=missing_goals[i%len(missing_goals)]
        allrows.append(dict(split='train',course=s['course'],group=s['group'],pages=[s['page']],source_text=text,quote=quote,input_text=clean(quote),
            goal=goal,target=None,proof={'missing_information':reason,'paired_topic':s['question']},review_origin='codex',human_verified=False,expert_verified=False))
    counts=Counter(r['split'] for r in allrows);assert dict(counts)=={'train':200,'validation':20,'test':30},counts
    page_lock={};group_lock={};stems={};chats={s:[] for s in counts}
    for i,r in enumerate(allrows,1):
        r['id']=f'R200-{i:03d}';sp=r['split'];group_lock.setdefault(r['group'],sp);assert group_lock[r['group']]==sp
        for p in r['pages']:assert page_lock.setdefault((r['course'],p),sp)==sp
        assert r['quote'] in r['source_text']
        r['source_pdf_sha256']=next(x['sha256'] for x in inventory if x['course']==r['course'])
        target=json.dumps(r['target'],ensure_ascii=False,separators=(',',':'));parsed=parse_minimal(target)
        if parsed:
            key=norm(parsed.question).casefold();assert key not in stems,(stems.get(key),r['id'],key);stems[key]=r['id']
        # A natural request wrapper; no target answers or distractor audit reasons in input.
        chat={'messages':[{'role':'system','content':MINIMAL_INSTRUCTION},
            {'role':'user','content':'Hãy soạn một câu trắc nghiệm đáp ứng yêu cầu: '+r['goal']+'\nTài liệu:\n'+r['input_text']},
            {'role':'assistant','content':target}]}
        chats[sp].append(chat)
    jsonl(DEST/'samples.jsonl',allrows);save(DEST/'source_inventory.json',inventory)
    save(DEST/'split_lock.json',{'groups':group_lock,'pages':{c+':'+str(p):s for (c,p),s in page_lock.items()}})
    shutil.copytree(old/'tokenizer',DEST/'tokenizer');(DEST/'tokenized').mkdir()
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(DEST/'tokenizer'),local_files_only=True)
    tok.chat_template=(DEST/'tokenizer/chat_template.jinja').read_text(encoding='utf-8')
    stats={}
    for split,msg in chats.items():
        subset=[r for r in allrows if r['split']==split]
        encoded=[encode_example(tok,m,r['id']) for m,r in zip(msg,subset,strict=True)]
        assert max(len(e['input_ids']) for e in encoded)<=1536
        jsonl(DEST/(split+'.messages.jsonl'),msg);jsonl(DEST/'tokenized'/(split+'.jsonl'),encoded)
        stats[split]={'count':len(subset),'null':sum(r['target'] is None for r in subset),'max_tokens':max(len(e['input_ids']) for e in encoded)}
    save(DEST/'manifest.json',dict(schema='minimal-repair-v1',stats=stats,old_tests_retired=True,expert_verified=False,human_verified=False,
        review='Codex source checks plus retained historical proofs; not expert or blind review',
        files_sha256={p.relative_to(DEST).as_posix():sha(p) for p in DEST.rglob('*') if p.is_file()}))
    print(json.dumps(dict(path=str(DEST),stats=stats),ensure_ascii=False))
if __name__=='__main__':main()
