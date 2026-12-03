from pathlib import Path
import zipfile,hashlib,sys
archive=Path('/content/quiz_ablation_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7b90da2b09df61cc8dcbd55a89a18ada43f95ccb45ae2663fff03e72b7b08996'
ABROOT=Path('/content/bkquiz_quiz_ablation_20261102');ABROOT.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 assert all(not n.startswith('/') and '..' not in Path(n).parts and '\\' not in n for n in z.namelist())
 z.extractall(ABROOT)
sys.path.insert(0,str(ABROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_quiz_ablation_env')
run_logged([py,'-m','pip','install','-r',str(ABROOT/'requirements.txt')],log_path=ABROOT/'setup.log')
run_logged([py,'-c',"import torch,peft,transformers,lmformatenforcer;assert torch.cuda.is_available();print('READY',torch.__version__,peft.__version__,transformers.__version__,torch.cuda.get_device_name(0))"],log_path=ABROOT/'setup.log')
