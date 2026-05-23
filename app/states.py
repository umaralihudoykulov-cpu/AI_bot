from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Session:
    mode: str = "idle"
    step: str = ""
    data: dict[str, Any] = field(default_factory=dict)


sessions: dict[int, Session] = {}


def get_session(user_id: int) -> Session:
    if user_id not in sessions:
        sessions[user_id] = Session()
    return sessions[user_id]


def reset_session(user_id: int) -> None:
    sessions[user_id] = Session()
