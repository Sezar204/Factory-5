import logging
import sys
from pythonjsonlogger import jsonlogger
from .config import settings


def setup_logging():
    """Configure structured JSON logging."""
    
    # إزالة المعالج الافتراضي
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    
    # إنشاء معالج مع تنسيق JSON
    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s %(correlation_id)s",
        datefmt="%Y-%m-%dT%H:%M:%SZ",
        rename_fields={
            "asctime": "timestamp",
            "name": "logger",
            "levelname": "level",
        }
    )
    handler.setFormatter(formatter)
    
    # تعيين مستوى التسجيل
    level = logging.DEBUG if settings.app_debug else logging.INFO
    root_logger.setLevel(level)
    root_logger.addHandler(handler)
    
    # إيقاف التسجيلات غير الضرورية من المكتبات الخارجية
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)