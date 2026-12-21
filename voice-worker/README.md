# Cadence companion neural voice backend

This folder contains a small Cloudflare Worker proxy for Azure Speech. The Android app sends text to this HTTPS endpoint and receives MP3 audio. The Azure key stays on the server and is never compiled into the APK.

## Voice direction

The initial voice profile is `en-IN-NeerjaNeural`: feminine Indian English, with a slightly slower pace and gently lowered pitch. This is a starting voice profile, not a claim that the final sound has been approved. The app uses the same approved avatar; only the expression overlay changes.

## Deploy

1. Create an Azure AI Speech resource and note its region and key.
2. Deploy `src/index.js` as a Cloudflare Worker.
3. Configure these Worker secrets/variables:
   - Secret `AZURE_SPEECH_KEY`: the Speech resource key.
   - Variable `AZURE_SPEECH_REGION`: the Azure region name, e.g. `centralindia`.
   - Optional variable `AZURE_SPEECH_VOICE`: defaults to `en-IN-NeerjaNeural`.
4. Apply Cloudflare rate limiting to the Worker route before sharing the endpoint.
5. In Cadence → companion help → Set up natural voice, enter the Worker HTTPS URL.

Do not put the Azure key in Android source, Gradle files, GitHub commits, or the APK.

## Request/response contract

The app sends JSON:
```json
{ "text": "Text to speak", "voice": "shreya", "locale": "en-IN", "style": "warm_mature_playful", "format": "mp3" }
```

The Worker validates the text, calls Azure Speech using SSML, and returns `audio/mpeg`. It does not persist the submitted text or generated audio. The current implementation is a voice transport layer only; it does not clone a real person's voice.

## Current limitation

The Android client and Worker source can be built into the project, but live speech is not active until a Worker is deployed and its HTTPS URL is entered in the app. No system-TTS fallback is used.
