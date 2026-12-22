import subprocess
import tempfile
import time
from collections import defaultdict, deque
from pathlib import Path
from threading import BoundedSemaphore, Lock

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

BASE_DIR = Path(__file__).parent
MODEL = BASE_DIR / "models" / "en_US-amy-medium.onnx"
MAX_TEXT_CHARS = 700
RATE_WINDOW_SECONDS = 600
RATE_LIMIT = 20

app = FastAPI(title="Shreya Voice Service", version="1.0.0")
_slots = BoundedSemaphore(1)
_rate_lock = Lock()
_requests = defaultdict(deque)


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)


@app.get("/")
def root():
    return {"service": "Shreya Voice Service", "status": "online"}


@app.get("/health")
def health():
    ready = MODEL.is_file() and MODEL.with_suffix(".onnx.json").is_file()
    return {"status": "ready" if ready else "model_missing", "engine": "piper", "voice": "en_US-amy-medium"}


def check_rate_limit(ip: str):
    now = time.monotonic()
    with _rate_lock:
        bucket = _requests[ip]
        while bucket and now - bucket[0] > RATE_WINDOW_SECONDS:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Voice request limit reached. Try again later.")
        bucket.append(now)


@app.post("/v1/speak")
def speak(payload: SpeakRequest, request: Request):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Text cannot be blank.")
    if not MODEL.is_file():
        raise HTTPException(status_code=503, detail="Voice model is not installed.")

    check_rate_limit(request.client.host if request.client else "unknown")
    if not _slots.acquire(blocking=False):
        raise HTTPException(status_code=503, detail="Voice engine is busy. Retry shortly.")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(prefix="shreya-", suffix=".wav", delete=False) as tmp:
            temp_path = tmp.name
        result = subprocess.run(
            ["piper", "--model", str(MODEL), "--output_file", temp_path],
            input=text,
            text=True,
            capture_output=True,
            timeout=45,
            check=False,
        )
        if result.returncode != 0 or not Path(temp_path).is_file() or Path(temp_path).stat().st_size < 44:
            detail = (result.stderr or "Piper synthesis failed")[-500:]
            raise HTTPException(status_code=502, detail=detail)
        return FileResponse(
            temp_path,
            media_type="audio/wav",
            filename="shreya.wav",
            background=BackgroundTask(Path(temp_path).unlink, missing_ok=True),
        )
    except subprocess.TimeoutExpired:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)
        raise HTTPException(status_code=504, detail="Speech generation timed out.")
    except HTTPException:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)
        raise
    finally:
        _slots.release()
