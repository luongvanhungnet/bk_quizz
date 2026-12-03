from pathlib import Path
import ast,hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent
def main():
    data=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
    out=ROOT/'tmp/repair200-colab-20261031';out.mkdir(exist_ok=False)
    manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8'))
    for name,h in manifest['files_sha256'].items():assert hashlib.sha256((data/name).read_bytes()).hexdigest()==h
    shutil.copytree(data,out/'data',ignore=shutil.ignore_patterns('tokenizer'))
    shutil.copytree(data/'tokenizer',out/'tokenizer')
    for source,name in [(TOOLS/'repair_runtime.py','repair_runtime.py'),(ROOT/'rag-service/app/services/minimal_quiz.py','minimal_codec.py'),
       (ROOT/'AI/Qweun_sft_version/sft_v2_tools/constrained.py','constrained.py'),(ROOT/'tmp/minimal100-colab-20261031/colab_bootstrap.py','colab_bootstrap.py')]:
        ast.parse(source.read_text(encoding='utf-8'));shutil.copy2(source,out/name)
    requirements=(ROOT/'tmp/minimal100-colab-20261031/requirements.txt').read_text(encoding='utf-8')+'\nlm-format-enforcer==0.11.3\n'
    (out/'requirements.txt').write_text(requirements,encoding='utf-8')
    hashes={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}
    (out/'bundle_hashes.json').write_text(json.dumps(hashes,indent=2))
    archive=out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in out.rglob('*'):
            if p.is_file():z.write(p,p.relative_to(out))
    print(json.dumps({'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}))
if __name__=='__main__':main()
