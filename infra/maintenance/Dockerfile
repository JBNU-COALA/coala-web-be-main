FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DISCOVERY_ROOT=/contest-data
WORKDIR /app
COPY scripts/build-hermes-knowledge.py scripts/research_library.py scripts/maintenance_common.py scripts/promote-research-catalog.py scripts/review-hermes-content.py /app/
COPY infra/maintenance/runner.py /app/runner.py
RUN useradd --uid 1000 --create-home coala && mkdir /state && chown coala:coala /state
USER coala
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
  CMD python -c "import json,time; assert time.time()-json.load(open('/state/status.json'))['heartbeat'] < 90"
CMD ["python", "/app/runner.py"]
