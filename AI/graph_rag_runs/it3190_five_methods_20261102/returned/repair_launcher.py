from pathlib import Path
import sys
R=Path('/content/bkquiz_it3190_five_20261102')
sys.path.insert(0,str(R))
from colab_bootstrap import run_logged
py='/content/bkquiz_it3190_five_env/bin/python'
run_logged([py,'-m','pip','install','groq','ollama','yachalk','python-dotenv'],log_path=R/'dependency-repair.log')
run_logged([py,str(R/'five_methods_runtime.py'),'--root',str(R)],log_path=R/'generation.log')
print('LAUNCHER_COMPLETE',flush=True)
