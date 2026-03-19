from __future__ import annotations

import io
from dataclasses import dataclass


@dataclass
class STTResult:
    transcript: str
    confidence: float
    error: str | None = None


class STTService:
    """Speech-to-text adapter with safe fallback behavior."""

    def __init__(self) -> None:
        try:
            import speech_recognition as sr

            self._sr = sr
            self._enabled = True
        except Exception:
            self._sr = None
            self._enabled = False

    def transcribe(self, audio_bytes: bytes) -> STTResult:
        if not audio_bytes:
            return STTResult(transcript="", confidence=0.0, error="Empty audio payload")

        if not self._enabled or self._sr is None:
            return STTResult(transcript="", confidence=0.0, error="SpeechRecognition not available")

        try:
            recognizer = self._sr.Recognizer()
            with self._sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            return STTResult(transcript=text, confidence=0.8, error=None)
        except Exception as exc:
            return STTResult(transcript="", confidence=0.0, error=f"STT failed: {exc}")
