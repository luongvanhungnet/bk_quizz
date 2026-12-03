from pathlib import Path
import sys, zipfile, hashlib
ROOT=Path('/content/bkquiz_self_refine_20261101')
ROOT.mkdir(exist_ok=True)
archive=Path('/content/self_refine_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='0073228758d369905aa52c81ab5862e2ba494701bd763880594c2a92d267fd83'
with zipfile.ZipFile(archive) as z:
    assert all('/' not in n and '\\' not in n for n in z.namelist())
    z.extractall(ROOT)
sys.path.insert(0,str(ROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
python=ensure_colab_venv('/content/bkquiz_self_refine_env')
run_logged([python,'-m','pip','install','transformers==4.57.1','accelerate==1.11.0','bitsandbytes==0.48.1','pydantic>=2.10,<3'],log_path=ROOT/'setup.log')
run_logged([python,'-c',"import torch,transformers,bitsandbytes; assert torch.cuda.is_available(); print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))"],log_path=ROOT/'setup.log')
