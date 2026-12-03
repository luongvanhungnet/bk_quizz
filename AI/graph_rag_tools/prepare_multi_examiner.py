"""Freeze an economical, source-matched Multi-Examiner adaptation before generation."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'AI/graph_rag_runs/multi_examiner_qwen8b_20261102'
OLD=ROOT/'AI/graph_rag_runs/quiz_ablation_sft17b_20261102'
GRAPH=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')

HOTS=[
 ('HOT-01',['KG-C01'],'analyze','Phân tích lỗi khi đánh đồng tiên nghiệm, likelihood và hậu nghiệm. Tình huống giả định: hai giả thuyết có likelihood bằng nhau nhưng tiên nghiệm khác nhau; một người kết luận hậu nghiệm bắt buộc bằng nhau. Tạo câu buộc người học phân tích lập luận đó, không chỉ hỏi tên một đại lượng.', 'Equal likelihoods do not imply equal posteriors when priors differ; compare the roles of prior and posterior.'),
 ('HOT-02',['KG-C01'],'evaluate','Đánh giá cách chọn giả thuyết sau khi đã quan sát dữ liệu, theo tiêu chí sử dụng đúng thông tin Bayes. Một kế hoạch chỉ nhìn tiên nghiệm, một kế hoạch bỏ qua tiên nghiệm và một kế hoạch dùng hậu nghiệm. Câu hỏi phải buộc lựa chọn và biện minh theo tiêu chí, không chỉ hỏi định nghĩa hậu nghiệm.', 'A decision after data should use posterior information rather than only the prior or likelihood; no concrete posterior number is supplied.'),
 ('HOT-03',['KG-C01'],'create_proxy','Chọn một thiết kế quy trình suy luận Bayes trong bốn phương án: phải có niềm tin trước dữ liệu, quan sát dữ liệu rồi cập nhật niềm tin. Câu hỏi cần mô tả đủ các bước để phân biệt phương án. Đây là chọn thiết kế có sẵn (create_proxy), không phải yêu cầu người học tự sáng tạo.', 'A coherent proposed workflow distinguishes pre-data prior, data likelihood and after-data posterior. Selecting it is a design-selection proxy, not actual creation.'),
 ('HOT-04',['KG-C03','KG-C04'],'analyze','Phân tích một quy trình Word2vec có mâu thuẫn giữa mục tiêu và thao tác: dự định học từ qua ngữ cảnh nhưng chỉ giữ từng từ tách rời và giảm xác suất của từ ngữ cảnh khi biết từ trung tâm. Tạo câu hỏi chẩn đoán lỗi dựa vào quan hệ corpus, ngữ cảnh và mục tiêu tối ưu; không chỉ hỏi Word2vec là gì.', 'Discarding contexts conflicts with contextual learning, and reducing the context conditional probability reverses the stated maximization objective.'),
 ('HOT-05',['KG-C03','KG-C04'],'evaluate','Đánh giá các kế hoạch học biểu diễn từ theo hai tiêu chí đồng thời: giữ được thông tin ngữ cảnh của corpus và tối ưu đúng xác suất được nguồn nêu. Các phương án phải khác nhau về thao tác học, không chỉ khác nhãn; yêu cầu chọn kế hoạch đáp ứng cả hai tiêu chí.', 'Use a large text corpus, word vectors and contexts, adjusting vectors to maximize the relevant conditional probability; reject plans violating either criterion.'),
 ('HOT-06',['KG-C03','KG-C04'],'create_proxy','Chọn một thiết kế hệ thống biểu diễn từ cho kho văn bản mới: quy trình phải sử dụng nhiều ngữ cảnh, gán vector cho từ trong tập từ vựng cố định và tinh chỉnh theo mục tiêu Word2vec. Bốn phương án là các thiết kế có sẵn với sai khác cụ thể; đây chỉ là create_proxy.', 'The selected design must jointly preserve multiple contexts, a vector per fixed-vocabulary word and conditional-probability maximization; MCQ selection is not generation of a novel design.'),
 ('HOT-07',['KG-C05','KG-C06'],'analyze','Phân tích sự nhầm lẫn DL và SL trong tình huống giả định: chương trình con B nằm trong phạm vi từ vựng của A, nhưng B hiện được gọi từ C. Câu hỏi yêu cầu phân biệt liên kết giúp tìm frame của caller và liên kết giúp tìm frame của chương trình bao ngoài; các phương án phải thể hiện cách gán hai liên kết khác nhau.', 'In the stipulated situation DL identifies caller C and SL identifies lexical enclosing A. Caller and enclosing scope are distinct roles.'),
 ('HOT-08',['KG-C05','KG-C06'],'evaluate','Đánh giá một kế hoạch trở về sau lời gọi hàm theo hai tiêu chí: khôi phục ngữ cảnh caller và tiếp tục đúng lệnh. Câu hỏi cần so sánh kế hoạch dùng DL/RA với kế hoạch nhầm RV hoặc SL; phải đánh giá đủ hai chức năng, không chỉ hỏi tên trường.', 'DL restores caller context and RA locates the next caller instruction. RV and SL have different roles.'),
 ('HOT-09',['KG-C05','KG-C06'],'create_proxy','Chọn một thiết kế bản hoạt động hỗ trợ đồng thời trả về giá trị, khôi phục caller, tiếp tục lệnh và truy cập biến phi cục bộ. Bốn thiết kế phải gán vai trò RV/DL/RA/SL cụ thể; chọn thiết kế nhất quán. Đây là create_proxy, không chứng minh người học tự thiết kế được.', 'A consistent design assigns return value to RV, caller-context restoration to DL, continuation instruction to RA, and nonlocal access to SL.'),
]

def main():
    assert not (RUN/'input').exists(),'Preserve frozen experiment, use a new run for changes'
    RUN.mkdir(parents=True,exist_ok=True);inp=RUN/'input';inp.mkdir()
    sources=read(OLD/'input/sources.json');by_id={r['id']:r for r in sources}
    legacy=read(OLD/'input/tasks.json');private=read(OLD/'reference_private.json');tasks=[]
    queries={'IT3190':'Bayes prior likelihood posterior random variable graphical model',
             'IT4653':'word2vec corpus word vector context conditional probability',
             'IT3323':'activation record stack frame dynamic link static link return address caller'}
    for t in legacy:
        tasks.append(dict(id=t['id'],chunk_ids=[t['chunk_id']],goal=t['goal'],bloom='remember_understand',block='legacy',query_terms=queries[by_id[t['chunk_id']]['metadata']['course']]))
    for identity,chunks,level,goal,fact in HOTS:
        task=dict(id=identity,chunk_ids=chunks,goal=goal,bloom=level,block='hots',query_terms=queries[by_id[chunks[0]]['metadata']['course']]);tasks.append(task)
        private.append(dict(id=identity,chunk_id=chunks[0],chunk_ids=chunks,goal=goal,expected_supported=True,reference_fact=fact,
            source='\n\n'.join(f"[{c}]\n{by_id[c]['text']}" for c in chunks),metadata=by_id[chunks[0]]['metadata'],reviewer='Codex pre-generation specification, not independent expert'))
    assert len(tasks)==33 and all(set(t)=={'id','chunk_ids','goal','bloom','block','query_terms'} for t in tasks)
    # Graph facts originate from the prior real GraphMaker 8B extraction + Codex review.
    edges=[json.loads(s) for s in (GRAPH/'export/relations_reviewed.jsonl').read_text(encoding='utf8').splitlines()];graph=[]
    for r in edges:
        graph.append(dict(id=r['id'],subject=r['node_1']['name'],object=r['node_2']['name'],predicate=r['relationship'],
            text=f"{r['node_1']['name']} | {r['relationship']} | {r['node_2']['name']}",
            course=r['metadata']['course'],chunk_id=r['metadata']['chunk_id'],source_pdf_page=r['metadata']['pdf_page'],quote=r['evidence']['quote'],
            knowledge_type='conceptual',tag_origin='Codex broad pedagogical tag, not source assertion or expert validated'))
    bloom={
      'remember_understand':dict(id='remember_understand',operation='Nhận biết hoặc diễn giải đúng khái niệm theo mục tiêu, không cưỡng ép thành HOTS.',knowledge_types=['factual','conceptual']),
      'analyze':dict(id='analyze',operation='Phân rã một tình huống, chỉ ra quan hệ hoặc mâu thuẫn giữa các thành phần. Phải cần phân tích quan hệ; chỉ nhớ thuật ngữ, thế số hay thêm động từ phân tích không đạt.',knowledge_types=['conceptual','procedural']),
      'evaluate':dict(id='evaluate',operation='So sánh lựa chọn theo tiêu chí được nêu rõ và chọn lập luận/kế hoạch phù hợp. Cần đánh giá ít nhất hai yếu tố hoặc nhận xét một lập luận; không chỉ chọn định nghĩa đúng.',knowledge_types=['conceptual','procedural']),
      'create_proxy':dict(id='create_proxy',operation='MCQ chỉ chọn một thiết kế được cung cấp. Đưa tiêu chí/ràng buộc và bốn phương án thiết kế cụ thể. Không gán kết quả này là chứng minh Bloom Create thực sự.',knowledge_types=['conceptual','procedural'])}
    domains=[
      dict(id='EXT-BAYES',course='IT3190',url='https://cs229.stanford.edu/notes_archive/cs229-notes2.pdf',title='Stanford CS229 Generative Learning Algorithms'),
      dict(id='EXT-W2V',course='IT4653',url='https://web.stanford.edu/class/cs224n/readings/cs224n-2019-notes01-wordvecs1.pdf',title='Stanford CS224n Word Vectors I'),
      dict(id='EXT-RUNTIME',course='IT3323',url='https://web.stanford.edu/class/cs143/lectures/lecture11.pdf',title='Stanford CS143 Run-time Environments')]
    plan=dict(primary_comparison='multi_candidate vs direct_source on the 18 legacy source-answerable tasks',
        secondary=['enriched_one_shot vs direct_source','multi_candidate vs enriched_one_shot','6 HOTS analyze/evaluate tasks; 3 design-selection proxies separately','accepted quality precision and coverage; no credit for host gate as LLM abstention'],
        tasks=33,legacy_positive=18,legacy_negative=6,hots_analyze_evaluate=6,design_selection_proxies=3,
        max_calls=264,model='Qwen/Qwen3-8B',revision='b968826d9c46dd6066d109eabc6255188de91218',
        model_loaded_once=True,roles_share_model=True,answer_seeds=False,retries=0,max_revision_rounds=1,
        decoding='greedy, thinking off, NF4 double quant FP16; unguided JSON, all quiz caps 384',
        statistics='paired wins/losses; McNemar descriptive; exact sign-flip across six page clusters and three PDF sensitivity; alpha .05, two-sided',
        review='Codex condition/key-hidden source packet, shuffled choices, identical outputs grouped. Not independent expert, not guaranteed blind.',
        quality='Clear goal-aligned question, source-supported correct answer, unique correct option by meaning, plausible distinct distractors. Invalid/null fails positive task.',
        bloom='Code reviewer actual cognitive operation separately from requested label; analyze/evaluate require scenario relations/criteria. Design selection does not prove Create.',
        adaptation='Four paper-named roles, small source-reviewed GraphMaker KG + Bloom sidecar KB, real primary-PDF fetch and TF-IDF specialized search. Not authors code/data/prompt reproduction; no general search-engine API.',
        historical_comparison='Previous 1.7B graph ablation uses exact same legacy goals/sources but different model/decoding. Prior 8B self-refinement and three-stage runs use different goals/answer conditioning. Describe separately, no causal leaderboard.',
        resource_policy='After generation export/download and SHA verification, run runtime.unassign immediately. All source grading/statistics thereafter local; do not keep GPU waiting for review.',
        limitations=['Six reused pages, three source PDFs, small diagnostic sample; not an unseen-document benchmark.',
          'Goals created after inspecting prior experiment failures and graph; frozen before this generation, not independent preregistration.',
          'All four agents share one model; critic judgments are not independent evaluation labels.',
          'Graph includes prior Codex source review; Bloom cards and broad knowledge-type tags are engineering choices.',
          'Full system vs direct comparison changes knowledge/tools/prompts/call budget together; does not isolate graph-only effect.',
          'Enriched vs multi uses the same allowable evidence pool, but dynamic retrieval/agent strategy may choose different passages.',
          'Minimal MCQ contract has no generated explanation/citation fields; these are not measured.',
          'Actual learner HOTS gains or actual creation cannot be established from MCQ generation alone.'])
    save(inp/'tasks.json',tasks);save(inp/'sources.json',sources);save(inp/'graph.json',graph);save(inp/'bloom_kb.json',bloom);save(inp/'domain_sources.json',domains);save(inp/'analysis_plan.json',plan)
    save(RUN/'reference_private.json',private);save(RUN/'ANALYSIS_PLAN.json',plan)
    shutil.copy2(ROOT/'AI/graph_rag_tools/multi_examiner_runtime.py',inp/'multi_examiner_runtime.py')
    shutil.copy2(ROOT/'rag-service/app/services/minimal_quiz.py',inp/'minimal_codec.py')
    shutil.copy2(OLD/'input/colab_bootstrap.py',inp/'colab_bootstrap.py')
    (inp/'requirements.txt').write_text('transformers==4.57.6\naccelerate==1.12.0\nbitsandbytes==0.49.1\nhuggingface-hub==0.36.0\ntokenizers==0.22.2\nsafetensors==0.7.0\npypdf==6.1.1\n',encoding='utf8')
    manifest=dict(files={f.name:sha(f) for f in sorted(inp.iterdir())},private_reference_sha256=sha(RUN/'reference_private.json'),
        previous_input_manifest_sha256=sha(OLD/'input/manifest.json'),graph_reviewed_sha256=sha(GRAPH/'export/relations_reviewed.jsonl'),
        paper_doi='10.3390/app15105719',authors_method_accessed='https://www.preprints.org/manuscript/202503.1067',published_pdf_access='Publisher returned 403/429; adaptation uses accessible author preprint, not claimed exact final-version replication')
    save(inp/'manifest.json',manifest)
    archive=RUN/'multi_examiner_input.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(inp.iterdir()):z.write(f,f.name)
    save(RUN/'STATE.json',dict(status='prepared',input_sha256=sha(archive),input_bytes=archive.stat().st_size,tasks=33,serving_changed=False,runtime_unassign_required=True))
    print(json.dumps(dict(archive=str(archive),sha256=sha(archive),bytes=archive.stat().st_size,tasks=len(tasks)),indent=2))

if __name__=='__main__':main()
