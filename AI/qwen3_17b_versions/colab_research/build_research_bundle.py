"""Build an allowlisted Colab research package; never include .env or credentials."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def notebook(info):
    name = info.get("name", "bkquiz_hf_research")
    code = [
        "import subprocess, torch\nsubprocess.run(['nvidia-smi'], check=True)\nassert torch.cuda.is_available(), 'Connect a GPU runtime first'\nprint(torch.__version__, torch.cuda.get_device_name(0))\n",
        f"""from pathlib import Path
import hashlib, zipfile
from google.colab import files
ARCHIVE = Path('/content/{name}.zip')
WORK = Path('/content/{name}')
if not ARCHIVE.exists():
    uploaded = files.upload()
    assert ARCHIVE.exists(), 'Upload the matching research ZIP'
assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == '{info['sha256']}', 'ZIP hash mismatch'
if not WORK.exists():
    WORK.mkdir()
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert all((WORK / item.filename).resolve().is_relative_to(WORK.resolve()) for item in archive.infolist())
        archive.extractall(WORK)
print(WORK)
""",
        "import subprocess, sys\nsubprocess.run([sys.executable, str(WORK/'setup_environment.py')], check=True)\n",
        "PYTHON = '/content/bkquiz_hf_research_venv_v1/bin/python'\nsubprocess.run([PYTHON, str(WORK/'research_worker.py'), '--root', str(WORK), '--check'], check=True)\n",
        "# One bounded adapter probe, no training and no batch benchmark.\nsubprocess.run([PYTHON, str(WORK/'research_worker.py'), '--root', str(WORK), '--request', str(WORK/'requests/adapter-probe.json'), '--output', str(WORK/'outputs')], check=True)\n",
        "import json\nRESULT = WORK/'outputs'/'adapter-probe-v1.json'\nresult = json.loads(RESULT.read_text())\nprint({k: result[k] for k in ['variant','gpu','contract_valid','generation_seconds','hit_token_cap','training_performed']})\nprint(result['raw'])\n",
        "# Download evidence; no Drive mount or public API is required for this probe.\nimport shutil\nEVIDENCE = shutil.make_archive(str(WORK)+'-evidence', 'zip', WORK/'outputs')\nfiles.download(EVIDENCE)\n",
    ]
    cells = [{"cell_type": "markdown", "metadata": {}, "source": [
        "# BKQuiz HF/PEFT research session\n",
        "One selected Qwen3-1.7B adapter, pinned base, NF4 on CUDA. No training, public API, automatic keep-alive, or nine-model batch. Run the notebook interactively; save outputs before ending the runtime.\n",
    ]}]
    for source in code:
        ast.parse(source)
        cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": source.splitlines(True)})
    return {"cells": cells, "metadata": {"colab": {"provenance": []}, "accelerator": "GPU",
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def build(variant_id):
    registry = json.loads((ROOT/'AI/qwen3_17b_versions/registry.json').read_text(encoding='utf-8'))
    variant = next(v for v in registry['variants'] if v['id'] == variant_id)
    if not variant.get('adapter_directory'):
        raise ValueError('Choose a registered adapter variant')
    # The first deployed probe intentionally uses the native minimal contract.
    if variant_id not in ('sft_minimal100', 'sft_repair200'):
        raise ValueError('This bounded probe currently supports minimal100 or repair200 only')
    adapter = ROOT/variant['adapter_directory']
    for filename, key in [('adapter_config.json', 'adapter_config_sha256'), ('adapter_model.safetensors', 'adapter_sha256')]:
        if digest(adapter/filename) != variant[key]:
            raise ValueError('Adapter changed: '+filename)
    name = 'bkquiz_hf_research_20261112_'+variant_id
    package = SOURCE/'packages'/name
    if package.exists():
        raise ValueError('Package already exists; preserve evidence and choose a new release name in the builder')
    package.mkdir(parents=True)
    for filename in ('research_worker.py', 'setup_environment.py', 'requirements-colab.txt', 'colab_bootstrap.py'):
        shutil.copy2(SOURCE/filename, package/filename)
    shutil.copy2(ROOT/'rag-service/app/services/minimal_quiz.py', package/'minimal_quiz.py')
    (package/'registry-snapshot.json').write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding='utf-8')
    target = package/'adapters'/variant_id
    target.mkdir(parents=True)
    for filename in ('adapter_config.json', 'adapter_model.safetensors'):
        shutil.copy2(adapter/filename, target/filename)
    instruction = ('Chỉ dựa vào tài liệu để tạo một câu trắc nghiệm có một đáp án đúng và ba đáp án sai rõ ràng. '
                   'Trả JSON {"question":"...","answer":"...","distractors":["...","...","..."]}; '
                   'nếu thiếu dữ kiện cho yêu cầu thì trả null. Không thêm văn bản.')
    request = {'request_id': 'adapter-probe-v1', 'variant': variant_id, 'contract': 'minimal-v1',
        'max_new_tokens': 256, 'research_only': True, 'messages': [
        {'role': 'system', 'content': instruction}, {'role': 'user', 'content':
        'Tài liệu: Redis thường được dùng làm bộ nhớ đệm. PostgreSQL là hệ quản trị cơ sở dữ liệu quan hệ. '
        'Qdrant lưu trữ vector để phục vụ tìm kiếm tương đồng.\nYêu cầu: Hỏi hệ thống nào dùng để lưu trữ vector.'}]}
    (package/'requests').mkdir()
    (package/'requests/adapter-probe.json').write_text(json.dumps(request, ensure_ascii=False, indent=2), encoding='utf-8')
    files = {p.relative_to(package).as_posix(): digest(p) for p in sorted(package.rglob('*')) if p.is_file()}
    manifest = {'base_model': 'Qwen/Qwen3-1.7B', 'revision': '70d244cc86ccca08cf5af4e1e306ecf908b1ad5e',
                'included_variants': ['base', variant_id], 'files': files,
                'scope': 'single-request research deployment probe; not a quality benchmark', 'training': False}
    (package/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    archive = package.with_suffix('.zip')
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(package.rglob('*')):
            if path.is_file(): bundle.write(path, path.relative_to(package).as_posix())
    info = {'name': name, 'sha256': digest(archive), 'bytes': archive.stat().st_size, 'variant': variant_id}
    (SOURCE/(name+'.ipynb')).write_text(json.dumps(notebook(info), ensure_ascii=False, indent=2), encoding='utf-8')
    (SOURCE/(name+'.json')).write_text(json.dumps(info, indent=2), encoding='utf-8')
    print(json.dumps(info, indent=2))
    return package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant', choices=['sft_minimal100', 'sft_repair200'], default='sft_repair200')
    build(parser.parse_args().variant)
