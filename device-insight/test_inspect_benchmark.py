"""Inspect plumbing tests with scripted SDK responses. Never live model evidence."""
import asyncio
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from inspect_ai import eval
from benchmark_cases import CASES
from event_pipeline import FIELDS
from inspect_benchmark import benchmark_dataset, device_baseline, device_pipeline, execute_case
from summarize_inspect import export_logs

CASE = CASES[23]


def fixture():
    return {'facts': {k: {'status': v['status'], 'value': v['contains']} for k, v in CASE['expected'].items()},
            'questions': [], 'conflicts': []}


class ScriptedClient:
    def __init__(self, *args, **kwargs):
        self.responses = self
    async def __aenter__(self):
        return self
    async def __aexit__(self, *args):
        pass
    async def create(self, **kwargs):
        facts = fixture()
        segments = [{'field': k, 'text': f['value']} for k, f in facts['facts'].items() if f['status'] != 'unanswered']
        name = kwargs['text']['format']['name']
        value = dict(facts, segments=segments) if name == 'baseline_event' else {'segments': segments} if name == 'event_draft' else facts
        return SimpleNamespace(output_text=json.dumps(value), usage=None)


class InspectChecks(unittest.TestCase):
    def test_case_filters_preserve_fixed_targets(self):
        self.assertEqual(len(benchmark_dataset()), 24)
        data = benchmark_dataset(['01','13','19'])
        self.assertEqual([s.id for s in data], ['01','13','19'])
        self.assertEqual(json.loads(data[0].target)['facts'], CASES[0]['expected'])

    def test_scripted_execution_uses_one_vs_two_calls(self):
        baseline = asyncio.run(execute_case(ScriptedClient(), 'test-model', CASE, 'baseline'))
        pipeline = asyncio.run(execute_case(ScriptedClient(), 'test-model', CASE, 'pipeline'))
        self.assertEqual(len(baseline['calls']), 1)
        self.assertEqual(len(pipeline['calls']), 2)
        self.assertTrue(baseline['task_success'])
        self.assertTrue(pipeline['task_success'])
        self.assertTrue(all(c['request']['store'] is False for c in pipeline['calls']))

    def test_unsupported_output_is_a_scored_failure(self):
        class Unsafe(ScriptedClient):
            async def create(self, **kwargs):
                value = fixture()
                value['facts']['patient_effect']['value'] = 'invented injury'
                return SimpleNamespace(output_text=json.dumps(value), usage=None)
        result = asyncio.run(execute_case(Unsafe(), 'test-model', CASE, 'pipeline'))
        self.assertEqual(result['error_type'], 'ValueError')
        self.assertFalse(result['task_success'])
        self.assertEqual(result['unsupported_fields'], 1)
        self.assertIsNone(result['draft'])
        self.assertEqual(len(result['calls']), 2)

    def test_pipeline_repairs_once_with_the_same_app_rules(self):
        class RepairOnce(ScriptedClient):
            first = True
            async def create(self, **kwargs):
                if self.first:
                    self.first = False
                    value = fixture()
                    value['facts']['patient_effect']['value'] = 'invented injury'
                    return SimpleNamespace(output_text=json.dumps(value), usage=None)
                return await super().create(**kwargs)
        result = asyncio.run(execute_case(RepairOnce(), 'test-model', CASE, 'pipeline'))
        self.assertIsNone(result['error_type'])
        self.assertEqual(len(result['calls']), 3)
        self.assertTrue(result['task_success'])
        self.assertEqual(result['calls'][-1]['request']['text']['format']['schema']['properties']['segments']['minItems'],
                         len(result['draft']['segments']))

    def test_real_inspect_eval_logs_scorer_and_export_with_scripted_sdk(self):
        with tempfile.TemporaryDirectory(prefix='device-insight-inspect-test-') as directory:
            with patch.dict(os.environ, {'OPENAI_API_KEY':'sk-scripted-not-real'}), patch('inspect_benchmark.AsyncOpenAI', ScriptedClient):
                logs = eval([device_baseline(['24']), device_pipeline(['24'])], model='openai/gpt-4.1-mini',
                            max_samples=1, max_tasks=1, log_dir=str(Path(directory)/'logs'), display='none')
            self.assertTrue(all(log.status=='success' for log in logs))
            summary, rows = export_logs([log.location for log in logs], Path(directory)/'export')
            self.assertEqual(summary['scope'], 'smoke_test_only')
            self.assertEqual(summary['cases_per_arm'], 1)
            self.assertEqual(summary['pipeline']['task_success'], 1)
            self.assertEqual(len(rows),2)
            self.assertIn('1 synthetic cases', (Path(directory)/'export'/'benchmark_comparison.svg').read_text(encoding='utf-8'))
            with self.assertRaises(ValueError):
                export_logs([logs[0].location], Path(directory)/'invalid')

    def test_notebook_has_no_outputs_and_compilable_python_cells(self):
        notebook = json.loads(Path(__file__).with_name('Device_Insight_Inspect_Benchmark.ipynb').read_text(encoding='utf-8'))
        for cell in notebook['cells']:
            if cell['cell_type']=='code':
                self.assertFalse(cell['outputs'])
                self.assertIsNone(cell['execution_count'])
                source = ''.join(cell['source'])
                compile(source, '<notebook-cell>', 'exec')
                self.assertNotIn('sk-proj-',source)


if __name__ == '__main__':
    unittest.main()
