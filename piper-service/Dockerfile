FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates libespeak-ng1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN mkdir -p /models \
 && curl -L --fail --retry 3 "https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx" -o /models/tr_TR-dfki-medium.onnx \
 && curl -L --fail --retry 3 "https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx.json" -o /models/tr_TR-dfki-medium.onnx.json
COPY app.py .
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port $PORT"]
