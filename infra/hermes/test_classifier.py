"""Exercise the actual patched Hermes classifier without a network/model request."""
import importlib.util
from pathlib import Path
import sys
import unittest

path = Path(sys.argv.pop(1))
spec = importlib.util.spec_from_file_location('hermes_classifier_under_test', path)
classifier = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = classifier
spec.loader.exec_module(classifier)


class RelayClassificationTest(unittest.TestCase):
    def classify(self, body, base_url='https://share.jedutools.io/v1/llm'):
        context = classifier._Ctx(RuntimeError('model service returned an invalid error response'),
                                  400, body, 'model service returned an invalid error response',
                                  'custom', 'deepseek-v4-flash', 0, 200000, 1, base_url)
        return classifier.ClassifiedError(**classifier._classify_400(context))

    def test_known_relay_server_failure_is_retryable(self):
        error = {'type': 'server_error', 'code': 'invalid_upstream_error', 'message': 'invalid upstream response'}
        for body in [error, {'error': error}]:
            with self.subTest(body=body):
                verdict = self.classify(body)
                self.assertEqual(verdict.reason, classifier.FailoverReason.server_error)
                self.assertTrue(verdict.retryable)

    def test_other_routes_and_request_errors_keep_original_handling(self):
        cases = [
            ({'error': {'type': 'invalid_request_error', 'code': 'invalid_upstream_error'}}, 'https://share.jedutools.io/v1/llm'),
            ({'error': {'type': 'server_error', 'code': 'invalid_request'}}, 'https://share.jedutools.io/v1/llm'),
            ({'error': {'type': 'server_error', 'code': 'invalid_upstream_error'}}, 'https://example.invalid/v1'),
            ({}, 'https://share.jedutools.io/v1/llm'),
        ]
        for body, url in cases:
            with self.subTest(body=body, url=url):
                verdict = self.classify(body, url)
                self.assertEqual(verdict.reason, classifier.FailoverReason.format_error)
                self.assertFalse(verdict.retryable)


if __name__ == '__main__':
    unittest.main()
