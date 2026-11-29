FROM nousresearch/hermes-agent@sha256:ef0650d523ee1b5ab32c779acabc446d9936869a9932591553688a62bcf0c42f
# Package scheduled helper code with the image, separate from durable Hermes state.
COPY scripts/*.py /opt/coala/scripts/
RUN python -m compileall -q /opt/coala/scripts
