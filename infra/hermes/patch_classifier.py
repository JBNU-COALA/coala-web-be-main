"""Apply COALA's JPU relay classification and cron recovery policy to pinned Hermes."""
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


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Pinned Hermes retry code changed; review compatibility patch')
    return source.replace(before, after, 1)


CRON_OUTAGE_HELPER = '''

def _coala_cron_relay_outage(agent, base_url, error):
    if getattr(agent, "platform", "") != "cron" or str(base_url).rstrip("/") != "https://share.jedutools.io/v1/llm":
        return None
    status = getattr(error, "status_code", None)
    if status == 503:
        return "service_unavailable"
    body = getattr(error, "body", None)
    relay_error = body.get("error", body) if isinstance(body, dict) else None
    if (status == 400 and isinstance(relay_error, dict)
            and relay_error.get("type") == "server_error"
            and relay_error.get("code") == "invalid_upstream_error"):
        return "server_error/invalid_upstream_error"
    return None


def _coala_arm_cron_fallback(agent, base_url, model, error, classified):
    if (model != "auto" or getattr(agent, "_fallback_chain", None) or not classified.retryable
            or classified.reason.value not in ("server_error", "overloaded")):
        return
    outage = _coala_cron_relay_outage(agent, base_url, error)
    if not outage:
        return

    from agent.agent_init_fallback import _init_fallback_chain

    fallback = {"provider": "custom:jpushare", "model": "deepseek-v4-flash"}
    _init_fallback_chain(agent, [fallback])
    logger.warning(
        "%sJPUShare cron model fallback selected: status=%s reason=%s from_model=auto to_model=%s",
        agent.log_prefix, error.status_code, outage, fallback["model"],
    )
'''


def patch_recovery(source):
    if CRON_OUTAGE_HELPER in source:
        return source
    logger = 'logger = logging.getLogger("agent.conversation_loop")\n'
    source = replace_once(source, logger, logger + CRON_OUTAGE_HELPER)
    source = replace_once(
        source,
        '    wait_time = _retry_after if _retry_after is not None else jittered_backoff(retry_count, base_delay=2.0, max_delay=60.0)\n',
        '''    _coala_outage = _coala_cron_relay_outage(agent, base_url, api_error)
    _base_delay = 5.0 if _coala_outage else 2.0
    wait_time = _retry_after if _retry_after is not None else jittered_backoff(
        retry_count, base_delay=_base_delay, max_delay=60.0,
    )
''',
    )
    source = replace_once(
        source,
        '''    logger.warning(
        "Retrying API call in %ss (attempt %s/%s) %s policy=%s error=%s",
        wait_time, retry_count, max_retries, agent._client_log_context(),
        _backoff_policy or "default", api_error,
    )
    return wait_time
''',
        '''    if _coala_outage:
        logger.warning(
            "%sJPUShare cron retry: status=%s reason=%s attempt=%s/%s wait_seconds=%.1f retry_after=%s",
            agent.log_prefix, api_error.status_code, _coala_outage, retry_count, max_retries,
            wait_time, _retry_after,
        )
    else:
        logger.warning(
            "Retrying API call in %ss (attempt %s/%s) %s policy=%s error=%s",
            wait_time, retry_count, max_retries, agent._client_log_context(),
            _backoff_policy or "default", api_error,
        )
    return wait_time
''',
    )
    return replace_once(
        source,
        '''    _final_summary = agent._summarize_api_error(api_error)
    _billing_guidance = ""
''',
        '''    _final_summary = agent._summarize_api_error(api_error)
    _coala_outage = _coala_cron_relay_outage(agent, base_url, api_error)
    if _coala_outage and classified.retryable and classified.reason.value in ("server_error", "overloaded"):
        _final_summary = (
            f"JPUShare HTTP {api_error.status_code} ({_coala_outage}); "
            "model retry budget exhausted"
        )
    _billing_guidance = ""
''',
    )


def patch_retry_handler(source):
    hook = '        _coala_arm_cron_fallback(agent, _base, _model, api_error, classified)\n'
    if hook in source:
        return source
    source = replace_once(
        source,
        'from agent.turn_recovery import (\n',
        'from agent.turn_recovery import (\n    _coala_arm_cron_fallback,\n',
    )
    before = '''        if agent._has_pending_fallback():
            agent._buffer_diagnostic_status(f"⚠️ Max retries ({max_retries}) exhausted — trying fallback...")
'''
    return replace_once(source, before, hook + before)


if __name__ == '__main__':
    target = Path(sys.argv[1])
    target.write_text(patch(target.read_text(encoding='utf-8')), encoding='utf-8')
    if len(sys.argv) > 2:
        target = Path(sys.argv[2])
        target.write_text(patch_recovery(target.read_text(encoding='utf-8')), encoding='utf-8')
    if len(sys.argv) > 3:
        target = Path(sys.argv[3])
        target.write_text(patch_retry_handler(target.read_text(encoding='utf-8')), encoding='utf-8')
