from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.files import router as files_router
from app.api.graphql_route import router as graphql_router
from app.api.health import router as health_router
from app.core.config import Settings, load_settings
from app.db.engine import Database
from app.services.otp import CaptureOtpDelivery


def _otp_delivery(settings: Settings):
    return CaptureOtpDelivery() if settings.otp_delivery == "capture" else None


def create_app(settings: Settings | None = None, db: Database | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = settings or load_settings()
        app.state.db = db or Database(app.state.settings.database_url)
        app.state.otp_delivery = _otp_delivery(app.state.settings)
        try:
            yield
        finally:
            if db is None:  # a database passed in by the caller is disposed by the caller
                await app.state.db.dispose()

    application = FastAPI(title="Pharmacy Fantasy API", version="0.1.0", lifespan=lifespan)
    if settings is not None:
        application.state.otp_delivery = _otp_delivery(settings)
        cors_origins = list(settings.cors_origins)
    else:
        cors_origins = [
            origin.strip().rstrip("/")
            for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
            if origin.strip()
        ]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Correlation-Id"],
        expose_headers=["X-Correlation-Id"],
    )
    application.include_router(health_router)
    application.include_router(graphql_router)
    application.include_router(files_router)

    @application.get("/")
    async def root():
        return {"service": "pharmacy-fantasy-api", "status": "running", "docs": "/docs"}

    return application


app = create_app()
