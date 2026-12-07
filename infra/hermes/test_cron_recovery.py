"""Verify the JPU cron retry policy in the pinned Hermes runtime."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, '/opt/hermes')
from agent.turn_recovery import _coala_arm_cron_fallback, compute_error_backoff


RELAY_URL = 'https://share.jedutools.io/v1/llm'
TRANSIENT_400 = {'error': {'type': 'server_error', 'code': 'invalid_upstream_error'}}


class CronRecoveryTests(unittest.TestCase):
    def retry(self, status, body=None, *, url=RELAY_URL, platform='cron', attempt=1, headers=None):
        error = SimpleNamespace(status_code=status, body=body, response=SimpleNamespace(headers=headers or {}))
        with patch('agent.retry_utils.jittered_backoff',
                   side_effect=lambda count, *, base_delay, max_delay: min(base_delay * 2 ** (count - 1), max_delay)):
            with self.assertLogs('agent.conversation_loop', level='WARNING') as logs:
                delay = compute_error_backoff(
                    Mock(platform=platform, log_prefix='cron:test ', _client_log_context=lambda: ''),
                    error, retry_count=attempt, max_retries=3, is_rate_limited=False,
                    is_zai_coding_overload=False, base_url=url, model='auto',
                )
        return delay, '\n'.join(logs.output)

    def test_transient_relay_errors_back_off_and_log_a_reason(self):
        for status, body, reason in (
            (400, TRANSIENT_400, 'server_error/invalid_upstream_error'),
            (503, None, 'service_unavailable'),
        ):
            with self.subTest(status=status):
                delay, log = self.retry(status, body, attempt=2)
                self.assertEqual(delay, 10.0)
                self.assertIn(f'status={status} reason={reason} attempt=2/3 wait_seconds=10.0', log)

    def test_honors_relay_retry_after(self):
        delay, log = self.retry(503, headers={'Retry-After': '13'})
        self.assertEqual(delay, 13)
        self.assertIn('retry_after=13', log)

    def test_does_not_add_backoff_to_unrelated_errors_or_routes(self):
        for status, body, kwargs in (
            (400, {'error': {'type': 'invalid_request_error', 'code': 'invalid_upstream_error'}}, {}),
            (400, TRANSIENT_400, {'url': 'https://example.invalid/v1/llm'}),
            (503, None, {'platform': 'api_server'}),
        ):
            with self.subTest(status=status, kwargs=kwargs):
                delay, log = self.retry(status, body, **kwargs)
                self.assertEqual(delay, 2.0)
                self.assertNotIn('JPUShare cron retry', log)

    def test_retry_log_omits_raw_provider_details(self):
        body = {'error': {**TRANSIENT_400['error'], 'message': 'fixture-only sensitive detail'}}
        _, log = self.retry(400, body)
        self.assertIn('invalid_upstream_error', log)
        self.assertNotIn('fixture-only', log)

    def test_auto_cron_uses_only_the_configured_fallback_model(self):
        for status, body, reason in (
            (400, TRANSIENT_400, 'server_error'),
            (503, None, 'overloaded'),
        ):
            with self.subTest(status=status):
                agent = SimpleNamespace(platform='cron', _fallback_chain=[], log_prefix='cron:test ')
                error = SimpleNamespace(status_code=status, body=body)
                classified = SimpleNamespace(retryable=True, reason=SimpleNamespace(value=reason))

                def configure(target, chain):
                    target._fallback_chain = chain

                with patch('agent.agent_init_fallback._init_fallback_chain', side_effect=configure) as initialize:
                    with self.assertLogs('agent.conversation_loop', level='WARNING') as logs:
                        _coala_arm_cron_fallback(agent, RELAY_URL, 'auto', error, classified)
                        _coala_arm_cron_fallback(agent, RELAY_URL, 'auto', error, classified)
                initialize.assert_called_once_with(agent, [{'provider':'custom:jpushare', 'model':'deepseek-v4-flash'}])
                self.assertIn('from_model=auto to_model=deepseek-v4-flash', '\n'.join(logs.output))

    def test_other_models_jobs_and_client_errors_do_not_fallback(self):
        cases = (
            ('cron', 'deepseek-v4-flash', 503, None, True, 'overloaded'),
            ('api_server', 'auto', 503, None, True, 'overloaded'),
            ('cron', 'auto', 400, {'error': {'code': 'invalid_request'}}, False, 'format_error'),
        )
        with patch('agent.agent_init_fallback._init_fallback_chain') as initialize:
            for platform, model, status, body, retryable, reason in cases:
                with self.subTest(platform=platform, model=model, status=status):
                    agent = SimpleNamespace(platform=platform, _fallback_chain=[])
                    error = SimpleNamespace(status_code=status, body=body)
                    classified = SimpleNamespace(retryable=retryable, reason=SimpleNamespace(value=reason))
                    _coala_arm_cron_fallback(agent, RELAY_URL, model, error, classified)
        initialize.assert_not_called()


if __name__ == '__main__':
    unittest.main()
