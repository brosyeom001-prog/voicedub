"""Small Edge TTS relay for VoiceDub Studio."""
import os
import edge_tts
from aiohttp import web

ALLOW_ORIGIN = os.environ.get("ALLOW_ORIGIN", "*")


def cors_headers():
    return {
        "Access-Control-Allow-Origin": ALLOW_ORIGIN,
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


async def tts_options(request):
    return web.Response(status=204, headers=cors_headers())


async def tts(request):
    text = request.query.get("text", "").strip()
    voice = request.query.get("voice", "km-KH-SreymomNeural").strip() or "km-KH-SreymomNeural"
    if not text or len(text) > 2000:
        return web.Response(status=400, text="text must be 1-2000 characters", headers=cors_headers())
    try:
        rate = max(-50, min(100, int(request.query.get("rate", "0"))))
        audio = bytearray()
        async for chunk in edge_tts.Communicate(text, voice, rate=f"{rate:+d}%").stream():
            if chunk.get("type") == "audio" and chunk.get("data"):
                audio += chunk["data"]
        if not audio:
            return web.Response(status=502, text="Empty audio stream from Edge TTS", headers=cors_headers())
    except Exception as error:
        return web.Response(status=502, text=str(error)[:200], headers=cors_headers())
    return web.Response(body=bytes(audio), content_type="audio/mpeg", headers=cors_headers())


async def home(request):
    return web.Response(text="VoiceDub voice server is running", headers=cors_headers())


app = web.Application()
app.add_routes([
    web.get("/", home),
    web.get("/tts", tts),
    web.options("/tts", tts_options),
])
web.run_app(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
