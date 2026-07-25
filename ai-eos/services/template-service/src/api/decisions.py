"""Decision API routes: decisions, recommendations and tasks.

Human-in-the-Loop (principle #1): write operations here never execute a
decision automatically. Recommendations become *pending* decisions only
when a human accepts them.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_factory
from src.application.decisions import (
    DecisionService,
    DomainError,
    NotFoundError,
    RecommendationService,
    TaskService,
)
from src.application.helpers import parse_uuid
from src.application.schemas import DecisionCreate, RecommendationCreate, TaskCreate
from src.domain.models.decision import DecisionStatus
from src.domain.models.factory import Factory

router = APIRouter(prefix="/api/v1/factories/{factory_id}", tags=["decisions"])


def _parse_id(value: str, what: str):
    parsed = parse_uuid(value)
    if parsed is None:
        raise HTTPException(status_code=400, detail=f"Invalid {what} id")
    return parsed


def _not_found(e: NotFoundError):
    return HTTPException(status_code=404, detail=str(e))


def _domain_error(e: DomainError):
    return HTTPException(status_code=400, detail=str(e))


# ---------------- Decisions ----------------

@router.get("/decisions")
async def get_decisions(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return DecisionService(db, factory.id).list_decisions()


@router.get("/decisions/{decision_id}")
async def get_decision(
    decision_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        return DecisionService(db, factory.id).get_decision(_parse_id(decision_id, "decision"))
    except NotFoundError as e:
        raise _not_found(e)


@router.post("/decisions")
async def create_decision(
    payload: DecisionCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return DecisionService(db, factory.id).create_decision(payload)


@router.post("/decisions/{decision_id}/transition")
async def transition_decision(
    decision_id: str,
    new_status: DecisionStatus,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        DecisionService(db, factory.id).transition_decision(
            _parse_id(decision_id, "decision"), new_status
        )
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": f"Decision transitioned to {new_status}"}


@router.post("/decisions/{decision_id}/approve")
async def approve_decision(
    decision_id: str,
    approved_by: str = "user",
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        DecisionService(db, factory.id).approve_decision(
            _parse_id(decision_id, "decision"), approved_by
        )
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": "Decision approved"}


# ---------------- Recommendations ----------------

@router.get("/recommendations")
async def get_recommendations(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return RecommendationService(db, factory.id).list_recommendations()


@router.post("/recommendations")
async def create_recommendation(
    payload: RecommendationCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return RecommendationService(db, factory.id).create_recommendation(payload)


@router.post("/recommendations/{rec_id}/accept")
async def accept_recommendation(
    rec_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        rec, decision = RecommendationService(db, factory.id).accept(
            _parse_id(rec_id, "recommendation")
        )
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": "Recommendation accepted", "decision_id": decision.id}


@router.post("/recommendations/{rec_id}/reject")
async def reject_recommendation(
    rec_id: str,
    reason: str = "Not suitable",
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        RecommendationService(db, factory.id).reject(
            _parse_id(rec_id, "recommendation"), reason
        )
    except NotFoundError as e:
        raise _not_found(e)
    return {"message": "Recommendation rejected"}


# ---------------- Tasks ----------------

@router.get("/tasks/open")
async def get_open_tasks(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return TaskService(db, factory.id).list_tasks(open_only=True)


@router.get("/tasks")
async def get_tasks(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return TaskService(db, factory.id).list_tasks()


@router.post("/tasks")
async def create_task(
    payload: TaskCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return TaskService(db, factory.id).create_task(payload)


@router.post("/tasks/{task_id}/start")
async def start_task(
    task_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        TaskService(db, factory.id).start_task(_parse_id(task_id, "task"))
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": "Task started"}


@router.post("/tasks/{task_id}/complete")
async def complete_task(
    task_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        TaskService(db, factory.id).complete_task(_parse_id(task_id, "task"))
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": "Task completed"}


@router.post("/tasks/{task_id}/verify")
async def verify_task(
    task_id: str,
    verified_by: str = "user",
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    try:
        TaskService(db, factory.id).verify_task(_parse_id(task_id, "task"), verified_by)
    except NotFoundError as e:
        raise _not_found(e)
    except DomainError as e:
        raise _domain_error(e)
    return {"message": "Task verified"}
