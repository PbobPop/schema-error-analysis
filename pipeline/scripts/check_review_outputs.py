#!/usr/bin/env python3
"""Report which reviewer-response runs are complete.

  python pipeline/scripts/check_review_outputs.py              # full runs
  python pipeline/scripts/check_review_outputs.py --max-rows 3 # smoke test
"""
import argparse
import json
from collections import Counter
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
MODELS = ['gemma-3-4b-it', 'Llama-3.1-8B-Instruct', 'Qwen3-8B', 'Mistral-7B-Instruct-v0.3']
ROWS = {'ARQA': 535, 'DeepJSONEval': 263, 'SchemaToJSON': 500}
CONDITIONS = ['json_free', 'json_constrained', 'yaml']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-rows', type=int, default=None)
    parser.add_argument('--output-dir', default=None)
    args, _ = parser.parse_known_args()
    default = 'outputs_review_smoke' if args.max_rows else 'outputs_review'
    root = Path(args.output_dir) if args.output_dir else PIPELINE / default

    finished = 0
    print(f'{"dataset":13s} {"model":26s} {"condition":17s} {"done":>9s} {"errors":>6s} {"cut_off":>7s}  status')
    for dataset, total in ROWS.items():
        expected = min(total, args.max_rows) if args.max_rows else total
        for model in MODELS:
            for condition in CONDITIONS:
                path = root / f'{dataset.lower()}_{model}_{condition}' / 'responses.jsonl'
                latest = {}
                if path.exists():
                    # Split on \\n only. splitlines() also breaks on U+2028 and
                    # U+2029, which json.dumps leaves inside a string and which
                    # Gemma emits. That cuts one record into an unterminated line.
                    lines = path.read_text(encoding='utf-8').split('\n')
                    for index, line in enumerate(lines):
                        if not line.strip():
                            continue
                        try:
                            item = json.loads(line)
                        except json.JSONDecodeError:
                            if index == len(lines) - 1:
                                continue
                            raise
                        latest[item['row_id']] = item
                done = sum(r.get('error') is None for r in latest.values())
                errors = len(latest) - done
                reasons = Counter(r.get('finish_reason') for r in latest.values())
                status = 'OK' if done == expected else 'MISSING' if not path.exists() else 'INCOMPLETE'
                finished += status == 'OK'
                print(f'{dataset:13s} {model:26s} {condition:17s} {done:4d}/{expected:<4d} {errors:6d} '
                      f'{reasons.get("length", 0):7d}  {status}')
    print(f'\n{finished} of 36 runs complete.')
    if finished == 36:
        print('EVERYTHING IS DONE. Go to the "Download the results" step.')
    else:
        print('Not finished yet. Rerun the same command; finished rows are skipped.')


if __name__ == '__main__':
    main()
