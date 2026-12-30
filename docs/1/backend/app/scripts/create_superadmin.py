import asyncio
from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.db.models import User, UserRole
from app.db.session import AsyncSessionLocal


async def main():
    email = input("Super Admin email: ").strip().lower()
    full_name = input("Full name: ").strip()
    password = getpass("Password (12+ chars): ")
    async with AsyncSessionLocal() as db:
        existing = await db.execute(select(User).where(User.role == UserRole.SUPER_ADMIN))
        if existing.scalar_one_or_none():
            raise SystemExit("A Super Admin already exists. Use the admin console for subsequent accounts.")
        user = User(email=email, full_name=full_name, role=UserRole.SUPER_ADMIN, password_hash=hash_password(password))
        db.add(user)
        await db.commit()
        print(f"Created Super Admin: {user.id}")

if __name__ == "__main__": asyncio.run(main())
