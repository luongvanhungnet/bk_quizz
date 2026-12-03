from pathlib import Path
import sys,zipfile,hashlib
M2_ROOT=Path('/content/bkquiz_mcq_three_stage_20261101');M2_ROOT.mkdir(exist_ok=True)
archive=Path('/content/mcq_three_stage_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7d26a829920e0ca578325e18a4146f0a17071d19adaf7ac35005d1c180c0971e'
with zipfile.ZipFile(archive) as z:
    assert all('/' not in n and '\\' not in n for n in z.namelist())
    z.extractall(M2_ROOT)
sys.path.insert(0,str(M2_ROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
m2_python=ensure_colab_venv('/content/bkquiz_self_refine_env')
import subprocess
probe=[str(m2_python),'-c',"import torch,transformers,bitsandbytes,accelerate; assert torch.cuda.is_available(); assert transformers.__version__=='4.57.1'; assert bitsandbytes.__version__=='0.48.1'; assert accelerate.__version__=='1.11.0'; print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))"]
if subprocess.run(probe,capture_output=True,text=True).returncode:
    run_logged([m2_python,'-m','pip','install','transformers==4.57.1','accelerate==1.11.0','bitsandbytes==0.48.1','pydantic>=2.10,<3'],log_path=M2_ROOT/'setup.log')
run_logged(probe,log_path=M2_ROOT/'setup.log')
