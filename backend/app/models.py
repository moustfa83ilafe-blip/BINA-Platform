
import uuid

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    LargeBinary,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
    func,
)

from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


# ============================================================
# BINA PLATFORM - SQLALCHEMY MODELS
# Database schema: bina
# PostgreSQL
# ============================================================


class Organization(Base):
    __tablename__ = "organizations"
    __table_args__ = (
        UniqueConstraint("id", "code", name="uq_organizations_id_code"),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[Optional[str]] = mapped_column(String(200))
    name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    organization_type: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(150))
    phone: Mapped[Optional[str]] = mapped_column(String(30))
    address_ar: Mapped[Optional[str]] = mapped_column(Text)
    address_en: Mapped[Optional[str]] = mapped_column(Text)
    address_fr: Mapped[Optional[str]] = mapped_column(Text)
    country: Mapped[Optional[str]] = mapped_column(String(100))
    subscription_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'trial'")
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("TRUE")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("organization_id", "email", name="uq_users_org_email"),
        UniqueConstraint("id", "organization_id", name="uq_users_id_org"),
        CheckConstraint(
            "preferred_language IN ('ar', 'en', 'fr')",
            name="chk_users_language",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    full_name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    full_name_en: Mapped[Optional[str]] = mapped_column(String(200))
    full_name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30))
    role: Mapped[str] = mapped_column(
        String(50), nullable=False, server_default=text("'staff'")
    )
    preferred_language: Mapped[str] = mapped_column(
        String(5), nullable=False, server_default=text("'ar'")
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("TRUE")
    )
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Building(Base):
    __tablename__ = "buildings"
    __table_args__ = (
        UniqueConstraint(
            "organization_id", "building_code", name="uq_buildings_org_code"
        ),
        UniqueConstraint("id", "organization_id", name="uq_buildings_id_org"),
        CheckConstraint(
            "total_area IS NULL OR total_area >= 0",
            name="chk_buildings_area",
        ),
        CheckConstraint(
            "number_of_floors > 0",
            name="chk_buildings_floors",
        ),
        CheckConstraint(
            "construction_year IS NULL OR construction_year BETWEEN 1 AND 9999",
            name="chk_buildings_year",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    building_code: Mapped[str] = mapped_column(String(50), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[Optional[str]] = mapped_column(String(200))
    name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    building_type: Mapped[Optional[str]] = mapped_column(String(100))
    address: Mapped[Optional[str]] = mapped_column(Text)
    city: Mapped[Optional[str]] = mapped_column(String(100))
    country: Mapped[Optional[str]] = mapped_column(String(100))
    total_area: Mapped[Optional[Decimal]] = mapped_column(Numeric(14, 2))
    number_of_floors: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("1")
    )
    construction_year: Mapped[Optional[int]] = mapped_column(Integer)
    operational_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'active'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class BuildingSpace(Base):
    __tablename__ = "building_spaces"
    __table_args__ = (
        ForeignKeyConstraint(
            ["parent_space_id", "building_id"],
            ["bina.building_spaces.id", "bina.building_spaces.building_id"],
            name="fk_spaces_parent_same_building",
        ),
        UniqueConstraint(
            "building_id", "space_code", name="uq_spaces_building_code"
        ),
        UniqueConstraint("id", "building_id", name="uq_spaces_id_building"),
        CheckConstraint(
            "area IS NULL OR area >= 0",
            name="chk_spaces_area",
        ),
        CheckConstraint(
            "parent_space_id IS DISTINCT FROM id",
            name="chk_spaces_not_own_parent",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.buildings.id"),
        nullable=False,
    )
    parent_space_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    space_code: Mapped[str] = mapped_column(String(50), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[Optional[str]] = mapped_column(String(200))
    name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    space_type: Mapped[Optional[str]] = mapped_column(String(50))
    floor_number: Mapped[Optional[int]] = mapped_column(Integer)
    area: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["building_id", "organization_id"],
            ["bina.buildings.id", "bina.buildings.organization_id"],
            name="fk_assets_building_same_org",
        ),
        ForeignKeyConstraint(
            ["space_id", "building_id"],
            ["bina.building_spaces.id", "bina.building_spaces.building_id"],
            name="fk_assets_space_same_building",
        ),
        UniqueConstraint("organization_id", "asset_code", name="uq_assets_org_code"),
        UniqueConstraint(
            "id", "organization_id", "building_id",
            name="uq_assets_id_org_building",
        ),
        CheckConstraint(
            "space_id IS NULL OR building_id IS NOT NULL",
            name="chk_assets_space_requires_building",
        ),
        CheckConstraint(
            "warranty_expiry IS NULL OR purchase_date IS NULL "
            "OR warranty_expiry >= purchase_date",
            name="chk_assets_warranty_date",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    building_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    space_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    asset_code: Mapped[str] = mapped_column(String(80), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[Optional[str]] = mapped_column(String(200))
    name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    category: Mapped[Optional[str]] = mapped_column(String(100))
    manufacturer: Mapped[Optional[str]] = mapped_column(String(150))
    model: Mapped[Optional[str]] = mapped_column(String(150))
    serial_number: Mapped[Optional[str]] = mapped_column(String(150))
    purchase_date: Mapped[Optional[date]] = mapped_column(Date)
    warranty_expiry: Mapped[Optional[date]] = mapped_column(Date)
    installation_date: Mapped[Optional[date]] = mapped_column(Date)
    asset_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'operational'")
    )
    criticality: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'medium'")
    )
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"
    __table_args__ = (
        ForeignKeyConstraint(
            ["building_id", "organization_id"],
            ["bina.buildings.id", "bina.buildings.organization_id"],
            name="fk_requests_building_same_org",
        ),
        ForeignKeyConstraint(
            ["asset_id", "organization_id", "building_id"],
            ["bina.assets.id", "bina.assets.organization_id", "bina.assets.building_id"],
            name="fk_requests_asset_same_org_building",
        ),
        ForeignKeyConstraint(
            ["requester_id", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_requests_requester_same_org",
        ),
        UniqueConstraint(
            "organization_id", "request_number", name="uq_requests_org_number"
        ),
        UniqueConstraint(
            "id", "organization_id", "building_id",
            name="uq_requests_id_org_building",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    building_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    asset_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    requester_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    request_number: Mapped[str] = mapped_column(String(50), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(250), nullable=False)
    title_en: Mapped[Optional[str]] = mapped_column(String(250))
    title_fr: Mapped[Optional[str]] = mapped_column(String(250))
    description: Mapped[Optional[str]] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default=text("'normal'")
    )
    request_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'open'")
    )
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class WorkOrder(Base):
    __tablename__ = "work_orders"
    __table_args__ = (
        ForeignKeyConstraint(
            ["building_id", "organization_id"],
            ["bina.buildings.id", "bina.buildings.organization_id"],
            name="fk_work_orders_building_same_org",
        ),
        ForeignKeyConstraint(
            ["request_id", "organization_id", "building_id"],
            [
                "bina.maintenance_requests.id",
                "bina.maintenance_requests.organization_id",
                "bina.maintenance_requests.building_id",
            ],
            name="fk_work_orders_request_same_org_building",
        ),
        ForeignKeyConstraint(
            ["asset_id", "organization_id", "building_id"],
            [
                "bina.assets.id",
                "bina.assets.organization_id",
                "bina.assets.building_id",
            ],
            name="fk_work_orders_asset_same_org_building",
        ),
        ForeignKeyConstraint(
            ["assigned_to", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_work_orders_assignee_same_org",
        ),
        UniqueConstraint(
            "organization_id", "work_order_number",
            name="uq_work_orders_org_number",
        ),
        UniqueConstraint("id", "organization_id", name="uq_work_orders_id_org"),
        CheckConstraint("labor_cost >= 0", name="chk_work_orders_labor_cost"),
        CheckConstraint("material_cost >= 0", name="chk_work_orders_material_cost"),
        CheckConstraint("additional_material_cost >= 0", name="chk_work_orders_additional_material_cost"),
        CheckConstraint(
            "scheduled_start IS NULL OR scheduled_end IS NULL "
            "OR scheduled_end >= scheduled_start",
            name="chk_work_orders_scheduled_dates",
        ),
        CheckConstraint(
            "actual_start IS NULL OR actual_end IS NULL "
            "OR actual_end >= actual_start",
            name="chk_work_orders_actual_dates",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    request_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    building_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    asset_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    work_order_number: Mapped[str] = mapped_column(String(50), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(250), nullable=False)
    title_en: Mapped[Optional[str]] = mapped_column(String(250))
    title_fr: Mapped[Optional[str]] = mapped_column(String(250))
    description: Mapped[Optional[str]] = mapped_column(Text)
    work_type: Mapped[str] = mapped_column(String(40), nullable=False)
    priority: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default=text("'normal'")
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'pending'")
    )
    scheduled_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    scheduled_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    actual_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    actual_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    labor_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    material_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    additional_material_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class InventoryItem(Base):
    __tablename__ = "inventory_items"
    __table_args__ = (
        UniqueConstraint(
            "organization_id", "item_code", name="uq_inventory_org_code"
        ),
        UniqueConstraint("id", "organization_id", name="uq_inventory_id_org"),
        CheckConstraint("quantity >= 0", name="chk_inventory_quantity"),
        CheckConstraint("minimum_quantity >= 0", name="chk_inventory_minimum"),
        CheckConstraint("unit_cost >= 0", name="chk_inventory_cost"),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    item_code: Mapped[str] = mapped_column(String(80), nullable=False)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[Optional[str]] = mapped_column(String(200))
    name_fr: Mapped[Optional[str]] = mapped_column(String(200))
    category: Mapped[Optional[str]] = mapped_column(String(100))
    unit: Mapped[Optional[str]] = mapped_column(String(30))
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    minimum_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class WorkOrderMaterial(Base):
    __tablename__ = "work_order_materials"
    __table_args__ = (
        ForeignKeyConstraint(
            ["work_order_id", "organization_id"],
            ["bina.work_orders.id", "bina.work_orders.organization_id"],
            name="fk_materials_work_order_same_org",
        ),
        ForeignKeyConstraint(
            ["inventory_item_id", "organization_id"],
            ["bina.inventory_items.id", "bina.inventory_items.organization_id"],
            name="fk_materials_inventory_same_org",
        ),
        CheckConstraint("quantity_used > 0", name="chk_materials_quantity"),
        CheckConstraint("unit_cost >= 0", name="chk_materials_cost"),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    work_order_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    inventory_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    quantity_used: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Contract(Base):
    __tablename__ = "contracts"
    __table_args__ = (
        UniqueConstraint(
            "organization_id", "contract_number",
            name="uq_contracts_org_number",
        ),
        CheckConstraint(
            "contract_value IS NULL OR contract_value >= 0",
            name="chk_contracts_value",
        ),
        CheckConstraint(
            "start_date IS NULL OR end_date IS NULL OR end_date >= start_date",
            name="chk_contracts_dates",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    contract_number: Mapped[str] = mapped_column(String(80), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(250), nullable=False)
    title_en: Mapped[Optional[str]] = mapped_column(String(250))
    title_fr: Mapped[Optional[str]] = mapped_column(String(250))
    contractor_name: Mapped[Optional[str]] = mapped_column(String(200))
    start_date: Mapped[Optional[date]] = mapped_column(Date)
    end_date: Mapped[Optional[date]] = mapped_column(Date)
    contract_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(16, 2))
    contract_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'active'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_notifications_user_same_org",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    title_ar: Mapped[Optional[str]] = mapped_column(String(250))
    title_en: Mapped[Optional[str]] = mapped_column(String(250))
    title_fr: Mapped[Optional[str]] = mapped_column(String(250))
    message: Mapped[Optional[str]] = mapped_column(Text)
    message_en: Mapped[Optional[str]] = mapped_column(Text)
    message_fr: Mapped[Optional[str]] = mapped_column(Text)
    notification_type: Mapped[Optional[str]] = mapped_column(String(50))
    is_read: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("FALSE")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class NotificationEmailOutbox(Base):
    """Durable, tenant-scoped email delivery jobs created with the notification transaction."""
    __tablename__ = "notification_email_outbox"
    __table_args__ = (
        Index("idx_notification_email_outbox_due", "status", "available_at", "created_at"),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bina.organizations.id", ondelete="CASCADE"), nullable=False
    )
    recipient: Mapped[str] = mapped_column(String(254), nullable=False)
    language: Mapped[str] = mapped_column(String(2), nullable=False)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'queued'"))
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    available_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    locked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[Optional[str]] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Attachment(Base):
    __tablename__ = "attachments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["uploaded_by", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_attachments_uploader_same_org",
        ),
        CheckConstraint("file_size > 0 AND file_size <= 10485760", name="chk_attachments_file_size"),
        CheckConstraint(
            "entity_type IN ('building', 'asset', 'maintenance', 'work_order')",
            name="chk_attachments_entity_type",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(30), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    content: Mapped[Optional[bytes]] = mapped_column(LargeBinary, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LoginAttempt(Base):
    __tablename__ = "login_attempts"
    __table_args__ = (
        Index("idx_login_attempts_window_started_at", "window_started_at"),
        {"schema": "bina"},
    )

    key_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    failure_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    window_started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    blocked_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_audit_logs_user_same_org",
        ),
        {"schema": "bina"},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False,
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    old_values: Mapped[Optional[dict]] = mapped_column(JSONB)
    new_values: Mapped[Optional[dict]] = mapped_column(JSONB)
    ip_address: Mapped[Optional[str]] = mapped_column(INET)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# Query indexes mirrored from database/schema.sql.
Index("idx_building_spaces_building", BuildingSpace.building_id)
Index("idx_assets_building", Asset.building_id)
Index("idx_assets_space", Asset.space_id)
Index("idx_requests_org_status", MaintenanceRequest.organization_id, MaintenanceRequest.request_status)
Index("idx_requests_building", MaintenanceRequest.building_id)
Index("idx_requests_asset", MaintenanceRequest.asset_id)
Index("idx_work_orders_org_status", WorkOrder.organization_id, WorkOrder.status)
Index("idx_work_orders_assigned", WorkOrder.assigned_to)
Index("idx_work_orders_building", WorkOrder.building_id)
Index("idx_materials_work_order", WorkOrderMaterial.work_order_id)
Index("idx_materials_inventory", WorkOrderMaterial.inventory_item_id)
Index("idx_inventory_org_name", InventoryItem.organization_id, InventoryItem.name_ar)
Index("idx_contracts_org_status", Contract.organization_id, Contract.contract_status)
Index("idx_notifications_user_read", Notification.user_id, Notification.is_read)
Index("idx_attachments_org_entity", Attachment.organization_id, Attachment.entity_type, Attachment.entity_id)
Index("idx_audit_logs_org_date", AuditLog.organization_id, AuditLog.created_at.desc())
