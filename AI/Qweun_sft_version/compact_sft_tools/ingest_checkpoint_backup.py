"""Verify a downloaded full checkpoint before retaining it in the experiment."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(8*1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def ingest(archive,receipt_file,run):
    receipt=json.loads(receipt_file.read_text(encoding='utf-8'))
    if sha(archive)!=receipt['archive_sha256']:
        raise ValueError('Downloaded archive SHA differs from callback receipt')
    checkpoint=receipt['checkpoint']
    prefix=checkpoint+'/'
    with zipfile.ZipFile(archive) as z:
        if not all(n.startswith(prefix) and '..' not in Path(n).parts and '\\' not in n for n in z.namelist()):
            raise ValueError('Unexpected checkpoint archive path')
        if hashlib.sha256(z.read(prefix+'adapter_model.safetensors')).hexdigest()!=receipt['adapter_sha256']:
            raise ValueError('Adapter SHA mismatch')
        state=json.loads(z.read(prefix+'trainer_state.json'))
        step=int(Path(checkpoint).name.split('-')[-1])
        if state['global_step']!=step or prefix+'optimizer.pt' not in z.namelist():
            raise ValueError('Not a complete resumable checkpoint')
        label=Path(checkpoint).parent.name
        weights=run/'weights'/label/f'checkpoint-{step}'
        weights.mkdir(parents=True,exist_ok=False)
        for name in z.namelist():
            relative=Path(name[len(prefix):])
            if relative.suffix in ['.pt','.pth','.bin']:continue
            target=weights/relative
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_bytes(z.read(name))
    retained=run/'checkpoint_archives'/archive.name
    retained.parent.mkdir(parents=True,exist_ok=True)
    if retained.exists():raise ValueError('Preserve existing retained archive')
    # A single agent-created file is moved; both absolute paths are explicit.
    if not retained.resolve().is_relative_to(run.resolve()):raise ValueError('Invalid destination')
    archive.rename(retained)
    report=dict(**receipt,archive_local=str(retained.resolve()),adapter_local=str(weights.resolve()),
                complete_optimizer_state=True,verified_download=True)
    (run/(archive.stem+'.verified.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['archive','receipt','run']:p.add_argument('--'+field,type=Path,required=True)
    args=p.parse_args();ingest(args.archive,args.receipt,args.run)
