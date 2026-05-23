from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    admin_id: int = int(os.getenv("ADMIN_ID", "0") or 0)
    database_path: str = os.getenv("DATABASE_PATH", "domiq_pro.db").strip()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5.5").strip()


settings = Settings()

if not settings.bot_token:
    raise RuntimeError("BOT_TOKEN .env faylda yo'q. Avval .env yarating.")
