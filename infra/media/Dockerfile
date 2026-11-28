FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libvips42 poppler-utils && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir boto3==1.42.0 beautifulsoup4==4.14.3 Pillow==12.1.0 pyvips==3.1.0
ENV VIPS_CONCURRENCY=1 VIPS_DISC_THRESHOLD=20m
WORKDIR /app
COPY *.py /app/
CMD ["python", "-u", "/app/worker.py"]
