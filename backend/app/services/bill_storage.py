"""
Local filesystem storage for uploaded wholesaler bill documents.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from app.core.config import settings


def bills_root() -> Path:
    root = Path(settings.upload_dir) / "bills"
    root.mkdir(parents=True, exist_ok=True)
    return root


def save_bill_bytes(
    content: bytes,
    original_filename: str,
    content_type: str,
) -> tuple[str, str]:
    """
    Persist uploaded bill bytes. Returns (relative_storage_path, safe_filename).
    """
    ext = Path(original_filename).suffix.lower() or _ext_from_content_type(content_type)
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = bills_root() / safe_name
    dest.write_bytes(content)
    # Store path relative to upload_dir for portability
    rel = f"bills/{safe_name}"
    return rel, safe_name


def resolve_storage_path(relative_path: str) -> Path:
    return Path(settings.upload_dir) / relative_path


def read_bill_bytes(relative_path: str) -> bytes:
    path = resolve_storage_path(relative_path)
    return path.read_bytes()


def _ext_from_content_type(content_type: str) -> str:
    mapping = {
        "application/pdf": ".pdf",
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
    }
    return mapping.get(content_type.lower(), ".bin")
