"""master data context

Revision ID: 0002_master_data
Revises: 0001_initial
Create Date: 2026-07-25

Creates the Phase 2a Master Data schema: products, customers, suppliers,
boms (versioned), machines, production_lines.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_master_data"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("sku", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("stock_quantity", sa.Float(), nullable=False),
        sa.Column("reorder_level", sa.Float(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_products_id"), "products", ["id"], unique=True)
    op.create_index(op.f("ix_products_factory_id"), "products", ["factory_id"], unique=False)
    op.create_index(op.f("ix_products_sku"), "products", ["sku"], unique=False)
    op.create_index(op.f("ix_products_category"), "products", ["category"], unique=False)

    op.create_table(
        "customers",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_customers_id"), "customers", ["id"], unique=True)
    op.create_index(op.f("ix_customers_factory_id"), "customers", ["factory_id"], unique=False)
    op.create_index(op.f("ix_customers_code"), "customers", ["code"], unique=False)

    op.create_table(
        "suppliers",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_suppliers_id"), "suppliers", ["id"], unique=True)
    op.create_index(op.f("ix_suppliers_factory_id"), "suppliers", ["factory_id"], unique=False)
    op.create_index(op.f("ix_suppliers_code"), "suppliers", ["code"], unique=False)

    op.create_table(
        "boms",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("bom_id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_boms_id"), "boms", ["id"], unique=True)
    op.create_index(op.f("ix_boms_bom_id"), "boms", ["bom_id"], unique=False)
    op.create_index(op.f("ix_boms_factory_id"), "boms", ["factory_id"], unique=False)
    op.create_index(op.f("ix_boms_product_id"), "boms", ["product_id"], unique=False)
    op.create_index(op.f("ix_boms_is_active"), "boms", ["is_active"], unique=False)

    op.create_table(
        "machines",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("line_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_machines_id"), "machines", ["id"], unique=True)
    op.create_index(op.f("ix_machines_factory_id"), "machines", ["factory_id"], unique=False)
    op.create_index(op.f("ix_machines_code"), "machines", ["code"], unique=False)
    op.create_index(op.f("ix_machines_line_id"), "machines", ["line_id"], unique=False)
    op.create_index(op.f("ix_machines_status"), "machines", ["status"], unique=False)

    op.create_table(
        "production_lines",
        sa.Column("seq", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("factory_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("seq"),
    )
    op.create_index(op.f("ix_production_lines_id"), "production_lines", ["id"], unique=True)
    op.create_index(
        op.f("ix_production_lines_factory_id"), "production_lines", ["factory_id"], unique=False
    )
    op.create_index(op.f("ix_production_lines_code"), "production_lines", ["code"], unique=False)
    op.create_index(op.f("ix_production_lines_status"), "production_lines", ["status"], unique=False)


def downgrade() -> None:
    op.drop_table("production_lines")
    op.drop_table("machines")
    op.drop_table("boms")
    op.drop_table("suppliers")
    op.drop_table("customers")
    op.drop_table("products")
