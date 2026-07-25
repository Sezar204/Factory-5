"""Master Data API routes.

Products, Customers, Suppliers, Machines, Production Lines and versioned
BOMs. All routes are factory-scoped and require authentication; writes
require the operator or admin role.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.auth import get_current_user_dependency, require_role
from src.api.deps import get_db, get_factory
from src.application.helpers import parse_uuid
from src.application.master_data import (
    BOMService,
    CustomerService,
    DomainError,
    DuplicateError,
    MachineService,
    NotFoundError,
    ProductService,
    ProductionLineService,
    SupplierService,
)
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
from src.domain.models.factory import Factory

router = APIRouter(prefix="/api/v1/factories/{factory_id}", tags=["master-data"])

write_access = require_role(["operator", "admin"])


def _parse_id(value: str, what: str):
    parsed = parse_uuid(value)
    if parsed is None:
        raise HTTPException(status_code=400, detail=f"Invalid {what} id")
    return parsed


# ---------------- Products ----------------

@router.get("/products")
async def list_products(
    active_only: bool = False,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return ProductService(db, factory.id).list(active_only=active_only)


@router.post("/products", status_code=201)
async def create_product(
    payload: ProductCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return ProductService(db, factory.id).create(payload)
    except DuplicateError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/products/{product_id}")
async def get_product(
    product_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    try:
        return ProductService(db, factory.id).get(_parse_id(product_id, "product"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/products/{product_id}")
async def update_product(
    product_id: str,
    payload: ProductUpdate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        product = ProductService(db, factory.id).get(_parse_id(product_id, "product"))
        data = payload.model_dump(exclude_unset=True)
        if "sku" in data and data["sku"] != product.sku:
            raise HTTPException(status_code=409, detail="SKU changes are not allowed")
        return ProductService(db, factory.id).update(product.id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/products/{product_id}")
async def archive_product(
    product_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        ProductService(db, factory.id).archive(_parse_id(product_id, "product"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Product archived"}


# ---------------- Customers ----------------

@router.get("/customers")
async def list_customers(
    active_only: bool = False,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return CustomerService(db, factory.id).list(active_only=active_only)


@router.post("/customers", status_code=201)
async def create_customer(
    payload: CustomerCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    return CustomerService(db, factory.id).create(payload)


@router.put("/customers/{customer_id}")
async def update_customer(
    customer_id: str,
    payload: CustomerUpdate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return CustomerService(db, factory.id).update(_parse_id(customer_id, "customer"), payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/customers/{customer_id}")
async def archive_customer(
    customer_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        CustomerService(db, factory.id).archive(_parse_id(customer_id, "customer"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Customer archived"}


# ---------------- Suppliers ----------------

@router.get("/suppliers")
async def list_suppliers(
    active_only: bool = False,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return SupplierService(db, factory.id).list(active_only=active_only)


@router.post("/suppliers", status_code=201)
async def create_supplier(
    payload: SupplierCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    return SupplierService(db, factory.id).create(payload)


@router.put("/suppliers/{supplier_id}")
async def update_supplier(
    supplier_id: str,
    payload: SupplierUpdate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return SupplierService(db, factory.id).update(_parse_id(supplier_id, "supplier"), payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/suppliers/{supplier_id}")
async def archive_supplier(
    supplier_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        SupplierService(db, factory.id).archive(_parse_id(supplier_id, "supplier"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Supplier archived"}


# ---------------- Machines ----------------

@router.get("/machines")
async def list_machines(
    active_only: bool = False,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return MachineService(db, factory.id).list(active_only=active_only)


@router.post("/machines", status_code=201)
async def create_machine(
    payload: MachineCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    return MachineService(db, factory.id).create(payload)


@router.put("/machines/{machine_id}")
async def update_machine(
    machine_id: str,
    payload: MachineUpdate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return MachineService(db, factory.id).update(_parse_id(machine_id, "machine"), payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/machines/{machine_id}")
async def archive_machine(
    machine_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        MachineService(db, factory.id).archive(_parse_id(machine_id, "machine"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Machine archived"}


# ---------------- Production Lines ----------------

@router.get("/production-lines")
async def list_production_lines(
    active_only: bool = False,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return ProductionLineService(db, factory.id).list(active_only=active_only)


@router.post("/production-lines", status_code=201)
async def create_production_line(
    payload: ProductionLineCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    return ProductionLineService(db, factory.id).create(payload)


@router.get("/production-lines/{line_id}/machines")
async def list_line_machines(
    line_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    try:
        return ProductionLineService(db, factory.id).machines_for_line(_parse_id(line_id, "line"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/production-lines/{line_id}")
async def update_production_line(
    line_id: str,
    payload: ProductionLineUpdate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return ProductionLineService(db, factory.id).update(_parse_id(line_id, "line"), payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ---------------- BOMs (versioned) ----------------

@router.get("/products/{product_id}/bom")
async def get_active_bom(
    product_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    try:
        return BOMService(db, factory.id).get_active(_parse_id(product_id, "product"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/products/{product_id}/bom/versions")
async def list_bom_versions(
    product_id: str,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    try:
        return BOMService(db, factory.id).list_versions(_parse_id(product_id, "product"))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/products/{product_id}/bom", status_code=201)
async def create_bom_revision(
    product_id: str,
    payload: BOMCreate,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
    token_data=Depends(write_access),
):
    try:
        return BOMService(db, factory.id).create_revision(
            _parse_id(product_id, "product"),
            payload,
            created_by=token_data.get("sub"),
        )
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except DomainError as e:
        raise HTTPException(status_code=400, detail=str(e))
