"""Small Edge TTS relay for VoiceDub Studio."""
import os
import edge_tts
from aiohttp import web

CORS = {"Access-Control-Allow-Origin": os.environ.get("ALLOW_ORIGIN", "*")}


async def tts(request):
    text = request.query.get("text", "").strip()
    voice = request.query.get("voice", "km-KH-SreymomNeural")
    if not text or len(text) > 2000:
        return web.Response(status=400, text="text must be 1-2000 characters", headers=CORS)
    try:
        rate = max(-50, min(100, int(request.query.get("rate", "0"))))
        audio = bytearray()
        async for chunk in edge_tts.Communicate(text, voice, rate=f"{rate:+d}%").stream():
            if chunk["type"] == "audio":
                audio += chunk["data"]
    except Exception as error:
        return web.Response(status=502, text=str(error)[:200], headers=CORS)
    return web.Response(body=bytes(audio), content_type="audio/mpeg", headers=CORS)


async def home(request):
    return web.Response(text="VoiceDub voice server is running")


app = web.Application()
app.add_routes([web.get("/", home), web.get("/tts", tts)])
web.run_app(app, port=int(os.environ.get("PORT", 8080)))
