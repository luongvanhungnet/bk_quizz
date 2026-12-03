"""Freeze a small source-only Graph Maker pilot and a reproducible Colab notebook."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'AI/graph_rag_runs/graphmaker_qwen8b_20261102'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')

def main():
    RUN.mkdir(parents=True,exist_ok=True);dest=RUN/'input';dest.mkdir(exist_ok=False)
    source=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031/samples.jsonl'
    rows=[json.loads(s) for s in source.read_text(encoding='utf8').splitlines()]
    choices=[('IT3190',274),('IT3190',278),('IT4653',480),('IT4653',483),('IT3323',288),('IT3323',290)]
    titles={'IT3190':'Nhập môn học máy và khai phá dữ liệu','IT4653':'Học sâu và ứng dụng','IT3323':'Xây dựng chương trình dịch'}
    chunks=[]
    for i,(course,page) in enumerate(choices):
        candidates=[r for r in rows if r['course']==course and r['pages']==[page]]
        assert candidates and len({r['source_text'] for r in candidates})==1
        row=candidates[0];text=row['source_text'];identity=f'KG-C{i+1:02}'
        # Each page is a semantic chunk; no cross-page merge or synthetic text.
        chunks.append(dict(id=identity,text=text,metadata=dict(chunk_id=identity,course=course,title=titles[course],
            pdf_page=page,source_pdf_sha256=row['source_pdf_sha256'],native_text_sha256=hashlib.sha256(text.encode()).hexdigest(),
            native_start=0,native_end=len(text),source_snapshot_id=row['id'])))
    save(dest/'chunks.json',chunks)
    shutil.copyfile(ROOT/'AI/graph_rag_tools/graphmaker_colab.py',dest/'graphmaker_colab.py')
    shutil.copyfile(Path.home()/'.codex/skills/colab-notebook-bootstrap/assets/colab_bootstrap.py',dest/'colab_bootstrap.py')
    wheel=ROOT/'tmp/graphmaker_wheel/knowledge_graph_maker-0.2.1-py3-none-any.whl';shutil.copyfile(wheel,dest/wheel.name)
    with zipfile.ZipFile(wheel) as z:library_sha=hashlib.sha256(z.read('knowledge_graph_maker/graph_maker.py')).hexdigest()
    manifest=dict(library='knowledge-graph-maker==0.2.1',wheel_source='https://pypi.org/project/knowledge-graph-maker/0.2.1/',
        graphmaker_file_sha256=library_sha,upstream='https://github.com/rahulnyk/knowledge_graph_maker',
        inspected_upstream_commit='135cae0385a333617b4c51eda9d36b4a6201adc7',source_samples_sha256=sha(source),
        scope='six selected PDF page snapshots, two per course; not the whole slide corpus',
        files={p.name:sha(p) for p in dest.iterdir()})
    save(dest/'manifest.json',manifest)
    archive=RUN/'graphmaker_input.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in dest.iterdir():z.write(p,p.name)
    setup=f'''from pathlib import Path
import zipfile,hashlib,sys,subprocess
archive=Path('/content/graphmaker_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=={sha(archive)!r}
GROOT=Path('/content/bkquiz_graphmaker_20261102');GROOT.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 assert all('/' not in n and '\\\\' not in n for n in z.namelist())
 z.extractall(GROOT)
sys.path.insert(0,str(GROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_graph_env')
probe=[str(py),'-c',"import torch,transformers,bitsandbytes,accelerate;assert torch.cuda.is_available();assert transformers.__version__=='4.57.1';assert bitsandbytes.__version__=='0.48.1';assert accelerate.__version__=='1.11.0'"]
if subprocess.run(probe,capture_output=True,text=True).returncode:
 run_logged([py,'-m','pip','install','transformers==4.57.1','bitsandbytes==0.48.1','accelerate==1.11.0'],log_path=GROOT/'setup.log')
run_logged([py,'-m','pip','install','--no-deps',str(GROOT/'knowledge_graph_maker-0.2.1-py3-none-any.whl')],log_path=GROOT/'setup.log')
run_logged([py,'-m','pip','install','yachalk','groq','openai','ollama','neomodel==5.3.0','python-dotenv'],log_path=GROOT/'setup.log')
run_logged(probe,log_path=GROOT/'setup.log')
run_logged([py,'-c',"from knowledge_graph_maker import GraphMaker;import torch;print('READY',torch.__version__,torch.cuda.get_device_name(0))"],log_path=GROOT/'setup.log')
'''
    (RUN/'setup.py').write_text(setup,encoding='utf8');compile(setup,'setup.py','exec')
    launch="""from pathlib import Path
import subprocess
GROOT=Path('/content/bkquiz_graphmaker_20261102');py=Path('/content/bkquiz_graph_env/bin/python')
assert not subprocess.run(['pgrep','-af','[g]raphmaker_colab.py'],capture_output=True,text=True).stdout.strip()
graph_log=(GROOT/'run.log').open('a')
graph_process=subprocess.Popen([str(py),'-u',str(GROOT/'graphmaker_colab.py'),'--root',str(GROOT)],stdout=graph_log,stderr=subprocess.STDOUT)
print('GRAPH_PID',graph_process.pid)
"""
    progress="print('EXIT',graph_process.poll());print((GROOT/'run.log').read_text()[-1000:])"
    export="""import shutil,hashlib
assert graph_process.poll()==0
p=Path(shutil.make_archive('/content/graphmaker_results','zip',GROOT))
print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
"""
    cells=[dict(cell_type='markdown',metadata={},source=['# BKQuiz — Graph Maker pilot\n6 source pages; Qwen3-8B NF4 on T4. Upload graphmaker_input.zip to /content. Download outputs through Files.'])]
    for code in [setup,launch,progress,export]:cells.append(dict(cell_type='code',metadata={},source=code.splitlines(True),execution_count=None,outputs=[]))
    save(RUN/'graphmaker_colab.ipynb',dict(nbformat=4,nbformat_minor=5,metadata=dict(accelerator='GPU',kernelspec=dict(display_name='Python 3',language='python',name='python3')),cells=cells))
    save(RUN/'STATE.json',dict(status='prepared',input_sha256=sha(archive),pages=6,model='Qwen/Qwen3-8B',serving_changed=False))
    print(json.dumps(dict(input_bytes=archive.stat().st_size,input_sha256=sha(archive),chunks=6,characters=sum(len(c['text']) for c in chunks))))

if __name__=='__main__':main()
