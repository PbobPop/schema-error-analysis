"""Where are gold values lost: before or during JSON serialization?

Uses the archived DeepJSONEval nl_to_format runs, whose responses contain a
prose answer (PART 1) followed by a JSON answer (PART 2). For every matchable
gold scalar (numbers, and strings of three or more characters) it records
whether the value appears in the prose and whether the JSON holds it at the
gold path (correct), holds a different value there (wrong), holds the value
only at some other path (misplaced), or lacks it entirely (missing).

Prose detection is literal matching, so paraphrased values count as absent
from prose; "stated in prose, missing from JSON" is therefore a lower bound on
loss introduced while writing the JSON.

Usage:
  python -m analysis.prose_vs_json
"""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

from scripts.Error_detector import extract_json_candidate
from scripts.gold_json_analysis import scalar_paths
from scripts.opportunity_metrics import strict_parse
from analysis.format_control import canonical, markdown

ROOT = Path(__file__).resolve().parents[1]
PART_HEADER = re.compile(r'PART\s*[12]\b[^:\n]*:?', re.IGNORECASE)


def normalize(text):
    return re.sub(r'\s+', ' ', str(text)).strip().casefold()


def number_variants(value):
    variants = {repr(value), str(value)}
    if float(value).is_integer():
        whole = int(value)
        variants |= {str(whole), f'{whole:,}'}
    else:
        variants |= {f'{value:,}', f'{value:g}'}
    return variants


def in_prose(value, prose):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return any(re.search(rf'(?<![\d.]){re.escape(v)}(?![\d]|\.\d)', prose) for v in number_variants(value))
    text = normalize(value)
    if len(text) < 3:
        return None
    return text in normalize(prose)


def split_response(raw):
    candidate, before, _, _ = extract_json_candidate(raw or '')
    has_part1 = bool(re.search(r'PART\s*1', before, re.IGNORECASE))
    return PART_HEADER.sub(' ', before), candidate, has_part1


def value_rows(record):
    gold_ok, gold = strict_parse(record.get('gold_json_raw') or '')
    prose, candidate, has_part1 = split_response(record.get('raw_response'))
    ok, output = strict_parse(candidate) if candidate else (False, None)
    base = dict(model=record['model'], row_id=str(record['row_id']), has_prose=has_part1,
                json_parsed=bool(ok and isinstance(output, dict)))
    if not gold_ok:
        return base, []
    actual = scalar_paths(canonical(output)) if base['json_parsed'] else {}
    present = {json.dumps(v) for v in actual.values()}
    rows = []
    for path, value in scalar_paths(gold).items():
        stated = in_prose(value, prose)
        if stated is None:
            continue
        expected = canonical(value)
        if path in actual:
            json_state = 'correct' if actual[path] == expected else 'wrong'
        else:
            json_state = 'misplaced' if json.dumps(expected) in present else 'missing'
        rows.append(dict(**base, path=json.dumps(path), prose='stated' if stated else 'absent', json=json_state))
    return base, rows


def load_runs(archive_dir):
    records = []
    for manifest_path in sorted(Path(archive_dir).glob('*/manifest.json')):
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if manifest.get('dataset') != 'DeepJSONEval' or manifest.get('method') != 'nl_to_format':
            continue
        latest = {}
        with open(manifest_path.parent / 'responses.jsonl', encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    item = json.loads(line)
                    latest[item['row_id']] = {**item, 'model': manifest['model']}
        records.extend(latest.values())
    return records


def summarize(values, responses):
    eligible = values[values.has_prose & values.json_parsed]
    out = []
    for model, part in list(eligible.groupby('model')) + [('ALL', eligible)]:
        rsp = responses if model == 'ALL' else responses[responses.model == model]
        counts = part.groupby(['prose', 'json']).size()
        get = lambda p, j: int(counts.get((p, j), 0))
        states = ('correct', 'wrong', 'misplaced', 'missing')
        stated = sum(get('stated', j) for j in states)
        absent = sum(get('absent', j) for j in states)
        total = stated + absent
        row = dict(model=model, responses=len(rsp),
                   responses_eligible=int((rsp.has_prose & rsp.json_parsed).sum()), gold_values=total)
        for prose in ('stated', 'absent'):
            for state in states:
                row[f'{prose}_json_{state}'] = get(prose, state) / total if total else None
        row['loss_during_serialization'] = sum(get('stated', j) for j in states[1:]) / stated if stated else None
        row['misplaced_share_of_that_loss'] = (get('stated', 'misplaced') / sum(get('stated', j) for j in states[1:])
                                               if sum(get('stated', j) for j in states[1:]) else None)
        out.append(row)
    return pd.DataFrame(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--archive-dir', type=Path, default=ROOT / 'pipeline' / 'outputs')
    parser.add_argument('--out', type=Path, default=ROOT / 'reports' / 'review_response' / 'results')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    responses, values = [], []
    for record in load_runs(args.archive_dir):
        base, rows = value_rows(record)
        responses.append(base)
        values.extend(rows)
    if not responses:
        raise SystemExit(f'No DeepJSONEval nl_to_format runs under {args.archive_dir}')
    responses, values = pd.DataFrame(responses), pd.DataFrame(values)
    summary = summarize(values, responses)
    values.to_csv(args.out / 'prose_vs_json_values.csv', index=False)
    summary.to_csv(args.out / 'prose_vs_json_by_model.csv', index=False)
    (args.out / 'prose_vs_json_summary.md').write_text(
        '# Prose versus JSON value retention, DeepJSONEval nl_to_format (generated)\n\n'
        'Shares are of matchable gold values in responses with both a prose part and a parsed JSON part.\n\n'
        + markdown(summary) + '\n', encoding='utf-8')
    print(markdown(summary))
    print(f'Wrote 3 files to {args.out}')


if __name__ == '__main__':
    main()
