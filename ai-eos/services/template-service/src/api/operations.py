"""Operations API routes (Operations screens).

Inventory, production lines, top products, supplier performance and
machine maintenance data are now served from the Master Data context
(Phase 2a) through contract-preserving read views. Time-series endpoints
(daily production, monthly sales) and order lists remain legacy demo data
until the Operations context (Phase 2b) and Analytics (Phase 2d) replace
them with real order/aggregate models.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_factory
from src.application.helpers import resolve_factory
from src.application.master_data import LegacyOperationsViews
from src.domain.models.factory import Factory

router = APIRouter(prefix="/api/v1/factories/{factory_id}", tags=["operations"])


# ---------------- Inventory (from Product master data) ----------------

@router.get("/inventory")
async def get_inventory(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return LegacyOperationsViews(db, factory.id).inventory_view()


@router.get("/inventory/{item_id}")
async def get_inventory_item(
    item_id: int,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    item = LegacyOperationsViews(db, factory.id).inventory_item_view(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


# ---------------- Production ----------------

@router.get("/production/lines")
async def get_production_lines(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return LegacyOperationsViews(db, factory.id).production_lines_view()


# Legacy aggregate demo data (Phase 2d computes these from the Operational Model)
_production_daily = [
    {"day": "Mon", "production": 920, "target": 900},
    {"day": "Tue", "production": 1050, "target": 950},
    {"day": "Wed", "production": 980, "target": 950},
    {"day": "Thu", "production": 1100, "target": 1000},
    {"day": "Fri", "production": 1020, "target": 1000},
    {"day": "Sat", "production": 800, "target": 850},
    {"day": "Sun", "production": 650, "target": 700},
]


@router.get("/production/daily")
async def get_production_daily(factory_id: str):
    return _production_daily


# ---------------- Sales ----------------

# Legacy aggregate demo data (Phase 2b/2d)
_sales_data = [
    {"month": "Jan", "sales": 4000, "target": 4200},
    {"month": "Feb", "sales": 4500, "target": 4300},
    {"month": "Mar", "sales": 4800, "target": 4500},
    {"month": "Apr", "sales": 5200, "target": 4800},
    {"month": "May", "sales": 5600, "target": 5200},
    {"month": "Jun", "sales": 5900, "target": 5600},
]


@router.get("/sales")
async def get_sales(factory_id: str):
    return _sales_data


@router.get("/sales/top-products")
async def get_top_products(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return LegacyOperationsViews(db, factory.id).top_products_view()


# ---------------- Purchasing ----------------

@router.get("/purchasing/suppliers")
async def get_purchasing_suppliers(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return LegacyOperationsViews(db, factory.id).suppliers_view()


# Legacy demo data until Phase 2b (PurchaseOrder)
_purchasing_orders = [
    {"id": "PO-001", "supplier": "Dairy Inc", "material": "Milk", "quantity": 500, "status": "Received", "date": "2026-07-20"},
    {"id": "PO-002", "supplier": "Sugar Co", "material": "Sugar", "quantity": 300, "status": "In Transit", "date": "2026-07-22"},
    {"id": "PO-003", "supplier": "Packaging Ltd", "material": "Boxes", "quantity": 1000, "status": "Pending", "date": "2026-07-25"},
    {"id": "PO-004", "supplier": "Fruit Supply", "material": "Fruit", "quantity": 200, "status": "Received", "date": "2026-07-18"},
    {"id": "PO-005", "supplier": "Dairy Inc", "material": "Cream", "quantity": 150, "status": "Pending", "date": "2026-07-26"},
]


@router.get("/purchasing/orders")
async def get_purchasing_orders(factory_id: str):
    return _purchasing_orders


# ---------------- Maintenance ----------------

@router.get("/maintenance")
async def get_maintenance(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    return LegacyOperationsViews(db, factory.id).machines_view()


# Legacy demo data (maintenance work orders — not yet a bounded context)
_maintenance_tasks = [
    {"id": "MT-001", "machine": "Filler A", "type": "Preventive", "status": "In Progress", "date": "2026-07-24"},
    {"id": "MT-002", "machine": "Packager", "type": "Corrective", "status": "Scheduled", "date": "2026-07-25"},
    {"id": "MT-003", "machine": "Labeler", "type": "Preventive", "status": "Completed", "date": "2026-07-23"},
    {"id": "MT-004", "machine": "Filler B", "type": "Emergency", "status": "Pending", "date": "2026-07-22"},
    {"id": "MT-005", "machine": "Filler A", "type": "Corrective", "status": "Scheduled", "date": "2026-07-26"},
]


@router.get("/maintenance/tasks")
async def get_maintenance_tasks(factory_id: str):
    return _maintenance_tasks
