"""
FreeSWITCH ESL call handler.

For each incoming call:
  1. Play a multilingual greeting
  2. Record caller's opening statement (~8 seconds)
  3. POST recording to NLP service
  4. Transfer call to the appropriate queue extension
  5. Fall back to legacy DTMF menu if confidence is below threshold
"""
import asyncio
import logging
import os
import tempfile

import httpx

log = logging.getLogger("esl_handler")

NLP_URL = os.environ.get("NLP_URL", "http://nlp:8080")
CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.65"))
RECORD_SECONDS = int(os.environ.get("RECORD_SECONDS", "8"))

# FreeSWITCH dial-plan extension targets
EXTENSION_MAP = {
    "complaint":      "complaint@internal",
    "installation":   "installation@internal",
    "delivery":       "delivery@internal",
    "warranty":       "warranty@internal",
    "billing":        "billing@internal",
    "general_inquiry": "info@internal",
    "emergency":      "9999@internal",
}

FALLBACK_EXTENSION = "dtmf_menu@internal"

# Path to the greeting audio file inside the FreeSWITCH sound tree.
# Replace with your own branded greeting if needed.
GREETING_SOUND = "ivr/8000/ivr-welcome_to_freeswitch.wav"


async def handle_call(call_uuid: str, fs_conn):
    """
    Called from the ESL inbound handler for every CHANNEL_ANSWER event.

    fs_conn — a greenswitch / ESL connection object that exposes .execute()
    """
    log.info("[%s] Call answered — starting NLP routing", call_uuid[:8])
    rec_path = None
    try:
        # 1. Play greeting
        fs_conn.execute("playback", GREETING_SOUND, call_uuid)
        await asyncio.sleep(1)

        # 2. Record caller's speech
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            rec_path = f.name
        fs_conn.execute(
            "record",
            f"{rec_path} {RECORD_SECONDS} 500 2",  # file, max_sec, silence_thresh, silence_hits
            call_uuid,
        )
        await asyncio.sleep(RECORD_SECONDS + 1)

        # 3. Send to NLP service
        async with httpx.AsyncClient(timeout=30) as c:
            with open(rec_path, "rb") as audio:
                resp = await c.post(
                    f"{NLP_URL}/detect/audio",
                    params={"call_id": call_uuid},
                    files={"file": ("greeting.wav", audio, "audio/wav")},
                )
            result = resp.json()

        intent = result.get("intent", "general_inquiry")
        language = result.get("language", "english")
        confidence = float(result.get("confidence", 0.0))
        routed_to = result.get("routed_to", "info_queue")

        log.info(
            "[%s] Detected lang=%-10s intent=%-18s conf=%.2f → %s",
            call_uuid[:8], language, intent, confidence, routed_to,
        )

        # 4. Route or fall back
        if confidence >= CONFIDENCE_THRESHOLD:
            target = EXTENSION_MAP.get(intent, EXTENSION_MAP["general_inquiry"])
            fs_conn.execute("transfer", target, call_uuid)
            log.info("[%s] Transferred to %s", call_uuid[:8], target)
        else:
            log.info("[%s] Low confidence (%.2f) → DTMF fallback", call_uuid[:8], confidence)
            fs_conn.execute("playback", "ivr/8000/ivr-please_try_again.wav", call_uuid)
            fs_conn.execute("transfer", FALLBACK_EXTENSION, call_uuid)

    except Exception as e:
        log.error("[%s] Handler error: %s", call_uuid[:8], e)
        fs_conn.execute("transfer", FALLBACK_EXTENSION, call_uuid)
    finally:
        if rec_path and os.path.exists(rec_path):
            os.unlink(rec_path)
