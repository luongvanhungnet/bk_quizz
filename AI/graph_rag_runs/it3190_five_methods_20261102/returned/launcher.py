from pathlib import Path
import sys
R=Path('/content/bkquiz_it3190_five_20261102')
sys.path.insert(0,str(R))
from colab_bootstrap import ensure_colab_venv,run_logged
py=ensure_colab_venv('/content/bkquiz_it3190_five_env')
run_logged([py,'-m','pip','install','-r',str(R/'requirements.txt')],log_path=R/'setup.log')
run_logged([py,'-m','pip','install','--no-deps',str(R/'knowledge_graph_maker-0.2.1-py3-none-any.whl'),'neomodel==5.3.0','neo4j==5.19.0'],log_path=R/'setup.log')
run_logged([py,str(R/'five_methods_runtime.py'),'--root',str(R)],log_path=R/'generation.log')
print('LAUNCHER_COMPLETE',flush=True)
