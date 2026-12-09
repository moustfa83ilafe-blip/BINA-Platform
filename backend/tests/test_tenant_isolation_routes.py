from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import (
    Asset, AuditLog, Building, BuildingSpace, InventoryItem,
    MaintenanceRequest, Organization, User, WorkOrder, WorkOrderMaterial,
)
from app.security import hash_password

client = TestClient(app)


def test_legacy_read_routes_remain_scoped_to_authenticated_tenant():
    suffix = uuid4().hex[:10]
    organization_ids = []
    try:
        with SessionLocal() as db:
            first = Organization(
                code=f"TENANT-A-{suffix}", name_ar="المؤسسة الأولى",
                organization_type="test", is_active=True,
            )
            second = Organization(
                code=f"TENANT-B-{suffix}", name_ar="المؤسسة الثانية",
                organization_type="test", is_active=True,
            )
            db.add_all([first, second])
            db.flush()
            manager = User(
                organization_id=first.id,
                full_name_ar="مدير المؤسسة الأولى",
                email=f"tenant-a-{suffix}@example.com",
                password_hash=hash_password("tenant-isolation-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            first_building = Building(
                organization_id=first.id,
                building_code=f"A-{suffix}",
                name_ar="مبنى المؤسسة الأولى",
                number_of_floors=1,
            )
            second_building = Building(
                organization_id=second.id,
                building_code=f"B-{suffix}",
                name_ar="مبنى المؤسسة الثانية",
                number_of_floors=1,
            )
            db.add_all([manager, first_building, second_building])
            db.flush()
            first_order = WorkOrder(
                organization_id=first.id,
                building_id=first_building.id,
                work_order_number=f"WO-A-{suffix}",
                title_ar="أمر المؤسسة الأولى",
                work_type="inspection",
                status="pending",
            )
            second_order = WorkOrder(
                organization_id=second.id,
                building_id=second_building.id,
                work_order_number=f"WO-B-{suffix}",
                title_ar="أمر المؤسسة الثانية",
                work_type="inspection",
                status="pending",
            )
            first_item = InventoryItem(
                organization_id=first.id,
                item_code=f"ITEM-A-{suffix}",
                name_ar="مخزون المؤسسة الأولى",
                quantity=Decimal("10"),
                minimum_quantity=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            second_item = InventoryItem(
                organization_id=second.id,
                item_code=f"ITEM-B-{suffix}",
                name_ar="مخزون المؤسسة الثانية",
                quantity=Decimal("10"),
                minimum_quantity=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            db.add_all([first_order, second_order, first_item, second_item])
            db.flush()
            foreign_material = WorkOrderMaterial(
                organization_id=second.id,
                work_order_id=second_order.id,
                inventory_item_id=second_item.id,
                quantity_used=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            db.add(foreign_material)
            db.commit()
            organization_ids = [first.id, second.id]
            second_id = second.id
            second_order_id = second_order.id
            second_item_id = second_item.id
            foreign_material_id = foreign_material.id
            email = manager.email
            first_code = first.code

        login = client.post("/api/v1/auth/login", json={
            "organization_code": first_code,
            "username": email,
            "password": "tenant-isolation-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        organizations = client.get("/api/v1/organizations/", headers=headers)
        assert organizations.status_code == 200
        assert [item["id"] for item in organizations.json()] == [str(organization_ids[0])]

        buildings = client.get(
            f"/api/v1/buildings/?organization_id={second_id}", headers=headers
        )
        assert buildings.status_code == 403

        work_orders = client.get(
            f"/api/v1/work-orders/?organization_id={second_id}", headers=headers
        )
        assert work_orders.status_code == 403
        foreign_order = client.get(
            f"/api/v1/work-orders/{second_order_id}?organization_id={second_id}",
            headers=headers,
        )
        assert foreign_order.status_code == 403

        materials = client.get(
            f"/api/v1/work-order-materials/?organization_id={second_id}",
            headers=headers,
        )
        assert materials.status_code == 403
        foreign_material = client.get(
            f"/api/v1/work-order-materials/{foreign_material_id}?organization_id={second_id}",
            headers=headers,
        )
        assert foreign_material.status_code == 403

        cross_tenant_material = client.post(
            "/api/v1/work-order-materials/",
            headers=headers,
            json={
                "organization_id": str(second_id),
                "work_order_id": str(second_order_id),
                "inventory_item_id": str(second_item_id),
                "quantity_used": "1",
                "unit_cost": "2",
            },
        )
        assert cross_tenant_material.status_code == 404
    finally:
        if organization_ids:
            with SessionLocal() as db:
                db.query(AuditLog).filter(
                    AuditLog.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(WorkOrderMaterial).filter(
                    WorkOrderMaterial.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(WorkOrder).filter(
                    WorkOrder.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(InventoryItem).filter(
                    InventoryItem.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(Building).filter(
                    Building.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(User).filter(
                    User.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(Organization).filter(
                    Organization.id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.commit()


def test_core_module_routes_reject_cross_tenant_reads_and_spoofed_writes():
    suffix = uuid4().hex[:10]
    organization_ids = []
    try:
        with SessionLocal() as db:
            first = Organization(code=f"CORE-A-{suffix}", name_ar="المؤسسة أ", organization_type="test", is_active=True)
            second = Organization(code=f"CORE-B-{suffix}", name_ar="المؤسسة ب", organization_type="test", is_active=True)
            db.add_all([first, second])
            db.flush()
            manager = User(
                organization_id=first.id, full_name_ar="مدير الاختبار",
                email=f"core-{suffix}@example.com",
                password_hash=hash_password("core-tenant-password"),
                role="manager", preferred_language="ar", is_active=True,
            )
            building_a = Building(organization_id=first.id, building_code=f"CA-{suffix}", name_ar="مبنى أ", number_of_floors=1)
            building_b = Building(organization_id=second.id, building_code=f"CB-{suffix}", name_ar="مبنى ب", number_of_floors=1)
            db.add_all([manager, building_a, building_b])
            db.flush()
            space_b = BuildingSpace(building_id=building_b.id, space_code=f"SPACE-{suffix}", name_ar="مساحة ب")
            space_a = BuildingSpace(building_id=building_a.id, space_code=f"SPACE-A-{suffix}", name_ar="مساحة أ")
            asset_b = Asset(organization_id=second.id, building_id=building_b.id, asset_code=f"ASSET-{suffix}", name_ar="أصل ب")
            item_b = InventoryItem(organization_id=second.id, item_code=f"INV-{suffix}", name_ar="صنف ب", quantity=Decimal("4"), minimum_quantity=Decimal("1"), unit_cost=Decimal("3"))
            request_b = MaintenanceRequest(
                organization_id=second.id, building_id=building_b.id, requester_id=manager.id,
                request_number=f"REQ-{suffix}", title_ar="طلب ب",
            )
            db.add_all([space_a, space_b, asset_b, item_b])
            db.flush()
            # Use a requester belonging to the second tenant for a valid foreign fixture.
            requester_b = User(
                organization_id=second.id, full_name_ar="مستخدم ب",
                email=f"core-b-{suffix}@example.com",
                password_hash=hash_password("core-tenant-password"),
                role="manager", preferred_language="ar", is_active=True,
            )
            db.add(requester_b)
            db.flush()
            request_b.requester_id = requester_b.id
            db.add(request_b)
            db.commit()
            organization_ids = [first.id, second.id]
            first_code, email = first.code, manager.email
            second_id = second.id
            foreign_ids = {
                "building": building_b.id, "space": space_b.id,
                "asset": asset_b.id, "inventory": item_b.id,
                "maintenance": request_b.id,
            }
            first_building_id = building_a.id
            first_space_id = space_a.id

        login = client.post("/api/v1/auth/login", json={
            "organization_code": first_code, "username": email,
            "password": "core-tenant-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        for route in ("buildings", "assets", "spaces", "inventory", "maintenance"):
            response = client.get(f"/api/v1/{route}/?organization_id={second_id}", headers=headers)
            assert response.status_code == 403, (route, response.status_code, response.text)

        detail_routes = {
            "buildings": foreign_ids["building"],
            "spaces": foreign_ids["space"],
            "assets": foreign_ids["asset"],
            "inventory": foreign_ids["inventory"],
            "maintenance": foreign_ids["maintenance"],
        }
        for route, record_id in detail_routes.items():
            response = client.get(
                f"/api/v1/{route}/{record_id}?organization_id={second_id}",
                headers=headers,
            )
            assert response.status_code == 403, (route, response.status_code, response.text)

        spoofed_building = client.post("/api/v1/buildings/", headers=headers, json={
            "organization_id": str(second_id), "building_code": f"SAFE-{suffix}",
            "name_ar": "مبنى آمن", "number_of_floors": 1,
        })
        assert spoofed_building.status_code == 201, spoofed_building.text
        assert spoofed_building.json()["organization_id"] == str(organization_ids[0])

        spoofed_inventory = client.post("/api/v1/inventory/", headers=headers, json={
            "organization_id": str(second_id), "item_code": f"SAFE-INV-{suffix}",
            "name_ar": "صنف آمن", "quantity": "2", "minimum_quantity": "1", "unit_cost": "5",
        })
        assert spoofed_inventory.status_code == 201, spoofed_inventory.text
        assert spoofed_inventory.json()["organization_id"] == str(organization_ids[0])

        cross_building_asset = client.post("/api/v1/assets/", headers=headers, json={
            "organization_id": str(second_id), "building_id": str(foreign_ids["building"]),
            "asset_code": f"BAD-ASSET-{suffix}", "name_ar": "أصل غير مسموح",
        })
        assert cross_building_asset.status_code == 404

        cross_building_request = client.post("/api/v1/maintenance/", headers=headers, json={
            "organization_id": str(second_id), "building_id": str(foreign_ids["building"]),
            "requester_id": str(manager.id) if False else str(login.json()["user"]["id"]),
            "request_number": f"BAD-REQ-{suffix}", "title_ar": "طلب غير مسموح",
        })
        assert cross_building_request.status_code == 404

        cross_space = client.post(
            f"/api/v1/spaces/?organization_id={second_id}", headers=headers,
            json={"building_id": str(first_building_id), "space_code": f"BAD-SPACE-{suffix}", "name_ar": "مساحة غير مسموحة"},
        )
        assert cross_space.status_code == 403

        # An owned space cannot be moved into another organization's building.
        cross_tenant_space_move = client.put(
            f"/api/v1/records/spaces/{first_space_id}",
            headers=headers,
            json={
                "building_id": str(foreign_ids["building"]),
                "parent_space_id": None,
                "space_code": f"SPACE-A-{suffix}",
                "name_ar": "مساحة أ",
                "name_en": None,
                "name_fr": None,
                "space_type": None,
                "floor_number": None,
                "area": None,
            },
        )
        assert cross_tenant_space_move.status_code == 404, cross_tenant_space_move.text
    finally:
        if organization_ids:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(MaintenanceRequest).filter(MaintenanceRequest.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(Asset).filter(Asset.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(BuildingSpace).filter(BuildingSpace.building_id.in_(
                    db.query(Building.id).filter(Building.organization_id.in_(organization_ids))
                )).delete(synchronize_session=False)
                db.query(InventoryItem).filter(InventoryItem.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id.in_(organization_ids)).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id.in_(organization_ids)).delete(synchronize_session=False)
                db.commit()
