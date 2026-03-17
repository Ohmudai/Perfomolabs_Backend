from dataclasses import dataclass
import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


@dataclass
class DBConfig:
    host: str
    port: int
    db_name: str
    user: str
    password: str


class ReadOnlyDBClient:
    """Read-only DB client for MES sources."""

    def __init__(self, config: DBConfig | None = None) -> None:
        self.config = config or DBConfig(
            # Reuse the same DB env keys used by Django settings.py
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            db_name=os.getenv("DB_NAME", "mes_database"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
        )
        db_url = URL.create(
            "mysql+pymysql",
            username=self.config.user,
            password=self.config.password,
            host=self.config.host,
            port=self.config.port,
            database=self.config.db_name,
        )
        self._engine = create_engine(
            db_url,
            pool_pre_ping=True,
        )

    def fetch_all(self, sql: str, params: dict | None = None) -> list[dict]:
        with self._engine.connect() as conn:
            rows = conn.execute(text(sql), params or {})
            return [dict(row._mapping) for row in rows]
