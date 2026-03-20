from __future__ import annotations

import os
import tempfile
import threading


class TTSService:
    """TTS service with WAV-byte output.

    Returns tuple: (audio_bytes, error_message)
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self._enabled = True
        except Exception as exc:
            self.engine = None
            self._enabled = False
            self._init_error = str(exc)

    @property
    def enabled(self) -> bool:
        return self._enabled

    def synthesize(self, text: str) -> tuple[bytes, str | None]:
        if not text:
            return b"", "Empty text"

        if not self._enabled or self.engine is None:
            return b"", f"TTS unavailable: {getattr(self, '_init_error', 'pyttsx3 not initialized')}"

        with self._lock:
            fd, path = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
            try:
                self.engine.save_to_file(text, path)
                self.engine.runAndWait()
                with open(path, "rb") as f:
                    return f.read(), None
            except Exception as exc:
                return b"", f"TTS synthesis failed: {exc}"
            finally:
                try:
                    os.remove(path)
                except OSError:
                    pass
