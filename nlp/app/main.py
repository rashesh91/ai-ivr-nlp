import logging
import os
import pathlib
import uuid
from collections import deque
from datetime import datetime

import httpx
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .detector import ROUTING_MAP, detect_language_intent
from .models import DetectTextRequest, DetectionResult
from .transcriber import transcribe_audio

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("nlp")

app = FastAPI(title="AI IVR NLP Service", version="1.0.0")

_log: deque = deque(maxlen=settings.max_detection_log)


def _record(call_id, transcript, result) -> dict:
    entry = {
        "call_id": call_id,
        "transcript": transcript,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        **result,
    }
    _log.appendleft(entry)
    log.info(
        "Detected [%s] lang=%-10s intent=%-18s conf=%.2f route=%s",
        call_id[:8],
        result["language"],
        result["intent"],
        result["confidence"],
        result["routed_to"],
    )
    return entry


@app.post("/detect/text", response_model=DetectionResult)
async def detect_from_text(req: DetectTextRequest):
    """Detect language and intent from text transcript (testing / direct integration)."""
    call_id = req.call_id or str(uuid.uuid4())
    result = await detect_language_intent(req.text)
    return DetectionResult(**_record(call_id, req.text, result))


@app.post("/detect/audio", response_model=DetectionResult)
async def detect_from_audio(
    call_id: str = Query(None),
    file: UploadFile = File(...),
):
    """Detect language and intent from an audio file (WAV/MP3/OGG)."""
    cid = call_id or str(uuid.uuid4())
    audio_bytes = await file.read()
    try:
        transcript = await transcribe_audio(audio_bytes, file.filename or "audio.wav")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Whisper unavailable: {e}")
    result = await detect_language_intent(transcript)
    return DetectionResult(**_record(cid, transcript, result))


@app.get("/stats")
async def get_stats():
    """Aggregated detection statistics for the dashboard."""
    entries = list(_log)
    total = len(entries)
    languages: dict = {}
    intents: dict = {}
    routes: dict = {}
    conf_sum = 0.0
    fallback_count = 0

    for e in entries:
        languages[e["language"]] = languages.get(e["language"], 0) + 1
        intents[e["intent"]] = intents.get(e["intent"], 0) + 1
        routes[e["routed_to"]] = routes.get(e["routed_to"], 0) + 1
        conf_sum += e.get("confidence", 0)
        if e.get("fallback"):
            fallback_count += 1

    return {
        "total_detections": total,
        "languages": languages,
        "intents": intents,
        "routes": routes,
        "avg_confidence": round(conf_sum / total, 3) if total else 0.0,
        "fallback_rate": round(fallback_count / total, 3) if total else 0.0,
        "recent": entries[:20],
    }


@app.get("/health")
async def health():
    """Health check — reports Whisper and Ollama availability."""
    whisper_ok = ollama_ok = False
    async with httpx.AsyncClient(timeout=3) as c:
        try:
            await c.get(f"{settings.whisper_url}/health")
            whisper_ok = True
        except Exception:
            pass
        try:
            await c.get(f"{settings.ollama_url}/api/tags")
            ollama_ok = True
        except Exception:
            pass
    return {
        "status": "ok",
        "whisper": whisper_ok,
        "ollama": ollama_ok,
        "model": settings.ollama_model,
    }


@app.get("/intents")
async def list_intents():
    return list(ROUTING_MAP.keys())


@app.get("/languages")
async def list_languages():
    return ["english", "hindi", "gujarati", "tamil", "telugu", "other"]


_STATIC_DIR = os.environ.get(
    "STATIC_DIR",
    str(pathlib.Path(__file__).parent.parent.parent / "dashboard"),
)
app.mount("/dashboard", StaticFiles(directory=_STATIC_DIR, html=True), name="static")


@app.get("/")
async def root():
    return FileResponse(os.path.join(_STATIC_DIR, "index.html"))
