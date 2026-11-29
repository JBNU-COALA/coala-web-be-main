"""Apply the narrowly scoped JPU relay compatibility fix to the pinned Hermes image."""
from pathlib import Path
import sys


MARKER = '    msg, code = c.msg, c.code\n'
PATCH = '''    # COALA: this relay wraps an upstream server failure in HTTP 400.
    # Keep Hermes' existing bounded server-error backoff; ordinary 4xx still fail fast.
    relay_error = c.body.get("error", c.body) if isinstance(c.body, dict) else None
    if (c.base_url.rstrip("/") == "https://share.jedutools.io/v1/llm"
            and c.code == "invalid_upstream_error"
            and isinstance(relay_error, dict)
            and relay_error.get("type") == "server_error"):
        return _V_SERVER_ERROR
'''


def patch(source):
    start = source.index('def _classify_400(c: _Ctx) -> Verdict:')
    end = source.index('\ndef ', start + 1)
    block = source[start:end]
    if PATCH in block:
        return source
    if block.count(MARKER) != 1:
        raise ValueError('Pinned Hermes classifier changed; review compatibility patch')
    return source[:start] + block.replace(MARKER, MARKER + PATCH, 1) + source[end:]


if __name__ == '__main__':
    target = Path(sys.argv[1])
    target.write_text(patch(target.read_text(encoding='utf-8')), encoding='utf-8')
