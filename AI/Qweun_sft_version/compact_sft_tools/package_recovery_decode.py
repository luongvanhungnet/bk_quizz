"""Reuse only complete validation outputs whose exact adapter and data hashes match."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile
ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output=ROOT/'tmp/repair200-recovery-decode-20261101'
    output.mkdir(exist_ok=False)
    data=ROOT/'AI/Qweun_sft_version/datasets/minimal_repair200_v2_20261031'
    run=ROOT/'AI/Qweun_sft_version/training_runs/repair200_20261031'
    original=json.loads((run/'validation_v1/results/validation_completed.json').read_text())['candidates']
    reused={}
    for step in [25,50]:
        name=f'lr2e5-validation-step-{step}.json'
        source=run/'early_v2'/name
        shutil.copyfile(source,output/name)
        reused[f'results/lr2e5/checkpoint-{step}']=dict(file=name,generation_sha256=sha(source),
            adapter_sha256=original[f'results/lr2e5/checkpoint-{step}/adapter_model.safetensors'],
            dataset_manifest_sha256=sha(data/'manifest.json'),
            decoder_sha256=sha(TOOLS/'repair_decode_v2.py'))
    (output/'validation_reuse.json').write_text(json.dumps(reused,indent=2),encoding='utf-8')
    source=(TOOLS/'repair_decode_v2.py').read_text(encoding='utf-8')
    source=source.replace("OUT = ROOT/'redecode_v2'","OUT = ROOT/'redecode_recovery_20261101'")
    source=source.replace("            if path.exists():raise ValueError('Preserve existing corrected output')", """            if path.exists():raise ValueError('Preserve existing corrected output')
            reused=read(ROOT/'validation_reuse.json').get(checkpoint.as_posix())
            if reused and reused['adapter_sha256']==complete['candidates'][adapter]:
                assert reused['dataset_manifest_sha256']==sha(ROOT/'data/manifest.json')
                assert reused['decoder_sha256']=='3b6e2011f9e7dcfbd45cf869b34ac6d299c0ad2b57c32e821f7505e9c61d2786'
                cached=ROOT/reused['file']
                assert sha(cached)==reused['generation_sha256']
                outputs=read(cached)
                assert len(outputs)==20 and len({o['id'] for o in outputs})==20
                assert {o['id'] for o in outputs}=={json.loads(l)['id'] for l in (ROOT/'data/tokenized/validation.jsonl').read_text().splitlines()}
                assert all(len(o['attempts'])==1 and o['guided'] is True for o in outputs)
                save(path,outputs)
                save(path.with_name('reuse-step-'+step+'.json'),reused)
                print('REUSED_VALIDATION_EXACT_ADAPTER',checkpoint.as_posix(),flush=True)
                continue""")
    source=source.replace("candidates=complete['candidates'],validation_files", "candidates=complete['candidates'],recovery=True,validation_files")
    source=source.replace("batch_size=4,explicit_unicode_alphabet=True,", "batch_size=4,explicit_unicode_alphabet=True,model='Qwen/Qwen3-1.7B',revision='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e',cpt_weights_loaded=False,")
    source=source.replace('repair200_v2_validation.zip','repair200_recovered_validation.zip').replace('repair200_v2_final.zip','repair200_recovered_final.zip')
    ast.parse(source)
    (output/'repair_decode_recovery.py').write_text(source,encoding='utf-8')
    hashes={p.name:sha(p) for p in output.iterdir()}
    (output/'recovery_decode_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    archive=output.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in output.iterdir():z.write(p,p.name)
    print(json.dumps(dict(path=str(archive),sha256=sha(archive),files=hashes)))


if __name__=='__main__':main()
