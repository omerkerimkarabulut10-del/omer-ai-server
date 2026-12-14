import os
import subprocess
import tempfile
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field

app = FastAPI(title="ÖMER AI Piper Speech", docs_url=None, redoc_url=None)
TOKEN = os.environ.get("PIPER_API_TOKEN", "")
MODEL = "/models/tr_TR-dfki-medium.onnx"

# Piper CLI loads a large voice model for each request. Keep inference
# single-file to prevent concurrent requests from exceeding the small RAM limit.
SPEECH_LOCK = Lock()


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    lang: str = "tr"


@app.get("/")
def root():
    return {"ok": True, "service": "ÖMER AI Piper Speech"}


@app.get("/health")
def health():
    return {"ok": True, "engine": "Piper", "language": "tr"}


@app.post("/api/speech")
def speech(body: SpeechRequest, authorization: str | None = Header(default=None)):
    if not TOKEN or authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")
    if body.lang.lower() not in ("tr", "tr-tr"):
        raise HTTPException(status_code=400, detail="Piper voice currently supports Turkish only.")

    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is empty.")

    output_path = None
    succeeded = False
    try:
        # Queue simultaneous requests instead of loading multiple Piper models at once.
        with SPEECH_LOCK:
            output = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            output_path = output.name
            output.close()
            result = subprocess.run(
                ["piper", "--model", MODEL, "--output_file", output_path],
                input=text,
                text=True,
                capture_output=True,
                timeout=90,
                check=False,
            )

        if (
            result.returncode != 0
            or not Path(output_path).exists()
            or Path(output_path).stat().st_size == 0
        ):
            raise HTTPException(status_code=502, detail="Piper could not generate audio.")

        response = FileResponse(
            output_path,
            media_type="audio/wav",
            filename="omer-ai-speech.wav",
            background=BackgroundTask(os.unlink, output_path),
        )
        succeeded = True
        return response
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Speech generation timed out.")
    finally:
        # FileResponse removes successful files after transmission; clean failed ones here.
        if not succeeded and output_path and os.path.exists(output_path):
            os.unlink(output_path)
