"""Per-request context passed to every resolver and service."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Awaitable, Callable

from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.config import Settings
from app.db.engine import Database

if TYPE_CHECKING:
    from app.services.policy import Principal


@dataclass
class RequestContext:
    db: Database
    settings: Settings
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    ip_address: str | None = None
    user_agent: str | None = None
    bearer_token: str | None = None
    principal: "Principal | None" = None
    operation: str | None = None
    conn: AsyncConnection | None = None  # the business transaction, set by the executor
    idempotent_replay: bool = False
    extra: dict[str, Any] = field(default_factory=dict)
    # Side effects (for example sending an OTP) run only after the business transaction has committed.
    after_commit: list[Callable[[], Awaitable[None]]] = field(default_factory=list)
    otp_delivery: Any = None

    @property
    def tx(self) -> AsyncConnection:
        if self.conn is None:
            raise RuntimeError("no open business transaction")
        return self.conn
