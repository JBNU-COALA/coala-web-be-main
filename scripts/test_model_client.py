"""Keep provider routing and outage behavior consistent for recurring workers."""
import io
import json
import unittest
import urllib.error
from unittest.mock import patch

import maintenance_common as common


class ModelClientTests(unittest.TestCase):
    def tearDown(self):
        common.STOP.clear()

    def test_jpu_default_and_persisted_alias_use_the_available_model(self):
        result = {'choices': [{'finish_reason': 'stop', 'message': {'content': '{"ok":true}'}}]}
        for provider in ('jpu', 'deepseek'):
            with self.subTest(provider=provider), patch.dict('os.environ', {'JPU_API_KEY': 'fixture'}, clear=True), \
                    patch.object(common.urllib.request, 'urlopen', return_value=io.BytesIO(json.dumps(result).encode())) as send:
                data, model, _ = common.call_model('Return JSON.', {}, provider, tokens=256, timeout=240)
                request = send.call_args.args[0]
                self.assertEqual('https://share.jedutools.io/v1/llm/chat/completions', request.full_url)
                self.assertEqual('auto', model)
                self.assertEqual(model, json.loads(request.data)['model'])
                self.assertEqual({'ok': True}, data)
                self.assertEqual(240, send.call_args.kwargs['timeout'])

    def test_model_override_does_not_change_the_provider(self):
        with patch.dict('os.environ', {'HERMES_DISCOVERY_MODEL': 'configured-jpu-model'}):
            self.assertEqual('configured-jpu-model', common.model_name('jpu'))
            self.assertEqual('gpt-6.2-sol', common.model_name('openai'))
            with self.assertRaisesRegex(ValueError, 'Unsupported provider'):
                common.model_name('unknown')

    def test_auto_receipt_records_the_model_selected_by_jpu(self):
        response = {'model': 'qwen3.8-27b', 'choices': [{'finish_reason': 'stop', 'message': {'content': '{}'}}]}
        with patch.dict('os.environ', {'JPU_API_KEY': 'fixture'}, clear=True), \
                patch.object(common.urllib.request, 'urlopen', return_value=io.BytesIO(json.dumps(response).encode())) as send:
            _, model, _ = common.call_model('Return JSON.', {}, 'jpu')
            self.assertEqual('auto', json.loads(send.call_args.args[0].data)['model'])
            self.assertEqual('qwen3.8-27b', model)

    def test_openai_budget_error_stops_the_run_without_returning_response_body(self):
        error = urllib.error.HTTPError('http://proxy', 429, 'Rejected', {}, io.BytesIO(b'budget exhausted: private detail'))
        with patch.dict('os.environ', {'HERMES_API_SERVER_KEY': 'fixture'}), \
                patch.object(common.urllib.request, 'urlopen', side_effect=error):
            with self.assertRaisesRegex(ValueError, '^Model HTTP 429$'):
                common.call_model('Return JSON.', {}, 'openai')
        self.assertTrue(common.STOP.is_set())

    def test_incomplete_response_never_becomes_a_published_record(self):
        for content, finish, message in [('', 'stop', 'Empty'), ('{}', 'length', 'Incomplete')]:
            response = {'choices': [{'finish_reason': finish, 'message': {'content': content}}]}
            with self.subTest(finish=finish), patch.dict('os.environ', {'JPU_API_KEY': 'fixture'}), \
                    patch.object(common.urllib.request, 'urlopen', return_value=io.BytesIO(json.dumps(response).encode())):
                with self.assertRaisesRegex(ValueError, message):
                    common.call_model('Return JSON.', {}, 'jpu')
