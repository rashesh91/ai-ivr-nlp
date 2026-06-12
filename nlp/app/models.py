from pydantic import BaseModel
from typing import Optional


class DetectTextRequest(BaseModel):
    text: str
    call_id: Optional[str] = None


class DetectionResult(BaseModel):
    call_id: Optional[str] = None
    language: str
    intent: str
    confidence: float
    reason: str
    transcript: Optional[str] = None
    routed_to: str
    timestamp: str
    fallback: bool = False
