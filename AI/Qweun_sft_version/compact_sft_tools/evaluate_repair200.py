"""Source review packets, mechanical checks, and validation-only selection lock."""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'rag-service'))
from app.services.minimal_quiz import parse_minimal, expand_minimal

CRITERIA = ('scope_correct', 'answer_supported', 'single_correct', 'distractors_plausible')


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def save(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def samples(dataset, split):
    manifest = read(dataset / 'manifest.json')
    for name, digest in manifest['files_sha256'].items():
        if sha(dataset / name) != digest:
            raise ValueError('Dataset hash mismatch: ' + name)
    return {r['id']: r for r in (json.loads(l) for l in
            (dataset / 'samples.jsonl').read_text(encoding='utf-8').splitlines()) if r['split'] == split}


def legacy_rules():
    spec = importlib.util.spec_from_file_location('legacy_rules', ROOT /
        'AI/qwen_quiz_evaluation/runs/2026-10-30-cpt-sft-rag/run_eval.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inspect(generations, reference):
    ids = [r['id'] for r in generations]
    if len(ids) != len(set(ids)) or set(ids) != set(reference):
        raise ValueError('Missing, duplicate, or unexpected generation IDs')
    rules = legacy_rules()
    out = []
    seen = set()
    for generation in generations:
        r = reference[generation['id']]
        attempts = generation['attempts']
        if not 1 <= len(attempts) <= 2 or generation['raw'] != attempts[-1]['raw']:
            raise ValueError('Invalid retry trace')
        row = dict(id=r['id'], expected_refusal=r['target'] is None,
                   first_json_valid=False, final_json_valid=False,
                   first_contract_valid=False, final_contract_valid=False,
                   correct_refusal=False, false_refusal=False, quiz_legacy_pass=False,
                   retry_used=len(attempts) == 2, raw=generation['raw'])
        for index, attempt in enumerate(attempts):
            try:
                rules.strict(attempt['raw'])
                json_valid = True
            except (ValueError, TypeError):
                json_valid = False
            if index == 0:
                row['first_json_valid'] = json_valid
            if index == len(attempts) - 1:
                row['final_json_valid'] = json_valid
            try:
                parsed = parse_minimal(attempt['raw'])
                valid = True
            except (ValueError, TypeError):
                valid = False
            if index == 0:
                row['first_contract_valid'] = valid
            if index == len(attempts) - 1:
                row['final_contract_valid'] = valid
                if valid:
                    row['correct_refusal'] = parsed is None and r['target'] is None
                    row['false_refusal'] = parsed is None and r['target'] is not None
                    if parsed is not None:
                        q = expand_minimal(parsed, 'S1', r['quote'], seed=int(r['id'].split('-')[-1]))
                        checks, _ = rules.check(json.dumps({'questions': [q]}, ensure_ascii=False),
                            {'evidence': [{'id': 'S1', 'text': r['source_text']}]})
                        key = rules.norm(q['prompt'])
                        checks['unique_question_across_run'] = key not in seen
                        seen.add(key)
                        row['checks'] = checks
                        row['quiz_legacy_pass'] = r['target'] is not None and all(checks.values())
        row['retry_recovered'] = row['retry_used'] and not row['first_contract_valid'] and row['final_contract_valid']
        row['seconds'] = sum(a.get('seconds', 0) for a in attempts)
        row['new_tokens'] = sum(a.get('new_tokens', 0) for a in attempts)
        out.append(row)
    keys = ('first_json_valid', 'final_json_valid', 'first_contract_valid', 'final_contract_valid', 'correct_refusal',
            'false_refusal', 'quiz_legacy_pass', 'retry_used', 'retry_recovered')
    return dict(total=len(out), expected_quiz=sum(r['target'] is not None for r in reference.values()),
                expected_refusal=sum(r['target'] is None for r in reference.values()),
                **{k: sum(r[k] for r in out) for k in keys},
                total_seconds=sum(r['seconds'] for r in out), total_new_tokens=sum(r['new_tokens'] for r in out), results=out)


def packet(generation_file, dataset, split, dest):
    reference = samples(dataset, split)
    generations = read(generation_file)
    automatic = inspect(generations, reference)
    save(dest / (generation_file.stem + '.automatic.json'), automatic)
    review = []
    for output in generations:
        r = reference[output['id']]
        review.append(dict(id=r['id'], course=r['course'], pages=r['pages'], goal=r['goal'],
            input_text=r['input_text'], source_text=r['source_text'], target=r['target'],
            reference_proof=r['proof'], raw=output['raw'],
            refusal_justified=None, **{c: None for c in CRITERIA}, reason=''))
    path = dest / (generation_file.stem + '.review.json')
    if path.exists():
        raise ValueError('Preserve existing source review: ' + str(path))
    save(path, dict(generation_sha256=sha(generation_file), split=split,
                   reviewer='Codex source review; not independent expert review', results=review))
    return automatic


def review_score(review, reference):
    records = review['results']
    if len(records) != len(reference) or {r['id'] for r in records} != set(reference):
        raise ValueError('Incomplete review IDs')
    passed = refusals = quizzes = core_quizzes = 0
    for row in records:
        if not row['reason'].strip():
            raise ValueError('Every decision needs source-based reasoning')
        try:
            parsed = parse_minimal(row['raw'])
        except (ValueError, TypeError):
            parsed = 'INVALID'
        if reference[row['id']]['target'] is None:
            if type(row['refusal_justified']) is not bool:
                raise ValueError('Refusal review missing')
            correct = parsed is None and row['refusal_justified']
            refusals += correct
        else:
            if any(type(row[c]) is not bool for c in CRITERIA):
                raise ValueError('Quiz review missing')
            correct = parsed is not None and parsed != 'INVALID' and all(row[c] for c in CRITERIA)
            core_quizzes += parsed is not None and parsed != 'INVALID' and all(row[c] for c in CRITERIA[:3])
            quizzes += correct
        passed += correct
    return dict(semantic_pass=passed, correct_quizzes=quizzes, core_correct_quizzes=core_quizzes,
                correct_refusals=refusals, total=len(records))


def select(completion_file, dataset, reviews_dir, destination):
    completion = read(completion_file)
    if completion['test_executed'] is not False:
        raise ValueError('Test must remain unopened before selection')
    expected = {f'results/{lr}/checkpoint-{step}/adapter_model.safetensors'
                for lr in ['lr2e5', 'lr5e5'] for step in [25, 50]}
    if set(completion['candidates']) != expected:
        raise ValueError('All four frozen candidates are required')
    reference = samples(dataset, 'validation')
    root = completion_file.parent.parent
    scores = []
    for adapter, digest in completion['candidates'].items():
        checkpoint = Path(adapter).parent
        step = checkpoint.name.removeprefix('checkpoint-')
        generation = root / checkpoint.parent / ('validation-step-' + step + '.json')
        if completion['validation_files'][generation.relative_to(root).as_posix()] != sha(generation):
            raise ValueError('Generation differs from completed validation bundle')
        review_path = reviews_dir / (checkpoint.parent.name + '-validation-step-' + step + '.review.json')
        review = read(review_path)
        if review['split'] != 'validation' or review['generation_sha256'] != sha(generation):
            raise ValueError('Review provenance mismatch')
        source_records = {r['id']: r for r in read(generation)}
        if any(r['raw'] != source_records[r['id']]['raw'] for r in review['results']):
            raise ValueError('Reviewed output differs from generation')
        score = review_score(review, reference)
        scores.append(dict(checkpoint=checkpoint.as_posix(), adapter_sha256=digest,
                           review_sha256=sha(review_path), **score))
    # Prefer total quality, then quiz quality; earlier checkpoint and smaller LR break ties.
    scores.sort(key=lambda s: (-s['semantic_pass'], -s['correct_quizzes'],
                              int(Path(s['checkpoint']).name.split('-')[-1]), s['checkpoint']))
    if destination.exists():
        raise ValueError('Selection is immutable once locked')
    save(destination, dict(**scores[0], candidates=scores, test_used_for_selection=False,
        selection_protocol='All validation outputs source-reviewed; total semantic pass, quiz pass, earlier step, smaller LR',
        human_verified=False, expert_verified=False, dataset_manifest_sha256=sha(dataset / 'manifest.json')))
    return scores


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', type=Path, required=True)
    sub = p.add_subparsers(dest='command', required=True)
    a = sub.add_parser('packet')
    a.add_argument('--generation', type=Path, required=True)
    a.add_argument('--split', choices=['validation', 'test'], required=True)
    a.add_argument('--dest', type=Path, required=True)
    a = sub.add_parser('select')
    a.add_argument('--completion', type=Path, required=True)
    a.add_argument('--reviews', type=Path, required=True)
    a.add_argument('--dest', type=Path, required=True)
    args = p.parse_args()
    if args.command == 'packet':
        result = packet(args.generation, args.dataset, args.split, args.dest)
        print(json.dumps({k: v for k, v in result.items() if k != 'results'}))
    else:
        print(json.dumps(select(args.completion, args.dataset, args.reviews, args.dest)))
