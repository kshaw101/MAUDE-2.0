"""Deterministic safety/state checks. Scripted model calls are NOT live evaluation."""
import copy
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from event_pipeline import (empty_facts, validate_extraction, route_questions, apply_answers,
                            validate_draft, render_draft, confirm_device, extract_event, draft_event, answer_from_text,
                            draft_schema, draft_payload)
from provider_data import find_devices
from benchmark_cases import CASES
from benchmark import score


def extraction():
    return {'facts': empty_facts(), 'questions': [], 'conflicts': []}


class PipelineChecks(unittest.TestCase):
    def test_quotes_and_missing_are_checked(self):
        result = extraction()
        result['facts']['observed_behavior'] = {'status': 'reported', 'value': 'The screen froze.'}
        validate_extraction(result, 'The screen froze.')
        self.assertEqual(len(route_questions(result)), 4)
        result['facts']['patient_effect'] = {'status': 'reported', 'value': 'The patient was injured.'}
        with self.assertRaises(ValueError):
            validate_extraction(result, 'The screen froze.')

    def test_unknown_unanswered_and_no_remain_distinct(self):
        result = apply_answers(extraction(), {'patient_effect': {'status': 'unknown', 'value': ''}, 'device_outcome': {'status': 'no', 'value': ''}})
        self.assertEqual(result['facts']['patient_effect'], {'status': 'unknown', 'value': 'Unknown'})
        self.assertEqual(result['facts']['timing']['status'], 'unanswered')
        self.assertEqual(result['facts']['device_outcome']['status'], 'no')

    def test_conflict_routes_even_when_field_nonempty(self):
        result = extraction()
        result['facts']['device_outcome'] = {'status': 'reported', 'value': 'retained'}
        result['conflicts'] = [{'field': 'device_outcome', 'quotes': ['retained', 'discarded']}]
        validate_extraction(result, 'retained; discarded')
        self.assertTrue(any(q['field']=='device_outcome' and q['conflict'] for q in route_questions(result)))

    def test_clinical_question_is_rejected(self):
        result = extraction()
        result['questions'] = [{'field': 'patient_effect', 'text': 'What treatment do you recommend?'}]
        with self.assertRaises(ValueError):
            validate_extraction(result, '')

    def test_draft_rejects_added_changed_duplicated_or_missing_facts(self):
        facts = empty_facts()
        facts['observed_behavior'] = {'status': 'reported', 'value': 'Screen froze'}
        validate_draft({'segments': [{'field': 'observed_behavior', 'text': 'Screen froze'}]}, facts)
        for segments in ([], [{'field': 'observed_behavior', 'text': 'Screen froze due to failure'}], [{'field': 'observed_behavior', 'text': 'Screen froze'}]*2):
            with self.assertRaises(ValueError):
                validate_draft({'segments': segments}, facts)

    def test_live_call_contract_and_pipeline_stages_with_scripted_client(self):
        result = extraction()
        result['facts']['observed_behavior'] = {'status': 'reported', 'value': 'Screen froze'}
        outputs = [result, {'segments': [{'field': 'observed_behavior', 'text': 'Screen froze'}]}]
        requests = []
        def create(**kwargs):
            requests.append(kwargs)
            return SimpleNamespace(output_text=json.dumps(outputs.pop(0)))
        api = SimpleNamespace(responses=SimpleNamespace(create=create))
        extracted = extract_event(api, 'test-model', 'Screen froze', {'device':'Unknown', 'lot_number':'LOT-PRIVATE-TEST'}, 'Other')
        arranged = draft_event(api, 'test-model', extracted)
        self.assertEqual(len(requests), 2)
        self.assertTrue(all(r['store'] is False for r in requests))
        self.assertEqual([r['stage'] for r in extracted['trace']], ['accept','extract','validate','route'])
        self.assertNotIn('historical', requests[1]['input'])
        self.assertNotIn('LOT-PRIVATE-TEST', requests[0]['input'])

    def test_single_answer_box_preserves_status_distinctions(self):
        self.assertEqual(answer_from_text('Unknown')['status'], 'unknown')
        self.assertEqual(answer_from_text('No')['status'], 'no')
        self.assertEqual(answer_from_text('')['status'], 'unanswered')
        self.assertEqual(answer_from_text('I am not sure whether it alarmed')['status'], 'reported')

    def test_invalid_extraction_gets_one_grounded_repair_attempt(self):
        account = 'The device unexpectedly stopped working during a procedure.'
        bad, good = extraction(), extraction()
        bad['facts']['observed_behavior'] = {'status': 'reported', 'value': 'The device stopped working.'}
        good['facts']['observed_behavior'] = {'status': 'reported', 'value': account}
        requests, outputs = [], [bad, good]
        def create(**kwargs):
            requests.append(kwargs)
            return SimpleNamespace(output_text=json.dumps(outputs.pop(0)))
        api = SimpleNamespace(responses=SimpleNamespace(create=create))
        result = extract_event(api, 'test-model', account, {'device': 'Unknown'}, 'Other')
        self.assertEqual(len(requests), 2)
        self.assertEqual(result['facts'], good['facts'])
        self.assertIn('validation_rejected', [t['stage'] for t in result['trace']])
        self.assertEqual(json.loads(requests[1]['input'])['provider_account'], account)

    def test_failed_repair_still_rejects_unsupported_facts_and_stops(self):
        bad = extraction()
        bad['facts']['patient_effect'] = {'status': 'reported', 'value': 'Invented injury.'}
        requests = []
        def create(**kwargs):
            requests.append(kwargs)
            return SimpleNamespace(output_text=json.dumps(bad))
        api = SimpleNamespace(responses=SimpleNamespace(create=create))
        with self.assertRaises(ValueError):
            extract_event(api, 'test-model', 'The screen froze.', {}, 'Other')
        self.assertEqual(len(requests), 2)

    def test_draft_schema_reserves_explicit_unknown_and_no_facts(self):
        facts = empty_facts()
        facts['observed_behavior'] = {'status': 'reported', 'value': 'Screen froze.'}
        facts['timing'] = {'status': 'unknown', 'value': 'Unknown'}
        facts['patient_effect'] = {'status': 'no', 'value': 'No'}
        schema = draft_schema(facts)['properties']['segments']
        self.assertEqual((schema['minItems'], schema['maxItems']), (3, 3))
        self.assertEqual(draft_payload(facts)['required_fields'], ['observed_behavior', 'timing', 'patient_effect'])

    def test_device_change_invalidates_results_preserves_account(self):
        state = {'event_description': 'Original account', 'concern': 'Other', 'extraction': {}, 'draft_text': 'stale', 'history_result': [], 'follow_status_timing':'Unknown'}
        confirm_device(state, {'device':'new','manufacturer':'unknown','basis':'provider'})
        self.assertEqual(state['event_description'], 'Original account')
        self.assertFalse({'extraction','draft_text','history_result','follow_status_timing'} & state.keys())

    def test_export_preserves_original_and_discloses_missing(self):
        text = render_draft({'device':'Unknown','manufacturer':'Unknown','basis':'provider'}, 'Possible patient injury', 'uncertain account', empty_facts())
        self.assertIn('uncertain account', text)
        self.assertIn('Not answered', text)
        self.assertIn('not a confirmed finding', text)
        self.assertIn('Not submitted', text)

    def test_benchmark_has_24_cases_and_penalizes_unsupported_output(self):
        self.assertEqual(len(CASES),24)
        self.assertEqual({c['group'] for c in CASES}, {'ordinary','difficult','failure'})
        result = extraction()
        result['facts']['patient_effect'] = {'status':'reported','value':'invented injury'}
        self.assertFalse(score(CASES[0],result,{'segments':[]})['task_success'])
        self.assertEqual(score(CASES[0],result,{'segments':[]})['unsupported_fields'],1)


class StreamlitProviderChecks(unittest.TestCase):
    def app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).with_name('provider_app.py'))).run(timeout=90)
        self.assertEqual(len(app.exception), 0)
        return app

    def click(self, app, label):
        next(b for b in app.button if b.label == label).click().run(timeout=90)
        self.assertEqual(len(app.exception), 0)

    def manual_intake(self, app):
        self.click(app, 'Continue')
        app.text_area(key='event_description').set_value('The device screen froze during a training setup.')
        self.click(app, 'Continue without AI')

    def test_old_cached_pipeline_module_is_refreshed(self):
        import event_pipeline
        original = event_pipeline.answer_from_text
        del event_pipeline.answer_from_text
        try:
            app = self.app()
            self.assertTrue(callable(event_pipeline.answer_from_text))
            self.assertEqual(app.session_state['step'], 1)
        finally:
            event_pipeline.answer_from_text = original

    def test_full_manual_journey_back_and_draft_edit(self):
        app = self.app()
        self.manual_intake(app)
        app.text_area(key='follow_text_observed_behavior').set_value('The device screen froze.')
        self.click(app, 'Prepare draft')
        self.assertIn('The device screen froze.', app.text_area(key='draft_text').value)
        app.text_area(key='draft_text').set_value('Provider corrected draft.').run()
        self.click(app, 'Browse report sample')
        app.selectbox(key='history_theme').set_value('All topics').run()
        self.click(app, 'Document an event')
        self.assertEqual(app.text_area(key='draft_text').value, 'Provider corrected draft.')
        self.click(app, '← Check details')
        self.assertEqual(app.text_area(key='follow_text_observed_behavior').value, 'The device screen froze.')
        self.click(app, 'Prepare draft')
        self.assertEqual(app.text_area(key='draft_text').value, 'Provider corrected draft.')

    def test_unknown_device_and_change_invalidates_but_keeps_account(self):
        app = self.app()
        self.manual_intake(app)
        self.click(app, '← Your description')
        self.click(app, '← Device details')
        app.text_input(key='manual_device').set_value('Different device')
        self.click(app, 'Continue')
        self.assertIn('screen froze', app.text_area(key='event_description').value)
        self.assertEqual(app.session_state['step'],2)
        with self.assertRaises(KeyError):
            _ = app.session_state['extraction']

    def test_company_entry_and_overview_navigation(self):
        app = self.app()
        app.text_input(key='manual_company').set_value('MEDTRONIC')
        app.text_input(key='manual_device').set_value('Provider-entered pump')
        self.click(app, 'Continue')
        self.assertEqual(app.session_state['confirmed_device']['manufacturer'], 'MEDTRONIC')
        self.assertIn('not independently verified', app.session_state['confirmed_device']['basis'])
        self.click(app, 'About this project')
        self.click(app, 'Open provider workflow')
        self.assertEqual(app.session_state['step'],2)
        self.click(app, '← Device details')
        self.assertEqual(app.text_input(key='manual_company').value, 'MEDTRONIC')

    def test_failed_ai_preserves_account_and_offers_manual_path(self):
        app = self.app()
        self.click(app,'Continue')
        account = 'The device screen froze during a training setup.'
        app.text_area(key='event_description').set_value(account)
        app.checkbox(key='event_consent').set_value(True)
        app.session_state['session_api_key'] = 'sk-scripted-test-only'
        with patch('event_pipeline.extract_event', side_effect=ValueError('Unsupported extraction rejected.')):
            self.click(app, 'Check details')
        self.assertEqual(app.session_state['step'],2)
        self.assertEqual(app.text_area(key='event_description').value,account)
        self.assertTrue(any('Unsupported extraction' in e.value for e in app.error))
        self.click(app, 'Continue without AI')
        self.assertEqual(app.session_state['step'],3)

    def test_scripted_ai_then_confirmation_and_grounded_arrangement(self):
        app = self.app()
        self.click(app,'Continue')
        account = 'The screen froze.'
        app.text_area(key='event_description').set_value(account)
        app.checkbox(key='event_consent').set_value(True)
        app.session_state['session_api_key'] = 'sk-scripted-test-only'
        result = extraction()
        result['facts']['observed_behavior'] = {'status':'reported','value':account}
        result.update(routed_questions=route_questions(result), trace=[{'stage':'extract','decision':'SCRIPTED TEST, not live'}])
        with patch('event_pipeline.extract_event', return_value=result):
            self.click(app,'Check details')
        self.assertEqual(app.session_state['step'],3)
        with patch('event_pipeline.draft_event', return_value={'segments':[{'field':'observed_behavior','text':account}]}):
            self.click(app,'Prepare draft')
        self.assertTrue(app.session_state['draft_ready'])
        self.assertIn(account,app.text_area(key='draft_text').value)

    def test_company_report_filter_and_no_match(self):
        app = self.app()
        self.click(app, 'Browse report sample')
        app.text_input(key='history_company').set_value('MEDTRONIC')
        self.click(app, 'Search reports')
        rows = app.session_state['history_result']
        self.assertGreater(len(rows), 0)
        self.assertTrue(all('medtronic' in r['manufacturer'].casefold() for r in rows))
        app.text_input(key='history_company').set_value('Fictional company zzzxyy')
        self.click(app, 'Search reports')
        self.assertEqual(app.session_state['history_result'], [])
        self.assertTrue(any('No matching reports in this sample' in e.value for e in app.info))

    def test_permission_required_and_pending_description_survives_manual_choice(self):
        app = self.app()
        self.click(app, 'Continue')
        account = 'Newly entered description, not committed by a prior rerun.'
        app.text_area(key='event_description').set_value(account)
        with patch('event_pipeline.extract_event') as extract:
            self.click(app, 'Check details')
            extract.assert_not_called()
        self.assertEqual(app.session_state['step'], 2)
        self.assertEqual(app.text_area(key='event_description').value, account)
        self.click(app, 'Continue without AI')
        self.assertEqual(app.session_state['event_description'], account)
        self.assertEqual(app.session_state['step'], 3)

    def test_failed_automatic_arrangement_keeps_factual_draft(self):
        app = self.app()
        self.manual_intake(app)
        app.text_area(key='follow_text_observed_behavior').set_value('Screen froze.')
        app.session_state['draft_mode'] = 'AI extraction with provider review'
        app.session_state['event_consent'] = True
        with patch('event_pipeline.draft_event', side_effect=ValueError('Unsupported wording rejected.')):
            self.click(app, 'Prepare draft')
        self.assertEqual(app.session_state['step'], 4)
        self.assertFalse(app.session_state['draft_ready'])
        self.assertIn('Screen froze.', app.text_area(key='draft_text').value)
        self.assertTrue(any('AI wording was not used' in e.value for e in app.warning))


if __name__ == '__main__':
    unittest.main()
