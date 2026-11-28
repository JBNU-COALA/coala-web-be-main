FROM python:3.12-slim
RUN pip install --no-cache-dir boto3==1.42.0 beautifulsoup4==4.14.3 Pillow==12.1.0
WORKDIR /app
COPY *.py /app/
CMD ["python", "-u", "/app/worker.py"]
