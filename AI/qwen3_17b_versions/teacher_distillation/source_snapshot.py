"""Freeze document-disjoint public Python documentation and task requests."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import random
import re
from urllib.request import urlopen

from protocol import LEVELS, SEED, digest, read_rows, validate_cases, write_json, write_rows, write_text


TAG = "v3.13.5"
ORIGIN = f"https://raw.githubusercontent.com/python/cpython/{TAG}"
LICENSE_URL = f"{ORIGIN}/LICENSE"
DOCUMENTS = {
    "train": ("argparse", "array", "calendar", "collections", "contextlib", "copy", "dataclasses", "decimal",
              "enum", "fractions", "functools", "heapq", "itertools", "math", "operator", "random", "statistics",
              "textwrap", "time", "unicodedata"),
    "validation": ("bisect", "csv", "difflib", "fnmatch", "graphlib", "pprint", "string", "stringprep"),
    "test": ("abc", "colorsys", "configparser", "datetime", "dis", "doctest", "filecmp", "json", "pathlib",
             "pydoc", "sched", "struct", "tomllib", "weakref"),
}
SPLIT_COUNTS = {"train": 50, "validation": 10, "test": 20}
HEADINGS = {"train": "doc-tr", "validation": "doc-val", "test": "doc-test"}
DIRECTIVES = re.compile(r"^\.\. (?:function|method|class|data|attribute|exception|decorator)::\s*([^\n]+)", re.M)
RST_REF = re.compile(r":(?:[a-z]+:)?[a-z]+:`([^`]+)`")


def download(url):
    with urlopen(url, timeout=25) as response:
        return response.read(2_000_000).decode("utf-8")


def candidate_sections(raw, module):
    matches = list(DIRECTIVES.finditer(raw))
    candidates = []
    for index, match in enumerate(matches):
        stop = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        topic = re.split(r"[\s(\[]", match.group(1).strip(), maxsplit=1)[0]
        topic = re.sub(r"[^\w.]", "", topic)
        if len(topic) < 2:
            continue
        body = raw[match.end():stop].strip()
        body = RST_REF.sub(lambda ref: ref.group(1).split(" <")[0].lstrip("~"), body)
        body = re.sub(r"(?m)^\s*\.\. (?:version\w+|index|seealso|impl-detail)::.*$", "", body)
        body = re.sub(r"``([^`]+)``", r"\1", body)
        words = body.split()
        if len(words) < 52:
            continue
        if len(words) > 230:
            body = " ".join(words[:230])
            boundary = body.rfind(". ")
            if boundary > len(body) // 2:
                body = body[:boundary + 1]
        candidates.append((topic, f"Python {module}\n{module}.{match.group(1).strip()}\n\n{body}"))
    if not candidates:
        prose = [part.strip() for part in re.split(r"\n\s*\n", raw) if 52 <= len(part.split()) <= 230]
        candidates = [(module, f"Python {module}\n\n{part}") for part in prose]
    return candidates


def chunks_by_split(raw_documents):
    candidates = {}
    for split, names in DOCUMENTS.items():
        lanes = []
        for name in names:
            items = candidate_sections(raw_documents[name], name)
            random.Random(f"{SEED}:{name}").shuffle(items)
            lanes.append((name, items))
        candidates[split] = [(name, topic, source) for index in range(max(map(lambda lane: len(lane[1]), lanes)))
                             for name, items in lanes if index < len(items) for topic, source in [items[index]]]
    return candidates


def make_cases(raw_documents):
    candidates = chunks_by_split(raw_documents)
    alternate = {split: [(name, topics[0]) for name in names
                         if (topics := [topic for topic, _ in candidate_sections(raw_documents[name], name)
                                       if len(topic) >= 5])]
                 for split, names in DOCUMENTS.items()}
    rows = []
    for split, limit in SPLIT_COUNTS.items():
        available = candidates[split]
        if len(available) < limit:
            raise ValueError(f"Need at least {limit} unique source chunks for {split}, got {len(available)}")
        for level in range(6):
            offset = 0 if level == 0 else (level - 1) * limit
            for index in range(limit):
                name, topic, source = available[(offset + index) % len(available)]
                answerable = level != 0
                difficulty = level or index % 5 + 1
                focus = f"{name}.{topic}"
                if not answerable:
                    foreign = next((f"{other}.{target}" for other, target in alternate[split]
                                    if other != name and target.casefold() not in source.casefold()), None)
                    if foreign is None:
                        raise ValueError(f"No unsupported target for {name}")
                    focus = foreign
                goal = f"Tạo một câu L{difficulty} ({LEVELS[difficulty]}) về {focus}, chỉ dựa vào đoạn tài liệu được cấp."
                rows.append({"id": f"{HEADINGS[split]}-{level}-{index + 1:03}", "split": split, "level": difficulty,
                             "answerable": answerable, "document": name, "source": source, "goal": goal,
                             "url": f"https://docs.python.org/3.13/library/{name}.html"})
    validate_cases(rows)
    return rows


def prepare(root):
    root = Path(root)
    if (root / "sources.json").exists():
        raise FileExistsError("Source snapshot already exists. Choose a new run directory to regenerate.")
    names = sorted({name for group in DOCUMENTS.values() for name in group})
    urls = {name: f"{ORIGIN}/Doc/library/{name}.rst" for name in names}
    with ThreadPoolExecutor(max_workers=8) as pool:
        raw_documents = dict(zip(names, pool.map(download, urls.values())))
    rows = make_cases(raw_documents)
    write_text(root / "sources" / "LICENSE", download(LICENSE_URL))
    split_rows = defaultdict(list)
    for row in rows:
        split_rows[row["split"]].append(row)
    for name, raw in raw_documents.items():
        write_text(root / "sources" / f"{name}.rst", raw)
    for split, items in split_rows.items():
        write_rows(root / f"{split}.jsonl", items)
    pilot = [row for level in range(6)
             for row in split_rows["train"][level * SPLIT_COUNTS["train"]:level * SPLIT_COUNTS["train"] + 2]]
    write_rows(root / "pilot.jsonl", pilot)
    write_json(root / "sources.json", {
        "tag": TAG, "license": LICENSE_URL, "documents": DOCUMENTS,
        "source_files": {name: {"url": urls[name], "sha256": sha256(raw.encode("utf-8")).hexdigest()}
                         for name, raw in raw_documents.items()},
        "case_files": {split: {"rows": len(items), "sha256": sha256((root / f"{split}.jsonl").read_bytes()).hexdigest()}
                       for split, items in split_rows.items()},
        "separation": "distinct source documents, exact normalized chunk check; legacy corpus overlap not yet measured",
    })
    print({split: len(items) for split, items in split_rows.items()}, flush=True)


def expand_refusals(root, count):
    root = Path(root)
    output = root / "train-augmentation.jsonl"
    if output.exists():
        raise FileExistsError(output)
    documents = DOCUMENTS["train"]
    by_document = {name: candidate_sections((root / "sources" / f"{name}.rst").read_text(encoding="utf-8"), name)
                   for name in documents}
    sections = [(name, topic, source) for index in range(max(map(len, by_document.values())))
                for name, matches in by_document.items() if index < len(matches) for topic, source in [matches[index]]]
    rng = random.Random(f"{SEED}:refusal-expansion")
    rng.shuffle(sections)
    existing = read_rows(root / "train.jsonl")
    seen = {(row["source"], row["goal"]) for row in existing}
    rows = []
    for name, topic, source in sections:
        candidates = [(name, item) for item, _ in by_document[name] if item != topic and len(item) >= 4]
        candidates.extend((other, item) for other, matches in by_document.items() if other != name for item, _ in matches[:1])
        for other, missing in candidates:
            basename = missing.split(".")[-1]
            if len(basename) < 4 or basename.casefold() in source.casefold():
                continue
            focus = missing if missing.startswith(other + ".") else f"{other}.{missing}"
            level = len(rows) % 5 + 1
            goal = f"Tạo một câu L{level} ({LEVELS[level]}) về {focus}, chỉ dựa vào đoạn tài liệu được cấp."
            if (source, goal) in seen:
                continue
            seen.add((source, goal))
            rows.append({"id": f"doc-tr-extra-0-{len(rows) + 1:03}", "split": "train", "level": level,
                         "answerable": False, "document": name, "source": source, "goal": goal,
                         "url": f"https://docs.python.org/3.13/library/{name}.html"})
            break
        if len(rows) == count:
            break
    if len(rows) != count:
        raise ValueError(f"Found {len(rows)} distinct refusal candidates instead of {count}")
    validate_cases(existing + rows + read_rows(root / "validation.jsonl") + read_rows(root / "test.jsonl"))
    write_rows(output, rows)
    write_json(root / "augmentation-manifest.json", {
        "rows": count, "data_sha256": digest(rows), "train_only": True,
        "purpose": "Add genuine missing-evidence candidate failures after observing the V0 training pool",
    })
    print(f"Prepared {count} additional train-only refusal candidates", flush=True)


def expand_positives(root, per_level):
    output = root / "train-positive-augmentation.jsonl"
    if output.exists():
        raise FileExistsError(output)
    existing = read_rows(root / "train.jsonl")
    sections = [(name, topic, source) for name in DOCUMENTS["train"]
                for topic, source in candidate_sections((root / "sources" / f"{name}.rst").read_text(encoding="utf-8"), name)]
    rows = []
    for level, instruction in LEVELS.items():
        used = {row["source"] for row in existing if row["answerable"] and row["level"] == level}
        order = sections.copy()
        random.Random(f"{SEED}:positive:{level}").shuffle(order)
        accepted = 0
        for name, topic, source in order:
            if source in used:
                continue
            used.add(source)
            accepted += 1
            focus = topic if topic.startswith(name + ".") else f"{name}.{topic}"
            rows.append({"id": f"doc-tr-extra-{level}-{accepted:03}", "split": "train", "level": level,
                         "answerable": True, "document": name, "source": source,
                         "goal": f"Tạo một câu L{level} ({instruction}) về {focus}, chỉ dựa vào đoạn tài liệu được cấp.",
                         "url": f"https://docs.python.org/3.13/library/{name}.html"})
            if accepted == per_level:
                break
        if accepted != per_level:
            raise ValueError(f"Only {accepted} additional sources are available for level {level}")
    validate_cases(existing + rows + read_rows(root / "validation.jsonl") + read_rows(root / "test.jsonl"))
    write_rows(output, rows)
    write_json(root / "positive-augmentation-manifest.json", {"rows": len(rows), "data_sha256": digest(rows), "train_only": True,
                                                             "reason": "Preserve exact per-level quotas after semantic filtering"})
    print(f"Prepared {len(rows)} additional answerable training candidates", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--augment-refusals", type=int)
    cli.add_argument("--augment-positive", type=int)
    args = cli.parse_args()
    if args.augment_refusals:
        expand_refusals(args.root, args.augment_refusals)
    elif args.augment_positive:
        expand_positives(args.root, args.augment_positive)
    else:
        prepare(args.root)
