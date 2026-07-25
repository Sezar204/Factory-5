"""Rules + Alerts API routes (Knowledge context)."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_factory
from src.application.helpers import parse_uuid
from src.application.rules import AlertService, RulesService
from src.application.schemas import RuleCreate
from src.domain.models.factory import Factory

router = APIRouter(prefix="/api/v1/factories/{factory_id}", tags=["rules"])


# ---------------- Rules ----------------

@router.get("/rules/all")
async def get_all_rules(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return RulesService(db, factory.id).list_rules(active_only=False)


@router.get("/rules")
async def get_rules(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return RulesService(db, factory.id).list_rules(active_only=True)


@router.post("/rules")
async def create_rule(
    payload: RuleCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    rule = RulesService(db, factory.id).create_rule(payload)
    return {"message": "Rule created", "rule_id": rule.id}


@router.put("/rules/{rule_id}")
async def update_rule(
    rule_id: str,
    payload: RuleCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    parsed = parse_uuid(rule_id)
    if parsed is None:
        raise HTTPException(status_code=400, detail="Invalid rule id")
    rule = RulesService(db, factory.id).update_rule(parsed, payload)
    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"message": "Rule updated"}


@router.delete("/rules/{rule_id}")
async def delete_rule(
    rule_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    parsed = parse_uuid(rule_id)
    if parsed is None:
        raise HTTPException(status_code=400, detail="Invalid rule id")
    if not RulesService(db, factory.id).delete_rule(parsed):
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"message": "Rule deleted"}


@router.post("/rules/execute")
async def execute_rules(
    context: dict,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    results = RulesService(db, factory.id).execute_rules(context)
    return {
        "factory_id": str(factory.id),
        "rules_executed": len(results),
        "results": [
            {
                "rule_id": str(r.rule_id),
                "triggered": r.triggered,
                "alert_id": str(r.alert_id) if r.alert_id else None,
                "message": r.message,
            }
            for r in results
        ],
    }


# ---------------- Alerts ----------------

@router.get("/alerts")
async def get_alerts(
    status: Optional[str] = None,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return AlertService(db, factory.id).list_alerts(status=status)


@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    parsed = parse_uuid(alert_id)
    if parsed is None:
        raise HTTPException(status_code=400, detail="Invalid alert id")
    alert = AlertService(db, factory.id).acknowledge(parsed)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert acknowledged"}


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    notes: Optional[str] = None,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    parsed = parse_uuid(alert_id)
    if parsed is None:
        raise HTTPException(status_code=400, detail="Invalid alert id")
    alert = AlertService(db, factory.id).resolve(parsed, notes=notes)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert resolved"}
