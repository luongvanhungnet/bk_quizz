"""Diagnostic-only memorization run; does not touch held-out examples."""
from pathlib import Path
import ast,hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[3]
def main():
    src=ROOT/'tmp/minimal100-colab-20261031'
    out=ROOT/'tmp/quiz-smoke8-v3-20261031';out.mkdir(exist_ok=False)
    shutil.copytree(src/'tokenizer',out/'tokenizer')
    (out/'data/tokenized').mkdir(parents=True)
    chats=[json.loads(l) for l in (src/'data/train.messages.jsonl').read_text(encoding='utf-8').split('\n') if l.strip()]
    tokens=[json.loads(l) for l in (src/'data/tokenized/train.jsonl').read_text(encoding='utf-8').split('\n') if l.strip()]
    chosen=[]
    for is_null in [False,True]:
        chosen += [i for i,c in enumerate(chats) if (c['messages'][-1]['content']=='null')==is_null][:4]
    assert len(chosen)==8
    (out/'data/manifest.json').write_text(json.dumps({'purpose':'memorization_diagnostic_not_heldout','train_ids':[tokens[i]['id'] for i in chosen]},indent=2),encoding='utf-8')
    for split in ['train','validation','test']:
        (out/'data'/f'{split}.messages.jsonl').write_text(''.join(json.dumps(chats[i],ensure_ascii=False)+'\n' for i in chosen),encoding='utf-8')
        (out/'data/tokenized'/f'{split}.jsonl').write_text(''.join(json.dumps(tokens[i])+'\n' for i in chosen),encoding='utf-8')
    source=(src/'train_minimal.py').read_text(encoding='utf-8')
    changes={"{'train':50,'validation':20,'test':30}":"{'train':8,'validation':8,'test':8}",
        'epochs=3, learning_rate=1e-4':'epochs=12, learning_rate=2e-4',
        'pilot_samples=50':'pilot_samples=8',"num_train_epochs=3":"num_train_epochs=12",
        'batch_size=1, gradient_accumulation_steps=4':'batch_size=1, gradient_accumulation_steps=1',
        'gradient_accumulation_steps=4,\n        learning_rate=1e-4':'gradient_accumulation_steps=1,\n        learning_rate=2e-4',
        "warmup_ratio=.1,lr_scheduler_type='cosine'":"warmup_ratio=.05,lr_scheduler_type='constant_with_warmup'",
        "eval_strategy='epoch',save_strategy='epoch'":"eval_strategy='no',save_strategy='no'",
        "load_best_model_at_end=True":"load_best_model_at_end=False",
        "generate('base')":"# Initial generation intentionally skipped; train loss measured before/after.",
        "bundle=ROOT/'minimal100_results.zip'":"bundle=ROOT/'smoke8_results.zip'",
        "status='completed_pilot'":"status='completed_memorization_diagnostic_only'",
        "training_variant='fresh_base_plus_minimal_SFT'":"training_variant='smoke8_same_examples_not_heldout'"}
    for old,new in changes.items():
        assert old in source,old;source=source.replace(old,new)
    ast.parse(source);(out/'smoke8.py').write_text(source,encoding='utf-8')
    for name in ['colab_bootstrap.py','requirements.txt']:shutil.copy2(src/name,out/name)
    hashes={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}
    (out/'bundle_hashes.json').write_text(json.dumps(hashes,indent=2))
    archive=out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in out.rglob('*'):
            if p.is_file():z.write(p,p.relative_to(out))
    print(json.dumps(dict(path=str(archive),sha256=hashlib.sha256(archive.read_bytes()).hexdigest())))
if __name__=='__main__':main()
