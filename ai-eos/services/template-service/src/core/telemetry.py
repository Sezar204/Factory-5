from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from fastapi import FastAPI
from sqlalchemy import create_engine
from .config import settings


def setup_telemetry(app: FastAPI):
    """Setup OpenTelemetry tracing."""

    # Allow disabling telemetry entirely (tests, minimal environments).
    import os
    if os.environ.get("DISABLE_TELEMETRY", "").lower() in ("1", "true", "yes"):
        return None

    # إنشاء TracerProvider
    provider = TracerProvider()
    
    # إضافة معالج لتصدير البيانات (console للتطوير)
    console_exporter = ConsoleSpanExporter()
    processor = BatchSpanProcessor(console_exporter)
    provider.add_span_processor(processor)
    
    # تعيين TracerProvider العالمي
    trace.set_tracer_provider(provider)
    
    # تثبيت FastAPI Instrumentation
    FastAPIInstrumentor.instrument_app(app)
    
    # تثبيت SQLAlchemy Instrumentation (عند استخدام قاعدة البيانات)
    # SQLAlchemyInstrumentor().instrument(engine=engine)
    
    return provider


def get_tracer():
    """Get tracer instance for creating spans."""
    return trace.get_tracer(__name__)