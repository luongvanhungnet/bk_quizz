"""Prepare an isolated Colab venv while preserving the runtime's CUDA torch."""
import json
from pathlib import Path
import subprocess
import sys

from colab_bootstrap import ensure_colab_venv, run_logged

ROOT = Path(__file__).resolve().parent
VENV = Path("/content/bkquiz_hf_research_venv_v1")
LOG = Path("/content/bkquiz_hf_research_setup.log")
if not Path("/content").is_dir():
    raise RuntimeError("Run setup only in the Colab runtime")

probe = "import json,torch;print(json.dumps({'torch':torch.__version__,'cuda':torch.cuda.is_available(),'cuda_version':torch.version.cuda}))"
before = json.loads(subprocess.check_output([sys.executable, "-c", probe], text=True))
if not before["cuda"]:
    raise RuntimeError("Select and connect a GPU runtime before installing dependencies")
python = ensure_colab_venv(VENV)
constraint = Path("/content/bkquiz_hf_research_torch_constraint.txt")
constraint.write_text("torch==" + before["torch"] + "\n", encoding="utf-8")
run_logged([python, "-m", "pip", "install", "-r", ROOT / "requirements-colab.txt",
            "-c", constraint], log_path=LOG)
after = json.loads(subprocess.check_output([python, "-c", probe], text=True))
if after != before:
    raise RuntimeError("CUDA torch changed during setup; inspect setup log")
run_logged([python, "-c", "from transformers import AutoModelForCausalLM; from peft import PeftModel; import bitsandbytes; print('HF_PEFT_IMPORTS_OK')"], log_path=LOG)
run_logged([python, "-m", "pip", "freeze"], log_path=LOG)
(ROOT / "environment-ready.json").write_text(json.dumps({
    "python": str(python), "cuda_torch": after, "setup_log": str(LOG),
}, indent=2), encoding="utf-8")
print("HF_PEFT_ENVIRONMENT_READY", python, flush=True)
