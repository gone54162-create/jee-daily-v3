import io
import threading
import time
import wave
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from piper import PiperVoice

BASE_DIR = Path(__file__).parent
MODEL = BASE_DIR / "models" / "en_US-amy-medium.onnx"
MAX_TEXT_CHARS = 700
RATE_WINDOW_SECONDS = 600
RATE_LIMIT = 20

app = FastAPI(title="Shreya Voice Service", version="1.1.0")
_slots = threading.BoundedSemaphore(1)
_rate_lock = threading.Lock()
_voice_lock = threading.Lock()
_requests = defaultdict(deque)
_voice = None


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)


@app.get("/")
def root():
    return {"service": "Shreya Voice Service", "status": "online"}


@app.get("/health")
def health():
    ready = MODEL.is_file() and MODEL.with_suffix(".onnx.json").is_file()
    return {
        "status": "ready" if ready else "model_missing",
        "engine": "piper-python-api",
        "voice": "en_US-amy-medium",
    }


def get_voice():
    global _voice
    if _voice is None:
        with _voice_lock:
            if _voice is None:
                if not MODEL.is_file():
                    raise RuntimeError("Piper voice model is missing.")
                _voice = PiperVoice.load(str(MODEL))
    return _voice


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
    if not MODEL.is_file() or not MODEL.with_suffix(".onnx.json").is_file():
        raise HTTPException(status_code=503, detail="Voice model files are not installed.")

    check_rate_limit(request.client.host if request.client else "unknown")
    if not _slots.acquire(blocking=False):
        raise HTTPException(status_code=503, detail="Voice engine is busy. Retry shortly.")

    try:
        audio = io.BytesIO()
        with wave.open(audio, "wb") as wav_file:
            voice = get_voice()
            # Build the WAV container from Piper's PCM chunks ourselves.
            # synthesize_wav() initializes the header lazily on the first
            # chunk; when Piper emits no chunks, wave.close() raises
            # "# channels not specified". Explicit parameters handle both
            # normal speech and empty/punctuation-only synthesis safely.
            chunks = list(voice.synthesize(text))
            if chunks:
                first = chunks[0]
                channels = first.sample_channels
                sample_width = first.sample_width
                sample_rate = first.sample_rate
            else:
                channels = 1
                sample_width = 2
                sample_rate = voice.config.sample_rate
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)
            for chunk in chunks:
                wav_file.writeframesraw(chunk.audio_int16_bytes)
        wav_bytes = audio.getvalue()
        if len(wav_bytes) < 44 or wav_bytes[:4] != b"RIFF" or wav_bytes[8:12] != b"WAVE":
            raise RuntimeError("Piper returned an invalid WAV stream.")
        return Response(
            content=wav_bytes,
            media_type="audio/wav",
            headers={
                "Content-Disposition": 'inline; filename="shreya.wav"',
                "Cache-Control": "no-store",
            },
        )
    except HTTPException:
        raise
    except Exception as exc:
        detail = f"{type(exc).__name__}: {str(exc)[:300]}"
        raise HTTPException(status_code=502, detail=f"Speech synthesis failed: {detail}") from exc
    finally:
        _slots.release()
