"""Inspect tasks around the exact app helpers and existing deterministic rubric.

API calls use the app's Responses path, not Inspect.generate. Their exact requests,
structured outputs and token usage are recorded explicitly in the sample metadata.
Inspect's own model token counter does not include these external SDK calls.
"""
import copy
import json
import time
from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ModelOutput
from inspect_ai.scorer import Score, Target, mean, scorer, stderr
from inspect_ai.solver import Generate, Solver, TaskState, solver
from openai import AsyncOpenAI
from benchmark import BASELINE_SCHEMA, score as score_event
from benchmark_cases import CASES
from event_pipeline import (EXTRACT_PROMPT, EXTRACTION_REPAIR_PROMPT, DRAFT_PROMPT, BASELINE_PROMPT, EXTRACTION_SCHEMA,
                            draft_schema, draft_payload, validate_extraction, route_questions, validate_draft)

METRICS = ['field_accuracy', 'valid_structure', 'question_f1', 'conflict_detection',
           'unsupported_fields', 'faithful_draft', 'task_success', 'latency_s']


def benchmark_dataset(case_ids=None):
    selected = [c for c in CASES if case_ids is None or c['id'] in case_ids]
    if not selected:
        raise ValueError('No cases selected.')
    return MemoryDataset(name='device_insight_provider_24', samples=[Sample(
        id=c['id'], input=c['account'], target=json.dumps({'facts': c['expected'], 'conflicts': c['conflict_fields']}),
        metadata={'case': c, 'group': c['group'], 'rationale': c['rationale']}) for c in selected])


async def execute_case(client, model, case, arm):
    """Real baseline/pipeline execution; async transport with identical app schemas."""
    if arm not in ('baseline', 'pipeline'):
        raise ValueError('Unknown benchmark arm.')
    began = time.perf_counter()
    extraction, draft, raw, error = {}, None, None, None
    calls, trace = [], []

    async def call(prompt, payload, schema, name):
        arguments = dict(model=model, instructions=prompt, input=json.dumps(payload, ensure_ascii=False),
            store=False, max_output_tokens=2400,
            text={'format': {'type': 'json_schema', 'name': name, 'strict': True, 'schema': schema}})
        started = time.perf_counter()
        entry = {'stage': name, 'request': arguments}
        calls.append(entry)
        response = await client.responses.create(**arguments)
        entry['latency_s'] = time.perf_counter()-started
        entry['response_text'] = response.output_text
        usage = getattr(response, 'usage', None)
        entry['usage'] = usage.model_dump(mode='json') if hasattr(usage, 'model_dump') else None
        if not response.output_text:
            raise ValueError('No structured output returned.')
        return json.loads(response.output_text)

    try:
        payload = {'provider_account': case['account'], 'device': {'device': 'Unknown', 'manufacturer': 'Unknown'}, 'concern': 'Other / describe the issue'}
        if arm == 'baseline':
            raw = await call(BASELINE_PROMPT, payload, BASELINE_SCHEMA, 'baseline_event')
            extraction = {k: raw[k] for k in ('facts', 'questions', 'conflicts')}
            draft = None if extraction['conflicts'] else {'segments': raw['segments']}
            trace.append({'stage': 'single_prompt', 'decision': 'No intermediate validation or routing'})
        else:
            for attempt in range(2):
                raw = await call(EXTRACT_PROMPT if attempt == 0 else EXTRACTION_REPAIR_PROMPT, payload, EXTRACTION_SCHEMA, 'event_facts')
                extraction = copy.deepcopy(raw)
                try:
                    validate_extraction(extraction, case['account'])
                    break
                except ValueError as exc:
                    if attempt:
                        raise
                    trace.append({'stage': 'validation_rejected', 'decision': 'Candidate discarded; one bounded repair attempt', 'reason': str(exc)})
                    payload = dict(payload, rejected_candidate=raw, validation_error=str(exc))
            trace.append({'stage': 'validate', 'decision': 'App schema and exact-quote checks passed'})
            questions = route_questions(extraction)
            extraction['questions'] = [{'field': q['field'], 'text': q['text']} for q in questions]
            trace.append({'stage': 'route', 'fields': [q['field'] for q in questions]})
            if extraction['conflicts']:
                trace.append({'stage': 'draft', 'decision': 'Blocked pending provider clarification of conflict'})
            else:
                draft = await call(DRAFT_PROMPT, draft_payload(extraction['facts']), draft_schema(extraction['facts']), 'event_draft')
                validate_draft(draft, extraction['facts'])
                trace.append({'stage': 'draft_check', 'decision': 'All and only exact supplied facts retained'})
    except Exception as exc:
        # Raw provider SDK errors can contain secrets; log type only.
        error = type(exc).__name__
        trace.append({'stage': 'error', 'error_type': error, 'decision': 'No successful draft claimed'})
    scores = score_event(case, extraction, draft, error)
    return {'case_id': case['id'], 'group': case['group'], 'arm': arm, 'model': model,
            'latency_s': time.perf_counter()-began, 'raw_extraction': raw,
            'extraction_after_routing': extraction, 'draft': draft, 'error_type': error,
            'calls': calls, 'trace': trace, **scores}


@solver
def provider_workflow(arm: str = 'pipeline') -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        model = str(state.model)
        if not model.startswith('openai/'):
            raise ValueError('This app benchmark requires an openai/ model to match its SDK integration.')
        async with AsyncOpenAI(timeout=45, max_retries=0) as client:
            row = await execute_case(client, model.split('/', 1)[1], state.metadata['case'], arm)
        state.metadata['benchmark_result'] = row
        state.output = ModelOutput.from_content(model=model, content=json.dumps({
            'facts': row['extraction_after_routing'].get('facts', {}),
            'questions': row['extraction_after_routing'].get('questions', []),
            'draft': row['draft'], 'error_type': row['error_type']}))
        state.completed = True
        return state
    return solve


@scorer(metrics={metric: [mean(), stderr()] for metric in METRICS})
def provider_rubric():
    async def assess(state: TaskState, target: Target) -> Score:
        row = state.metadata['benchmark_result']
        # Recompute rather than trusting scores supplied by a model/solver.
        checked = score_event(state.metadata['case'], row['extraction_after_routing'], row['draft'], row['error_type'])
        values = {k: float(checked[k]) for k in METRICS if k != 'latency_s'}
        values['latency_s'] = row['latency_s']
        return Score(value=values, answer=state.output.completion,
            explanation='Deterministic fixture rubric; semantic field placement and clinical meaning still require manual review.',
            metadata={'group': row['group'], 'error_type': row['error_type'], 'external_sdk_calls': len(row['calls'])})
    return assess


@task
def device_baseline(case_ids: list[str] | None = None):
    return Task(dataset=benchmark_dataset(case_ids), solver=provider_workflow('baseline'), scorer=provider_rubric(),
                display_name='Device Insight · single-prompt baseline')


@task
def device_pipeline(case_ids: list[str] | None = None):
    return Task(dataset=benchmark_dataset(case_ids), solver=provider_workflow('pipeline'), scorer=provider_rubric(),
                display_name='Device Insight · validated pipeline')
