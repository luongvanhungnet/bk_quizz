"""Build an immutable Colab bundle from the verified minimal100 release."""
from pathlib import Path
import ast,hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent
DATA=ROOT/'AI/Qweun_sft_version/datasets/minimal_quiz_100_20261031'
OUT=ROOT/'tmp/minimal100-colab-20261031'

def main():
    OUT.mkdir(exist_ok=False)
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'))
    for name,digest in manifest['files_sha256'].items():assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==digest
    shutil.copytree(DATA,OUT/'data',ignore=shutil.ignore_patterns('tokenizer'))
    shutil.copytree(DATA/'tokenizer',OUT/'tokenizer')
    source=(TOOLS/'train_pilot.py').read_text(encoding='utf-8')
    replacements={"{'train':40,'validation':5,'test':5}":"{'train':50,'validation':20,'test':30}",
        'pilot_samples=40':'pilot_samples=50', 'max_new_tokens=1000':'max_new_tokens=384',
        "bundle=ROOT/'compact_pilot_results.zip'":"bundle=ROOT/'minimal100_results.zip'",
        "training_variant='fresh_base_plus_compact_SFT'":"training_variant='fresh_base_plus_minimal_SFT'"}
    for old,new in replacements.items():
        assert old in source;source=source.replace(old,new)
    source=source.replace("save(output/'config.json',config)","config.update(dataset_sha256=hashlib.sha256((ROOT/'data/manifest.json').read_bytes()).hexdigest(),runtime_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),max_new_tokens=384,contract='minimal-v1')\n    save(output/'config.json',config)")
    ast.parse(source);(OUT/'train_minimal.py').write_text(source,encoding='utf-8')
    shutil.copy2(ROOT/'tmp/compact-colab-pilot-20261030/colab_bootstrap.py',OUT/'colab_bootstrap.py')
    shutil.copy2(ROOT/'tmp/compact-colab-pilot-20261030/requirements.txt',OUT/'requirements.txt')
    hashes={p.relative_to(OUT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.rglob('*') if p.is_file()}
    (OUT/'bundle_hashes.json').write_text(json.dumps(hashes,indent=2))
    archive=OUT.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in OUT.rglob('*'):
            if p.is_file():z.write(p,p.relative_to(OUT))
    print(json.dumps(dict(path=str(archive),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),size=archive.stat().st_size)))

if __name__=='__main__':main()
