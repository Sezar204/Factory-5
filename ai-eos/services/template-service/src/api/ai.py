"""AI API routes (AI layer).

Recommendation generation enriches the request context with the Operational
Model (Source of Truth, principle #7) and active alerts before delegating to
``core.ai_service``. Phase 4 makes the provider selection, knowledge-first
behavior, and RAG retrieval real.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_factory
from src.application.operational_model import OperationalModelService
from src.application.rules import AlertService
from src.core.ai_service import ai_service
from src.core.logging import get_logger
from src.domain.models.ai import AIRecommendationRequest, RAGContext
from src.domain.models.factory import Factory

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/factories/{factory_id}/ai", tags=["ai"])


@router.post("/recommend")
async def generate_ai_recommendation(
    request: AIRecommendationRequest,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    """Generate an AI recommendation."""
    request.factory_id = factory.id
    request.context["factory_name"] = factory.name
    request.context["factory_status"] = factory.status.model_dump()
    request.context["data_quality"] = factory.data_quality_score

    model = OperationalModelService(db).get_or_create_default(factory.id)
    request.context["operational_model"] = {
        "version": model.version,
        "overall_health": model.overall_health,
        "demand_summary": model.get_demand_summary(),
        "supply_summary": model.get_supply_summary(),
        "capacity_summary": model.get_capacity_summary(),
    }

    alerts = AlertService(db, factory.id).list_alerts(status="active")
    request.context["active_alerts"] = [
        {"title": a.title, "severity": a.severity}
        for a in alerts
    ]

    try:
        result = await ai_service.generate_recommendation(request)
        return result
    except Exception as e:
        logger.error(f"❌ AI recommendation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI recommendation failed: {str(e)}"
        )


@router.get("/memory")
async def get_ai_memory(factory: Factory = Depends(get_factory)):
    return ai_service.get_all_memories(factory.id)


@router.post("/memory")
async def set_ai_memory(
    key: str,
    value: str,
    factory: Factory = Depends(get_factory),
):
    memory = ai_service.set_memory(factory.id, key, value)
    return {"message": "Memory set", "id": memory.id}


@router.post("/rag")
async def rag_search(
    context: RAGContext,
    factory: Factory = Depends(get_factory),
):
    context.factory_id = factory.id
    return await ai_service.rag_search(context)


@router.get("/prompts")
async def get_prompt_templates(factory: Factory = Depends(get_factory)):
    return ai_service.get_prompt_templates()


@router.get("/models")
async def get_ai_models(factory: Factory = Depends(get_factory)):
    return ai_service.get_models()
