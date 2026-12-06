
import uuid

from datetime import datetime, date
from sqlalchemy import (
    String, Text, Boolean, Integer, Numeric,
    Date, DateTime, ForeignKey, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


# ==========================================
# BINA PLATFORM - DATABASE MODELS
# Schema: bina
# ==========================================


class Organization(Base):
    __tablename__ = "organizations"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4
    )
    code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    name_ar: Mapped[str] = mapped_column(String(200))
    name_en: Mapped[str | None] = mapped_column(String(200))
    name_fr: Mapped[str | None] = mapped_column(String(200))
    organization_type: Mapped[str] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(150))
    phone: Mapped[str | None] = mapped_column(String(30))
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False
    )
    full_name_ar: Mapped[str] = mapped_column(String(200))
    full_name_en: Mapped[str | None] = mapped_column(String(200))
    full_name_fr: Mapped[str | None] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(50), default="staff")
    preferred_language: Mapped[str] = mapped_column(
        String(5), default="ar"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )


class Building(Base):
    __tablename__ = "buildings"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True,
        default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.organizations.id"),
        nullable=False
    )
    building_code: Mapped[str] = mapped_column(String(50))
    name_ar: Mapped[str] = mapped_column(String(200))
    name_en: Mapped[str | None] = mapped_column(String(200))
    name_fr: Mapped[str | None] = mapped_column(String(200))
    building_type: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    total_area: Mapped[float | None] = mapped_column(Numeric(14, 2))
    number_of_floors: Mapped[int] = mapped_column(
        Integer, default=1
    )
    operational_status: Mapped[str] = mapped_column(
        String(30), default="active"
    )
class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.buildings.id"),
        nullable=False
    )

    space_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.building_spaces.id"),
        nullable=True
    )

    asset_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name_ar: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    name_en: Mapped[str | None] = mapped_column(String(200))
    name_fr: Mapped[str | None] = mapped_column(String(200))

    category: Mapped[str | None] = mapped_column(String(100))
    manufacturer: Mapped[str | None] = mapped_column(String(150))
    model_number: Mapped[str | None] = mapped_column(String(100))
    serial_number: Mapped[str | None] = mapped_column(String(150))

    purchase_date: Mapped[date | None] = mapped_column(Date)
    warranty_expiry: Mapped[date | None] = mapped_column(Date)

    asset_status: Mapped[str] = mapped_column(
        String(30),
        default="operational"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
    class MaintenanceRequest(Base)

    __tablename__ = "maintenance_requests"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.buildings.id"),
        nullable=False
    )

    asset_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.assets.id"),
        nullable=True
    )

    request_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(Text)

    priority: Mapped[str] = mapped_column(
        String(30),
        default="medium"
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="open"
    )

    reported_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.users.id"),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


   
class WorkOrder(Base):
    __tablename__ = "work_orders"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    request_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.maintenance_requests.id"),
        nullable=True
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.buildings.id"),
        nullable=False
    )

    asset_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.assets.id"),
        nullable=True
    )

    work_order_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(Text)

    assigned_to: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.users.id"),
        nullable=True
    )

    priority: Mapped[str] = mapped_column(
        String(30),
        default="medium"
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="pending"
    )

    scheduled_date: Mapped[date | None] = mapped_column(Date)
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
class BuildingSpace(Base):
    __tablename__ = "building_spaces"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.buildings.id"),
        nullable=False
    )

    parent_space_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bina.building_spaces.id"),
        nullable=True
    )

    space_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name_ar: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    name_en: Mapped[str | None] = mapped_column(String(200))
    name_fr: Mapped[str | None] = mapped_column(String(200))
    space_type: Mapped[str | None] = mapped_column(String(50))
    floor_number: Mapped[int | None] = mapped_column(Integer)
    area: Mapped[float | None] = mapped_column(Numeric(12, 2))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
class InventoryItem(Base):
    __tablename__ = "inventory_items"
    __table_args__ = {"schema": "bina"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    item_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name_ar: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    name_en: Mapped[str | None] = mapped_column(String(200))
    name_fr: Mapped[str | None] = mapped_column(String(200))

    category: Mapped[str | None] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(
        String(30),
        default="piece"
    )

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 2),
        default=0
    )

    minimum_quantity: Mapped[float] = mapped_column(
        Numeric(12, 2),
        default=0
    )

    unit_cost: Mapped[float] = mapped_column(
        Numeric(12, 2),
        default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    class WorkOrderMaterial(Base):
    __tablename__ = "work_order_materials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    work_order_id = Column(
        UUID(as_uuid=True),
        ForeignKey("work_orders.id"),
        nullable=False
    )

    inventory_item_id = Column(
        UUID(as_uuid=True),
        ForeignKey("inventory_items.id"),
        nullable=False
    )

    quantity_used = Column(Numeric(14, 2), nullable=False)
    unit_cost = Column(Numeric(14, 2), default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
