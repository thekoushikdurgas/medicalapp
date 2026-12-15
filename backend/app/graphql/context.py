from datetime import UTC, datetime
from uuid import UUID

import jwt
from fastapi import Request
from sqlalchemy import select

from app.core.security import decode_access_token
from app.db import models
from app.db.models import User
from app.db.session import AsyncSessionLocal


async def get_context(request: Request):
    async with AsyncSessionLocal() as db:
        user = None
        session_id = None
        jti = None
        header = request.headers.get("authorization", "")
        token = ""
        if header.lower().startswith("bearer "):
            token = header.split(" ", 1)[1].strip()
        elif "access_token" in request.cookies:
            token = request.cookies.get("access_token", "").strip()

        if token:
            try:
                claims = decode_access_token(token)
                user_id = UUID(claims["sub"])
                jti = claims.get("jti")
                sid_raw = claims.get("sid")
                if sid_raw:
                    session_id = UUID(sid_raw)
                result = await db.execute(
                    select(User).where(User.id == user_id, User.is_active.is_(True))
                )
                candidate = result.scalar_one_or_none()
                if candidate is not None:
                    # Verify session is active if UserSession model is present and sid was issued
                    user_session_cls = getattr(models, "UserSession", None)
                    if user_session_cls is not None and session_id is not None:
                        now = datetime.now(UTC)
                        sess_res = await db.execute(
                            select(user_session_cls).where(
                                user_session_cls.id == session_id,
                                user_session_cls.user_id == user_id,
                                user_session_cls.revoked_at.is_(None),
                                user_session_cls.expires_at > now,
                            )
                        )
                        if sess_res.scalar_one_or_none() is not None:
                            user = candidate
                    else:
                        user = candidate
            except (jwt.PyJWTError, ValueError, KeyError):
                user = None
                session_id = None
                jti = None

        yield {
            "request": request,
            "db": db,
            "user": user,
            "session_id": session_id,
            "jti": jti,
        }
