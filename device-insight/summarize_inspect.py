"""Export matched-arm raw rows, metrics, examples and chart from actual Inspect logs."""
import argparse
import hashlib
import json
import statistics
from datetime import datetime, timezone
from pathlib import Path
from inspect_ai.log import read_eval_log
from benchmark import chart
from benchmark_cases import CASES


def export_logs(paths, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    reference_cases = {c['id']: c for c in CASES}
    for path in paths:
        log = read_eval_log(str(path))
        if log.status != 'success':
            raise ValueError(f'Incomplete Inspect run: {Path(path).name}. Resolve failures before reporting results.')
        for sample in log.samples or []:
            row = (sample.metadata or {}).get('benchmark_result')
            if row:
                recorded_case = (sample.metadata or {}).get('case')
                if reference_cases.get(row['case_id']) != recorded_case:
                    raise ValueError('Logged case differs from the current frozen fixture. Use the source version recorded for that run.')
                rows.append(row)
    if not rows:
        raise ValueError('No Device Insight benchmark rows in these logs.')
    ids = {arm: {r['case_id'] for r in rows if r['arm'] == arm} for arm in ('baseline', 'pipeline')}
    if not ids['baseline'] or ids['baseline'] != ids['pipeline']:
        raise ValueError('Select exactly one baseline and one pipeline run with identical case IDs.')
    pairs = [(r['arm'], r['case_id']) for r in rows]
    if len(pairs) != len(set(pairs)):
        raise ValueError('Duplicate case/arm rows. Select one matched pair of logs.')
    models = {r['model'] for r in rows}
    if len(models) != 1:
        raise ValueError('Both arms must use the same model.')
    n = len(ids['baseline'])
    summary = {'framework': 'Inspect AI', 'model': next(iter(models)), 'cases_per_arm': n,
        'scope': 'full_24_case_benchmark' if ids['baseline'] == set(reference_cases) else 'smoke_test_only',
        'run_utc': datetime.now(timezone.utc).isoformat(), 'source_logs': [str(p) for p in paths],
        'cases_sha256': hashlib.sha256(json.dumps(CASES, sort_keys=True).encode()).hexdigest(),
        'note': 'External SDK token usage is in per-call metadata, not Inspect built-in model counters. No human follow-up conversation is simulated.'}
    for arm in ('baseline', 'pipeline'):
        group = [r for r in rows if r['arm'] == arm]
        summary[arm] = {metric: statistics.mean(float(r[metric]) for r in group) for metric in
            ('field_accuracy','valid_structure','question_f1','faithful_draft','task_success','conflict_detection','unsupported_fields','latency_s')}
        summary[arm]['errors'] = sum(bool(r['error_type']) for r in group)
    (output / 'benchmark_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    (output / 'benchmark_raw.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows), encoding='utf-8')
    chart(output / 'benchmark_comparison.svg', summary, ['field_accuracy','question_f1','faithful_draft','task_success'])
    examples = []
    for success in (True, False):
        available = [r for r in rows if r['arm']=='pipeline' and r['task_success']==success]
        examples.append({'kind': 'success' if success else 'failure', 'example': available[0] if available else 'No such result observed; do not invent one.'})
    (output / 'examples_to_inspect.json').write_text(json.dumps(examples, indent=2), encoding='utf-8')
    (output / 'benchmark_cases.json').write_text(json.dumps(CASES, indent=2), encoding='utf-8')
    (output / 'MANUAL_REVIEW.md').write_text('''# Human review after the actual run

These are real outputs; automatic example selection is not human inspection.
Review at least six matched baseline/pipeline case pairs, including ordinary,
uncertain/negated, conflicting, injection, and insufficient-input cases.
Record case ID, output excerpt, factual placement (0/1), preserved uncertainty
(0/1), no unsupported additions (0/1), useful follow-ups (0/1), and no material
omission (0/1). Explain disagreements with the automated rubric separately.

Success example observed: [fill from actual output]
Failure or limitation observed: [fill from actual output; never manufacture failure]
Improvement 1 and supporting case IDs: [fill]
Improvement 2 and supporting case IDs: [fill]
''', encoding='utf-8')
    return summary, rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('logs', nargs='+')
    parser.add_argument('--output', default='evaluation/inspect-run')
    args = parser.parse_args()
    result, _ = export_logs(args.logs, args.output)
    print(json.dumps(result, indent=2))
