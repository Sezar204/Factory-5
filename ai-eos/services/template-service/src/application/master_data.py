"""Master Data context — use cases.

Also owns the *legacy read views* used by the operations screens
(inventory list, production lines, top products, supplier performance,
machine maintenance) so those endpoints now read from real Master Data
instead of demo dicts, while keeping their historical response shapes.

Legacy ordinal ids: the old UI/tests address inventory items etc. by small
integers. Views expose a per-factory 1-based ordinal derived from stable
creation order; internally everything is keyed by UUID.
"""

import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.application.schemas import (
    BOMCreate,
    CustomerCreate,
    CustomerUpdate,
    MachineCreate,
    MachineUpdate,
    ProductCreate,
    ProductUpdate,
    ProductionLineCreate,
    ProductionLineUpdate,
    SupplierCreate,
    SupplierUpdate,
)
from src.domain.models.master_data import (
    BOM,
    Customer,
    Machine,
    Product,
    ProductionLine,
    Supplier,
)
from src.infrastructure.master_data_repositories import (
    BOMRepository,
    CustomerRepository,
    MachineRepository,
    ProductRepository,
    ProductionLineRepository,
    SupplierRepository,
)

logger = logging.getLogger(__name__)


class DomainError(Exception):
    """Business rule violation (HTTP 400)."""


class NotFoundError(Exception):
    """Aggregate missing within the factory (HTTP 404)."""


class DuplicateError(Exception):
    """Uniqueness violation within the factory (HTTP 409)."""


# ---------------------------------------------------------------------------
# Generic CRUD base
# ---------------------------------------------------------------------------

class MasterDataService:
    repo_type = None
    domain_name = "entity"

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.repo = self.repo_type(session)

    def list(self, active_only: bool = False) -> List:
        return self.repo.list_by_factory(self.factory_id, active_only=active_only)

    def get(self, entity_id: UUID):
        entity = self.repo.get_for_factory(self.factory_id, entity_id)
        if entity is None:
            raise NotFoundError(f"{self.domain_name.capitalize()} not found")
        return entity

    def update(self, entity_id: UUID, payload):
        entity = self.get(entity_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(entity, field, value)
        from datetime import datetime

        entity.updated_at = datetime.utcnow()
        self.repo.update(entity)
        return entity

    def archive(self, entity_id: UUID):
        """Soft delete: master data is archived, never wiped."""
        entity = self.get(entity_id)
        entity.is_active = False
        from datetime import datetime

        entity.updated_at = datetime.utcnow()
        self.repo.update(entity)
        return entity


class ProductService(MasterDataService):
    repo_type = ProductRepository
    domain_name = "product"

    def create(self, payload: ProductCreate) -> Product:
        if self.repo.get_by_sku(self.factory_id, payload.sku) is not None:
            raise DuplicateError(f"Product with sku {payload.sku} already exists")
        product = Product(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(product)
        logger.info(f"Product created: {product.name} ({product.id}) for factory {self.factory_id}")
        return product


class CustomerService(MasterDataService):
    repo_type = CustomerRepository
    domain_name = "customer"

    def create(self, payload: CustomerCreate) -> Customer:
        customer = Customer(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(customer)
        return customer


class SupplierService(MasterDataService):
    repo_type = SupplierRepository
    domain_name = "supplier"

    def create(self, payload: SupplierCreate) -> Supplier:
        supplier = Supplier(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(supplier)
        return supplier


class MachineService(MasterDataService):
    repo_type = MachineRepository
    domain_name = "machine"

    def create(self, payload: MachineCreate) -> Machine:
        machine = Machine(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(machine)
        return machine


class ProductionLineService(MasterDataService):
    repo_type = ProductionLineRepository
    domain_name = "production line"

    def create(self, payload: ProductionLineCreate) -> ProductionLine:
        line = ProductionLine(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(line)
        return line

    def machines_for_line(self, line_id: UUID) -> List[Machine]:
        line = self.get(line_id)
        machines = MachineRepository(self.repo.session).list_by_factory(self.factory_id)
        return [m for m in machines if m.line_id == line.id]


class BOMService:
    """BOM revisions are immutable; posting a BOM for a product creates the
    next version and supersedes the previously active one."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.repo = BOMRepository(session)
        self.session = session

    def get_active(self, product_id: UUID) -> BOM:
        # Validate the product belongs to this factory first.
        ProductService(self.session, self.factory_id).get(product_id)
        bom = self.repo.get_active_for_product(self.factory_id, product_id)
        if bom is None:
            raise NotFoundError("BOM not found for product")
        return bom

    def list_versions(self, product_id: UUID) -> List[BOM]:
        ProductService(self.session, self.factory_id).get(product_id)
        return self.repo.list_versions_for_product(self.factory_id, product_id)

    def create_revision(self, product_id: UUID, payload: BOMCreate, created_by: Optional[str] = None) -> BOM:
        product = ProductService(self.session, self.factory_id).get(product_id)

        # Validate referenced materials belong to this factory.
        product_repo = ProductRepository(self.session)
        for item in payload.items:
            material = product_repo.get_for_factory(self.factory_id, item.material_product_id)
            if material is None:
                raise DomainError(f"BOM material {item.material_product_id} is not a product of this factory")

        current = self.repo.get_active_for_product(self.factory_id, product_id)
        if current is not None:
            current.is_active = False
            self.repo.update(current)
            version = current.version + 1
            bom_id = current.bom_id
        else:
            version = 1
            from uuid import uuid4

            bom_id = uuid4()

        bom = BOM(
            bom_id=bom_id,
            factory_id=self.factory_id,
            product_id=product.id,
            version=version,
            items=payload.items,
            notes=payload.notes,
            is_active=True,
            created_by=created_by,
        )
        self.repo.add(bom)
        logger.info(
            f"BOM v{version} created for product {product.name} in factory {self.factory_id}"
        )
        return bom


# ---------------------------------------------------------------------------
# Legacy read views (contract-compatible with the old demo endpoints)
# ---------------------------------------------------------------------------

class LegacyOperationsViews:
    """Read models feeding the legacy operations-screen endpoints."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.session = session

    # --- Inventory -------------------------------------------------------

    def inventory_view(self) -> List[Dict[str, Any]]:
        products = ProductRepository(self.session).list_by_factory(
            self.factory_id, active_only=True
        )
        return [
            {
                "id": index,
                "product_id": str(p.id),
                "name": p.name,
                "quantity": p.stock_quantity,
                "reorderLevel": p.reorder_level,
                "value": p.stock_value,
                "status": p.stock_status,
            }
            for index, p in enumerate(products, start=1)
        ]

    def inventory_item_view(self, ordinal: int) -> Optional[Dict[str, Any]]:
        items = self.inventory_view()
        if ordinal < 1 or ordinal > len(items):
            return None
        return items[ordinal - 1]

    # --- Production ------------------------------------------------------

    def production_lines_view(self) -> List[Dict[str, Any]]:
        lines = ProductionLineRepository(self.session).list_by_factory(
            self.factory_id, active_only=True
        )
        return [
            {
                "id": index,
                "line_id": str(line.id),
                "line": line.name,
                "target": line.target_units,
                "actual": line.actual_units,
                "efficiency": line.efficiency,
            }
            for index, line in enumerate(lines, start=1)
        ]

    # --- Sales -----------------------------------------------------------

    def top_products_view(self, limit: int = 5) -> List[Dict[str, Any]]:
        products = ProductRepository(self.session).list_by_factory(
            self.factory_id, active_only=True
        )
        sellers = [p for p in products if p.sales_to_date > 0]
        ranked = sorted(sellers, key=lambda p: p.sales_to_date, reverse=True)[:limit]
        return [
            {
                "id": index,
                "product_id": str(p.id),
                "product": p.name,
                "sales": p.sales_to_date,
                "revenue": p.revenue_to_date,
            }
            for index, p in enumerate(ranked, start=1)
        ]

    # --- Purchasing ------------------------------------------------------

    def suppliers_view(self) -> List[Dict[str, Any]]:
        suppliers = SupplierRepository(self.session).list_by_factory(
            self.factory_id, active_only=True
        )
        return [
            {
                "id": index,
                "supplier_id": str(s.id),
                "supplier": s.name,
                "orders": s.orders_count,
                "onTime": s.on_time_deliveries,
                "late": s.late_deliveries,
            }
            for index, s in enumerate(suppliers, start=1)
        ]

    # --- Maintenance -----------------------------------------------------

    def machines_view(self) -> List[Dict[str, Any]]:
        machines = MachineRepository(self.session).list_by_factory(
            self.factory_id, active_only=True
        )
        return [
            {
                "id": index,
                "machine_id": str(m.id),
                "machine": m.name,
                "downtime": m.downtime_hours,
                "maintenance": m.maintenance_hours,
                "total": m.total_lost_hours,
            }
            for index, m in enumerate(machines, start=1)
        ]
