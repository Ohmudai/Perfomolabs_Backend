from dataclasses import dataclass
import os
from sqlalchemy import create_engine, text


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
            host=os.getenv("MES_DB_HOST", "127.0.0.1"),
            port=int(os.getenv("MES_DB_PORT", "3306")),
            db_name=os.getenv("MES_DB_NAME", "mes_database"),
            user=os.getenv("MES_DB_USER", "readonly_user"),
            password=os.getenv("MES_DB_PASSWORD", ""),
        )
        self._engine = create_engine(
            f"mysql+pymysql://{self.config.user}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.db_name}",
            pool_pre_ping=True,
        )

    def fetch_all(self, sql: str, params: dict | None = None) -> list[dict]:
        with self._engine.connect() as conn:
            rows = conn.execute(text(sql), params or {})
            return [dict(row._mapping) for row in rows]
