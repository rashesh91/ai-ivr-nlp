import json
import logging
import httpx
from .config import settings

log = logging.getLogger("detector")

SYSTEM_PROMPT = """You are an IVR call routing assistant for a multilingual customer service system.
Analyze the customer's spoken text and return ONLY a JSON object — no other text, no markdown.

SUPPORTED LANGUAGES (detect from vocabulary and script):
- english    : Standard English words and grammar
- hindi      : Devanagari script or Roman transliteration (mujhe, chahiye, hai, mera, karna, nahi, etc.)
- gujarati   : Gujarati words (mara, che, joie, 6e, tamaru, karvu, nathi, etc.)
- tamil      : Tamil words (enakku, venum, enna, naan, sollunga, pannunga, etc.)
- telugu     : Telugu words (naaku, kavali, emi, nenu, cheppandi, cheyyandi, etc.)
- other      : Any other language not listed above

SUPPORTED INTENTS:
- complaint       : Product defect, malfunction, not working, leaking, broken, cracked, damaged
- installation    : Installation help, fitting request, plumber needed, how-to-install questions
- delivery        : Delivery inquiry, order not received, shipment status, tracking
- warranty        : Warranty claim, free repair/replacement under guarantee period
- billing         : Payment issue, invoice query, price discrepancy, refund request
- general_inquiry : Dealer location, product specs, pricing info, general questions
- emergency       : Urgent issue — flooding, major water damage, immediate help needed

Return ONLY this JSON, nothing else:
{"language": "...", "intent": "...", "confidence": 0.0, "reason": "..."}

Rules:
- confidence must be between 0.0 and 1.0
- If the text is very short (< 5 words) or ambiguous, use confidence 0.4–0.6
- reason must be one short sentence explaining the detection
- If the caller mentions a model name like ARIA, MAGNUM, CORONA — that is irrelevant to routing
"""

ROUTING_MAP = {
    "complaint":      "complaint_queue",
    "installation":   "installation_queue",
    "delivery":       "delivery_queue",
    "warranty":       "warranty_queue",
    "billing":        "billing_queue",
    "general_inquiry": "info_queue",
    "emergency":      "emergency_queue",
}

VALID_LANGUAGES = {"english", "hindi", "gujarati", "tamil", "telugu", "other"}
VALID_INTENTS = set(ROUTING_MAP.keys())


async def detect_language_intent(text: str) -> dict:
    prompt = f'Customer said: "{text}"\n\nDetect language and intent. Return JSON only.'
    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {"temperature": 0.05, "num_predict": 120},
    }
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            resp = await c.post(f"{settings.ollama_url}/api/generate", json=payload)
            resp.raise_for_status()
            raw = resp.json().get("response", "").strip()

        result = _parse_response(raw)
        result["routed_to"] = ROUTING_MAP.get(result.get("intent", ""), "info_queue")
        result["fallback"] = False
        return result

    except Exception as e:
        log.warning("Detection failed: %s", e)
        return {
            "language": settings.fallback_language,
            "intent": settings.fallback_intent,
            "confidence": 0.0,
            "reason": f"Detection service error: {type(e).__name__}",
            "routed_to": ROUTING_MAP[settings.fallback_intent],
            "fallback": True,
        }


def _parse_response(raw: str) -> dict:
    # Strip markdown code fences if present
    if "```" in raw:
        parts = raw.split("```")
        for part in parts:
            p = part.strip()
            if p.startswith("json"):
                p = p[4:].strip()
            if p.startswith("{"):
                raw = p
                break

    # Find first { ... }
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start >= 0 and end > start:
        raw = raw[start:end]

    data = json.loads(raw)

    lang = str(data.get("language", "english")).lower().strip()
    intent = str(data.get("intent", "general_inquiry")).lower().strip()
    confidence = float(data.get("confidence", 0.5))
    reason = str(data.get("reason", "")).strip()

    if lang not in VALID_LANGUAGES:
        lang = "other"
    if intent not in VALID_INTENTS:
        intent = "general_inquiry"
    confidence = max(0.0, min(1.0, confidence))

    return {
        "language": lang,
        "intent": intent,
        "confidence": round(confidence, 3),
        "reason": reason,
    }
