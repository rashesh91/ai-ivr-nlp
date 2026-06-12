import httpx
from .config import settings


async def transcribe_audio(audio_bytes: bytes, filename: str = "audio.wav") -> str:
    async with httpx.AsyncClient(timeout=60) as c:
        resp = await c.post(
            f"{settings.whisper_url}/transcribe",
            files={"file": (filename, audio_bytes, "audio/wav")},
        )
        resp.raise_for_status()
        return resp.json().get("text", "")
