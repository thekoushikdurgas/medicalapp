"""Retained for import compatibility. Use app.db.engine.Database (built from DATABASE_URL in the environment)."""
from app.db.engine import Database

__all__ = ["Database"]
