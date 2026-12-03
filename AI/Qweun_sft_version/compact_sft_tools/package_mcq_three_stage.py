"""Freeze explicitly answer-conditioned inputs; preserve earlier experiments."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[3];TOOLS=Path(__file__).resolve().parent
RUN=ROOT/'AI/Qweun_sft_version/training_runs/mcq_three_stage_qwen8b_20261101'
DATA=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
REMOTE='/content/bkquiz_mcq_three_stage_20261101'

def main():
    bundle=RUN/'input';bundle.mkdir(parents=True,exist_ok=False)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'))
    for name,digest in manifest['files_sha256'].items():assert sha(DATA/name)==digest,name
    audit=ROOT/'AI/Qweun_sft_version/training_runs/repair200_20261031/recovery_20261101/test_reference_audit.json'
    assert json.loads(audit.read_text(encoding='utf-8'))['positive_references_supported']==24
    cases=[];ledger=[]
    for r in map(json.loads,(DATA/'samples.jsonl').read_text(encoding='utf-8').splitlines()):
        if r['split']!='test':continue
        answer=r['target']['answer'] if r['target'] is not None else None
        cases.append(dict(id=r['id'],goal=r['goal'],source=r['input_text'],source_text=r['source_text'],
            verified_answer=answer,answer_verification='codex_source_audit' if answer is not None else None,
            course=r['course'],pages=r['pages'],source_pdf_sha256=r['source_pdf_sha256']))
        ledger.append(dict(id=r['id'],answer=answer,course=r['course'],pages=r['pages'],source_quote=r['quote'],
            reviewed_by='Codex source audit, not independent expert',source_audit_sha256=sha(audit)))
    assert len(cases)==30 and sum(c['verified_answer'] is not None for c in cases)==24
    (bundle/'cases.json').write_text(json.dumps(cases,ensure_ascii=False),encoding='utf-8')
    (RUN/'answer_seed_ledger.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    for src,name in [(TOOLS/'mcq_three_stage.py','mcq_three_stage.py'),
                     (ROOT/'rag-service/app/services/minimal_quiz.py','minimal_codec.py'),
                     (Path('C:/Users/hungw/.codex/skills/colab-notebook-bootstrap/assets/colab_bootstrap.py'),'colab_bootstrap.py')]:
        shutil.copyfile(src,bundle/name)
    metadata=dict(files={p.name:sha(p) for p in bundle.iterdir()},dataset_manifest_sha256=sha(DATA/'manifest.json'),
        source_audit_sha256=sha(audit),answer_seed_ledger_sha256=sha(RUN/'answer_seed_ledger.json'),
        answer_seeds_supplied=True,reference_distractors_supplied=False,reference_proof_supplied=False,
        reused_test=True,comparison='24 paired answer-conditioned cases; 6 host missing-seed cases',serving_changed=False)
    (bundle/'input_manifest.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    archive=RUN/'mcq_three_stage_input.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in bundle.iterdir():z.write(p,p.name)
    setup=f'''from pathlib import Path
import sys,zipfile,hashlib
M2_ROOT=Path({REMOTE!r});M2_ROOT.mkdir(exist_ok=True)
archive=Path('/content/mcq_three_stage_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=={sha(archive)!r}
with zipfile.ZipFile(archive) as z:
    assert all('/' not in n and '\\\\' not in n for n in z.namelist())
    z.extractall(M2_ROOT)
sys.path.insert(0,str(M2_ROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
m2_python=ensure_colab_venv('/content/bkquiz_self_refine_env')
import subprocess
probe=[str(m2_python),'-c',"import torch,transformers,bitsandbytes,accelerate; assert torch.cuda.is_available(); assert transformers.__version__=='4.57.1'; assert bitsandbytes.__version__=='0.48.1'; assert accelerate.__version__=='1.11.0'; print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))"]
if subprocess.run(probe,capture_output=True,text=True).returncode:
    run_logged([m2_python,'-m','pip','install','transformers==4.57.1','accelerate==1.11.0','bitsandbytes==0.48.1','pydantic>=2.10,<3'],log_path=M2_ROOT/'setup.log')
run_logged(probe,log_path=M2_ROOT/'setup.log')
'''
    launch='''import subprocess
assert 'm2_process' not in globals() or m2_process.poll() is not None, 'Already running'
m2_log=(M2_ROOT/'run.log').open('a',encoding='utf-8')
m2_process=subprocess.Popen([str(m2_python),'-u',str(M2_ROOT/'mcq_three_stage.py'),'--root',str(M2_ROOT)],stdout=m2_log,stderr=subprocess.STDOUT)
print('THREE_STAGE_PID',m2_process.pid)
'''
    progress='''import json
records=[json.loads(p.read_text()) for p in (M2_ROOT/'results').glob('R200-*.json')]
print('EXIT',m2_process.poll(),'COMPLETE',sum('status' in r for r in records))
print((M2_ROOT/'run.log').read_text()[-1500:])
'''
    export='''import hashlib,shutil
assert m2_process.poll()==0
archive=Path(shutil.make_archive('/content/mcq_three_stage_results','zip',M2_ROOT))
print('RESULT_SHA256',hashlib.sha256(archive.read_bytes()).hexdigest())
print('RESULT_BYTES',archive.stat().st_size)
'''
    cells=[]
    for title,code in [('setup',setup),('run',launch),('progress',progress),('export',export)]:
        ast.parse(code);cells.append(dict(cell_type='code',metadata={'id':title},source=code.splitlines(keepends=True),outputs=[],execution_count=None))
    notebook=dict(nbformat=4,nbformat_minor=5,metadata={'accelerator':'GPU','kernelspec':{'display_name':'Python 3','name':'python3'},'colab':{'gpuType':'T4'}},cells=cells)
    (RUN/'mcq_three_stage_colab.ipynb').write_text(json.dumps(notebook,ensure_ascii=False,indent=2),encoding='utf-8')
    (RUN/'setup_cell.py').write_text(setup,encoding='utf-8')
    (RUN/'STATE.json').write_text(json.dumps(dict(status='prepared',input_sha256=sha(archive),paired_answer_seeded_cases=24,host_gate_cases=6,
        serving_changed=False,reused_test=True,answer_conditioned_comparison=True),indent=2),encoding='utf-8')
    print(json.dumps(dict(archive=str(archive),sha256=sha(archive),bytes=archive.stat().st_size)))

if __name__=='__main__':main()
