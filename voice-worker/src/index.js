function escapeXml(value) {
  return value.replace(/[<>&"']/g, ch => ({
    "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;", "'": "&apos;"
  }[ch]));
}

export default {
  async fetch(request, env) {
    if (request.method !== "POST") {
      return new Response("Method not allowed", { status: 405 });
    }
    if (!env.AZURE_SPEECH_KEY || !env.AZURE_SPEECH_REGION) {
      return new Response("Voice provider is not configured", { status: 503 });
    }
    let body;
    try { body = await request.json(); }
    catch { return new Response("Invalid JSON", { status: 400 }); }

    const text = typeof body.text === "string" ? body.text.trim() : "";
    if (!text || text.length > 1800) {
      return new Response("Text must contain 1–1800 characters", { status: 400 });
    }

    const voice = env.AZURE_SPEECH_VOICE || "en-IN-NeerjaNeural";
    const ssml = `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="en-IN"><voice name="${escapeXml(voice)}"><mstts:express-as style="empathetic" styledegree="0.9"><prosody rate="-3%" pitch="-2%"><s>${escapeXml(text)}</s></prosody></mstts:express-as></voice></speak>`;
    const region = env.AZURE_SPEECH_REGION;
    const upstream = await fetch(`https://${region}.tts.speech.microsoft.com/cognitiveservices/v1`, {
      method: "POST",
      headers: {
        "Ocp-Apim-Subscription-Key": env.AZURE_SPEECH_KEY,
        "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
        "User-Agent": "Cadence-Shreya-Voice"
      },
      body: ssml
    });

    if (!upstream.ok) {
      return new Response("Speech synthesis failed", {
        status: upstream.status === 429 ? 429 : 502,
        headers: { "Cache-Control": "no-store" }
      });
    }
    return new Response(upstream.body, {
      status: 200,
      headers: {
        "Content-Type": "audio/mpeg",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff"
      }
    });
  }
};
