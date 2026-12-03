"""Run the independent SFT arms one at a time on a single CUDA runtime."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

from protocol import read_json, write_json


def invoke(root, arguments, filename):
    with (root / filename).open("a", encoding="utf-8") as log:
        return subprocess.call([sys.executable, "-u", "student.py", *arguments], cwd=root, stdout=log,
                               stderr=subprocess.STDOUT)


def run(root, versions):
    progress = root / "matrix-progress.json"
    outcomes = read_json(progress) if progress.exists() else {}
    for variant in versions:
        start = time.monotonic()
        trained = None
        for precision in ("auto", "fp32"):
            directory = variant if precision == "auto" else f"{variant}-fp32"
            log = f"{directory}-train.log"
            if (root / directory / "training.json").exists() or invoke(
                root, ["train", "sft", f"train-{variant}.jsonl", directory, "--epochs", "1", "--save-steps", "30",
                       "--precision", precision], log,
            ) == 0:
                trained = directory
                break
            if "Non-finite" not in (root / log).read_text(encoding="utf-8"):
                break
        validation = None
        if trained:
            generation = f"{variant}-validation.jsonl"
            rc = invoke(root, ["generate", variant, "validation.jsonl", generation,
                               "--adapter", f"{trained}/adapter", "--batch", "12"], f"{variant}-validation.log")
            if rc == 0:
                validation = generation
        outcomes[variant] = {"train_directory": trained, "validation": validation, "seconds": time.monotonic()-start}
        write_json(progress, outcomes)
        print(variant, outcomes[variant], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("versions", nargs="*", metavar="V1–V4")
    args = parser.parse_args()
    variants = ("V1", "V2", "V3", "V4")
    if any(version not in variants for version in args.versions):
        parser.error("Expected one or more of V1, V2, V3, V4")
    run(args.root.resolve(), args.versions or variants)
