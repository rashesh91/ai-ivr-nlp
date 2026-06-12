import io
import logging
import os

from fastapi import FastAPI, File, UploadFile, HTTPException

log = logging.getLogger("whisper")
logging.basicConfig(level=logging.INFO)

MODEL_SIZE = os.environ.get("WHISPER_MODEL", "small")

try:
    from faster_whisper import WhisperModel
    _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    log.info("Whisper model '%s' loaded", MODEL_SIZE)
    _model_ready = True
except Exception as e:
    log.error("Failed to load Whisper model: %s", e)
    _model = None
    _model_ready = False

app = FastAPI(title="Whisper STT Service")


@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    if not _model_ready:
        raise HTTPException(status_code=503, detail="Whisper model not loaded")
    audio_bytes = await file.read()
    segments, info = _model.transcribe(
        io.BytesIO(audio_bytes),
        vad_filter=True,
        beam_size=5,
    )
    text = " ".join(s.text.strip() for s in segments).strip()
    return {
        "text": text,
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "model": MODEL_SIZE,
    }


@app.get("/health")
async def health():
    return {"status": "ok" if _model_ready else "degraded", "model": MODEL_SIZE}
