from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from .constants import APP_TITLE, APP_VERSION

load_dotenv()


@dataclass(frozen=True)
class EnvConfig:
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "postgres"
    db_password: str = ""
    db_name: str = "postgres"
    db_sslmode: str = "prefer"
    vietful_base_url: str = "http://localhost:8081"
    poll_interval_seconds: float = 300.0
    emulator_callback_url: str = "http://localhost:8080/api/v1/Webhooks"
    emit_interval_seconds: int = 5
    server_port: int = 8080

    @classmethod
    def get_env(cls) -> EnvConfig:
        return cls(
            db_host=os.environ.get("DB_HOST", cls.db_host),
            db_port=int(os.environ.get("DB_PORT", cls.db_port)),
            server_port=int(os.environ.get("SERVER_PORT", cls.server_port)),
            db_user=os.environ.get("DB_USER", cls.db_user),
            db_password=os.environ.get("DB_PASSWORD", cls.db_password),
            db_name=os.environ.get("DB_NAME", cls.db_name),
            db_sslmode=os.environ.get("DB_SSL_MODE", cls.db_sslmode),
            vietful_base_url=os.environ.get("VIETFUL_BASE_URL", cls.vietful_base_url),
            poll_interval_seconds=float(
                os.environ.get("POLL_INTERVAL_SECONDS", cls.poll_interval_seconds)
            ),
            emulator_callback_url=os.environ.get(
                "EMULATOR_CALLBACK_URL", cls.emulator_callback_url
            ),
            emit_interval_seconds=max(
                int(os.environ.get("EMIT_INTERVAL_SECONDS", cls.emit_interval_seconds)),
                5,  # keep the interval 5s or larger
            ),
        )


env = EnvConfig.get_env()

__all__ = ["APP_TITLE", "APP_VERSION", "env"]
