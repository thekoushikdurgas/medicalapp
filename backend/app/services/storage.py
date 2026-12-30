"""Private object storage (ADR-0111): a driver interface, signed upload targets, content sniffing and a content-safety check.

The filesystem driver is for development and tests. Objects are never served from a public path: they are read only through the authorised
download endpoint. `scan_content` is a structural safety check, NOT a malware engine; an antivirus integration is an open item.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import time
import uuid
from pathlib import Path
from typing import Protocol

ALLOWED_TYPES = ("application/pdf", "image/jpeg", "image/png")
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class Storage(Protocol):
    async def put(self, key: str, data: bytes) -> None: ...
    async def get(self, key: str) -> bytes | None: ...
    async def exists(self, key: str) -> bool: ...


class FilesystemStorage:
    def __init__(self, root: str) -> None:
        self.root = Path(root).resolve()

    def _path(self, key: str) -> Path:
        path = (self.root / key).resolve()
        if self.root not in path.parents:  # keys are server generated, but never trust path joins
            raise ValueError("storage key escapes the storage root")
        return path

    async def put(self, key: str, data: bytes) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(path)

    async def get(self, key: str) -> bytes | None:
        path = self._path(key)
        return path.read_bytes() if path.is_file() else None

    async def exists(self, key: str) -> bool:
        return self._path(key).is_file()


def storage_key(purpose: str, owner: uuid.UUID, file_id: uuid.UUID) -> str:
    """Opaque key: purpose folder, owner id and file id only. No file name or personal data."""
    return f"{purpose.lower()}/{owner}/{file_id}"


def valid_sha256(value: str) -> bool:
    return bool(_SHA_RE.match(value))


# ------------------------------------------------------------------------------------------------------------- signed URLs
def _sig(key: bytes, file_id: uuid.UUID, exp: int, sha256: str, size: int, content_type: str) -> str:
    return hmac.new(key, f"upload:{file_id}:{exp}:{sha256}:{size}:{content_type}".encode(), hashlib.sha256).hexdigest()


def sign_upload(key: bytes, *, file_id: uuid.UUID, sha256: str, size: int, content_type: str, ttl_seconds: int, now: float | None = None) -> tuple[int, str]:
    exp = int((now if now is not None else time.time()) + ttl_seconds)
    return exp, _sig(key, file_id, exp, sha256, size, content_type)


def verify_upload(key: bytes, *, file_id: uuid.UUID, exp: int, sig: str, sha256: str, size: int, content_type: str, now: float | None = None) -> bool:
    if exp < (now if now is not None else time.time()):
        return False
    return hmac.compare_digest(sig, _sig(key, file_id, exp, sha256, size, content_type))


# ---------------------------------------------------------------------------------------------------- content inspection
def sniff(data: bytes) -> str | None:
    """The real type from the leading bytes, ignoring whatever the client claimed."""
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    return None


# PDF name objects for active content, followed by a delimiter so ordinary binary stream bytes rarely match.
_PDF_ACTIVE = re.compile(rb"/(JavaScript|JS|Launch|EmbeddedFile|OpenAction)(?=[\s/<(\[>])")


def scan_content(content_type: str, data: bytes) -> str:
    """Returns CLEAN or REJECTED. Checks structure and refuses PDFs with active content; it does not detect malware signatures."""
    if content_type == "application/pdf":
        if b"%%EOF" not in data[-2048:] or _PDF_ACTIVE.search(data):
            return "REJECTED"
        return "CLEAN"
    if content_type == "image/jpeg":
        return "CLEAN" if data.rstrip(b"\x00").endswith(b"\xff\xd9") else "REJECTED"
    if content_type == "image/png":
        return "CLEAN" if data[-8:-4] == b"IEND" else "REJECTED"
    return "REJECTED"
