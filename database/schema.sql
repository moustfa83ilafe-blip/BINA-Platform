
-- ============================================================
-- BINA PLATFORM 1.0
-- Integrated Facility Management Platform
-- Database: PostgreSQL
-- Languages: Arabic / English / French
-- Multi-organization data isolation
-- ============================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS bina;

SET search_path TO bina, public;

-- ============================================================
-- 1. ORGANIZATIONS
-- ============================================================

CREATE TABLE bina.organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL UNIQUE,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    organization_type VARCHAR(50) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(30),
    address_ar TEXT,
    address_en TEXT,
    address_fr TEXT,
    country VARCHAR(100),
    subscription_status VARCHAR(30) NOT NULL DEFAULT 'trial',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (id, code)
);

-- ============================================================
-- 2. USERS
-- ============================================================

CREATE TABLE bina.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    full_name_ar VARCHAR(200) NOT NULL,
    full_name_en VARCHAR(200),
    full_name_fr VARCHAR(200),
    email VARCHAR(150) NOT NULL,
    password_hash TEXT NOT NULL,
    phone VARCHAR(30),
    role VARCHAR(50) NOT NULL DEFAULT 'staff',
    preferred_language VARCHAR(5) NOT NULL DEFAULT 'ar',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_users_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT uq_users_org_email
        UNIQUE (organization_id, email),

    CONSTRAINT uq_users_id_org
        UNIQUE (id, organization_id),

    CONSTRAINT chk_users_language
        CHECK (preferred_language IN ('ar', 'en', 'fr'))
);

-- ============================================================
-- 3. BUILDINGS
-- ============================================================

CREATE TABLE bina.buildings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    building_code VARCHAR(50) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    building_type VARCHAR(100),
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(100),
    total_area NUMERIC(14,2),
    number_of_floors INTEGER NOT NULL DEFAULT 1,
    construction_year INTEGER,
    operational_status VARCHAR(30) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_buildings_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT uq_buildings_org_code
        UNIQUE (organization_id, building_code),

    CONSTRAINT uq_buildings_id_org
        UNIQUE (id, organization_id),

    CONSTRAINT chk_buildings_area
        CHECK (total_area IS NULL OR total_area >= 0),

    CONSTRAINT chk_buildings_floors
        CHECK (number_of_floors > 0),

    CONSTRAINT chk_buildings_year
        CHECK (
            construction_year IS NULL
            OR construction_year BETWEEN 1 AND 9999
        )
);

-- ============================================================
-- 4. BUILDING SPACES
-- ============================================================

CREATE TABLE bina.building_spaces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    building_id UUID NOT NULL,
    parent_space_id UUID,
    space_code VARCHAR(50) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    space_type VARCHAR(50),
    floor_number INTEGER,
    area NUMERIC(12,2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_spaces_building
        FOREIGN KEY (building_id)
        REFERENCES bina.buildings(id),

    CONSTRAINT fk_spaces_parent_same_building
        FOREIGN KEY (parent_space_id, building_id)
        REFERENCES bina.building_spaces(id, building_id),

    CONSTRAINT uq_spaces_building_code
        UNIQUE (building_id, space_code),

    CONSTRAINT uq_spaces_id_building
        UNIQUE (id, building_id),

    CONSTRAINT chk_spaces_area
        CHECK (area IS NULL OR area >= 0),

    CONSTRAINT chk_spaces_not_own_parent
        CHECK (parent_space_id IS DISTINCT FROM id)
);

-- ============================================================
-- 5. ASSETS
-- ============================================================

CREATE TABLE bina.assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    building_id UUID,
    space_id UUID,
    asset_code VARCHAR(80) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    category VARCHAR(100),
    manufacturer VARCHAR(150),
    model VARCHAR(150),
    serial_number VARCHAR(150),
    purchase_date DATE,
    warranty_expiry DATE,
    installation_date DATE,
    asset_status VARCHAR(30) NOT NULL DEFAULT 'operational',
    criticality VARCHAR(30) NOT NULL DEFAULT 'medium',
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_assets_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT fk_assets_building_same_org
        FOREIGN KEY (building_id, organization_id)
        REFERENCES bina.buildings(id, organization_id),

    CONSTRAINT fk_assets_space_same_building
        FOREIGN KEY (space_id, building_id)
        REFERENCES bina.building_spaces(id, building_id),

    CONSTRAINT uq_assets_org_code
        UNIQUE (organization_id, asset_code),

    CONSTRAINT uq_assets_id_org_building
        UNIQUE (id, organization_id, building_id),

    CONSTRAINT chk_assets_space_requires_building
        CHECK (space_id IS NULL OR building_id IS NOT NULL),

    CONSTRAINT chk_assets_warranty_date
        CHECK (
            warranty_expiry IS NULL
            OR purchase_date IS NULL
            OR warranty_expiry >= purchase_date
        )
);

-- ============================================================
-- 6. MAINTENANCE REQUESTS
-- ============================================================

CREATE TABLE bina.maintenance_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    building_id UUID NOT NULL,
    asset_id UUID,
    requester_id UUID NOT NULL,
    request_number VARCHAR(50) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    description TEXT,
    priority VARCHAR(20) NOT NULL DEFAULT 'normal',
    request_status VARCHAR(30) NOT NULL DEFAULT 'open',
    requested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_requests_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT fk_requests_building_same_org
        FOREIGN KEY (building_id, organization_id)
        REFERENCES bina.buildings(id, organization_id),

    CONSTRAINT fk_requests_asset_same_org_building
        FOREIGN KEY (asset_id, organization_id, building_id)
        REFERENCES bina.assets(id, organization_id, building_id),

    CONSTRAINT fk_requests_requester_same_org
        FOREIGN KEY (requester_id, organization_id)
        REFERENCES bina.users(id, organization_id),

    CONSTRAINT uq_requests_org_number
        UNIQUE (organization_id, request_number),

    CONSTRAINT uq_requests_id_org_building
        UNIQUE (id, organization_id, building_id)
);

-- ============================================================
-- 7. WORK ORDERS
-- ============================================================

CREATE TABLE bina.work_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    request_id UUID,
    building_id UUID NOT NULL,
    asset_id UUID,
    assigned_to UUID,
    work_order_number VARCHAR(50) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    description TEXT,
    work_type VARCHAR(40) NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'normal',
    status VARCHAR(30) NOT NULL DEFAULT 'pending',
    scheduled_start TIMESTAMPTZ,
    scheduled_end TIMESTAMPTZ,
    actual_start TIMESTAMPTZ,
    actual_end TIMESTAMPTZ,
    labor_cost NUMERIC(14,2) NOT NULL DEFAULT 0,
    material_cost NUMERIC(14,2) NOT NULL DEFAULT 0,
    additional_material_cost NUMERIC(14,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_work_orders_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT fk_work_orders_building_same_org
        FOREIGN KEY (building_id, organization_id)
        REFERENCES bina.buildings(id, organization_id),

    CONSTRAINT fk_work_orders_request_same_org_building
        FOREIGN KEY (request_id, organization_id, building_id)
        REFERENCES bina.maintenance_requests(id, organization_id, building_id),

    CONSTRAINT fk_work_orders_asset_same_org_building
        FOREIGN KEY (asset_id, organization_id, building_id)
        REFERENCES bina.assets(id, organization_id, building_id),

    CONSTRAINT fk_work_orders_assignee_same_org
        FOREIGN KEY (assigned_to, organization_id)
        REFERENCES bina.users(id, organization_id),

    CONSTRAINT uq_work_orders_org_number
        UNIQUE (organization_id, work_order_number),

    CONSTRAINT uq_work_orders_id_org
        UNIQUE (id, organization_id),

    CONSTRAINT chk_work_orders_labor_cost
        CHECK (labor_cost >= 0),

    CONSTRAINT chk_work_orders_material_cost
        CHECK (material_cost >= 0),

    CONSTRAINT chk_work_orders_additional_material_cost
        CHECK (additional_material_cost >= 0),

    CONSTRAINT chk_work_orders_scheduled_dates
        CHECK (
            scheduled_start IS NULL
            OR scheduled_end IS NULL
            OR scheduled_end >= scheduled_start
        ),

    CONSTRAINT chk_work_orders_actual_dates
        CHECK (
            actual_start IS NULL
            OR actual_end IS NULL
            OR actual_end >= actual_start
        )
);

-- ============================================================
-- 8. INVENTORY ITEMS
-- ============================================================

CREATE TABLE bina.inventory_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    item_code VARCHAR(80) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    category VARCHAR(100),
    unit VARCHAR(30),
    quantity NUMERIC(14,2) NOT NULL DEFAULT 0,
    minimum_quantity NUMERIC(14,2) NOT NULL DEFAULT 0,
    unit_cost NUMERIC(14,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_inventory_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT uq_inventory_org_code
        UNIQUE (organization_id, item_code),

    CONSTRAINT uq_inventory_id_org
        UNIQUE (id, organization_id),

    CONSTRAINT chk_inventory_quantity
        CHECK (quantity >= 0),

    CONSTRAINT chk_inventory_minimum
        CHECK (minimum_quantity >= 0),

    CONSTRAINT chk_inventory_cost
        CHECK (unit_cost >= 0)
);

-- ============================================================
-- 9. WORK ORDER MATERIALS
-- ============================================================

CREATE TABLE bina.work_order_materials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    work_order_id UUID NOT NULL,
    inventory_item_id UUID NOT NULL,
    quantity_used NUMERIC(14,2) NOT NULL,
    unit_cost NUMERIC(14,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_materials_work_order_same_org
        FOREIGN KEY (work_order_id, organization_id)
        REFERENCES bina.work_orders(id, organization_id),

    CONSTRAINT fk_materials_inventory_same_org
        FOREIGN KEY (inventory_item_id, organization_id)
        REFERENCES bina.inventory_items(id, organization_id),

    CONSTRAINT chk_materials_quantity
        CHECK (quantity_used > 0),

    CONSTRAINT chk_materials_cost
        CHECK (unit_cost >= 0)
);

-- ============================================================
-- 10. CONTRACTS
-- ============================================================

CREATE TABLE bina.contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    contract_number VARCHAR(80) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    contractor_name VARCHAR(200),
    start_date DATE,
    end_date DATE,
    contract_value NUMERIC(16,2),
    contract_status VARCHAR(30) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_contracts_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT uq_contracts_org_number
        UNIQUE (organization_id, contract_number),

    CONSTRAINT chk_contracts_value
        CHECK (contract_value IS NULL OR contract_value >= 0),

    CONSTRAINT chk_contracts_dates
        CHECK (
            start_date IS NULL
            OR end_date IS NULL
            OR end_date >= start_date
        )
);

-- ============================================================
-- 11. NOTIFICATIONS
-- ============================================================

CREATE TABLE bina.notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    user_id UUID NOT NULL,
    title_ar VARCHAR(250),
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    message TEXT,
    notification_type VARCHAR(50),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_notifications_user_same_org
        FOREIGN KEY (user_id, organization_id)
        REFERENCES bina.users(id, organization_id)
);

-- ============================================================
-- 12. AUDIT LOGS
-- ============================================================

CREATE TABLE bina.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    user_id UUID,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_audit_logs_organization
        FOREIGN KEY (organization_id)
        REFERENCES bina.organizations(id),

    CONSTRAINT fk_audit_logs_user_same_org
        FOREIGN KEY (user_id, organization_id)
        REFERENCES bina.users(id, organization_id)
);

-- ============================================================
-- 13. INDEXES
-- ============================================================

CREATE INDEX idx_building_spaces_building
    ON bina.building_spaces(building_id);

CREATE INDEX idx_assets_building
    ON bina.assets(building_id);

CREATE INDEX idx_assets_space
    ON bina.assets(space_id);

CREATE INDEX idx_requests_org_status
    ON bina.maintenance_requests(organization_id, request_status);

CREATE INDEX idx_requests_building
    ON bina.maintenance_requests(building_id);

CREATE INDEX idx_requests_asset
    ON bina.maintenance_requests(asset_id);

CREATE INDEX idx_work_orders_org_status
    ON bina.work_orders(organization_id, status);

CREATE INDEX idx_work_orders_assigned
    ON bina.work_orders(assigned_to);

CREATE INDEX idx_work_orders_building
    ON bina.work_orders(building_id);

CREATE INDEX idx_materials_work_order
    ON bina.work_order_materials(work_order_id);

CREATE INDEX idx_materials_inventory
    ON bina.work_order_materials(inventory_item_id);

CREATE INDEX idx_inventory_org_name
    ON bina.inventory_items(organization_id, name_ar);

CREATE INDEX idx_contracts_org_status
    ON bina.contracts(organization_id, contract_status);

CREATE INDEX idx_notifications_user_read
    ON bina.notifications(user_id, is_read);

CREATE INDEX idx_audit_logs_org_date
    ON bina.audit_logs(organization_id, created_at DESC);


-- ============================================================
-- 13A. PRIVATE FILE ATTACHMENTS
-- Files are stored outside the public web root; only metadata is stored here.
-- ============================================================

CREATE TABLE attachments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    uploaded_by UUID NOT NULL,
    entity_type VARCHAR(30) NOT NULL
        CHECK (entity_type IN ('building', 'asset', 'maintenance', 'work_order')),
    entity_id UUID NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(80) NOT NULL UNIQUE,
    content_type VARCHAR(100) NOT NULL,
    file_size INTEGER NOT NULL CHECK (file_size > 0 AND file_size <= 10485760),
    sha256 VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_attachments_uploader_same_org
        FOREIGN KEY (uploaded_by, organization_id)
        REFERENCES users(id, organization_id)
);

CREATE INDEX idx_attachments_org_entity
    ON attachments(organization_id, entity_type, entity_id);

-- ============================================================
-- 14. AUTOMATIC UPDATED_AT FUNCTION
-- ============================================================

CREATE OR REPLACE FUNCTION bina.update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 15. UPDATED_AT TRIGGERS
-- ============================================================

DROP TRIGGER IF EXISTS trg_organizations_updated_at
    ON bina.organizations;

CREATE TRIGGER trg_organizations_updated_at
BEFORE UPDATE ON bina.organizations
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


DROP TRIGGER IF EXISTS trg_users_updated_at
    ON bina.users;

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON bina.users
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


DROP TRIGGER IF EXISTS trg_buildings_updated_at
    ON bina.buildings;

CREATE TRIGGER trg_buildings_updated_at
BEFORE UPDATE ON bina.buildings
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


DROP TRIGGER IF EXISTS trg_assets_updated_at
    ON bina.assets;

CREATE TRIGGER trg_assets_updated_at
BEFORE UPDATE ON bina.assets
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


DROP TRIGGER IF EXISTS trg_work_orders_updated_at
    ON bina.work_orders;

CREATE TRIGGER trg_work_orders_updated_at
BEFORE UPDATE ON bina.work_orders
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


DROP TRIGGER IF EXISTS trg_inventory_items_updated_at
    ON bina.inventory_items;

CREATE TRIGGER trg_inventory_items_updated_at
BEFORE UPDATE ON bina.inventory_items
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();

-- ============================================================
-- END OF BINA DATABASE SCHEMA 1.0
-- ============================================================
