import tempfile
import unittest
import http.client
import io
import json
import base64
from PIL import Image
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from openai_budget_proxy import Handler, Ledger, prepare


class BudgetTests(unittest.TestCase):
    def test_reservation_survives_restart_and_prevents_overspend(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'budget.db'
            Ledger(path, 1).reserve(.7)
            with self.assertRaises(ValueError):
                Ledger(path, 1).reserve(.4)

    def test_usage_settlement_releases_unused_reservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / 'budget.db', 1)
            call = ledger.reserve(.7)
            ledger.settle(call, {'input_tokens': 1000, 'output_tokens': 1000})
            self.assertAlmostEqual(ledger.status()['charged_or_reserved_usd'], .012)

    def test_hidden_state_paid_tools_and_media_are_rejected(self):
        for extra in [{'previous_response_id': 'resp_1'}, {'tools': [{'type': 'web_search'}]},
                      {'input': [{'content': [{'type': 'input_image', 'image_url': 'https://example.com'}]}]}]:
            with self.assertRaises(ValueError):
                prepare({'model': 'gpt-6.2-sol', **extra})

    def test_bounded_inline_image_is_budgeted_but_large_dimensions_are_rejected(self):
        def request(width):
            buffer = io.BytesIO()
            Image.new('RGB', (width, 100)).save(buffer, 'PNG')
            return {'model':'gpt-6.2-sol','input':[{'role':'user','content':[{'type':'input_image',
                    'image_url':'data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode()}]}]}
        _, text_reservation = prepare({'model':'gpt-6.2-sol','input':'hello'})
        _, image_reservation = prepare(request(500))
        self.assertGreater(image_reservation, text_reservation + .25)
        with self.assertRaises(ValueError):
            prepare(request(2049))

    def test_streaming_response_is_forwarded_and_usage_is_settled(self):
        class Response(io.BytesIO):
            headers = {'Content-Type': 'text/event-stream'}
        events = b'data: {"type":"response.created"}\n\ndata: {"type":"response.completed","response":{"usage":{"input_tokens":1000,"output_tokens":1000}}}\n\n'
        with tempfile.TemporaryDirectory() as tmp:
            server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
            server.ledger = Ledger(Path(tmp) / 'budget.db', 1)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch.dict('os.environ', {'PROXY_TOKEN': 'internal-test', 'OPENAI_API_KEY': 'test-only'}), \
                        patch('openai_budget_proxy.urllib.request.urlopen', return_value=Response(events)):
                    connection = http.client.HTTPConnection('127.0.0.1', server.server_port)
                    connection.request('POST', '/v1/responses', json.dumps({'model': 'gpt-6.2-sol', 'input': 'hello', 'stream': True}),
                                       {'Authorization': 'Bearer internal-test'})
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.read(), events)
                    self.assertAlmostEqual(server.ledger.status()['charged_or_reserved_usd'], .012)
                    connection.close()
            finally:
                server.shutdown()
                server.server_close()


if __name__ == '__main__':
    unittest.main()
