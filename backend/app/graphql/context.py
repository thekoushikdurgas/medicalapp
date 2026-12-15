from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.core.security import decode_access_token
from app.db.models import User
from sqlalchemy import select
from uuid import UUID
import jwt

async def get_context(request: Request):
    async with AsyncSessionLocal() as db:
        user = None
        header = request.headers.get("authorization", "")
        if header.lower().startswith("bearer "):
            try:
                claims = decode_access_token(header.split(" ", 1)[1])
                result = await db.execute(select(User).where(User.id == UUID(claims["sub"]), User.is_active.is_(True)))
                user = result.scalar_one_or_none()
            except (jwt.PyJWTError, ValueError, KeyError):
                user = None
        yield {"request": request, "db": db, "user": user}
