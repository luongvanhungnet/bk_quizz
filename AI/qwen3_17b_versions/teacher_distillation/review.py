"""Blind packets, checkpoint selection, and paired document-level benchmark."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import random
import statistics

from protocol import PASS_LIMIT, SEED, check_output, digest, read_json, read_rows, write_json, write_rows


CRITERIA = ("correct", "unique", "grounded", "self_contained", "difficulty", "distractors")


def prepare(cases_path, generations, output):
    rows = read_rows(cases_path)
    cases = {row["id"]: row for row in rows}
    packet, mapping = [], []
    for name, filename in sorted(generations.items()):
        seen = set()
        for result in read_rows(filename):
            identity = result["id"]
            if identity in seen or identity not in cases:
                raise ValueError(f"Unexpected generation {identity} in {filename}")
            seen.add(identity)
            case = cases[identity]
            checked = check_output(result["raw"], case)
            key = digest({"name": name, "id": identity, "raw": result["raw"], "seed": SEED})
            mapping.append({"key": key, "name": name, "id": identity, "case": case, "checked": checked,
                            "raw": result["raw"], "generation": result})
            if checked["quiz"] and checked["quiz"]["status"] == "ok" and case["answerable"]:
                packet.append({"key": key, "source": case["source"], "goal": case["goal"], "quiz": checked["quiz"]})
        if seen != set(cases):
            raise ValueError(f"Expected {len(cases)} results in {filename}, read {len(seen)}")
    random.Random(SEED).shuffle(packet)
    write_rows(output / "review-packet.jsonl", packet)
    write_rows(output / "review-key.jsonl", mapping)
    write_json(output / "review-manifest.json", {"cases": len(cases), "generation_rows": len(mapping), "to_review": len(packet),
                                                  "criteria": CRITERIA, "packet_sha256": digest(packet),
                                                  "mapping_sha256": digest(mapping)})


def score(mapping_path, reviews_path):
    mapping = read_rows(mapping_path)
    reviews = read_rows(reviews_path)
    expected = {row["key"] for row in mapping if row["case"]["answerable"] and
                row["checked"]["quiz"] and row["checked"]["quiz"]["status"] == "ok"}
    if len(reviews) != len(expected) or {row["key"] for row in reviews} != expected:
        raise ValueError("Each valid quiz must have exactly one blind review")
    keyed_reviews = {row["key"]: row for row in reviews}
    for row in reviews:
        if not all(type(row.get(key)) is bool for key in CRITERIA) or not str(row.get("reason", "")).strip():
            raise ValueError(f"Incomplete rubric review: {row['key']}")
    results = []
    for row in mapping:
        quiz = row["checked"]["quiz"]
        case = row["case"]
        review = keyed_reviews.get(row["key"])
        refusal = bool(quiz and quiz["status"] == "insufficient")
        results.append({"id": row["id"], "name": row["name"], "level": case["level"], "document": case["document"],
                        "answerable": case["answerable"], "json_valid": row["checked"]["json_valid"], "schema_valid": bool(quiz),
                        "refused": refusal, "usable": bool(review and all(review[key] for key in CRITERIA)), "review": review,
                        **{key: row["generation"].get(key) for key in ("batch_start", "elapsed_batch_seconds", "batch_size",
                                                                     "peak_allocated_bytes", "new_tokens", "token_cap")}})
    return results


def metrics(rows):
    positives = [row for row in rows if row["answerable"]]
    negatives = [row for row in rows if not row["answerable"]]
    batches = {row["batch_start"]: row["elapsed_batch_seconds"] for row in rows if row["elapsed_batch_seconds"] is not None}
    total_seconds = sum(batches.values())
    generated = sum(row["new_tokens"] or 0 for row in rows)
    return {"total": len(rows), "answerable": len(positives), "insufficient": len(negatives),
            "usable": sum(row["usable"] for row in positives), "false_refusals": sum(row["refused"] for row in positives),
            "correct_refusals": sum(row["refused"] for row in negatives), "json_valid": sum(row["json_valid"] for row in rows),
            "schema_valid": sum(row["schema_valid"] for row in rows), "tokens": generated,
            "generation_seconds": total_seconds, "tokens_per_second": generated / total_seconds if total_seconds else None,
            "peak_allocated_bytes": max((row["peak_allocated_bytes"] or 0 for row in rows), default=0),
            "per_level_usable": dict(Counter(row["level"] for row in positives if row["usable"]))}


def paired_interval(reference, variant):
    base = {row["id"]: row["usable"] for row in reference if row["answerable"]}
    rows = [row for row in variant if row["answerable"]]
    if set(base) != {row["id"] for row in rows}:
        raise ValueError("Paired comparison requires the same answerable cases")
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["document"]].append(int(row["usable"]) - int(base[row["id"]]))
    clusters = list(grouped.values())
    result = {"delta": statistics.mean(value for cluster in clusters for value in cluster), "documents": len(clusters)}
    if len(clusters) < 5:
        return result
    sampler = random.Random(SEED)
    deltas = sorted(statistics.mean(value for cluster in sampler.choices(clusters, k=len(clusters)) for value in cluster)
                    for _ in range(5000))
    return {**result, "cluster_bootstrap_95_ci": [deltas[125], deltas[4874]]}


def choose(summaries, variant, candidates, baseline="V0"):
    if baseline not in summaries:
        raise ValueError(f"Validation baseline {baseline} missing")
    base = summaries[baseline]
    reviewed = [name for name in candidates if name in summaries and summaries[name]["total"] == base["total"] and
                summaries[name]["answerable"] == base["answerable"]]
    if not reviewed:
        raise ValueError(f"No complete validation review for {variant}")
    eligible = [name for name in reviewed if summaries[name]["false_refusals"] <= base["false_refusals"] + PASS_LIMIT]
    return max(eligible or reviewed, key=lambda name: (summaries[name]["usable"], summaries[name]["correct_refusals"],
                                                       -summaries[name]["false_refusals"], -candidates.index(name)))


def summarize(mapping, reviews, output, checkpoint_paths=None):
    results = score(mapping, reviews)
    groups = defaultdict(list)
    for row in results:
        groups[row["name"]].append(row)
    summary = {name: metrics(rows) for name, rows in sorted(groups.items())}
    write_rows(output / "case-scores.jsonl", results)
    write_json(output / "summary.json", summary)
    if checkpoint_paths:
        if any(row["case"]["split"] != "validation" for row in read_rows(mapping)):
            raise ValueError("Checkpoint selection only accepts validation reviews")
        selection = {}
        for variant, paths in checkpoint_paths.items():
            baseline = "V0" if variant != "V7" else "V1"
            winner = choose(summary, variant, list(paths), baseline)
            threshold = summary[baseline]["false_refusals"] + PASS_LIMIT
            selection[variant] = {"checkpoint": winner, "adapter": paths[winner],
                                  "validation_review_sha256": digest(read_rows(reviews)), "metrics": summary[winner],
                                  "validation_false_refusal_gate_passed": summary[winner]["false_refusals"] <= threshold}
        write_json(output / "selection.json", selection)
    else:
        comparators = {"V1": "V0", **{f"V{i}": "V1" for i in range(2, 8)}}
        paired = {name: {"reference": ref, **paired_interval(groups[ref], groups[name])}
                  for name, ref in comparators.items() if name in groups and ref in groups}
        write_json(output / "paired-comparison.json", paired)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    choices = cli.add_subparsers(dest="command", required=True)
    make = choices.add_parser("prepare")
    make.add_argument("cases", type=Path)
    make.add_argument("generations", type=Path, help="JSON map from variant/checkpoint to output JSONL")
    make.add_argument("output", type=Path)
    evaluate = choices.add_parser("score")
    evaluate.add_argument("mapping", type=Path)
    evaluate.add_argument("reviews", type=Path)
    evaluate.add_argument("output", type=Path)
    evaluate.add_argument("--checkpoints", type=Path)
    args = cli.parse_args()
    if args.command == "prepare":
        prepare(args.cases, read_json(args.generations), args.output)
    else:
        summarize(args.mapping, args.reviews, args.output, read_json(args.checkpoints) if args.checkpoints else None)
