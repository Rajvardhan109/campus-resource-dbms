-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- DATABASE SECURITY, RBAC & SQL INJECTION DEFENSE (CO3 Alignment)
-- Demonstrating Principle of Least Privilege & Parameterized Precompilation
-- ============================================================================

-- ============================================================================
-- 1. ROLE-BASED ACCESS CONTROL (RBAC) PRIVILEGE MATRIX
-- Standard ANSI SQL / PostgreSQL / MySQL Syntax
-- ============================================================================

/*
-- Step 1: Create Institutional Roles
CREATE ROLE campus_admin;
CREATE ROLE lab_coordinator;
CREATE ROLE faculty_member;
CREATE ROLE student_scholar;

-- Step 2: Configure campus_admin Privileges (Full Institutional Governance)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO campus_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO campus_admin;

-- Step 3: Configure lab_coordinator Privileges
-- Can review, update, and manage bookings and maintenance for campus resources
GRANT SELECT, UPDATE ON bookings TO lab_coordinator;
GRANT SELECT, INSERT, UPDATE ON booking_approvals TO lab_coordinator;
GRANT SELECT, INSERT, UPDATE ON maintenance_records TO lab_coordinator;
GRANT SELECT, INSERT, UPDATE, DELETE ON resource_amenity_map TO lab_coordinator;
GRANT SELECT ON resources TO lab_coordinator;
GRANT SELECT ON locations TO lab_coordinator;
GRANT SELECT ON departments TO lab_coordinator;
GRANT SELECT ON users TO lab_coordinator;
GRANT SELECT ON vw_current_available_resources TO lab_coordinator;
GRANT SELECT ON vw_resource_maintenance_health TO lab_coordinator;
GRANT SELECT ON vw_sla_breached_approvals TO lab_coordinator;

-- Step 4: Configure faculty_member Privileges
-- Can view catalog, submit bookings, and manage own reservations
GRANT SELECT ON resources TO faculty_member;
GRANT SELECT ON locations TO faculty_member;
GRANT SELECT ON resource_amenities TO faculty_member;
GRANT SELECT ON resource_amenity_map TO faculty_member;
GRANT SELECT ON vw_current_available_resources TO faculty_member;
GRANT INSERT ON bookings TO faculty_member;
GRANT SELECT ON bookings TO faculty_member;
GRANT SELECT ON booking_approvals TO faculty_member;

-- Step 5: Configure student_scholar Privileges (Least Privilege)
-- Strictly read-only on catalog and views; insert permitted on bookings
GRANT SELECT ON resources TO student_scholar;
GRANT SELECT ON locations TO student_scholar;
GRANT SELECT ON vw_current_available_resources TO student_scholar;
GRANT INSERT ON bookings TO student_scholar;
GRANT SELECT ON bookings TO student_scholar;

-- Revoke dangerous administrative operations from non-admin roles
REVOKE DROP, ALTER, TRUNCATE ON ALL TABLES IN SCHEMA public FROM student_scholar;
REVOKE DROP, ALTER, TRUNCATE ON ALL TABLES IN SCHEMA public FROM faculty_member;
REVOKE DROP, ALTER, TRUNCATE ON ALL TABLES IN SCHEMA public FROM lab_coordinator;
*/


-- ============================================================================
-- 2. SQL INJECTION (SQLi) VULNERABILITY VS PARAMETERIZED DEFENSE
-- ============================================================================

-- THE THREAT: Malicious Attacker Payload
-- Attacker enters into login/search field:
-- admin@campus.edu.in' OR '1'='1' --

-- [VULNERABLE PATTERN]: Unsanitized Dynamic SQL Concatenation
-- If an application constructs query using string interpolation:
-- query = "SELECT * FROM users WHERE email = '" + user_input + "' AND account_status = 'ACTIVE';"
-- Resulting parsed AST (Abstract Syntax Tree):
-- SELECT * FROM users WHERE email = 'admin@campus.edu.in' OR '1'='1' --' AND account_status = 'ACTIVE';
-- Effect: The OR '1'='1' evaluates to TRUE for all rows; '--' comments out remaining conditions.
-- The attacker bypasses authentication and gains unauthorized access to admin records!

-- [SECURE PATTERN]: Parameterized Queries / Prepared Statements (AST Precompilation)
-- The database engine precompiles the SQL syntax tree BEFORE user inputs are bound.
-- Query Template:
-- PREPARE stmt_user_lookup FROM 'SELECT user_id, full_name, email, role_id FROM users WHERE email = ? AND account_status = ?';
-- EXECUTE stmt_user_lookup USING 'admin@campus.edu.in'' OR ''1''=''1', 'ACTIVE';
--
-- Technical Rationale:
-- The bound value is treated strictly as an atomic LITERAL STRING operand, never as executable SQL tokens.
-- Even if the string contains quotes, semicolons, or comments, the database lexical scanner
-- never re-interprets it as SQL grammar.
