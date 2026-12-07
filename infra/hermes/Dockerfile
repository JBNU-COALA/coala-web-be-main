FROM nousresearch/hermes-agent@sha256:ef0650d523ee1b5ab32c779acabc446d9936869a9932591553688a62bcf0c42f
# Package scheduled helper code with the image, separate from durable Hermes state.
COPY scripts/*.py /opt/coala/scripts/
COPY infra/hermes/patch_classifier.py infra/hermes/test_classifier.py /opt/coala/
COPY infra/hermes/test_context.py infra/hermes/test_cron_recovery.py /opt/coala/
COPY infra/hermes/config.yaml /opt/coala/hermes-config.yaml
RUN python /opt/coala/patch_classifier.py /opt/hermes/agent/error_classifier.py /opt/hermes/agent/turn_recovery.py /opt/hermes/agent/turn_api_error.py \
    && python /opt/coala/test_classifier.py /opt/hermes/agent/error_classifier.py \
    && /opt/hermes/.venv/bin/python /opt/coala/test_cron_recovery.py \
    && /opt/hermes/.venv/bin/python /opt/coala/test_context.py
RUN python -m compileall -q /opt/coala/scripts
