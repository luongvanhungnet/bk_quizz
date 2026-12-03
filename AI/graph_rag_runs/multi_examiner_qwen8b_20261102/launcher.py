from pathlib import Path
import sys
R=Path('/content/bkquiz_multi_examiner_20261102')
sys.path.insert(0,str(R))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_multi_examiner_env')
run_logged([py,'-m','pip','install','-r',str(R/'requirements.txt')],log_path=R/'setup.log')
run_logged([py,'-c',"import torch,transformers,bitsandbytes;assert torch.cuda.is_available();print('T4_READY',torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))"],log_path=R/'setup.log')
run_logged([py,str(R/'multi_examiner_runtime.py'),'--root',str(R)],log_path=R/'generation.log')
print('LAUNCHER_COMPLETE',flush=True)
