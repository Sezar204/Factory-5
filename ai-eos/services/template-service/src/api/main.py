"""AI-EOS Template Service — application entrypoint.

This module only wires the application together: logging, telemetry, CORS,
audit middleware, database bootstrap, and router registration. All route
handlers live in per-domain routers under ``src/api/``; all business
use-cases live in ``src/application/``; all persistence lives in
``src/infrastructure/``.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.logging import get_logger, setup_logging
from src.core.telemetry import setup_telemetry

# ============================================================
# EVENT BUS & HANDLERS (import registers all handlers)
# ============================================================
from src.core.event_bus import event_bus
from src.core.event_handlers import *  # noqa: F401,F403

# ============================================================
# AUDIT
# ============================================================
from src.core.audit_middleware import audit_middleware, set_factory_resolver

# ============================================================
# PERSISTENCE BOOTSTRAP
# ============================================================
from src.infrastructure.database import SessionLocal
from src.infrastructure.seed import bootstrap_database
from src.application.helpers import resolve_factory

# ============================================================
# ROUTERS
# ============================================================
from src.api.ai import router as ai_router
from src.api.audit import router as audit_router
from src.api.auth import router as auth_router
from src.api.decisions import router as decisions_router
from src.api.factories import router as factories_router
from src.api.imports import router as imports_router
from src.api.master_data import router as master_data_router
from src.api.operational_model import router as operational_model_router
from src.api.operations import router as operations_router
from src.api.reports import router as reports_router
from src.api.rules import router as rules_router
from src.api.system import router as system_router

# ============================================================
# 1. إعداد التسجيل والتهيئة
# ============================================================
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-EOS Service Template with Core Platform",
    debug=settings.app_debug,
)

setup_telemetry(app)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://ai-eos.onrender.com",
        "https://ai-eos.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# AUDIT MIDDLEWARE
# ============================================================

def _resolve_factory_alias(factory_id: str):
    """Resolve legacy factory aliases (e.g. "1") to UUIDs for auditing."""
    session = SessionLocal()
    try:
        factory = resolve_factory(session, factory_id)
        return factory.id if factory else None
    finally:
        session.close()


set_factory_resolver(_resolve_factory_alias)
app.middleware("http")(audit_middleware)
logger.info("✅ Audit middleware initialized")

# ============================================================
# DATABASE BOOTSTRAP (create tables + idempotent seed)
# ============================================================
bootstrap_database()
logger.info("✅ Database initialized")

# Initialize event bus
logger.info("🚀 Event bus initialized with registered handlers")

# ============================================================
# ROUTER REGISTRATION
# ============================================================
app.include_router(system_router)
app.include_router(auth_router)
app.include_router(factories_router)
app.include_router(operational_model_router)
app.include_router(imports_router)
app.include_router(rules_router)
app.include_router(decisions_router)
app.include_router(master_data_router)
app.include_router(operations_router)
app.include_router(reports_router)
app.include_router(ai_router)
app.include_router(audit_router)

logger.info("✅ All routers registered")
