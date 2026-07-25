"""Reports API routes (reports + advanced reports).

Report templates/schedules are still the legacy in-memory demo data from
``api/main.py``. Phase 2d (Analytics) will compute report content from the
Operational Model instead of hardcoded demo numbers.
"""

from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from src.application.helpers import publish_event
from src.domain.models.events import ReportGeneratedEvent

router = APIRouter(prefix="/api/v1/factories/{factory_id}/reports", tags=["reports"])


# ============================================================
# Reports (legacy demo data)
# ============================================================
_reports = [
    {"id": "rep-001", "name": "Daily Production Report", "type": "Production", "format": "PDF", "lastRun": "2026-07-24"},
    {"id": "rep-002", "name": "Weekly Sales Summary", "type": "Sales", "format": "Excel", "lastRun": "2026-07-23"},
    {"id": "rep-003", "name": "Inventory Status", "type": "Inventory", "format": "PDF", "lastRun": "2026-07-22"},
    {"id": "rep-004", "name": "Supplier Performance", "type": "Purchasing", "format": "Excel", "lastRun": "2026-07-21"},
    {"id": "rep-005", "name": "Machine OEE Report", "type": "Maintenance", "format": "PDF", "lastRun": "2026-07-20"},
    {"id": "rep-006", "name": "Executive Dashboard", "type": "Executive", "format": "PDF", "lastRun": "2026-07-19"},
]

# ============================================================
# Advanced Reports (legacy demo data)
# ============================================================
_report_templates = [
    {
        "id": "rpt-001",
        "name": "Production Summary",
        "category": "Production",
        "description": "Summary of production output and efficiency",
        "fields": ["Line", "Output", "Efficiency", "Downtime"],
        "defaultPeriod": "weekly",
        "isActive": True
    },
    {
        "id": "rpt-002",
        "name": "Sales Performance",
        "category": "Sales",
        "description": "Sales trends and revenue analysis",
        "fields": ["Period", "Revenue", "Orders", "Growth"],
        "defaultPeriod": "monthly",
        "isActive": True
    },
    {
        "id": "rpt-003",
        "name": "Inventory Status",
        "category": "Inventory",
        "description": "Stock levels and valuation",
        "fields": ["Product", "Stock", "Value", "Status"],
        "defaultPeriod": "daily",
        "isActive": True
    },
    {
        "id": "rpt-004",
        "name": "Supplier Performance",
        "category": "Purchasing",
        "description": "Supplier delivery and quality",
        "fields": ["Supplier", "Orders", "OnTime", "Quality"],
        "defaultPeriod": "monthly",
        "isActive": True
    },
]

_report_schedules = []


@router.get("")
async def get_reports(factory_id: str):
    return _reports


@router.get("/advanced/templates")
async def get_report_templates(factory_id: str):
    return _report_templates


@router.post("/advanced/generate")
async def generate_advanced_report(factory_id: str, request: dict):
    template_id = request.get("templateId")
    period = request.get("period", "weekly")
    filters = request.get("filters", {})

    template = None
    for t in _report_templates:
        if t["id"] == template_id:
            template = t
            break

    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")

    report_id = f"rpt-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    publish_event(ReportGeneratedEvent(
        report_id=report_id,
        factory_id=factory_id,
        name=template["name"],
        report_type=template["category"]
    ))

    report_data = {
        "id": report_id,
        "templateId": template_id,
        "name": template["name"],
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "period": period,
        "data": [
            {"label": "Category 1", "value": 1000},
            {"label": "Category 2", "value": 1500},
            {"label": "Category 3", "value": 800},
            {"label": "Category 4", "value": 1200},
        ],
        "summary": {
            "total": 4500,
            "average": 1125,
            "max": 1500,
            "min": 800,
        },
        "filters": filters,
    }

    return report_data


@router.post("/advanced/schedule")
async def schedule_report(factory_id: str, request: dict):
    schedule = {
        "id": f"sch-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "factory_id": factory_id,
        "template_id": request.get("templateId"),
        "frequency": request.get("frequency", "weekly"),
        "recipients": request.get("recipients", []),
        "format": request.get("format", "pdf"),
        "isActive": True,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    _report_schedules.append(schedule)
    return schedule


@router.get("/advanced/schedules")
async def get_report_schedules(factory_id: str):
    return [s for s in _report_schedules if s["factory_id"] == factory_id]
