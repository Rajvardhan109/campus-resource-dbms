-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- DDL SCRIPT: Relational Schema & Integrity Constraints
-- Standard ANSI SQL / SQLite / PostgreSQL / MySQL Compatible
-- ============================================================================

-- Clean slate initialization (drops in reverse foreign key order)
DROP TABLE IF EXISTS cancellation_audit;
DROP TABLE IF EXISTS usage_telemetry_logs;
DROP TABLE IF EXISTS maintenance_records;
DROP TABLE IF EXISTS booking_approvals;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS resource_amenity_map;
DROP TABLE IF EXISTS resource_amenities;
DROP TABLE IF EXISTS resources;
DROP TABLE IF EXISTS resource_types;
DROP TABLE IF EXISTS locations;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS user_roles;
DROP TABLE IF EXISTS departments;

-- 1. DEPARTMENTS TABLE
CREATE TABLE departments (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_code VARCHAR(16) NOT NULL UNIQUE,
    dept_name VARCHAR(128) NOT NULL,
    building_block VARCHAR(32) NOT NULL,
    hod_email VARCHAR(128) NOT NULL,
    budget_allocation DECIMAL(12, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_dept_email CHECK (hod_email LIKE '%@%.%')
);

-- 2. USER ROLES TABLE
CREATE TABLE user_roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name VARCHAR(32) NOT NULL UNIQUE,
    access_level INTEGER NOT NULL,
    max_booking_duration_hrs INTEGER NOT NULL,
    can_approve BOOLEAN NOT NULL DEFAULT 0,
    description TEXT,
    CONSTRAINT chk_access_level CHECK (access_level BETWEEN 1 AND 5),
    CONSTRAINT chk_max_duration CHECK (max_booking_duration_hrs > 0)
);

-- 3. USERS TABLE
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    institutional_id VARCHAR(32) NOT NULL UNIQUE,
    full_name VARCHAR(128) NOT NULL,
    email VARCHAR(128) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    role_id INTEGER NOT NULL,
    dept_id INTEGER NOT NULL,
    account_status VARCHAR(16) DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_users_role FOREIGN KEY (role_id) REFERENCES user_roles(role_id) ON DELETE RESTRICT,
    CONSTRAINT fk_users_dept FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE RESTRICT,
    CONSTRAINT chk_user_status CHECK (account_status IN ('ACTIVE', 'SUSPENDED', 'ALUMNI', 'INACTIVE')),
    CONSTRAINT chk_user_email CHECK (email LIKE '%@%.%')
);

-- 4. LOCATIONS TABLE
CREATE TABLE locations (
    location_id INTEGER PRIMARY KEY AUTOINCREMENT,
    location_code VARCHAR(32) NOT NULL UNIQUE,
    campus_zone VARCHAR(32) NOT NULL,
    building VARCHAR(64) NOT NULL,
    floor_num INTEGER NOT NULL,
    room_number VARCHAR(16) NOT NULL,
    seating_capacity INTEGER NOT NULL,
    is_air_conditioned BOOLEAN DEFAULT 1,
    CONSTRAINT chk_capacity CHECK (seating_capacity > 0),
    CONSTRAINT uq_building_room UNIQUE (building, room_number)
);

-- 5. RESOURCE TYPES TABLE
CREATE TABLE resource_types (
    type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_code VARCHAR(32) NOT NULL UNIQUE,
    type_name VARCHAR(64) NOT NULL,
    category VARCHAR(32) NOT NULL,
    requires_supervisor_approval BOOLEAN DEFAULT 1,
    cooldown_mins INTEGER DEFAULT 15,
    CONSTRAINT chk_category CHECK (category IN ('LAB_SPACE', 'SEMINAR_HALL', 'SMART_CLASSROOM', 'COMPUTE_CLUSTER', 'PORTABLE_EQUIPMENT')),
    CONSTRAINT chk_cooldown CHECK (cooldown_mins >= 0)
);

-- 6. MASTER RESOURCES TABLE
CREATE TABLE resources (
    resource_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_tag VARCHAR(32) NOT NULL UNIQUE,
    resource_name VARCHAR(128) NOT NULL,
    type_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    owning_dept_id INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT 1,
    hourly_cost_internal DECIMAL(8, 2) DEFAULT 0.00,
    specs_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_res_type FOREIGN KEY (type_id) REFERENCES resource_types(type_id) ON DELETE RESTRICT,
    CONSTRAINT fk_res_loc FOREIGN KEY (location_id) REFERENCES locations(location_id) ON DELETE RESTRICT,
    CONSTRAINT fk_res_dept FOREIGN KEY (owning_dept_id) REFERENCES departments(dept_id) ON DELETE RESTRICT,
    CONSTRAINT chk_cost CHECK (hourly_cost_internal >= 0)
);

-- 7. RESOURCE AMENITIES TABLE
CREATE TABLE resource_amenities (
    amenity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amenity_code VARCHAR(32) NOT NULL UNIQUE,
    amenity_name VARCHAR(64) NOT NULL,
    category VARCHAR(32) NOT NULL,
    specifications TEXT
);

-- 8. RESOURCE AMENITY MAPPING (M:N Associative Table)
CREATE TABLE resource_amenity_map (
    resource_id INTEGER NOT NULL,
    amenity_id INTEGER NOT NULL,
    quantity INTEGER DEFAULT 1,
    operational_status VARCHAR(16) DEFAULT 'OPERATIONAL',
    PRIMARY KEY (resource_id, amenity_id),
    CONSTRAINT fk_ram_res FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE CASCADE,
    CONSTRAINT fk_ram_amenity FOREIGN KEY (amenity_id) REFERENCES resource_amenities(amenity_id) ON DELETE RESTRICT,
    CONSTRAINT chk_amenity_qty CHECK (quantity > 0),
    CONSTRAINT chk_amenity_status CHECK (operational_status IN ('OPERATIONAL', 'DEGRADED', 'DEFECTIVE'))
);

-- 9. BOOKINGS TABLE (Core OLTP Table)
CREATE TABLE bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_reference VARCHAR(32) NOT NULL UNIQUE,
    requested_by_user_id INTEGER NOT NULL,
    resource_id INTEGER NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    purpose TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bkg_user FOREIGN KEY (requested_by_user_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    CONSTRAINT fk_bkg_res FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE RESTRICT,
    CONSTRAINT chk_bkg_time CHECK (end_time > start_time),
    CONSTRAINT chk_bkg_status CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED', 'IN_USE', 'COMPLETED', 'CANCELLED'))
);

-- 10. BOOKING APPROVALS TABLE (1:1 with Booking)
CREATE TABLE booking_approvals (
    approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE,
    reviewed_by_user_id INTEGER NOT NULL,
    decision VARCHAR(16) NOT NULL,
    remarks TEXT,
    decided_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_appr_bkg FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_appr_user FOREIGN KEY (reviewed_by_user_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    CONSTRAINT chk_appr_decision CHECK (decision IN ('APPROVED', 'REJECTED', 'CONDITIONAL'))
);

-- 11. MAINTENANCE RECORDS TABLE
CREATE TABLE maintenance_records (
    maint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL,
    reported_by_user_id INTEGER NOT NULL,
    issue_category VARCHAR(32) NOT NULL,
    issue_description TEXT NOT NULL,
    scheduled_start TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    status VARCHAR(16) DEFAULT 'SCHEDULED',
    repair_cost DECIMAL(10, 2) DEFAULT 0.00,
    technician_notes TEXT,
    CONSTRAINT fk_maint_res FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE CASCADE,
    CONSTRAINT fk_maint_user FOREIGN KEY (reported_by_user_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    CONSTRAINT chk_maint_status CHECK (status IN ('SCHEDULED', 'IN_PROGRESS', 'RESOLVED', 'CANCELLED')),
    CONSTRAINT chk_maint_cost CHECK (repair_cost >= 0.00)
);

-- 12. USAGE TELEMETRY LOGS (1:1 with Booking)
CREATE TABLE usage_telemetry_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE,
    actual_check_in TIMESTAMP NOT NULL,
    actual_check_out TIMESTAMP,
    peak_power_draw_watts DECIMAL(8, 2),
    attendee_count INTEGER,
    log_notes TEXT,
    CONSTRAINT fk_telemetry_bkg FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT chk_attendees CHECK (attendee_count >= 0)
);

-- 13. CANCELLATION AUDIT TABLE (BR-11 Immutable Audit Trail)
CREATE TABLE cancellation_audit (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    cancelled_by_user_id INTEGER NOT NULL,
    reason TEXT NOT NULL,
    prior_status VARCHAR(20) NOT NULL,
    cancelled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_bkg FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_audit_user FOREIGN KEY (cancelled_by_user_id) REFERENCES users(user_id) ON DELETE RESTRICT
);
