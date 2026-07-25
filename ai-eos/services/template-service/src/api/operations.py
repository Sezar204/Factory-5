"""Operations API routes (legacy raw-data endpoints).

⚠️ These endpoints still serve the legacy in-memory demo datasets that used
to live in ``api/main.py``. They are intentionally NOT migrated to database
tables: Phase 2 replaces them with real Master Data / Operations context
models (Product, Machine, ProductionLine, SalesOrder, InventoryItem, ...)
rather than persisting these ad-hoc dicts as-is.

Known limitation (to be fixed in Phases 2–3): responses are not yet scoped
per factory.
"""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1/factories/{factory_id}", tags=["operations"])


# ============================================================
# Inventory (legacy demo data — replaced by Master Data in Phase 2)
# ============================================================
_inventory_items = [
    {"id": 1, "name": "Vanilla Ice Cream", "quantity": 1250, "reorderLevel": 500, "value": 25000, "status": "In Stock"},
    {"id": 2, "name": "Chocolate Ice Cream", "quantity": 850, "reorderLevel": 300, "value": 17000, "status": "In Stock"},
    {"id": 3, "name": "Strawberry Ice Cream", "quantity": 320, "reorderLevel": 400, "value": 6400, "status": "Low Stock"},
    {"id": 4, "name": "Tissue Box", "quantity": 620, "reorderLevel": 200, "value": 12400, "status": "In Stock"},
    {"id": 5, "name": "Paper Towel", "quantity": 180, "reorderLevel": 250, "value": 3600, "status": "Out of Stock"},
    {"id": 6, "name": "Milk (Raw)", "quantity": 5000, "reorderLevel": 2000, "value": 25000, "status": "In Stock"},
    {"id": 7, "name": "Sugar (Raw)", "quantity": 3000, "reorderLevel": 1500, "value": 9000, "status": "In Stock"},
]

# ============================================================
# Production (legacy demo data)
# ============================================================
_production_lines = [
    {"id": 1, "line": "Line 1", "target": 1200, "actual": 1150, "efficiency": 96},
    {"id": 2, "line": "Line 2", "target": 900, "actual": 820, "efficiency": 91},
    {"id": 3, "line": "Line 3", "target": 700, "actual": 580, "efficiency": 83},
    {"id": 4, "line": "Line 4", "target": 500, "actual": 390, "efficiency": 78},
    {"id": 5, "line": "Line 5", "target": 300, "actual": 280, "efficiency": 93},
]

_production_daily = [
    {"day": "Mon", "production": 920, "target": 900},
    {"day": "Tue", "production": 1050, "target": 950},
    {"day": "Wed", "production": 980, "target": 950},
    {"day": "Thu", "production": 1100, "target": 1000},
    {"day": "Fri", "production": 1020, "target": 1000},
    {"day": "Sat", "production": 800, "target": 850},
    {"day": "Sun", "production": 650, "target": 700},
]

# ============================================================
# Sales (legacy demo data)
# ============================================================
_sales_data = [
    {"month": "Jan", "sales": 4000, "target": 4200},
    {"month": "Feb", "sales": 4500, "target": 4300},
    {"month": "Mar", "sales": 4800, "target": 4500},
    {"month": "Apr", "sales": 5200, "target": 4800},
    {"month": "May", "sales": 5600, "target": 5200},
    {"month": "Jun", "sales": 5900, "target": 5600},
]

_sales_top_products = [
    {"id": 1, "product": "Vanilla Ice Cream", "sales": 1200, "revenue": 6000},
    {"id": 2, "product": "Chocolate Ice Cream", "sales": 980, "revenue": 4900},
    {"id": 3, "product": "Strawberry Ice Cream", "sales": 750, "revenue": 3750},
    {"id": 4, "product": "Tissue Box", "sales": 620, "revenue": 3100},
    {"id": 5, "product": "Paper Towel", "sales": 450, "revenue": 2250},
]

# ============================================================
# Purchasing (legacy demo data)
# ============================================================
_purchasing_suppliers = [
    {"id": 1, "supplier": "Dairy Inc", "orders": 45, "onTime": 42, "late": 3},
    {"id": 2, "supplier": "Sugar Co", "orders": 30, "onTime": 28, "late": 2},
    {"id": 3, "supplier": "Packaging Ltd", "orders": 25, "onTime": 20, "late": 5},
    {"id": 4, "supplier": "Fruit Supply", "orders": 20, "onTime": 18, "late": 2},
]

_purchasing_orders = [
    {"id": "PO-001", "supplier": "Dairy Inc", "material": "Milk", "quantity": 500, "status": "Received", "date": "2026-07-20"},
    {"id": "PO-002", "supplier": "Sugar Co", "material": "Sugar", "quantity": 300, "status": "In Transit", "date": "2026-07-22"},
    {"id": "PO-003", "supplier": "Packaging Ltd", "material": "Boxes", "quantity": 1000, "status": "Pending", "date": "2026-07-25"},
    {"id": "PO-004", "supplier": "Fruit Supply", "material": "Fruit", "quantity": 200, "status": "Received", "date": "2026-07-18"},
    {"id": "PO-005", "supplier": "Dairy Inc", "material": "Cream", "quantity": 150, "status": "Pending", "date": "2026-07-26"},
]

# ============================================================
# Maintenance (legacy demo data)
# ============================================================
_maintenance_data = [
    {"id": 1, "machine": "Filler A", "downtime": 4.5, "maintenance": 2.0, "total": 6.5},
    {"id": 2, "machine": "Filler B", "downtime": 2.0, "maintenance": 1.5, "total": 3.5},
    {"id": 3, "machine": "Packager", "downtime": 3.0, "maintenance": 2.5, "total": 5.5},
    {"id": 4, "machine": "Labeler", "downtime": 1.5, "maintenance": 1.0, "total": 2.5},
]

_maintenance_tasks = [
    {"id": "MT-001", "machine": "Filler A", "type": "Preventive", "status": "In Progress", "date": "2026-07-24"},
    {"id": "MT-002", "machine": "Packager", "type": "Corrective", "status": "Scheduled", "date": "2026-07-25"},
    {"id": "MT-003", "machine": "Labeler", "type": "Preventive", "status": "Completed", "date": "2026-07-23"},
    {"id": "MT-004", "machine": "Filler B", "type": "Emergency", "status": "Pending", "date": "2026-07-22"},
    {"id": "MT-005", "machine": "Filler A", "type": "Corrective", "status": "Scheduled", "date": "2026-07-26"},
]


# ---------------- Inventory ----------------

@router.get("/inventory")
async def get_inventory(factory_id: str):
    return _inventory_items


@router.get("/inventory/{item_id}")
async def get_inventory_item(factory_id: str, item_id: int):
    for item in _inventory_items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


# ---------------- Production ----------------

@router.get("/production/lines")
async def get_production_lines(factory_id: str):
    return _production_lines


@router.get("/production/daily")
async def get_production_daily(factory_id: str):
    return _production_daily


# ---------------- Sales ----------------

@router.get("/sales")
async def get_sales(factory_id: str):
    return _sales_data


@router.get("/sales/top-products")
async def get_top_products(factory_id: str):
    return _sales_top_products


# ---------------- Purchasing ----------------

@router.get("/purchasing/suppliers")
async def get_purchasing_suppliers(factory_id: str):
    return _purchasing_suppliers


@router.get("/purchasing/orders")
async def get_purchasing_orders(factory_id: str):
    return _purchasing_orders


# ---------------- Maintenance ----------------

@router.get("/maintenance")
async def get_maintenance(factory_id: str):
    return _maintenance_data


@router.get("/maintenance/tasks")
async def get_maintenance_tasks(factory_id: str):
    return _maintenance_tasks
