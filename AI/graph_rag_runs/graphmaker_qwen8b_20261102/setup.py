from pathlib import Path
import zipfile,hashlib,sys,subprocess
archive=Path('/content/graphmaker_input.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='e1ffcf13b209308775204688be14fd34c76f668bcaa768fd8922ecb8cbb426c4'
GROOT=Path('/content/bkquiz_graphmaker_20261102');GROOT.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 assert all('/' not in n and '\\' not in n for n in z.namelist())
 z.extractall(GROOT)
sys.path.insert(0,str(GROOT))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_graph_env')
probe=[str(py),'-c',"import torch,transformers,bitsandbytes,accelerate;assert torch.cuda.is_available();assert transformers.__version__=='4.57.1';assert bitsandbytes.__version__=='0.48.1';assert accelerate.__version__=='1.11.0'"]
if subprocess.run(probe,capture_output=True,text=True).returncode:
 run_logged([py,'-m','pip','install','transformers==4.57.1','bitsandbytes==0.48.1','accelerate==1.11.0'],log_path=GROOT/'setup.log')
run_logged([py,'-m','pip','install','--no-deps',str(GROOT/'knowledge_graph_maker-0.2.1-py3-none-any.whl')],log_path=GROOT/'setup.log')
run_logged([py,'-m','pip','install','yachalk','groq','openai','ollama','neomodel==5.3.0','python-dotenv'],log_path=GROOT/'setup.log')
run_logged(probe,log_path=GROOT/'setup.log')
run_logged([py,'-c',"from knowledge_graph_maker import GraphMaker;import torch;print('READY',torch.__version__,torch.cuda.get_device_name(0))"],log_path=GROOT/'setup.log')
