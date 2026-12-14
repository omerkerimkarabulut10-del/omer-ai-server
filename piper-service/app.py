import asyncio
import os
import tempfile
from pathlib import Path

import edge_tts
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field

app = FastAPI(title="ÖMER AI Turkish Neural Speech", docs_url=None, redoc_url=None)
TOKEN = os.environ.get("PIPER_API_TOKEN", "")
VOICE = os.environ.get("EDGE_TTS_VOICE", "tr-TR-EmelNeural")


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    lang: str = "tr"


@app.get("/")
def root():
    return {"ok": True, "service": "ÖMER AI Turkish Neural Speech"}


@app.get("/health")
def health():
    return {"ok": True, "engine": "Edge TTS", "language": "tr", "voice": VOICE}


@app.post("/api/speech")
async def speech(body: SpeechRequest, authorization: str | None = Header(default=None)):
    if not TOKEN or authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")
    if body.lang.lower() not in ("tr", "tr-tr"):
        raise HTTPException(status_code=400, detail="This endpoint is for Turkish speech only.")

    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is empty.")

    output_path = None
    succeeded = False
    try:
        output = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        output_path = output.name
        output.close()

        communicate = edge_tts.Communicate(text, VOICE)
        await asyncio.wait_for(communicate.save(output_path), timeout=60)

        if not Path(output_path).exists() or Path(output_path).stat().st_size == 0:
            raise HTTPException(status_code=502, detail="Neural voice returned an empty audio file.")

        response = FileResponse(
            output_path,
            media_type="audio/mpeg",
            filename="omer-ai-speech.mp3",
            background=BackgroundTask(os.unlink, output_path),
        )
        succeeded = True
        return response
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Speech generation timed out.")
    except HTTPException:
        raise
    except Exception as error:
        print(f"Edge TTS error: {type(error).__name__}: {error}", flush=True)
        raise HTTPException(status_code=502, detail="Turkish neural voice is temporarily unavailable.")
    finally:
        if not succeeded and output_path and os.path.exists(output_path):
            os.unlink(output_path)
