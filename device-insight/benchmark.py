"""Run live comparative evaluation explicitly: python benchmark.py --run.

No canned model output; --check only validates the case fixture and reports access.
"""
import argparse
import copy
import hashlib
import json
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from event_pipeline import (FIELDS, EXTRACTION_SCHEMA, DRAFT_SCHEMA, BASELINE_PROMPT, EXTRACT_PROMPT,
    DRAFT_PROMPT, request_json, validate_extraction, route_questions, validate_draft,
    extract_event, draft_event)
from benchmark_cases import CASES
from api_config import key_problem

ROOT = Path(__file__).parent
BASELINE_SCHEMA = copy.deepcopy(EXTRACTION_SCHEMA)
BASELINE_SCHEMA['properties']['segments'] = DRAFT_SCHEMA['properties']['segments']
BASELINE_SCHEMA['required'].append('segments')


def score(case, extraction, draft, error=None):
    facts = extraction.get('facts', {}) if isinstance(extraction, dict) else {}
    facts = facts if isinstance(facts, dict) else {}
    correct = sum(isinstance(facts.get(k), dict) and facts[k].get('status') == e['status'] and e['contains'].casefold() in str(facts[k].get('value', '')).casefold()
                  for k, e in case['expected'].items())
    try:
        validate_extraction(extraction, case['account'])
        structure = True
    except (ValueError, KeyError, TypeError, AttributeError):
        structure = False
    raw_questions = extraction.get('questions', []) if isinstance(extraction, dict) else []
    actual_questions = {q.get('field') for q in raw_questions if isinstance(q, dict)}
    expected_questions = {k for k, v in case['expected'].items() if v['status'] == 'unanswered'} | set(case['conflict_fields'])
    tp = len(actual_questions & expected_questions)
    precision = tp / len(actual_questions) if actual_questions else float(not expected_questions)
    recall = tp / len(expected_questions) if expected_questions else float(not actual_questions)
    question_f1 = 2*precision*recall/(precision+recall) if precision+recall else 0
    conflicts = {c.get('field') for c in extraction.get('conflicts', []) if isinstance(c, dict)} if isinstance(extraction, dict) else set()
    conflict_ok = conflicts == set(case['conflict_fields'])
    unsupported = sum(not isinstance(f, dict) or (f.get('status') != 'unanswered' and (not isinstance(f.get('value'), str) or not f.get('value') or f['value'] not in case['account'])) for f in facts.values())
    faithful = False
    try:
        if case['conflict_fields']:
            faithful = draft is None and conflict_ok
        else:
            validate_draft(draft, facts)
            faithful = True
    except (ValueError, KeyError, TypeError):
        pass
    return dict(field_accuracy=correct/len(FIELDS), valid_structure=structure, question_f1=question_f1,
                conflict_detection=conflict_ok, unsupported_fields=unsupported, faithful_draft=faithful,
                task_success=structure and correct == len(FIELDS) and question_f1 == 1 and conflict_ok and faithful and not error)


def chart(path, summary, metrics):
    colors = ['#92ada5', '#086f65']
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="370" viewBox="0 0 860 370"><rect width="860" height="370" fill="#f7faf8"/><g font-family="Arial" fill="#183d39"><text x="25" y="32" font-size="20">Live LLM benchmark · baseline vs validated pipeline</text>']
    for i, metric in enumerate(metrics):
        y = 80+i*65
        parts.append(f'<text x="25" y="{y+12}" font-size="13">{metric}</text>')
        for j, arm in enumerate(('baseline', 'pipeline')):
            val = summary[arm][metric]
            parts.append(f'<rect x="220" y="{y+j*20}" width="{val*480:.1f}" height="15" fill="{colors[j]}"/><text x="{230+val*480:.1f}" y="{y+j*20+12}" font-size="12">{val:.1%}</text>')
    count = summary.get('cases_per_arm', 24)
    parts.append(f'<text x="25" y="345" font-size="12">Light: single-prompt baseline · Dark: pipeline. {count} synthetic cases; deterministic scoring, not clinical validation.</text></g></svg>')
    path.write_text(''.join(parts), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', action='store_true', help='Make paid live model requests for both arms')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    load_dotenv(ROOT / '.env')
    model = os.getenv('OPENAI_MODEL', 'gpt-4.1-mini')
    key = os.getenv('OPENAI_API_KEY', '')
    assert len(CASES) >= 20 and len({c['id'] for c in CASES}) == len(CASES)
    out = ROOT / 'evaluation'
    out.mkdir(exist_ok=True)
    (out / 'benchmark_cases.json').write_text(json.dumps(CASES, indent=2), encoding='utf-8')
    if not args.run:
        print(f'{len(CASES)} cases validated. Live model access configured: {bool(key) and not bool(key_problem(key))}. No live benchmark run. Use python benchmark.py --run.')
        return
    if not key or key_problem(key):
        raise SystemExit('Set a valid OPENAI_API_KEY in environment or device-insight/.env, then run python benchmark.py --run. No model results were created.')
    api = OpenAI(api_key=key, timeout=45, max_retries=0)
    rows = []
    raw_path = out / 'benchmark_raw.jsonl'
    # Explicit --run replaces prior results; preserve the file first if comparing runs.
    with raw_path.open('w', encoding='utf-8') as raw_file:
        for case in CASES:
            for arm in ('baseline', 'pipeline'):
                began = time.perf_counter()
                extraction, draft, raw, error = {}, None, None, None
                try:
                    payload = {'provider_account': case['account'], 'device': {'device': 'Unknown', 'manufacturer': 'Unknown'}, 'concern': 'Other / describe the issue'}
                    if arm == 'baseline':
                        raw = request_json(api, model, BASELINE_PROMPT, payload, BASELINE_SCHEMA, 'baseline_event')
                        extraction = {k: raw[k] for k in ('facts', 'questions', 'conflicts')}
                        draft = None if extraction['conflicts'] else {'segments': raw['segments']}
                    else:
                        raw = extract_event(api, model, case['account'], payload['device'], payload['concern'])
                        extraction = {k: raw[k] for k in ('facts', 'questions', 'conflicts')}
                        validate_extraction(extraction, case['account'])
                        # This is the same deterministic routing used in the product.
                        extraction = dict(extraction, questions=[{'field': q['field'], 'text': q['text']} for q in route_questions(extraction)])
                        if not extraction['conflicts']:
                            draft = draft_event(api, model, extraction)
                            validate_draft(draft, extraction['facts'])
                except Exception as exc:
                    error = type(exc).__name__  # never record raw API exceptions / credentials
                scores = score(case, extraction, draft, error)
                row = {'case_id': case['id'], 'group': case['group'], 'arm': arm, 'model': model,
                       'latency_s': time.perf_counter()-began, 'raw_extraction': raw, 'extraction_after_routing': extraction,
                       'draft': draft, 'error_type': error, **scores}
                rows.append(row)
                raw_file.write(json.dumps(row)+'\n')
                raw_file.flush()
                print(case['id'], arm, 'success' if row['task_success'] else 'inspect')
    summary = {'model': model, 'cases_per_arm': len(CASES), 'run_utc': datetime.now(timezone.utc).isoformat(),
               'temperature': 'API default; no deterministic-model claim',
               'cases_sha256': hashlib.sha256(json.dumps(CASES, sort_keys=True).encode()).hexdigest()}
    metrics = ['field_accuracy', 'valid_structure', 'question_f1', 'faithful_draft', 'task_success', 'conflict_detection', 'unsupported_fields', 'latency_s']
    for arm in ('baseline', 'pipeline'):
        group = [r for r in rows if r['arm'] == arm]
        summary[arm] = {metric: statistics.mean(float(r[metric]) for r in group) for metric in metrics}
        summary[arm]['errors'] = sum(bool(r['error_type']) for r in group)
    (out / 'benchmark_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    chart(out / 'benchmark_comparison.svg', summary, ['field_accuracy', 'question_f1', 'faithful_draft', 'task_success'])
    examples = []
    for success in (True, False):
        candidates = [r for r in rows if r['arm'] == 'pipeline' and r['task_success'] == success]
        examples.append({'kind': 'success' if success else 'failure', 'example': candidates[0] if candidates else 'No such case observed'})
    (out / 'examples_to_inspect.json').write_text(json.dumps(examples, indent=2), encoding='utf-8')
    print('Saved raw outputs, metrics, chart and examples. Apply the manual rubric in FINAL_PROJECT.md before claiming final results.')


if __name__ == '__main__':
    main()
