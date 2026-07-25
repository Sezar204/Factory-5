"""Master Data repositories — all factory-scoped in SQL."""

from typing import Generic, List, Optional, Type, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.domain.models.master_data import (
    BOM,
    Customer,
    Machine,
    Product,
    ProductionLine,
    Supplier,
)
from src.infrastructure.models import (
    BOMRow,
    CustomerRow,
    MachineRow,
    ProductRow,
    ProductionLineRow,
    SupplierRow,
)

DomainT = TypeVar("DomainT", bound=BaseModel)
RowT = TypeVar("RowT")


def _dump(model: BaseModel) -> dict:
    data = model.model_dump(mode="json")
    # Do not persist derived/computed values; they are recomputed on load.
    for key in set(data) - set(type(model).model_fields):
        data.pop(key, None)
    return data


class FactoryScopedRepository(Generic[DomainT, RowT]):
    """Generic master-data repository with SQL-level factory scoping."""

    row_type: Type[RowT]
    domain_type: Type[DomainT]

    def __init__(self, session: Session):
        self.session = session

    # --- mapping -------------------------------------------------------

    def _to_domain(self, row: RowT) -> DomainT:
        return self.domain_type(**row.payload)

    def _row_for(self, factory_id: UUID, entity_id: UUID) -> Optional[RowT]:
        return (
            self.session.query(self.row_type)
            .filter(
                self.row_type.factory_id == factory_id,
                self.row_type.id == entity_id,
            )
            .one_or_none()
        )

    def _scalars(self, entity: DomainT) -> dict:
        """Scalar column values kept in sync with the payload. Override."""
        return {}

    # --- queries --------------------------------------------------------

    def list_by_factory(self, factory_id: UUID, active_only: bool = False) -> List[DomainT]:
        query = self.session.query(self.row_type).filter(
            self.row_type.factory_id == factory_id
        )
        if active_only:
            query = query.filter(self.row_type.is_active.is_(True))
        rows = query.order_by(self.row_type.seq).all()
        return [self._to_domain(r) for r in rows]

    def get_for_factory(self, factory_id: UUID, entity_id: UUID) -> Optional[DomainT]:
        row = self._row_for(factory_id, entity_id)
        return self._to_domain(row) if row else None

    # --- writes ----------------------------------------------------------

    def add(self, entity: DomainT) -> DomainT:
        row = self.row_type(
            id=entity.id,
            factory_id=entity.factory_id,
            payload=_dump(entity),
            created_at=entity.created_at,
            **self._scalars(entity),
        )
        self.session.add(row)
        self.session.commit()
        return entity

    def update(self, entity: DomainT) -> DomainT:
        row = self._row_for(entity.factory_id, entity.id)
        if row is None:
            raise ValueError(f"{self.domain_type.__name__} with id {entity.id} not found")
        row.payload = _dump(entity)
        for key, value in self._scalars(entity).items():
            setattr(row, key, value)
        self.session.commit()
        return entity


class ProductRepository(FactoryScopedRepository[Product, ProductRow]):
    row_type = ProductRow
    domain_type = Product

    def _scalars(self, p: Product) -> dict:
        return {
            "sku": p.sku,
            "name": p.name,
            "category": p.category.value,
            "is_active": p.is_active,
            "stock_quantity": p.stock_quantity,
            "reorder_level": p.reorder_level,
        }

    def get_by_sku(self, factory_id: UUID, sku: str) -> Optional[Product]:
        row = (
            self.session.query(ProductRow)
            .filter(ProductRow.factory_id == factory_id, ProductRow.sku == sku)
            .one_or_none()
        )
        return self._to_domain(row) if row else None


class CustomerRepository(FactoryScopedRepository[Customer, CustomerRow]):
    row_type = CustomerRow
    domain_type = Customer

    def _scalars(self, c: Customer) -> dict:
        return {"code": c.code, "name": c.name, "is_active": c.is_active}


class SupplierRepository(FactoryScopedRepository[Supplier, SupplierRow]):
    row_type = SupplierRow
    domain_type = Supplier

    def _scalars(self, s: Supplier) -> dict:
        return {"code": s.code, "name": s.name, "is_active": s.is_active}


class BOMRepository(FactoryScopedRepository[BOM, BOMRow]):
    row_type = BOMRow
    domain_type = BOM

    def _scalars(self, b: BOM) -> dict:
        return {
            "bom_id": b.bom_id,
            "product_id": b.product_id,
            "version": b.version,
            "is_active": b.is_active,
        }

    def get_active_for_product(self, factory_id: UUID, product_id: UUID) -> Optional[BOM]:
        row = (
            self.session.query(BOMRow)
            .filter(
                BOMRow.factory_id == factory_id,
                BOMRow.product_id == product_id,
                BOMRow.is_active.is_(True),
            )
            .one_or_none()
        )
        return self._to_domain(row) if row else None

    def list_versions_for_product(self, factory_id: UUID, product_id: UUID) -> List[BOM]:
        rows = (
            self.session.query(BOMRow)
            .filter(BOMRow.factory_id == factory_id, BOMRow.product_id == product_id)
            .order_by(BOMRow.version.desc())
            .all()
        )
        return [self._to_domain(r) for r in rows]


class MachineRepository(FactoryScopedRepository[Machine, MachineRow]):
    row_type = MachineRow
    domain_type = Machine

    def _scalars(self, m: Machine) -> dict:
        return {
            "code": m.code,
            "name": m.name,
            "line_id": m.line_id,
            "status": m.status.value,
            "is_active": m.is_active,
        }


class ProductionLineRepository(FactoryScopedRepository[ProductionLine, ProductionLineRow]):
    row_type = ProductionLineRow
    domain_type = ProductionLine

    def _scalars(self, pl: ProductionLine) -> dict:
        return {
            "code": pl.code,
            "name": pl.name,
            "status": pl.status.value,
            "is_active": pl.is_active,
        }
