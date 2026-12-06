تم
-- =====================================================
-- BINA PLATFORM 1.0
-- Integrated Facility Management Platform
-- Database: PostgreSQL
-- Languages: Arabic / English / French
-- =====================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS bina;
SET search_path TO bina, public;

-- =====================================================
-- 1. ORGANIZATIONS
-- =====================================================

CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) UNIQUE NOT NULL,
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
    subscription_status VARCHAR(30) DEFAULT 'trial',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 2. USERS
-- =====================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    full_name_ar VARCHAR(200) NOT NULL,
    full_name_en VARCHAR(200),
    full_name_fr VARCHAR(200),
    email VARCHAR(150) NOT NULL,
    password_hash TEXT NOT NULL,
    phone VARCHAR(30),
    role VARCHAR(50) NOT NULL DEFAULT 'staff',
    preferred_language VARCHAR(5) DEFAULT 'ar',
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, email)
);

-- =====================================================
-- 3. BUILDINGS
-- =====================================================

CREATE TABLE buildings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    building_code VARCHAR(50) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    building_type VARCHAR(100),
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(100),
    total_area NUMERIC(14,2),
    number_of_floors INTEGER DEFAULT 1,
    construction_year INTEGER,
    operational_status VARCHAR(30) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, building_code),
    CHECK (total_area IS NULL OR total_area >= 0),
    CHECK (number_of_floors > 0)
);

-- =====================================================
-- 4. BUILDING SPACES
-- =====================================================

CREATE TABLE building_spaces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    building_id UUID NOT NULL REFERENCES buildings(id),
    parent_space_id UUID REFERENCES building_spaces(id),
    space_code VARCHAR(50) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    space_type VARCHAR(50),
    floor_number INTEGER,
    area NUMERIC(12,2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (building_id, space_code)
);

-- =====================================================
-- 5. ASSETS
-- =====================================================

CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    building_id UUID REFERENCES buildings(id),
    space_id UUID REFERENCES building_spaces(id),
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
    asset_status VARCHAR(30) DEFAULT 'operational',
    criticality VARCHAR(30) DEFAULT 'medium',
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, asset_code)
);

-- =====================================================
-- 6. MAINTENANCE REQUESTS
-- =====================================================

CREATE TABLE maintenance_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    building_id UUID NOT NULL REFERENCES buildings(id),
    asset_id UUID REFERENCES assets(id),
    requester_id UUID NOT NULL REFERENCES users(id),
    request_number VARCHAR(50) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    description TEXT,
    priority VARCHAR(20) DEFAULT 'normal',
    request_status VARCHAR(30) DEFAULT 'open',
    requested_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, request_number)
);

-- =====================================================
-- 7. WORK ORDERS
-- =====================================================

CREATE TABLE work_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    request_id UUID REFERENCES maintenance_requests(id),
    building_id UUID NOT NULL REFERENCES buildings(id),
    asset_id UUID REFERENCES assets(id),
    assigned_to UUID REFERENCES users(id),
    work_order_number VARCHAR(50) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    description TEXT,
    work_type VARCHAR(40) NOT NULL,
    priority VARCHAR(20) DEFAULT 'normal',
    status VARCHAR(30) DEFAULT 'pending',
    scheduled_start TIMESTAMPTZ,
    scheduled_end TIMESTAMPTZ,
    actual_start TIMESTAMPTZ,
    actual_end TIMESTAMPTZ,
    labor_cost NUMERIC(14,2) DEFAULT 0,
    material_cost NUMERIC(14,2) DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, work_order_number),
    CHECK (labor_cost >= 0),
    CHECK (material_cost >= 0)
);

-- =====================================================
-- 8. INVENTORY
-- =====================================================

CREATE TABLE inventory_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    item_code VARCHAR(80) NOT NULL,
    name_ar VARCHAR(200) NOT NULL,
    name_en VARCHAR(200),
    name_fr VARCHAR(200),
    category VARCHAR(100),
    unit VARCHAR(30),
    quantity NUMERIC(14,2) DEFAULT 0,
    minimum_quantity NUMERIC(14,2) DEFAULT 0,
    unit_cost NUMERIC(14,2) DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, item_code),
    CHECK (quantity >= 0),
    CHECK (minimum_quantity >= 0),
    CHECK (unit_cost >= 0)
);

-- =====================================================
-- 9. WORK ORDER MATERIALS
-- =====================================================

CREATE TABLE work_order_materials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    work_order_id UUID NOT NULL REFERENCES work_orders(id),
    inventory_item_id UUID NOT NULL REFERENCES inventory_items(id),
    quantity_used NUMERIC(14,2) NOT NULL,
    unit_cost NUMERIC(14,2) DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CHECK (quantity_used > 0),
    CHECK (unit_cost >= 0)
);

-- =====================================================
-- 10. CONTRACTS
-- =====================================================

CREATE TABLE contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    contract_number VARCHAR(80) NOT NULL,
    title_ar VARCHAR(250) NOT NULL,
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    contractor_name VARCHAR(200),
    start_date DATE,
    end_date DATE,
    contract_value NUMERIC(16,2),
    contract_status VARCHAR(30) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (organization_id, contract_number),
    CHECK (contract_value IS NULL OR contract_value >= 0)
);

-- =====================================================
-- 11. NOTIFICATIONS
-- =====================================================

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    user_id UUID NOT NULL REFERENCES users(id),
    title_ar VARCHAR(250),
    title_en VARCHAR(250),
    title_fr VARCHAR(250),
    message TEXT,
    notification_type VARCHAR(50),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 12. AUDIT LOGS
-- =====================================================

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- 13. INDEXES
-- =====================================================

CREATE INDEX idx_users_org
ON users(organization_id);

CREATE INDEX idx_buildings_org
ON buildings(organization_id);

CREATE INDEX idx_assets_org
ON assets(organization_id);

CREATE INDEX idx_assets_building
ON assets(building_id);

CREATE INDEX idx_requests_status
ON maintenance_requests(organization_id, request_status);

CREATE INDEX idx_work_orders_status
ON work_orders(organization_id, status);

CREATE INDEX idx_work_orders_assigned
ON work_orders(assigned_to);

CREATE INDEX idx_notifications_user
ON notifications(user_id, is_read);

CREATE INDEX idx_audit_logs_org_date
ON audit_logs(organization_id, created_at DESC);

-- ==========================================
-- BINA - AUTOMATIC UPDATED_AT TRIGGERS
-- ==========================================

CREATE OR REPLACE FUNCTION bina.update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER trg_organizations_updated_at
BEFORE UPDATE ON bina.organizations
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON bina.users
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


CREATE TRIGGER trg_buildings_updated_at
BEFORE UPDATE ON bina.buildings
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


CREATE TRIGGER trg_assets_updated_at
BEFORE UPDATE ON bina.assets
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


CREATE TRIGGER trg_work_orders_updated_at
BEFORE UPDATE ON bina.work_orders
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();


CREATE TRIGGER trg_inventory_items_updated_at
BEFORE UPDATE ON bina.inventory_items
FOR EACH ROW
EXECUTE FUNCTION bina.update_modified_column();

-- =====================================================
-- END OF BINA DATABASE SCHEMA 1.0
-- =====================================================
  
