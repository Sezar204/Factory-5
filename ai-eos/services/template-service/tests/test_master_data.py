"""Phase 2a — Master Data context tests.

Covers: seeded master data, CRUD + role enforcement on the new
master-data resources, BOM versioning, the rewired legacy operations
views (inventory/lines/top-products/suppliers/machines) and cross-factory
isolation of master data.
"""

import pytest

pytestmark = pytest.mark.integration


# ---------------- Seeded data via the new Master Data API ----------------

def test_seeded_products_available(auth_client):
    r = auth_client.get("/api/v1/factories/1/products")
    assert r.status_code == 200
    products = r.json()
    assert len(products) >= 7
    vanilla = products[0]
    assert vanilla["name"] == "Vanilla Ice Cream"
    assert vanilla["sku"] == "FG-VAN-001"
    assert vanilla["stock_quantity"] == 1250
    assert all(p["factory_id"] == vanilla["factory_id"] for p in products)


def test_seeded_customers_suppliers_machines_lines(auth_client):
    assert len(auth_client.get("/api/v1/factories/1/customers").json()) >= 3
    suppliers = auth_client.get("/api/v1/factories/1/suppliers").json()
    assert len(suppliers) >= 4
    assert suppliers[0]["name"] == "Dairy Inc"
    assert suppliers[0]["orders_count"] == 45
    machines = auth_client.get("/api/v1/factories/1/machines").json()
    assert len(machines) >= 4
    assert machines[0]["name"] == "Filler A"
    assert machines[0]["total_lost_hours"] == 6.5
    lines = auth_client.get("/api/v1/factories/1/production-lines").json()
    assert len(lines) >= 5
    assert lines[0]["name"] == "Line 1"
    assert lines[0]["efficiency"] == 96


# ---------------- Product CRUD + roles ----------------

def test_product_crud_flow(auth_client):
    payload = {
        "sku": "FG-MNG-001", "name": "Mango Ice Cream", "category": "finished_good",
        "unit": "pcs", "unit_cost": 9.0, "unit_price": 22.0,
        "stock_quantity": 100, "reorder_level": 40,
    }
    r = auth_client.post("/api/v1/factories/1/products", json=payload)
    assert r.status_code == 201
    product = r.json()
    assert product["name"] == "Mango Ice Cream"
    assert product["stock_status"] == "In Stock"
    pid = product["id"]

    # Duplicate SKU rejected
    r = auth_client.post("/api/v1/factories/1/products", json=payload)
    assert r.status_code == 409

    # Read
    r = auth_client.get(f"/api/v1/factories/1/products/{pid}")
    assert r.status_code == 200

    # Update
    r = auth_client.put(f"/api/v1/factories/1/products/{pid}", json={"unit_price": 25.0})
    assert r.status_code == 200
    assert r.json()["unit_price"] == 25.0

    # Archive (soft delete) -> leaves active views but stays listed
    r = auth_client.delete(f"/api/v1/factories/1/products/{pid}")
    assert r.status_code == 200
    r = auth_client.get("/api/v1/factories/1/products?active_only=true")
    assert all(p["id"] != pid for p in r.json())
    r = auth_client.get(f"/api/v1/factories/1/products/{pid}")
    assert r.json()["is_active"] is False


def test_product_write_requires_operator_role(client):
    # Register a plain viewer and try to write
    client.post("/api/v1/auth/register?username=viewer1&password=pass1234&email=v1@example.com")
    login = client.post("/api/v1/auth/login", data={"username": "viewer1", "password": "pass1234"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    r = client.get("/api/v1/factories/1/products", headers=headers)
    assert r.status_code == 200  # viewers may read

    r = client.post("/api/v1/factories/1/products", headers=headers, json={
        "sku": "XX-1", "name": "Nope",
    })
    assert r.status_code == 403  # viewers may not write


def test_master_data_requires_auth(client):
    r = client.get("/api/v1/factories/1/products")
    assert r.status_code == 401


# ---------------- Customers / Suppliers / Machines / Lines writes ----------------

def test_customer_supplier_machine_line_writes(auth_client):
    r = auth_client.post("/api/v1/factories/1/customers", json={
        "code": "CUS-NEW", "name": "New Customer", "city": "Erbil"})
    assert r.status_code == 201
    customer_id = r.json()["id"]
    r = auth_client.put(f"/api/v1/factories/1/customers/{customer_id}", json={"phone": "123"})
    assert r.status_code == 200
    assert r.json()["phone"] == "123"

    r = auth_client.post("/api/v1/factories/1/suppliers", json={
        "code": "SUP-NEW", "name": "New Supplier", "lead_time_days": 4})
    assert r.status_code == 201
    supplier_id = r.json()["id"]
    r = auth_client.delete(f"/api/v1/factories/1/suppliers/{supplier_id}")
    assert r.status_code == 200

    lines = auth_client.get("/api/v1/factories/1/production-lines").json()
    line_id = lines[0]["id"]
    r = auth_client.post("/api/v1/factories/1/machines", json={
        "code": "MC-NEW", "name": "New Mixer", "line_id": line_id, "status": "idle"})
    assert r.status_code == 201
    machine_id = r.json()["id"]

    r = auth_client.get(f"/api/v1/factories/1/production-lines/{line_id}/machines")
    assert any(m["id"] == machine_id for m in r.json())

    r = auth_client.post("/api/v1/factories/1/production-lines", json={
        "code": "LN-NEW", "name": "Line X", "target_units": 100, "actual_units": 50})
    assert r.status_code == 201
    assert r.json()["efficiency"] == 50


# ---------------- BOM versioning ----------------

def test_bom_seed_and_versioning(auth_client):
    products = auth_client.get("/api/v1/factories/1/products").json()
    vanilla = next(p for p in products if p["sku"] == "FG-VAN-001")
    milk = next(p for p in products if p["sku"] == "RM-MLK-001")
    sugar = next(p for p in products if p["sku"] == "RM-SUG-001")

    # Seed gave us v1
    r = auth_client.get(f"/api/v1/factories/1/products/{vanilla['id']}/bom")
    assert r.status_code == 200
    bom_v1 = r.json()
    assert bom_v1["version"] == 1
    assert len(bom_v1["items"]) == 2

    # Posting a new recipe supersedes it (v2 active, v1 retained)
    r = auth_client.post(f"/api/v1/factories/1/products/{vanilla['id']}/bom", json={
        "items": [
            {"material_product_id": milk["id"], "material_name": milk["name"], "quantity": 1.3, "unit": "l"},
            {"material_product_id": sugar["id"], "material_name": sugar["name"], "quantity": 0.28, "unit": "kg"},
        ],
        "notes": "Reformulated",
    })
    assert r.status_code == 201
    assert r.json()["version"] == 2
    assert r.json()["bom_id"] == bom_v1["bom_id"]

    r = auth_client.get(f"/api/v1/factories/1/products/{vanilla['id']}/bom")
    assert r.json()["version"] == 2
    assert r.json()["items"][0]["quantity"] == 1.3

    r = auth_client.get(f"/api/v1/factories/1/products/{vanilla['id']}/bom/versions")
    versions = r.json()
    assert [v["version"] for v in versions] == [2, 1]

    # Unknown material rejected
    r = auth_client.post(f"/api/v1/factories/1/products/{vanilla['id']}/bom", json={
        "items": [{"material_product_id": "00000000-0000-0000-0000-000000000000",
                   "material_name": "Ghost", "quantity": 1, "unit": "kg"}],
    })
    assert r.status_code == 400


# ---------------- Legacy views now served from Master Data ----------------

def test_inventory_view_comes_from_products(auth_client):
    r = auth_client.get("/api/v1/factories/1/inventory")
    assert r.status_code == 200
    items = r.json()
    assert items[0]["name"] == "Vanilla Ice Cream"
    assert items[0]["quantity"] == 1250
    assert items[0]["reorderLevel"] == 500
    assert items[0]["value"] == 25000.0
    assert items[0]["status"] == "In Stock"
    statuses = {i["name"]: i["status"] for i in items}
    assert statuses["Strawberry Ice Cream"] == "Low Stock"
    assert "product_id" in items[0]


def test_legacy_views_shapes(auth_client):
    lines = auth_client.get("/api/v1/factories/1/production/lines").json()
    assert lines[0] == {"id": 1, "line_id": lines[0]["line_id"], "line": "Line 1",
                        "target": 1200, "actual": 1150, "efficiency": 96}

    top = auth_client.get("/api/v1/factories/1/sales/top-products").json()
    assert top[0]["product"] == "Vanilla Ice Cream"
    assert top[0]["sales"] == 1200
    assert top[0]["revenue"] == 6000
    assert len(top) == 5

    suppliers = auth_client.get("/api/v1/factories/1/purchasing/suppliers").json()
    assert suppliers[0]["supplier"] == "Dairy Inc"
    assert suppliers[0]["orders"] == 45
    assert suppliers[0]["onTime"] == 42

    machines = auth_client.get("/api/v1/factories/1/maintenance").json()
    assert machines[0]["machine"] == "Filler A"
    assert machines[0]["total"] == 6.5


# ---------------- Cross-factory isolation ----------------

def test_master_data_isolated_per_factory(auth_client):
    r = auth_client.post("/api/v1/factories", json={
        "name": "MD Isolation Factory", "code": "MD-ISO-1",
        "status": {
            "overall_health": "Healthy", "sales_status": "On Target",
            "production_status": "Running", "inventory_status": "Adequate",
            "purchasing_status": "On Track", "maintenance_status": "Scheduled",
        },
        "data_quality_score": 90.0,
    })
    assert r.status_code == 201
    factory_b = r.json()["id"]

    # Factory B starts empty everywhere
    assert auth_client.get(f"/api/v1/factories/{factory_b}/products").json() == []
    assert auth_client.get(f"/api/v1/factories/{factory_b}/inventory").json() == []
    assert auth_client.get(f"/api/v1/factories/{factory_b}/machines").json() == []

    # Cross-factory object access -> 404
    products_a = auth_client.get("/api/v1/factories/1/products").json()
    vanilla_id = products_a[0]["id"]
    r = auth_client.get(f"/api/v1/factories/{factory_b}/products/{vanilla_id}")
    assert r.status_code == 404

    # Create a product in B; A unaffected
    r = auth_client.post(f"/api/v1/factories/{factory_b}/products", json={
        "sku": "B-ONLY", "name": "B Product", "stock_quantity": 5})
    assert r.status_code == 201
    assert len(auth_client.get(f"/api/v1/factories/{factory_b}/products").json()) == 1
    b_inventory = auth_client.get(f"/api/v1/factories/{factory_b}/inventory").json()
    assert [i["name"] for i in b_inventory] == ["B Product"]
    assert all(p["sku"] != "B-ONLY" for p in auth_client.get("/api/v1/factories/1/products").json())
