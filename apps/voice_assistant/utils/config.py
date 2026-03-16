from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


def _default_har_json_path() -> str:
    # INTERNSHIP/apps/voice_assistant/utils/config.py -> INTERNSHIP
    internship_root = Path(__file__).resolve().parents[4]
    return str(internship_root / "CHEERSAGAR" / "extracted_json" / "requests_responses_full.json")


@dataclass
class AppConfig:
    env: str = os.getenv("VOICE_ASSISTANT_ENV", "development")
    log_level: str = os.getenv("VOICE_ASSISTANT_LOG_LEVEL", "INFO")

    # Data source mode: har (default), api, db
    data_source_mode: str = os.getenv("VOICE_DATA_SOURCE_MODE", "har").lower()

    # HAR source path (captured from existing MES screens)
    har_json_path: str = os.getenv("VOICE_HAR_JSON_PATH", _default_har_json_path())

    # MES API access (optional live mode)
    mes_api_base_url: str = os.getenv("MES_API_BASE_URL", "https://devcsapi.performolabs.com")
    mes_api_timeout_sec: int = int(os.getenv("MES_API_TIMEOUT_SEC", "20"))
    mes_auth_token: str = os.getenv("MES_AUTH_TOKEN", "")

    # DB read-only access (optional future mode)
    mes_db_host: str = os.getenv("MES_DB_HOST", "127.0.0.1")
    mes_db_port: int = int(os.getenv("MES_DB_PORT", "3306"))
    mes_db_name: str = os.getenv("MES_DB_NAME", "mes_database")
    mes_db_user: str = os.getenv("MES_DB_USER", "readonly_user")
    mes_db_password: str = os.getenv("MES_DB_PASSWORD", "")


CONFIG = AppConfig()
