"""Source review and export of frozen Colab GraphMaker outputs; no synthetic relations."""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
def digest(r):return hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def prepare(run):
    path=run/'reviews.json';assert not path.exists(),'Preserve existing review'
    rows=read(run/'returned/results/relations_raw.json');chunks={c['id']:c for c in read(run/'input/chunks.json')}
    save(path,dict(reviewer='Codex source review, not independent expert',relations_sha256=sha(run/'returned/results/relations_raw.json'),items=[dict(id=r['id'],content_sha256=digest(r),relation=r,source=chunks[r['metadata']['chunk_id']]['text'],supported=None,duplicate_of=None,reason='') for r in rows]))

def finalize(run):
    cloud=run/'returned';out=cloud/'results';manifest=read(cloud/'manifest.json')
    assert sha(cloud/'manifest.json')==sha(run/'input/manifest.json')
    for name,value in manifest['files'].items():assert sha(cloud/name)==value
    config=read(out/'config.json');complete=read(out/'completed.json')
    assert config['runtime_sha256']==sha(cloud/'graphmaker_colab.py')
    assert config['graphmaker_file_sha256']==manifest['graphmaker_file_sha256']
    assert config['input_manifest_sha256']==sha(cloud/'manifest.json')
    assert complete['config_sha256']==sha(out/'config.json') and complete['relations_sha256']==sha(out/'relations_raw.json')
    chunks={c['id']:c for c in read(cloud/'chunks.json')};assert len(chunks)==complete['chunks']==6
    records=[read(out/(k+'.json')) for k in chunks];rows=[r for record in records for r in record['relations']]
    assert rows==read(out/'relations_raw.json') and len(rows)==complete['relations']
    review=read(run/'reviews.json');assert review['relations_sha256']==sha(out/'relations_raw.json')
    assert len(rows)==len(review['items']);accepted=[]
    decisions={d['id']:d for d in review['items']};assert len(decisions)==len(rows)
    for row,decision in zip(rows,review['items'],strict=True):
        assert decision['id']==row['id'] and decision['content_sha256']==digest(row) and decision['relation']==row
        assert decision['source']==chunks[row['metadata']['chunk_id']]['text']
        assert type(decision['supported']) is bool and decision['reason'].strip()
        duplicate=decision.get('duplicate_of')
        if duplicate is not None:
            assert duplicate in decisions and duplicate!=row['id']
            assert decisions[duplicate]['supported'] is True and decisions[duplicate]['duplicate_of'] is None
            assert decisions[duplicate]['relation']['metadata']['course']==row['metadata']['course']
        if decision['supported'] and row['evidence_valid'] and duplicate is None:
            span=row['evidence'];source=chunks[row['metadata']['chunk_id']]['text']
            assert source[span['start']:span['end']]==span['quote']
            accepted.append(dict(row,semantic_review='Codex source-supported; not expert verified',review_reason=decision['reason']))
    export=run/'export';export.mkdir(exist_ok=True)
    with (export/'relations_reviewed.jsonl').open('w',encoding='utf8') as f:
        for r in accepted:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    with (export/'relations.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['id','subject','relationship','object','course','pdf_page','evidence_quote','source_pdf_sha256'])
        for r in accepted:w.writerow([r['id'],r['node_1']['name'],r['relationship'],r['node_2']['name'],r['metadata']['course'],r['metadata']['pdf_page'],r['evidence']['quote'],r['metadata']['source_pdf_sha256']])
    facts=[];readable=['# Văn bản quan hệ từ slide','', 'Các quan hệ dưới đây đã được Codex đối chiếu nguồn; chưa được chuyên gia độc lập xác minh.','']
    for r in accepted:
        m=r['metadata'];fact=f"{r['node_1']['name']} — {r['relationship']} → {r['node_2']['name']}"
        facts.append(f"[{r['id']}; {m['course']}; PDF p{m['pdf_page']}] {fact}")
        readable += [f"## {r['id']} · {m['course']} · trang PDF {m['pdf_page']}",fact,'', '> '+r['evidence']['quote'].replace('\n','\n> '),'']
    (export/'relational_context.txt').write_text('\n'.join(facts)+'\n',encoding='utf8')
    (export/'VAN_BAN_QUAN_HE.md').write_text('\n'.join(readable),encoding='utf8')
    save(export/'sources.json',list(chunks.values()))
    ns='http://graphml.graphdrawing.org/xmlns';ET.register_namespace('',ns)
    graph=ET.Element('{'+ns+'}graphml')
    for name in ['name','label','course','relationship','source_page','quote']:
        ET.SubElement(graph,'{'+ns+'}key',{'id':name,'for':'all','attr.name':name,'attr.type':'string'})
    g=ET.SubElement(graph,'{'+ns+'}graph',{'edgedefault':'directed','id':'BKQuiz'});nodes={}
    def norm(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
    for r in accepted:
        ids=[]
        for side in ['node_1','node_2']:
            n=r[side];key=(r['metadata']['course'],norm(n['label']),norm(n['name']))
            if key not in nodes:
                identity=f'N{len(nodes)+1}';nodes[key]=identity;node=ET.SubElement(g,'{'+ns+'}node',{'id':identity})
                for k,v in dict(name=n['name'],label=n['label'],course=key[0]).items():ET.SubElement(node,'{'+ns+'}data',{'key':k}).text=v
            ids.append(nodes[key])
        edge=ET.SubElement(g,'{'+ns+'}edge',{'id':r['id'],'source':ids[0],'target':ids[1]})
        for k,v in dict(relationship=r['relationship'],source_page=str(r['metadata']['pdf_page']),quote=r['evidence']['quote']).items():ET.SubElement(edge,'{'+ns+'}data',{'key':k}).text=v
    ET.ElementTree(graph).write(export/'knowledge_graph.graphml',encoding='utf-8',xml_declaration=True)
    metrics=dict(chunks=6,native_characters=sum(len(c['text']) for c in chunks.values()),raw_relations=len(rows),
        evidence_valid=sum(r['evidence_valid'] for r in rows),source_supported=sum(d['supported'] for d in review['items']),
        exported_relations=len(accepted),nodes=len(nodes),model_calls=len(records),generate_seconds=sum(r['call']['seconds'] for r in records),
        generated_tokens=sum(r['call']['new_tokens'] for r in records),hit_token_cap=sum(r['call']['hit_token_cap'] for r in records),
        semantic_duplicates_removed=sum(bool(d.get('duplicate_of')) and d['supported'] and d['relation']['evidence_valid'] for d in review['items']),
        relational_context_characters=len((export/'relational_context.txt').read_text(encoding='utf8')),
        course_relations=dict(collections.Counter(r['metadata']['course'] for r in accepted)),reviewer=review['reviewer'],
        model=config['model'],library_version=config['graphmaker_version'],serving_changed=False,rag_quality_improvement_measured=False)
    save(run/'EVALUATION.json',metrics)
    report=['# Graph Maker — chạy thử trên Colab T4','',
        f"Đã chạy knowledge-graph-maker {config['graphmaker_version']} với {config['model']} NF4 trên T4: 6 trang PDF, {metrics['native_characters']} ký tự nguồn, {len(rows)} quan hệ thô; {metrics['evidence_valid']} khớp trích dẫn, {len(accepted)} quan hệ được giữ sau đối chiếu nguồn của Codex. Chưa xác minh chuyên gia.",'',
        f"{metrics['model_calls']} lần gọi, {metrics['generate_seconds']:.1f} giây generate, {metrics['generated_tokens']} token sinh, {metrics['hit_token_cap']} đầu ra chạm trần. Không tính tải/nạp model.",'',
        '## Nguồn','']
    report += [f"- {c['metadata']['title']}: trang PDF {c['metadata']['pdf_page']}, SHA PDF {c['metadata']['source_pdf_sha256']}." for c in chunks.values()]
    report += ['','## Cách đọc kết quả','',
        '[Văn bản quan hệ kèm trích nguồn](export/VAN_BAN_QUAN_HE.md) · [Ngữ cảnh quan hệ gọn](export/relational_context.txt) · [CSV](export/relations.csv) · [JSONL](export/relations_reviewed.jsonl) · [GraphML](export/knowledge_graph.graphml) · [Nguồn gốc](export/sources.json) · [Quyết định duyệt](reviews.json) · [Notebook](graphmaker_colab.ipynb)','',
        'Dùng GraphMaker.from_document thật với một client Transformers local; không gọi API OpenAI/Groq/Ollama hoặc tạo quan hệ thủ công. Bổ sung evidence_quote ngoài schema thư viện và giữ sidecar; backend căn chỉnh NFD/khoảng trắng rồi lấy đúng chuỗi con gốc. Mọi quan hệ thô, prompt và kết quả chấm đều được giữ. Không sử dụng mục tiêu quiz, đáp án hay distractor làm đầu vào.','',
        '## Các quan hệ không xuất','',
        '- KG-C03-R02: gán cách dùng cửa sổ cố định trong ví dụ ngữ cảnh cho toàn bộ ngữ nghĩa phân tán, quá rộng so với nguồn.',
        '- KG-C04-R01: đổi hướng vai trò; nguồn tính xác suất từ độ tương đồng vector, không nêu tính quan hệ từ xác suất.',
        '- KG-C04-R03: thay quan hệ biểu diễn từ bằng vector thành mô tả từ như một thành phần, không giữ đúng ý chính.',
        '- KG-C03-R03: ý nghĩa có căn cứ nhưng quote không khớp native text.',
        '- KG-C03-R04: lặp ý của KG-C03-R01.','',
        '## Môi trường','',
        'Import ban đầu không tương thích neomodel 7; đã khóa neomodel 5.3.0 / Neo4j 5.19.0 và kiểm tra import + chạy thật thành công. Cài wheel Graph Maker không kéo toàn bộ dependency cũ để giữ CUDA/Python 3.13. Vẫn có cảnh báo metadata dependency cũ; không coi môi trường là pip-check sạch. Chi tiết ở returned/setup.log, returned/repair.log và returned/pip-freeze.txt.','',
        '## Giới hạn','',
        'Đây là pilot 6 trang đã chọn từ snapshot native text của ba slide, mỗi trang là một chunk theo ngữ nghĩa; chưa chạy toàn bộ tài liệu dài và chưa thử chunk xuyên trang. Mỗi chunk bị giới hạn tối đa bốn quan hệ, nên không phải bản chuyển đổi đầy đủ hoặc không mất thông tin. Công thức/hình từ PDF có thể thiếu hoặc lỗi. Khớp quote không chứng minh entailment; review Codex cũng không thay chuyên gia. GraphML chỉ chuẩn hóa chữ/khoảng trắng trong từng môn, chưa hợp nhất alias theo ngữ nghĩa.','',
        f"Bản ngữ cảnh quan hệ có {metrics['relational_context_characters']} ký tự (nguồn native {metrics['native_characters']}). Đây không phải phép nén không mất dữ liệu. Model thường viết relationship thành câu dài và lặp tên thực thể; ontology/predicate chưa được chuẩn hóa tốt. Bản xuất giữ nguyên câu quan hệ của model, không sửa thành các fact mới bằng tay. Đã loại {metrics['semantic_duplicates_removed']} quan hệ lặp nghĩa theo review riêng.",'',
        'Văn bản quan hệ gọn bỏ quote khỏi ngữ cảnh để dễ dùng; khi sinh quiz cần truy xuất lại sources.json/JSONL để kiểm chứng và trích dẫn. Chưa đo retrieval, chất lượng quiz hoặc lợi ích so với RAG văn bản; không tự động đưa dữ liệu này vào RAG đang phục vụ.','',
        'Thư viện được chọn cho tác vụ text-to-graph là [Knowledge Graph Maker](https://github.com/rahulnyk/knowledge_graph_maker), theo hướng dẫn của [Graph Maker](https://github.com/rahulnyk/graph_maker). Không chạy AutoRAG hoặc coi đây là so sánh hai thư viện.']
    (run/'REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    state=read(run/'STATE.json');state.update(status='complete',generation_complete=True,source_review_complete=True,exported_relations=len(accepted),evaluation_sha256=sha(run/'EVALUATION.json'))
    save(run/'STATE.json',state);print(json.dumps(metrics,ensure_ascii=True,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=RUN);p.add_argument('--mode',choices=['prepare','finalize'],required=True)
    a=p.parse_args();prepare(a.run) if a.mode=='prepare' else finalize(a.run)
