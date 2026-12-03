"""Immutable input-only package and runnable Colab notebook."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent
RUN=ROOT/'AI/Qweun_sft_version/training_runs/self_refine_qwen8b_20261101'
DATA=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
REMOTE='/content/bkquiz_self_refine_20261101'

def main():
    bundle=RUN/'input';bundle.mkdir(parents=True,exist_ok=False)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'))
    for name,digest in manifest['files_sha256'].items():assert sha(DATA/name)==digest,name
    sources={r['id']:r for r in map(json.loads,(DATA/'samples.jsonl').read_text(encoding='utf-8').splitlines()) if r['split']=='test'}
    chats=list(map(json.loads,(DATA/'test.messages.jsonl').read_text(encoding='utf-8').splitlines()))
    tokens=list(map(json.loads,(DATA/'tokenized/test.jsonl').read_text(encoding='utf-8').splitlines()))
    cases=[dict(id=r['id'],messages=c['messages'][:-1],evidence_text=sources[r['id']]['input_text']) for c,r in zip(chats,tokens,strict=True)]
    assert len(cases)==30 and all([m['role'] for m in c['messages']]==['system','user'] for c in cases)
    (bundle/'cases.json').write_text(json.dumps(cases,ensure_ascii=False),encoding='utf-8')
    shutil.copyfile(TOOLS/'self_refine.py',bundle/'self_refine.py')
    shutil.copyfile(ROOT/'rag-service/app/services/minimal_quiz.py',bundle/'minimal_codec.py')
    shutil.copyfile(Path('C:/Users/hungw/.codex/skills/colab-notebook-bootstrap/assets/colab_bootstrap.py'),bundle/'colab_bootstrap.py')
    metadata=dict(files={p.name:sha(p) for p in bundle.iterdir()},dataset_manifest_sha256=sha(DATA/'manifest.json'),
        source_dataset=str(DATA),reused_test=True,gold_labels_packaged=False,rounds=2,serving_changed=False)
    (bundle/'input_manifest.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    archive=RUN/'self_refine_input.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in bundle.iterdir():z.write(p,p.name)
    setup=f'''from pathlib import Path
import sys, zipfile, hashlib
ROOT=Path({REMOTE!r})
ROOT.mkdir(exist_ok=True)
archive=Path('/content/self_refine_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=={sha(archive)!r}
with zipfile.ZipFile(archive) as z:
    assert all('/' not in n and '\\\\' not in n for n in z.namelist())
    z.extractall(ROOT)
sys.path.insert(0,str(ROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
python=ensure_colab_venv('/content/bkquiz_self_refine_env')
run_logged([python,'-m','pip','install','transformers==4.57.1','accelerate==1.11.0','bitsandbytes==0.48.1','pydantic>=2.10,<3'],log_path=ROOT/'setup.log')
run_logged([python,'-c',"import torch,transformers,bitsandbytes; assert torch.cuda.is_available(); print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))"],log_path=ROOT/'setup.log')
'''
    launch="""import subprocess
log=(ROOT/'run.log').open('a',encoding='utf-8')
process=subprocess.Popen([str(python),'-u',str(ROOT/'self_refine.py'),'--root',str(ROOT),'--limit','30'],stdout=log,stderr=subprocess.STDOUT)
print('SELF_REFINE_PID',process.pid)
"""
    poll="""print('EXIT',process.poll())
print((ROOT/'run.log').read_text(encoding='utf-8')[-4000:])
print('COMPLETED_CASES',len(list((ROOT/'results').glob('R200-*.json'))))
"""
    export="""import shutil,hashlib
assert process.poll()==0
archive=Path(shutil.make_archive('/content/self_refine_results','zip',ROOT))
print('RESULT_SHA256',hashlib.sha256(archive.read_bytes()).hexdigest())
from google.colab import files
files.download(str(archive))
"""
    cells=[]
    for title,code in [('Setup',setup),('Run',launch),('Progress',poll),('Export',export)]:
        ast.parse(code)
        cells.append(dict(cell_type='code',metadata={'id':title},source=code.splitlines(keepends=True),outputs=[],execution_count=None))
    notebook=dict(nbformat=4,nbformat_minor=5,metadata={'accelerator':'GPU','kernelspec':{'display_name':'Python 3','name':'python3'},'colab':{'gpuType':'T4'}},cells=cells)
    (RUN/'self_refine_colab.ipynb').write_text(json.dumps(notebook,ensure_ascii=False,indent=2),encoding='utf-8')
    (RUN/'setup_cell.py').write_text(setup,encoding='utf-8')
    (RUN/'STATE.json').write_text(json.dumps(dict(status='prepared_not_executed',input_zip_sha256=sha(archive),reused_test=True,serving_changed=False),indent=2),encoding='utf-8')
    print(json.dumps(dict(archive=str(archive),sha256=sha(archive),bytes=archive.stat().st_size)))

if __name__=='__main__':main()
