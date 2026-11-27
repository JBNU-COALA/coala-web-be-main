"""Private execution adapter; run beside, never inside, a challenge container."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Bridge(BaseHTTPRequestHandler):
    key: bytes
    challenges: dict
    engine: object
    db: object
    auth: object
    flags: object
    nonces: dict[str, float] = {}
    guard = threading.Lock()

    def log_message(self, *_args):
        pass

    def reply(self, status, data, binary=False):
        body = data if binary else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/octet-stream" if binary else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(404, {"error": "not found"})

    def authorize(self, body):
        stamp = self.headers.get("X-Coala-Time", "")
        nonce = self.headers.get("X-Coala-Nonce", "")
        signature = self.headers.get("X-Coala-Signature", "")
        try:
            if abs(time.time() - int(stamp)) > 30 or not (16 <= len(nonce) <= 80):
                return False
        except ValueError:
            return False
        expected = hmac.new(self.key, (stamp + "\n" + nonce + "\n").encode() + body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature):
            return False
        with self.guard:
            now = time.time()
            cls = type(self)
            cls.nonces = {value: expiry for value, expiry in cls.nonces.items() if expiry > now}
            if nonce in cls.nonces or len(cls.nonces) >= 10000:
                return False
            cls.nonces[nonce] = now + 65
        return True

    def participant(self, external_id):
        if not isinstance(external_id, int) or isinstance(external_id, bool) or external_id <= 0:
            raise ValueError("invalid user")
        with self.guard:
            with self.db.connect() as connection:
                row = connection.execute("SELECT user_id FROM coala_runtime_users WHERE external_id = ?", (external_id,)).fetchone()
            if row:
                return row["user_id"]
            internal_id = self.auth.register("c_" + secrets.token_hex(12), secrets.token_urlsafe(48))
            with self.db.connect() as connection:
                connection.execute("INSERT INTO coala_runtime_users(external_id, user_id) VALUES (?, ?)", (external_id, internal_id))
            return internal_id

    def public_instance(self, row):
        dry = row["host"] == "dry-run"
        url = None if dry else (f"nc {row['host']} {row['port']}" if row["kind"] == "tcp" else f"http://{row['host']}:{row['port']}/")
        return {key: row[key] for key in ("id", "challenge_id", "host", "port", "kind", "expires_at")} | {"url": url, "dry_run": dry}

    def do_POST(self):
        if self.path != "/coala/runtime":
            return self.reply(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                return self.reply(400, {"error": "invalid body"})
            body = self.rfile.read(length)
            if not self.authorize(body):
                return self.reply(403, {"error": "invalid signature"})
            request = json.loads(body)
            if request.get("operation") == "health":
                return self.reply(200, {"ok": True, "dry_run": getattr(self.engine, "docker", None) is None, "challenges": len(self.challenges)})
            challenge = self.challenges.get(request.get("challengeId"))
            if challenge is None:
                return self.reply(404, {"error": "challenge not found"})
            operation = request.get("operation")
            if operation == "file":
                name = request.get("name")
                if name not in challenge.files:
                    raise ValueError("undeclared file")
                target = (challenge.path / name).resolve()
                if not target.is_relative_to(challenge.path.resolve()) or not target.is_file() or target.stat().st_size > 52428800:
                    raise ValueError("invalid file")
                return self.reply(200, target.read_bytes(), binary=True)
            user_id = self.participant(request.get("userId"))
            if not challenge.is_dynamic:
                raise ValueError("not a dynamic challenge")
            if operation == "launch":
                return self.reply(200, {"instance": self.public_instance(self.engine.launch(user_id, challenge))})
            if operation == "stop":
                row = self.db.get_active_instance(user_id, challenge.id)
                if row:
                    self.engine.stop(row["id"])
                return self.reply(200, {"ok": True})
            if operation == "verify":
                flag = request.get("flag")
                if not isinstance(flag, str) or not 0 < len(flag) <= 4096:
                    raise ValueError("invalid submission")
                # Reuse the engine's grader; the Coala server never derives dynamic answers.
                return self.reply(200, {"correct": self.flags.check_dynamic(user_id, challenge, flag)})
            raise ValueError("invalid operation")
        except (ValueError, TypeError, KeyError):
            self.reply(400, {"error": "invalid request"})
        except Exception:
            self.reply(503, {"error": "runtime unavailable"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8012)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    key = os.environ.get("CTF_RUNTIME_KEY", "")
    secret = os.environ.get("CTF_SECRET", "")
    if len(key) < 32 or len(secret) < 32:
        parser.error("CTF_RUNTIME_KEY and CTF_SECRET must each contain at least 32 private characters")
    sys.path.insert(0, str(args.source.resolve()))
    from ctfplat import auth, challenges, db, flags, orchestrator
    args.database.parent.mkdir(parents=True, exist_ok=True)
    db.DB_PATH = args.database.resolve()
    db.init()
    with db.connect() as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS coala_runtime_users(external_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL UNIQUE REFERENCES users(id))")
    if args.dry_run:
        orchestrator.DOCKER = None
    Bridge.key = key.encode()
    Bridge.challenges = challenges.load_all()
    Bridge.engine = orchestrator.Orchestrator()
    Bridge.db, Bridge.auth, Bridge.flags = db, auth, flags
    Bridge.engine.start_cleanup_thread()
    ThreadingHTTPServer((args.host, args.port), Bridge).serve_forever()


if __name__ == "__main__":
    main()
