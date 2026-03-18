from __future__ import annotations

import base64

from fastapi import APIRouter, HTTPException

from ai_response_engine.confidence_engine import ConfidenceEngine
from ai_response_engine.response_composer import ResponseComposer
from api_layer.schemas import AudioQueryRequest, IntentInfo, QueryResponse, RouteInfo, VoiceResponse
from command_router.router import CommandRouter
from intent_engine.entity_extractor import EntityExtractor
from intent_engine.intent_classifier import IntentClassifier
from query_executor import QueryExecutor
from voice_input.stt_service import STTService
from voice_output.tts_service import TTSService


router = APIRouter()
_classifier = IntentClassifier()
_extractor = EntityExtractor()
_router = CommandRouter()
_executor = QueryExecutor()
_composer = ResponseComposer()
_confidence = ConfidenceEngine()
_stt = STTService()
_tts = TTSService()


@router.post("/query-audio", response_model=QueryResponse)
def query_audio(req: AudioQueryRequest) -> QueryResponse:
    transcript = ""

    if req.audio_base64:
        try:
            audio_bytes = base64.b64decode(req.audio_base64)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid audio_base64: {exc}") from exc

        stt_result = _stt.transcribe(audio_bytes)
        if stt_result.transcript:
            transcript = stt_result.transcript
        elif req.fallback_text:
            transcript = req.fallback_text.strip()
        else:
            raise HTTPException(status_code=400, detail=stt_result.error or "Unable to transcribe audio")
    else:
        transcript = (req.fallback_text or "").strip()

    if not transcript:
        raise HTTPException(status_code=400, detail="Provide audio_base64 or fallback_text")

    intent_result = _classifier.classify(transcript)
    entities = _extractor.extract(transcript)
    route = _router.route(intent_result.intent)

    execution = _executor.execute(route, entities.__dict__, transcript)
    response_text = _composer.compose(intent_result.intent, execution.summary, execution.records)
    confidence = _confidence.score(intent_result.confidence, len(execution.records))

    voice_payload = VoiceResponse(available=False)
    if req.include_voice:
        audio_out, tts_error = _tts.synthesize(response_text)
        if audio_out:
            voice_payload = VoiceResponse(
                available=True,
                audio_format="wav",
                audio_base64=base64.b64encode(audio_out).decode("utf-8"),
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
