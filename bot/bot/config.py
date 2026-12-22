"""Environment-backed settings and dependency-free input checks."""
from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class Settings:
    telegram_token: str
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    worker_base_url: str = ""
    worker_api_token: str = ""
    admin_user_ids: frozenset[int] = frozenset()

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is required")
        raw_admins = os.getenv("ADMIN_USER_IDS", "")
        try:
            admins = frozenset(int(value.strip()) for value in raw_admins.split(",") if value.strip())
        except ValueError as exc:
            raise RuntimeError("ADMIN_USER_IDS must be comma-separated numeric Telegram user IDs") from exc
        return cls(
            telegram_token=token,
            openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
            openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
            worker_base_url=os.getenv("WORKER_BASE_URL", "").rstrip("/"),
            worker_api_token=os.getenv("WORKER_API_TOKEN", ""),
            admin_user_ids=admins,
        )


def is_admin(settings: Settings, user_id: int | None) -> bool:
    # Fail closed: an empty allowlist must not expose an API-billed assistant or
    # voice-call controls to every user who can reach the bot.
    return bool(settings.admin_user_ids) and user_id is not None and user_id in settings.admin_user_ids


def valid_audio_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc)
