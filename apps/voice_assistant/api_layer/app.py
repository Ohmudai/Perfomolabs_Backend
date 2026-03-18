from __future__ import annotations

from fastapi import FastAPI

from api_layer.routes_query import router as query_router
from api_layer.routes_voice import router as voice_router


app = FastAPI(
    title="MES Voice Assistant (Independent Module)",
    version="1.0.0",
    description="Voice assistant built under apps/voice_assistant without modifying existing MES modules.",
)


@app.get("/")
def home() -> dict:
    return {
        "service": "mes-voice-assistant",
        "status": "running",
        "endpoints": [
            "GET /voice/health",
            "POST /voice/query",
            "POST /voice/query-audio",
        ],
    }


app.include_router(query_router, prefix="/voice", tags=["voice-query"])
app.include_router(voice_router, prefix="/voice", tags=["voice-audio"])
