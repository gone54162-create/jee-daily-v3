# Shreya Voice Service

A small FastAPI service that synthesizes Shreya dialogue with the Piper neural TTS voice `en_US-amy-medium`.

## Deploy on Render

1. In Render, choose **New + → Blueprint** (or create a Web Service manually).
2. Select the `gone54162-create/jee-daily-v3` repository.
3. Select branch `v4/cadence-2.0-shreya-cloud`.
4. If using Blueprint, set the Blueprint file path to `voice-service/render.yaml`.
5. Review the service settings and deploy.

The service exposes:
- `GET /` — basic status
- `GET /health` — readiness check
- `POST /v1/speak` — accepts JSON `{"text":"Hello, I'm Shreya."}` and returns WAV audio

## Limits and safety

- Text is limited to 700 characters per request.
- A lightweight in-memory limit allows 20 requests per client IP per 10 minutes.
- Only one synthesis runs at a time to limit CPU and memory use.
- Render free instances can sleep when idle and may take time to wake.
- Do not send private or sensitive text to this public demo endpoint.

## Local run

```bash
pip install -r requirements.txt
python download_model.py
uvicorn main:app --host 127.0.0.1 --port 8000
```

Test:
```bash
curl -X POST http://127.0.0.1:8000/v1/speak \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello, I am Shreya. Let us get started."}' \
  --output shreya.wav
```
