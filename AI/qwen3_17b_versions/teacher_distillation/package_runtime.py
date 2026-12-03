"""Package the verified November V0-V7 run for BKQuiz's llama.cpp serving path."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = ROOT / "AI/qwen3_17b_versions/distillation-runtime"
BASE = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
BASE_HASH = "3d0b790534fe4b79525fc3692950408dca41171676ed7e21db57af5c65ef6ab6"
TOOLS = ROOT / "AI/Qwen_cpt_version/local_qwen3/tools/b6500"
CHECKPOINTS = (
    ("V1", "V1-adapter"),
    ("V2", "V2-V3-V4-adapters"),
    ("V3", "V2-V3-V4-adapters"),
    ("V4", "V2-V3-V4-adapters"),
    ("V5", "V5-adapter"),
    ("V6-r3", "V6-r3-adapter"),
    ("V7-pilot", "V7-pilot-adapter"),
)

def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()

def json_file(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

def package(run, base, output):
    if sha(base) != BASE_HASH:
        raise ValueError("The base GGUF is not the expected original Qwen3-1.7B artifact")
    backups = json.loads((run / "colab-resumed-status.json").read_text(encoding="utf-8"))["adapter_backup"]
    output.mkdir(parents=True, exist_ok=True)
    packaged_base = output / "Qwen3-1.7B.gguf"
    if not packaged_base.exists():
        with TemporaryDirectory(dir=output) as staging:
            staged_base = Path(staging) / packaged_base.name
            try:
                staged_base.hardlink_to(base.resolve())
            except OSError:
                shutil.copyfile(base, staged_base)
            staged_base.replace(packaged_base)
    elif sha(packaged_base) != BASE_HASH:
        raise ValueError("Packaged GGUF differs from the expected base")
    entries = [{"id": "Distillation_v0", "checkpoint": "V0", "gguf": packaged_base.name, "sha256": BASE_HASH}]
    verified = set()
    with TemporaryDirectory(dir=output) as staging:
        work = Path(staging)
        base_config = work / "base"
        base_config.mkdir()
        urlretrieve(f"https://huggingface.co/{BASE}/resolve/{REVISION}/config.json", base_config / "config.json")
        converter = TOOLS / "llama.cpp-b6500/convert_lora_to_gguf.py"
        python = TOOLS / ".venv/Scripts/python.exe"
        for version, (checkpoint, suffix) in enumerate(CHECKPOINTS, start=1):
            identity = f"Distillation_v{version}"
            archive = run / f"bkquiz-resumed-{suffix}.zip"
            if archive.name not in verified:
                trusted = backups[archive.name]
                if archive.stat().st_size != trusted["size"] or sha(archive) != trusted["sha256"]:
                    raise ValueError(f"Archive differs from verified Colab backup: {archive}")
                verified.add(archive.name)
            adapter = work / identity
            adapter.mkdir()
            with ZipFile(archive) as source:
                for name in ("adapter_config.json", "adapter_model.safetensors"):
                    (adapter / name).write_bytes(source.read(f"{checkpoint}/adapter/{name}"))
            config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
            if config.get("base_model_name_or_path") != BASE:
                raise ValueError(f"{checkpoint} targets a different base")
            generated = work / f"{identity}.gguf"
            subprocess.run([str(python), str(converter), "--base", str(base_config),
                            "--outfile", str(generated), str(adapter)], check=True)
            with generated.open("rb") as stream:
                if stream.read(4) != b"GGUF":
                    raise ValueError(f"Invalid adapter export: {identity}")
            entry = {"id": identity, "checkpoint": checkpoint, "gguf": generated.name,
                     "sha256": sha(generated), "source_archive_sha256": backups[archive.name]["sha256"],
                     "adapter_sha256": sha(adapter / "adapter_model.safetensors")}
            generated.replace(output / generated.name)
            entries.append(entry)
            print(f"Packaged {identity} from {checkpoint}", flush=True)
        manifest = work / "manifest.json"
        json_file(manifest, {"base": BASE, "training_base_revision": REVISION,
                             "runtime_base": packaged_base.name, "variants": entries})
        manifest.replace(output / manifest.name)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--base-gguf", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    package(args.run, args.base_gguf, args.output)
