"""Assemble an allow-listed Colab package and a reproducible notebook."""

import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from protocol import write_json


HERE = Path(__file__).resolve().parent
BOOTSTRAP = HERE.parent / "colab_research"
FILES = {
    "pilot": ("pilot.jsonl", "pilot-V1.jsonl"),
    "sources": ("train.jsonl", "validation.jsonl", "sources.json", "sources/LICENSE"),
    "training": ("train-V1.jsonl", "train-V2.jsonl", "train-V3.jsonl", "train-V4.jsonl", "train-V5.jsonl",
                 "training-manifest.json", "validation.jsonl"),
    "test": ("test.jsonl",),
}


def cell(source, kind="code"):
    result = {"cell_type": kind, "metadata": {}, "source": source.strip().splitlines(keepends=True)}
    if kind == "code":
        compile(source.strip(), "<Colab notebook>", "exec")
        result.update(execution_count=None, outputs=[])
    return result


def build(root, phase):
    output = root / f"bkquiz-deepseek-{phase}.zip"
    with ZipFile(output, "w", ZIP_DEFLATED) as package:
        for name in ("protocol.py", "student.py"):
            package.write(HERE / name, name)
        for name in ("colab_bootstrap.py", "setup_environment.py"):
            package.write(BOOTSTRAP / name, name)
        requirements = (BOOTSTRAP / "requirements-colab.txt").read_text(encoding="utf-8")
        package.writestr("requirements-colab.txt", requirements + "\ntrl==0.26.2\n")
        for name in FILES[phase]:
            package.write(root / name, name)
    digest = sha256(output.read_bytes()).hexdigest()
    notebook = {
        "nbformat": 4, "nbformat_minor": 0,
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                     "language_info": {"name": "python"}, "accelerator": "GPU"},
        "cells": [
            cell("Upload the exact ZIP in the Files pane. Run each stage intentionally. Collect and verify the ZIP of "
                 "logs and checkpoints on the local machine before running the final cell.", "markdown"),
            cell(f"""
from pathlib import Path
from zipfile import ZipFile
import hashlib, subprocess, sys, torch
root = Path('/content/bkquiz-deepseek')
root.mkdir(exist_ok=True)
package = Path('/content/{output.name}')
assert hashlib.sha256(package.read_bytes()).hexdigest() == '{digest}'
assert torch.cuda.is_available()
with ZipFile(package) as incoming:
    incoming.extractall(root)
subprocess.run([sys.executable, '-u', 'setup_environment.py'], cwd=root, check=True)
py = '/content/bkquiz_hf_research_venv_v1/bin/python'
subprocess.run([py, '-u', 'student.py', 'probe', 'runtime.json'], cwd=root, check=True)
"""),
            cell("""
# Set arguments for one stage. The runner persists logs, checkpoints and raw generations.
arguments = []
if arguments:
    with (root / 'last-run.log').open('a') as log:
        subprocess.run([py, '-u', 'student.py', *arguments], cwd=root, stdout=log, stderr=subprocess.STDOUT, check=True)
"""),
            cell("""
import shutil
evidence = shutil.make_archive('/content/bkquiz-deepseek-evidence', 'zip', root)
print(evidence, Path(evidence).stat().st_size, hashlib.sha256(Path(evidence).read_bytes()).hexdigest())
"""),
            cell("""
# Run only after verifying the local archive and confirming that this runtime owns no other active task.
local_archive_verified = False
assert local_archive_verified
from google.colab import runtime
runtime.unassign()
"""),
        ],
    }
    write_json(root / f"BKQuiz_DeepSeek_{phase}.ipynb", notebook)
    print(f"{output.name} {output.stat().st_size} bytes SHA256 {digest}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("phase", choices=FILES)
    args = cli.parse_args()
    build(args.root, args.phase)
