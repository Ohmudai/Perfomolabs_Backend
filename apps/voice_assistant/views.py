from __future__ import annotations

import base64
from typing import Any

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.voice_assistant.parser import VoiceCommandParser
from apps.voice_assistant.transaction_service import VoiceTransactionService
from apps.voice_assistant.voice_input.stt_service import STTService
from apps.voice_assistant.voice_output.tts_service import TTSService


class VoiceExecuteAPI(APIView):
    """
    POST /api/voice/execute/
    Validation-driven voice/text command execution endpoint.
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    _parser = VoiceCommandParser()
    _service = VoiceTransactionService()
    _stt = STTService()
    _tts = TTSService()

    def post(self, request):
        try:
            payload = request.data if isinstance(request.data, dict) else {}
            include_voice = self._to_bool(payload.get("include_voice", False))
            confirm = self._to_bool(payload.get("confirm", False))
            idempotent = self._to_bool(payload.get("idempotent", True))

            voice_text = str(payload.get("voice_text") or "").strip()
            audio_base64 = payload.get("audio_base64")

            transcript = voice_text
            input_type = "text"

            if not voice_text:
                if not audio_base64:
                    return Response(
                        {
                            "status": "error",
                            "message": "Either 'voice_text' or 'audio_base64' is required.",
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                audio_bytes, decode_error = self._decode_audio(audio_base64)
                if decode_error:
                    return Response(
                        {"status": "error", "message": decode_error},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                stt_result = self._stt.transcribe(audio_bytes)
                if stt_result.error:
                    return Response(
                        {"status": "error", "message": stt_result.error},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                transcript = stt_result.transcript
                input_type = "voice"

            parsed = self._parser.parse(transcript)
            if not parsed.ok:
                response_payload = {
                    "status": "error",
                    "message": parsed.errors[0]["message"] if parsed.errors else "Unable to parse command.",
                    "errors": parsed.errors,
                    "input_type": input_type,
                    "transcript": transcript,
                }
                self._attach_voice_response(response_payload, include_voice=include_voice, text=response_payload["message"])
                return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

            execution = self._service.execute(
                intent=parsed.intent or "",
                entities=parsed.entities,
                attributes=parsed.attributes,
                confirm=confirm,
                idempotent=idempotent,
                request=request,
            )

            response_payload: dict[str, Any] = {
                "status": execution.status,
                "intent": execution.intent,
                "message": execution.message,
                "data": execution.data,
                "errors": execution.errors,
                "input_type": input_type,
                "transcript": transcript,
                "parsed": {
                    "intent": parsed.intent,
                    "confidence": parsed.confidence,
                    "entities": self._sanitize(parsed.entities),
                },
            }

            self._attach_voice_response(response_payload, include_voice=include_voice, text=execution.message)
            return Response(response_payload, status=self._status_code_for_execution(execution.status))

        except Exception as exc:
            return Response(
                {"status": "error", "message": f"Internal server error: {exc}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @staticmethod
    def _decode_audio(audio_base64: Any) -> tuple[bytes, str | None]:
        if not isinstance(audio_base64, str) or not audio_base64.strip():
            return b"", "audio_base64 must be a non-empty string."
        try:
            return base64.b64decode(audio_base64, validate=True), None
        except Exception:
            return b"", "Invalid base64 audio payload."

    @staticmethod
    def _to_bool(value: Any) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() in {"1", "true", "yes", "y"}
        if isinstance(value, (int, float)):
            return bool(value)
        return False

    def _attach_voice_response(self, response_payload: dict[str, Any], *, include_voice: bool, text: str) -> None:
        if not include_voice:
            return
        audio_bytes, tts_error = self._tts.synthesize(text)
        response_payload["voice_response"] = {
            "available": bool(audio_bytes),
            "audio_format": "wav",
            "audio_base64": base64.b64encode(audio_bytes).decode("ascii") if audio_bytes else "",
            "error": tts_error,
        }

    @staticmethod
    def _status_code_for_execution(exec_status: str) -> int:
        if exec_status == "success":
            return status.HTTP_200_OK
        if exec_status == "needs_confirmation":
            return status.HTTP_200_OK
        return status.HTTP_422_UNPROCESSABLE_ENTITY

    @classmethod
    def _sanitize(cls, value: Any) -> Any:
        sensitive_keys = {"password", "password_hash", "token", "refresh_token", "audio_base64"}
        if isinstance(value, dict):
            clean: dict[str, Any] = {}
            for k, v in value.items():
                if str(k).lower() in sensitive_keys:
                    clean[k] = "***REDACTED***"
                else:
                    clean[k] = cls._sanitize(v)
            return clean
        if isinstance(value, list):
            return [cls._sanitize(v) for v in value]
        return value
