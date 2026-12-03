"""Freeze goals, four contexts, adapter and analysis plan before generation."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'AI/graph_rag_runs/quiz_ablation_sft17b_20261102'
GRAPH=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')

GOALS=[
 ['Nhận diện đại lượng Bayes mô tả tri thức về theta trước khi quan sát dữ liệu.',
  'Diễn giải đúng P(D|theta) trong định lý Bayes.',
  'Nhận diện xác suất hậu nghiệm của theta sau khi đã quan sát dữ liệu D.',
  'Tính giá trị số của P(theta|D) cho một theta cụ thể trong bài toán trên trang này.'],
 ['Ý nghĩa của một đỉnh trong mô hình đồ thị xác suất PGM.',
  'Ý nghĩa của màu trắng trong sơ đồ PGM theo trang này.',
  'Phân biệt đồ thị có hướng và vô hướng theo chiều của cạnh.',
  'Xác định chính xác số đỉnh của mạng PGM bệnh viện được trình bày trên trang này.'],
 ['Yếu tố quyết định ý nghĩa một từ theo ngữ nghĩa phân tán.',
  'Cách xác định tập từ thuộc ngữ cảnh của một từ trong ví dụ cửa sổ trên trang này.',
  'Thao tác với các ngữ cảnh khác nhau được trang này nêu để xây dựng ý nghĩa của một từ.',
  'Xác định chính xác số từ của cửa sổ ngữ cảnh được chọn trong ví dụ trên trang này.'],
 ['Loại dữ liệu được dùng làm đầu vào để học Word2vec theo trang này.',
  'Đại lượng Word2vec muốn cực đại hóa khi tinh chỉnh vector biểu diễn từ.',
  'Dạng biểu diễn của mỗi từ trong tập từ vựng cố định của Word2vec.',
  'Xác định chính xác số chiều của các vector Word2vec được chọn trên trang này.'],
 ['Thời điểm cấp phát bản hoạt động của một chương trình con.',
  'DL lưu loại địa chỉ nào trong cấu trúc bản hoạt động được liệt kê trên trang này.',
  'Khả năng một chương trình con có nhiều bản hoạt động theo trang này.',
  'Xác định chính xác địa chỉ RAM dạng số của bản hoạt động hiện tại từ trang này.'],
 ['Loại dữ liệu mà trường RV lưu trữ.',
  'Phân biệt nhiệm vụ hồi phục ngữ cảnh của DL với nhiệm vụ tìm lệnh tiếp theo của RA.',
  'Loại biến mà SL hỗ trợ truy nhập.',
  'Xác định giá trị số cụ thể của RA khi một lần gọi hàm hiện tại kết thúc theo trang này.']]
FACTS=[
 ['P(theta) is prior before observing D.','P(D|theta) is observing D given theta.','Posterior is theta after observing D.'],
 ['Every PGM vertex represents a random variable.','White represents hidden variables.','Directed edges have a direction; undirected edges do not.'],
 ['Meaning is determined by nearby words.','Context is neighboring words in a fixed-size window.','Use multiple different contexts to build word meaning.'],
 ['Use a large text corpus.','Maximize probability of context given center or reverse.','Each fixed-vocabulary word is represented by a vector.'],
 ['Allocate on activation of a subprogram, including main.','DL is the caller frame base address.','A subprogram may have multiple activation records.'],
 ['RV stores function return value.','DL restores caller context; RA locates next caller instruction.','SL accesses nonlocal variables.']]

def main():
    RUN.mkdir(parents=True,exist_ok=True);dest=RUN/'input';dest.mkdir(exist_ok=False)
    chunks=json.loads((GRAPH/'input/chunks.json').read_text(encoding='utf8'))
    raw=json.loads((GRAPH/'returned/results/relations_raw.json').read_text(encoding='utf8'))
    reviewed=[json.loads(l) for l in (GRAPH/'export/relations_reviewed.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(raw)==24 and sum(r['evidence_valid'] for r in raw)==23 and len(reviewed)==19
    contexts={};tasks=[];reference=[]
    for i,c in enumerate(chunks):
        identity=c['id'];clean='\n'.join(' '.join(l.split()) for l in c['text'].splitlines() if l.strip())
        def relations(rows):return '\n'.join(f"{r['node_1']['name']} | {r['relationship']} | {r['node_2']['name']}" for r in rows if r['metadata']['chunk_id']==identity)
        auto=relations([r for r in raw if r['evidence_valid']]);curated=relations(reviewed)
        contexts[identity]=dict(text=clean,graph_auto=auto,graph_reviewed=curated,text_graph_auto=clean+'\n\nQuan hệ trích xuất:\n'+auto)
        for j,goal in enumerate(GOALS[i]):
            task=dict(id=f'AB-{i*4+j+1:02}',chunk_id=identity,goal=goal);tasks.append(task)
            reference.append(dict(**task,expected_supported=j<3,reference_fact=FACTS[i][j] if j<3 else 'The required specific numeric data is absent from the full source.',
                source=c['text'],metadata=c['metadata'],reviewer='Codex pre-generation source check; not expert verified'))
    save(dest/'tasks.json',tasks);save(dest/'contexts.json',contexts);save(dest/'sources.json',chunks);save(RUN/'reference_private.json',reference)
    selected=json.loads((ROOT/'AI/Qweun_sft_version/LATEST_MINIMAL_SFT.json').read_text(encoding='utf8'))
    adapter=Path(selected['adapter']).parent
    assert sha(adapter/'adapter_model.safetensors')==selected['adapter_sha256']=='0fcaf6ca025f1b1d6523204fea289dbb921456a0f7a898d21081087d3dd298e1'
    (dest/'adapter').mkdir();(dest/'tokenizer').mkdir()
    for name in ['adapter_model.safetensors','adapter_config.json']:shutil.copyfile(adapter/name,dest/'adapter'/name)
    for name in ['tokenizer.json','tokenizer_config.json','special_tokens_map.json','added_tokens.json','chat_template.jinja','merges.txt','vocab.json']:
        shutil.copyfile(adapter/name,dest/'tokenizer'/name)
    shutil.copyfile(ROOT/'rag-service/app/services/minimal_quiz.py',dest/'minimal_codec.py')
    shutil.copyfile(ROOT/'AI/Qweun_sft_version/sft_v2_tools/constrained.py',dest/'constrained.py')
    shutil.copyfile(ROOT/'AI/graph_rag_tools/quiz_ablation_runtime.py',dest/'quiz_ablation_runtime.py')
    shutil.copyfile(Path.home()/'.codex/skills/colab-notebook-bootstrap/assets/colab_bootstrap.py',dest/'colab_bootstrap.py')
    requirements=(ROOT/'tmp/minimal100-colab-20261031/requirements.txt').read_text(encoding='utf8')+'\nlm-format-enforcer==0.11.3\n'
    (dest/'requirements.txt').write_text(requirements,encoding='utf8')
    plan=dict(primary_comparison='graph_reviewed vs text',primary_endpoint='four source criteria MCQ success over 18 source-answerable tasks',
        secondary_comparisons=['graph_auto vs text','text_graph_auto vs text'],negative_endpoint='LLM null on 6 full-source-insufficient numeric tasks; all conditions call the model',
        tasks=24,positive=18,negative=6,pages=6,planned_outputs=96,answer_seeds=False,retries=0,model=selected['model'],
        adapter_sha256=selected['adapter_sha256'],cpt_weights_loaded=False,selected_checkpoint=selected['selected_checkpoint'],
        generation='greedy, 384 tokens, repetition_penalty=1.05, NF4 FP16, thinking off, LMFE Unicode grammar, batch 4 conditions per task',
        analysis='paired wins/losses; exact two-sided McNemar descriptive; exact sign-flip permutation across six page clusters primary; no best-arm selection',
        review='condition-hidden deduplicated packets with shuffled options; Codex not independent expert and not guaranteed blinded; source truth assessed against native full source',
        limitations=['six reused/previously inspected pages, not unseen-document test','goals authored after graph inspection but frozen before generation; not independent preregistration',
        'graph_reviewed includes Codex curation; graph_auto has quote-match filter only','graph-only can omit facts: non-emission is end-to-end coverage loss, not necessarily bad model refusal',
        'MCQ content and missing-data handling only; generated explanations/citations not assessed','six page clusters are small and correlated; no broad superiority claim'])
    save(dest/'analysis_plan.json',plan);save(RUN/'ANALYSIS_PLAN.json',plan)
    manifest=dict(files={p.relative_to(dest).as_posix():sha(p) for p in dest.rglob('*') if p.is_file()},private_reference_sha256=sha(RUN/'reference_private.json'),
        graph_source_manifest_sha256=sha(GRAPH/'input/manifest.json'),graph_raw_sha256=sha(GRAPH/'returned/results/relations_raw.json'),
        graph_review_sha256=sha(GRAPH/'reviews.json'),graph_reviewed_sha256=sha(GRAPH/'export/relations_reviewed.jsonl'))
    save(dest/'manifest.json',manifest)
    archive=RUN/'quiz_ablation_input.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in dest.rglob('*'):
            if p.is_file():z.write(p,p.relative_to(dest))
    setup=f'''from pathlib import Path
import zipfile,hashlib,sys
archive=Path('/content/quiz_ablation_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=={sha(archive)!r}
ABROOT=Path('/content/bkquiz_quiz_ablation_20261102');ABROOT.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 assert all(not n.startswith('/') and '..' not in Path(n).parts and '\\\\' not in n for n in z.namelist())
 z.extractall(ABROOT)
sys.path.insert(0,str(ABROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_quiz_ablation_env')
run_logged([py,'-m','pip','install','-r',str(ABROOT/'requirements.txt')],log_path=ABROOT/'setup.log')
run_logged([py,'-c',"import torch,peft,transformers,lmformatenforcer;assert torch.cuda.is_available();print('READY',torch.__version__,peft.__version__,transformers.__version__,torch.cuda.get_device_name(0))"],log_path=ABROOT/'setup.log')
'''
    (RUN/'setup.py').write_text(setup,encoding='utf8');compile(setup,'setup.py','exec')
    launch="""from pathlib import Path
import subprocess
ABROOT=Path('/content/bkquiz_quiz_ablation_20261102');py=Path('/content/bkquiz_quiz_ablation_env/bin/python')
assert not subprocess.run(['pgrep','-af','[q]uiz_ablation_runtime.py'],capture_output=True,text=True).stdout.strip()
ab_log=(ABROOT/'run.log').open('a');ab_process=subprocess.Popen([str(py),'-u',str(ABROOT/'quiz_ablation_runtime.py'),'--root',str(ABROOT)],stdout=ab_log,stderr=subprocess.STDOUT)
print('ABLATION_PID',ab_process.pid)
"""
    progress="print('EXIT',ab_process.poll());print((ABROOT/'run.log').read_text()[-800:])"
    export="""import zipfile,hashlib
assert ab_process.poll()==0
p=Path('/content/quiz_ablation_results.zip')
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for f in ABROOT.rglob('*'):
  if f.is_file() and f.relative_to(ABROOT).parts[0] not in ['adapter','tokenizer']:z.write(f,f.relative_to(ABROOT))
print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
"""
    cells=[dict(cell_type='markdown',metadata={},source=['# BKQuiz — paired context ablation\nSelected Qwen3-1.7B SFT; 24 frozen tasks, four arms, 96 outputs; T4. Upload quiz_ablation_input.zip.'])]
    for code in [setup,launch,progress,export]:cells.append(dict(cell_type='code',metadata={},source=code.splitlines(True),execution_count=None,outputs=[]))
    save(RUN/'quiz_ablation_colab.ipynb',dict(nbformat=4,nbformat_minor=5,metadata=dict(accelerator='GPU',kernelspec=dict(name='python3',display_name='Python 3',language='python')),cells=cells))
    save(RUN/'STATE.json',dict(status='prepared',input_sha256=sha(archive),planned_outputs=96,serving_changed=False))
    print(json.dumps(dict(archive_bytes=archive.stat().st_size,input_sha256=sha(archive))))

if __name__=='__main__':main()
