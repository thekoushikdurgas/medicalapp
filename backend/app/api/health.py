"""REST edge: liveness and readiness (openapi.yaml /health, /ready)."""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/ready")
async def ready(request: Request):
    db = getattr(request.app.state, "db", None)
    checks: dict[str, dict] = {}
    if db is None:
        checks["database"] = {"ok": False, "detail": "not configured"}
    else:
        try:
            async with db.engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            checks["database"] = {"ok": True}
        except Exception:  # noqa: BLE001 - readiness reports any failure without leaking its text
            checks["database"] = {"ok": False, "detail": "unavailable"}
    ok = all(c["ok"] for c in checks.values())
    return JSONResponse({"status": "ok" if ok else "degraded", "checks": checks}, status_code=200 if ok else 503)
