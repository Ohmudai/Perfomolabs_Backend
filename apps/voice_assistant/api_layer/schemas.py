from __future__ import annotations

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query_text: str = Field(..., min_length=1)
    include_voice: bool = False


class AudioQueryRequest(BaseModel):
    audio_base64: str | None = None
    fallback_text: str | None = None
    include_voice: bool = True


class IntentInfo(BaseModel):
    name: str
    confidence: float
    entities: dict


class RouteInfo(BaseModel):
    source: str
    action: str


class VoiceResponse(BaseModel):
    available: bool
    audio_format: str = "wav"
    audio_base64: str | None = None
    error: str | None = None


class QueryResponse(BaseModel):
    transcript: str
    intent: IntentInfo
    route: RouteInfo
    response_text: str
    summary: dict
    records_count: int
    sample_records: list[dict]
    notes: list[str]
    voice_response: VoiceResponse
