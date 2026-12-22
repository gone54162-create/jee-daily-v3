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

app = FastAPI(title="Shreya Voice Service", version="1.3.0")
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
        "engine": "piper-synthesize-pcm-3",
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
        voice = get_voice()
        audio = io.BytesIO()
        chunks_written = 0
        # piper-tts 1.2.0 exposes synthesize(), yielding AudioChunk PCM data.
        # It does not expose synthesize_wav(). Set the WAV header explicitly,
        # then stream each PCM chunk into the container.
        with wave.open(audio, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(voice.config.sample_rate)
            for chunk in voice.synthesize(text):
                if chunk.sample_channels != 1 or chunk.sample_width != 2:
                    raise RuntimeError(
                        f"Unexpected Piper PCM format: {chunk.sample_channels} channels, "
                        f"{chunk.sample_width} bytes/sample"
                    )
                if chunk.sample_rate != voice.config.sample_rate:
                    raise RuntimeError(
                        f"Unexpected Piper sample rate: {chunk.sample_rate}"
                    )
                pcm = chunk.audio_int16_bytes
                if pcm:
                    wav_file.writeframesraw(pcm)
                    chunks_written += 1

        wav_bytes = audio.getvalue()
        if chunks_written == 0 or len(wav_bytes) <= 44:
            raise HTTPException(status_code=502, detail="Piper returned no speech audio.")
        if wav_bytes[:4] != b"RIFF" or wav_bytes[8:12] != b"WAVE":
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
