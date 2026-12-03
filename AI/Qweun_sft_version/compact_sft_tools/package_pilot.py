"""Package frozen pilot data and runtime for the authorized Colab run."""
from pathlib import Path
import hashlib,json,shutil,zipfile,py_compile

ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent

def main():
    latest=json.loads((ROOT/'AI/Qweun_sft_version/LATEST_COMPACT_SFT.json').read_text())
    export=Path(latest['export'])
    destination=ROOT/'tmp/compact-colab-pilot-20261030'
    destination.mkdir(exist_ok=False)
    shutil.copytree(export,destination/'data')
    tok=ROOT/'AI/data_preprocessing/training_evaluations/cpt_27courses_20261023_001/extracted/cpt_27courses_20261023_001/train/adapter'
    (destination/'tokenizer').mkdir()
    report=json.loads((export/'tokenization_report.json').read_text())
    for name,digest in report['tokenizer_sha256'].items():
        assert hashlib.sha256((tok/name).read_bytes()).hexdigest()==digest
        shutil.copy2(tok/name,destination/'tokenizer'/name)
    shutil.copy2(TOOLS/'train_pilot.py',destination/'train_pilot.py')
    shutil.copy2(Path('C:/Users/hungw/.codex/skills/colab-notebook-bootstrap/assets/colab_bootstrap.py'),destination/'colab_bootstrap.py')
    shutil.copy2(ROOT/'AI/Qweun_sft_version/sft_v2_tools/completed_native/runtime/requirements.txt',destination/'requirements.txt')
    hashes={p.relative_to(destination).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in destination.rglob('*') if p.is_file()}
    (destination/'bundle_hashes.json').write_text(json.dumps(hashes,indent=2))
    py_compile.compile(str(destination/'train_pilot.py'),doraise=True)
    archive=destination.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in destination.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts: z.write(p,p.relative_to(destination))
    print(json.dumps({'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'size':archive.stat().st_size}))

if __name__=='__main__': main()
