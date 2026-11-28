"""Private Responses gateway with bounded inline images and a durable prepaid campaign cap.

Unknown/failed calls retain their reservation, including across process restarts.
No prompts, response bodies, or credentials are written to the ledger/log.
"""
import hmac
import base64
import io
import json
import os
import sqlite3
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image

MODEL = "gpt-6.2-sol"
MAX_BODY = 12_000_000
MAX_OUTPUT = 16384


class Ledger:
    def __init__(self, path, limit):
        self.path, self.limit = str(path), limit
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, at REAL, cost REAL, state TEXT, input_tokens INTEGER, output_tokens INTEGER)")

    def reserve(self, amount):
        with sqlite3.connect(self.path, timeout=30) as db:
            db.execute("BEGIN IMMEDIATE")
            used = db.execute("SELECT coalesce(sum(cost),0) FROM calls").fetchone()[0]
            if used + amount > self.limit:
                raise ValueError("Campaign budget exhausted")
            return db.execute("INSERT INTO calls(at,cost,state) VALUES(?,?,'reserved')", (time.time(), amount)).lastrowid

    def settle(self, call_id, usage):
        # Ignore cache discounts; conservative Standard pricing: $2/$10 per million tokens.
        inputs, outputs = int(usage["input_tokens"]), int(usage["output_tokens"])
        if inputs < 0 or outputs < 0:
            return
        input_rate, output_rate = (4, 15) if inputs > 272_000 else (2, 10)
        cost = (inputs * input_rate + outputs * output_rate) / 1_000_000
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE calls SET cost=?,state='completed',input_tokens=?,output_tokens=? WHERE id=?",
                       (cost, inputs, outputs, call_id))

    def status(self):
        with sqlite3.connect(self.path) as db:
            count, cost, pending = db.execute("SELECT count(*),coalesce(sum(cost),0),sum(state='reserved') FROM calls").fetchone()
        return dict(requests=count, charged_or_reserved_usd=round(cost, 6), unresolved_requests=pending or 0, limit_usd=self.limit)


def prepare(body):
    if body.get("model") != MODEL:
        raise ValueError("Only the campaign model is allowed")
    if any(t.get("type") != "function" for t in body.get("tools", [])):
        raise ValueError("Only local function tools are allowed")
    image_bytes, images = 0, 0
    def inspect(value):
        nonlocal image_bytes, images
        if isinstance(value, dict):
            if value.get("type") in ("input_file", "image_url", "file"):
                raise ValueError("File inputs are not allowed")
            if value.get("type") == "input_image":
                url = value.get("image_url", "")
                if not url.startswith(('data:image/jpeg;base64,', 'data:image/png;base64,')):
                    raise ValueError("Only validated inline JPEG/PNG images are allowed")
                encoded = url.split(',', 1)[1]
                raw = base64.b64decode(encoded, validate=True)
                if len(raw) > 2_000_000:
                    raise ValueError("Image is too large")
                with Image.open(io.BytesIO(raw)) as image:
                    if image.format not in ('JPEG','PNG') or max(image.size) > 2048 or min(image.size) < 1:
                        raise ValueError("Image dimensions exceed the budgeted limit")
                    image.verify()
                images += 1
                image_bytes += len(encoded)
                if images > 4:
                    raise ValueError("At most four inline images per request")
            for child in value.values():
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)
    inspect(body)
    if any(body.get(k) for k in ("previous_response_id", "conversation", "background")):
        raise ValueError("External conversation state is not allowed")
    body["store"] = False
    body["service_tier"] = "default"
    body["max_output_tokens"] = min(int(body.get("max_output_tokens") or MAX_OUTPUT), MAX_OUTPUT)
    payload = json.dumps(body, ensure_ascii=False).encode()
    if len(payload) > MAX_BODY:
        raise ValueError("Request exceeds campaign context limit; split the task")
    text_bytes = len(payload) - image_bytes
    if text_bytes > 1_000_000:
        raise ValueError("Text context exceeds campaign limit")
    # UTF-8 bytes upper-bound text tokens, with room for protocol overhead.
    # Reserve at long-context rates even when the actual request uses the cheaper tier.
    # Up to 2048x2048 pixels per image, with a deliberately generous 64K-token reservation.
    reserve = ((text_bytes + 20_000 + images * 64_000) * 4 + MAX_OUTPUT * 15) / 1_000_000
    return payload, reserve


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, code, data, content_type="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def authenticated(self):
        return hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + os.environ["PROXY_TOKEN"])

    def do_GET(self):
        if self.path == "/health":
            return self.reply(200, {"ok": True})
        if not self.authenticated():
            return self.reply(401, {"error": {"message": "Unauthorized"}})
        if self.path == "/v1/models":
            return self.reply(200, {"object": "list", "data": [{"id": MODEL, "object": "model"}]})
        if self.path == "/budget":
            return self.reply(200, self.server.ledger.status())
        return self.reply(404, {})

    def do_POST(self):
        streaming = False
        if not self.authenticated():
            return self.reply(401, {"error": {"message": "Unauthorized"}})
        if self.path != "/v1/responses":
            return self.reply(404, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BODY:
                raise ValueError("Request body exceeds campaign limit")
            payload, reservation = prepare(json.loads(self.rfile.read(size)))
            call_id = self.server.ledger.reserve(reservation)
        except (ValueError, TypeError, KeyError) as error:
            return self.reply(400, {"error": {"message": str(error)}})
        try:
            req = urllib.request.Request("https://api.openai.com/v1/responses", data=payload,
                headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=180) as response:
                content_type = response.headers.get("Content-Type", "application/json")
                if "text/event-stream" in content_type:
                    # Forward progress immediately: Hermes uses stream activity to detect stalls.
                    self.send_response(200)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    streaming = True
                    connected, size = True, 0
                    for line in response:
                        size += len(line)
                        if size > 20_000_000:
                            raise ValueError("Upstream response too large")
                        if line.startswith(b"data: ") and line[6:].strip() != b"[DONE]":
                            event = json.loads(line[6:])
                            usage = event.get("response", {}).get("usage")
                            if usage:
                                self.server.ledger.settle(call_id, usage)
                        if connected:
                            try:
                                self.wfile.write(line)
                                self.wfile.flush()
                            except (BrokenPipeError, ConnectionResetError):
                                connected = False
                    return
                data = response.read(20_000_001)
            if len(data) > 20_000_000:
                raise ValueError("Upstream response too large")
            usage = json.loads(data).get("usage")
            if usage:
                self.server.ledger.settle(call_id, usage)
            self.reply(200, data, content_type)
        except urllib.error.HTTPError as error:
            # Keep reservation: upstream errors can follow billable execution.
            self.reply(error.code, {"error": {"message": "Upstream request failed", "status": error.code}})
        except Exception:
            if not streaming:
                self.reply(502, {"error": {"message": "Upstream request did not complete; reservation retained"}})


if __name__ == "__main__":
    if not os.environ.get("OPENAI_API_KEY") or not os.environ.get("PROXY_TOKEN"):
        raise SystemExit("OPENAI_API_KEY and PROXY_TOKEN are required")
    path = Path(os.environ.get("BUDGET_DB", "/state/budget.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("0.0.0.0", 8090), Handler)
    server.ledger = Ledger(path, float(os.environ.get("CAMPAIGN_BUDGET_USD", "100")))
    server.serve_forever()
