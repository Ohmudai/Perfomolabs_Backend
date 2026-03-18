from __future__ import annotations

import base64

from fastapi import APIRouter

from ai_response_engine.confidence_engine import ConfidenceEngine
from ai_response_engine.response_composer import ResponseComposer
from api_layer.schemas import IntentInfo, QueryRequest, QueryResponse, RouteInfo, VoiceResponse
from command_router.router import CommandRouter
from intent_engine.entity_extractor import EntityExtractor
from intent_engine.intent_classifier import IntentClassifier
from query_executor import QueryExecutor
from voice_output.tts_service import TTSService


router = APIRouter()
_classifier = IntentClassifier()
_extractor = EntityExtractor()
_router = CommandRouter()
_executor = QueryExecutor()
_composer = ResponseComposer()
_confidence = ConfidenceEngine()
_tts = TTSService()


@router.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "voice-assistant-module",
        "mode": "independent",
        "har_source": _executor.har.health(),
        "tts_enabled": _tts.enabled,
    }


@router.post("/query", response_model=QueryResponse)
def query(req: QueryRequest) -> QueryResponse:
    transcript = req.query_text.strip()

    intent_result = _classifier.classify(transcript)
    entities = _extractor.extract(transcript)
    route = _router.route(intent_result.intent)

    execution = _executor.execute(route, entities.__dict__, transcript)
    response_text = _composer.compose(intent_result.intent, execution.summary, execution.records)

    confidence = _confidence.score(intent_result.confidence, len(execution.records))

    voice_payload = VoiceResponse(available=False)
    if req.include_voice:
        audio_bytes, tts_error = _tts.synthesize(response_text)
        if audio_bytes:
            voice_payload = VoiceResponse(
                available=True,
                audio_format="wav",
                audio_base64=base64.b64encode(audio_bytes).decode("utf-8"),
                error=None,
            )
        else:
            voice_payload = VoiceResponse(available=False, error=tts_error)

    return QueryResponse(
        transcript=transcript,
        intent=IntentInfo(name=intent_result.intent, confidence=confidence, entities=entities.__dict__),
        route=RouteInfo(source=route.source, action=route.action),
        response_text=response_text,
        summary=execution.summary,
        records_count=len(execution.records),
        sample_records=execution.records[:10],
        notes=execution.notes,
        voice_response=voice_payload,
    )
