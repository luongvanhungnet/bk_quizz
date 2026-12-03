"""Recover identical training settings; back up every full checkpoint immediately."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[3]
TOOLS=Path(__file__).resolve().parent


def main():
    output=ROOT/'tmp/repair200-recovery-20261101'
    output.mkdir(exist_ok=False)
    source=(TOOLS/'repair_runtime.py').read_text(encoding='utf-8')
    old="""            class ValidationGeneration(TrainerCallback):
                def on_evaluate(self,args,state,control,model=None,**kwargs):
                    if state.global_step:
                        generate(model,'validation',folder/f'validation-step-{state.global_step}.json',guided=True)
"""
    new="""            class CheckpointBackup(TrainerCallback):
                def on_save(self,args,state,control,**kwargs):
                    checkpoint=folder/f'checkpoint-{state.global_step}'
                    archive=ROOT/f'backup-{label}-{state.global_step}.zip'
                    assert not archive.exists()
                    partial=archive.with_suffix('.partial')
                    with zipfile.ZipFile(partial,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
                        for p in checkpoint.rglob('*'):
                            if p.is_file():z.write(p,p.relative_to(ROOT))
                    partial.rename(archive)
                    key=(checkpoint/'adapter_model.safetensors').relative_to(ROOT).as_posix()
                    adapter_sha=sha(checkpoint/'adapter_model.safetensors')
                    expected=read(ROOT/'expected_candidates.json')
                    receipt=dict(checkpoint=checkpoint.relative_to(ROOT).as_posix(),archive=archive.name,
                        archive_sha256=sha(archive),adapter_sha256=adapter_sha,
                        original_adapter_sha256=expected[key],matches_original=adapter_sha==expected[key])
                    save(ROOT/f'backup-{label}-{state.global_step}.json',receipt)
                    print('CHECKPOINT_BACKUP',json.dumps(receipt),flush=True)
"""
    assert source.count(old)==1
    source=source.replace(old,new).replace('callbacks=[ValidationGeneration()]','callbacks=[CheckpointBackup()]')
    source=source.replace("status='awaiting_validation_review_before_test'","status='recovered_weights_awaiting_corrected_validation'")
    source=source.replace("ROOT=Path(__file__).resolve().parent","ROOT=Path('/content/bkquiz_repair200_20261031')")
    source=source.replace("cpt_weights_loaded=False)","cpt_weights_loaded=False,recovery=True,legacy_generation_skipped=True)")
    ast.parse(source)
    (output/'repair_recovery.py').write_text(source,encoding='utf-8')
    candidates=json.loads((ROOT/'AI/Qweun_sft_version/training_runs/repair200_20261031/validation_v1/results/validation_completed.json').read_text(encoding='utf-8'))['candidates']
    (output/'expected_candidates.json').write_text(json.dumps(candidates,indent=2),encoding='utf-8')
    for name in ['repair_decode_v2.py']:
        shutil.copyfile(TOOLS/name,output/name)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir()}
    (output/'recovery_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    archive=output.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in output.iterdir():z.write(p,p.name)
    print(json.dumps(dict(path=str(archive),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),files=hashes)))


if __name__=='__main__':main()
