"""Generate the recoverable Colab pilot notebook; never claim it executed."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]

def main():
    bundle=ROOT/'tmp/compact-colab-pilot-20261030.zip'
    digest=hashlib.sha256(bundle.read_bytes()).hexdigest()
    upload=f'''from google.colab import files
from pathlib import Path
import hashlib, zipfile
uploaded=files.upload()
p=Path('/content/compact-colab-pilot-20261030.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=={digest!r}
root=Path('/content/bkquiz_compact_pilot_20261030')
assert not root.exists(), 'Preserve previous experiment; do not overwrite'
with zipfile.ZipFile(p) as z:
    assert all(not n.startswith('/') and '..' not in Path(n).parts for n in z.namelist())
    z.extractall(root)
print('BUNDLE_VERIFIED',root)
'''
    setup='''import sys, os
sys.path.insert(0,str(root))
from colab_bootstrap import ensure_colab_venv,run_logged
python=ensure_colab_venv('/content/bkquiz_compact_env')
log=root/'setup.log'
run_logged([python,'-m','pip','install','-r',root/'requirements.txt'],log_path=log)
run_logged([python,'-c',"import torch,transformers,peft,bitsandbytes; assert torch.cuda.is_available(); print(torch.__version__,torch.cuda.get_device_name(0)); print(torch.ones(1,device='cuda')+1)"],log_path=log)
'''
    train='''run_logged([python,'-u',root/'train_pilot.py'],log_path=root/'training.log',env={**os.environ,'TOKENIZERS_PARALLELISM':'false'})
'''
    download="files.download(str(root/'compact_pilot_results.zip'))\n"
    cells=[{'cell_type':'markdown','metadata':{},'source':['# BKQuiz compact SFT pilot\n','40 train / 5 validation / 5 held-out test. Base + fresh LoRA SFT; no CPT adapter.\n','3 epochs, checkpoint chosen only by validation loss. This is a small pilot, not the 200/1000 sample release.\n','Upload compact-colab-pilot-20261030.zip, then run cells sequentially. Results need local source-aware evaluation.']}]
    for source in (upload,setup,train,download):
        ast.parse(source)
        cells.append({'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':source.splitlines(keepends=True)})
    path=ROOT/'tmp/BKQuiz_Compact_SFT_Pilot_20261030.ipynb'
    path.write_text(json.dumps({'nbformat':4,'nbformat_minor':5,'metadata':{'accelerator':'GPU','kernelspec':{'display_name':'Python 3','name':'python3'}},'cells':cells},ensure_ascii=False,indent=2),encoding='utf-8')
    print(path)

if __name__=='__main__': main()
