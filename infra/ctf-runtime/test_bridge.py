import hashlib
import hmac
import io
import json
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from coala_bridge import Bridge


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.handler = object.__new__(Bridge)
        self.handler.key = b"test-only-runtime-key-at-least-32-characters"
        Bridge.nonces = {}
        self.handler.reply = Mock()
        self.handler.engine = Mock()
        self.handler.participant = Mock(return_value=42)
        self.handler.flags = Mock()

    def signed(self, payload, nonce="test-only-nonce-123456", stamp=None):
        body = json.dumps(payload).encode()
        stamp = str(int(time.time()) if stamp is None else stamp)
        signature = hmac.new(self.handler.key, (stamp + "\n" + nonce + "\n").encode() + body, hashlib.sha256).hexdigest()
        self.handler.headers = {"X-Coala-Time": stamp, "X-Coala-Nonce": nonce, "X-Coala-Signature": signature, "Content-Length": str(len(body))}
        self.handler.path = "/coala/runtime"
        self.handler.rfile = io.BytesIO(body)
        return body

    def test_valid_signature_replay_expiry_and_tampering(self):
        body = self.signed({"operation": "launch"})
        self.assertTrue(self.handler.authorize(body))
        self.assertFalse(self.handler.authorize(body))
        body = self.signed({}, nonce="another-test-nonce-1234", stamp=int(time.time()) - 31)
        self.assertFalse(self.handler.authorize(body))
        body = self.signed({}, nonce="third-test-nonce-123456")
        self.assertFalse(self.handler.authorize(body + b" "))

    def test_public_instances_never_expose_answer_container_or_internal_user(self):
        row = {"id": "one", "challenge_id": "web-test", "host": "dry-run", "port": 0, "kind": "http", "expires_at": "2099-01-01 00:00:00", "flag": "private", "container_id": "private", "user_id": 42}
        result = self.handler.public_instance(row)
        self.assertIsNone(result["url"])
        self.assertTrue(result["dry_run"])
        self.assertFalse({"flag", "container_id", "user_id"} & result.keys())

    def test_reuses_engine_grader_instead_of_implementing_dynamic_answers(self):
        challenge = SimpleNamespace(id="web-test", is_dynamic=True)
        self.handler.challenges = {challenge.id: challenge}
        self.handler.flags.check_dynamic.return_value = True
        self.signed({"operation": "verify", "challengeId": challenge.id, "userId": 7, "flag": "test-only"})
        self.handler.do_POST()
        self.handler.flags.check_dynamic.assert_called_once_with(42, challenge, "test-only")
        self.handler.reply.assert_called_once_with(200, {"correct": True})

    def test_files_must_be_declared_and_stay_inside_challenge(self):
        with tempfile.TemporaryDirectory() as directory:
            challenge = SimpleNamespace(path=Path(directory), files=["../outside.txt"])
            self.handler.challenges = {"test": challenge}
            self.signed({"operation": "file", "challengeId": "test", "name": "../outside.txt"})
            self.handler.do_POST()
            self.handler.reply.assert_called_once_with(400, {"error": "invalid request"})
            self.handler.engine.assert_not_called()

    def test_missing_or_invalid_signatures_do_not_reach_engine(self):
        self.handler.headers = {"Content-Length": "2"}
        self.handler.path = "/coala/runtime"
        self.handler.rfile = io.BytesIO(b"{}")
        self.handler.do_POST()
        self.handler.reply.assert_called_once_with(403, {"error": "invalid signature"})
        self.handler.participant.assert_not_called()
    def test_health_requires_signature_and_returns_no_runtime_secrets(self):
        self.handler.challenges = {"test": object()}
        self.handler.engine.docker = None
        self.signed({"operation": "health"})
        self.handler.do_POST()
        self.handler.reply.assert_called_once_with(200, {"ok": True, "dry_run": True, "challenges": 1})
        self.handler.participant.assert_not_called()

    def test_errors_return_no_traceback_or_private_diagnostics(self):
        challenge = SimpleNamespace(id="web-test", is_dynamic=True)
        self.handler.challenges = {challenge.id: challenge}
        self.handler.engine.launch.side_effect = RuntimeError("private-diagnostic")
        self.signed({"operation": "launch", "challengeId": challenge.id, "userId": 7})
        self.handler.do_POST()
        self.handler.reply.assert_called_once_with(503, {"error": "runtime unavailable"})


if __name__ == "__main__":
    unittest.main()
