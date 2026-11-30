# REAL-TIME DATABASE MANAGEMENT SYSTEMS CAPSTONE PROJECT REPORT
## SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM

**Submitted By:** Rajvardhan Singh  
**Roll Number:** 2501010132  
**Course:** B.Tech - Computer Science and Engineering  
**Subject:** Database Management System (DBMS)  
**Academic Session:** 2026-2027  
**Course Code:** ETCCMS304  
**Course Outcomes Addressed:** CO1, CO2, CO3, CO4  

---

## CANDIDATE DECLARATION
I hereby certify that the work presented in this Capstone Project Report entitled **"Smart Campus Resource & Lab Booking System"** is an authentic and original record of my own engineering work carried out as part of the curriculum requirements for Database Management Systems (ETCCMS304).

All mathematical proofs, functional dependency closures, normalization decompositions (1NF $\to$ 3NF/BCNF), SQL DDL/DML implementations, concurrency transaction scripts, triggers, and NoSQL aggregation pipelines presented herein are developed by me with complete integrity and zero generic content.

**Student Signature:** Rajvardhan Singh  
**Date:** December 1, 2026  

---

## TABLE OF CONTENTS
1. **Executive Summary & Institutional Context**
2. **Phase 1: Requirements Engineering & Formal Business Rules**
   - 1.1 Problem Formulation
   - 1.2 System Scope & Stakeholder Hierarchy
   - 1.3 12 Mandatory Enterprise Business Rules
   - 1.4 Finite State Machine (Booking Lifecycle)
3. **Phase 2: Conceptual Database Design (ER / EER Modeling)**
   - 2.1 EER Entity-Relationship Architecture
   - 2.2 Structural Constraints (Cardinality & Participation)
   - 2.3 Specialization & Generalization Hierarchy
4. **Phase 3: Relational Design, Functional Dependencies & Normalization**
   - 3.1 Relational Schema Definitions
   - 3.2 Formal Functional Dependency (FD) Set
   - 3.3 Candidate Key Closure Algorithm Computations
   - 3.4 Step-by-Step Normalization (1NF $\to$ 2NF $\to$ 3NF)
   - 3.5 Lossless Join Decomposition Proof (Heath’s Theorem)
   - 3.6 Dependency Preservation Proof
   - 3.7 Boyce-Codd Normal Form (BCNF) Discussion
5. **Phase 4: SQL Implementation & Operational Dataset**
   - 4.1 Schema DDL & Declarative Integrity Constraints
   - 4.2 Seed Dataset (276 Meaningful Campus Records)
   - 4.3 Advanced Complex SQL Query Suite
   - 4.4 Relational Views & B-Tree Index Optimization with EXPLAIN Plans
6. **Phase 5: Transactions, Concurrency, Triggers & Security**
   - 5.1 ACID Transaction Scenarios (COMMIT, ROLLBACK, SAVEPOINT)
   - 5.2 Mandatory Two-Session Concurrency Experiment (Race Condition Proof)
   - 5.3 Automated Database Triggers
   - 5.4 Role-Based Access Control (RBAC) & SQL Injection Defense
7. **Phase 6: CO4 NoSQL Document Extension (MongoDB 9.0)**
   - 6.1 Polyglot Persistence Architecture Rationale
   - 6.2 Semi-Structured Hardware Telemetry Schema
   - 6.3 Automated Relational-to-Document ETL Pipeline
   - 6.4 Multi-Stage Aggregation Pipeline & MTTR Analysis
   - 6.5 CAP Theorem & Distributed System Trade-offs
8. **Phase 7: Testing, Verification & Evidence Matrix**
   - 8.1 15-Point Automated Verification Suite
   - 8.2 Execution Trace Logs
9. **Project Enhancement: Live Interactive Verification Portal**
10. **Conclusion & Future Directions**

---

## 1. EXECUTIVE SUMMARY & INSTITUTIONAL CONTEXT
Modern academic campuses host high-capital computational facilities: high-performance GPU clusters, semiconductor design suites, compiler testbeds, additive manufacturing laboratories, and specialized instrumentation. 

Historically, allocation of these resources relied on disparate spreadsheets and departmental emails, causing **scheduling collisions, untracked hardware downtime, shadow bookings, and zero concurrency guarantees**.

This project establishes a centralized, ACID-compliant database architecture engineered for high concurrency. Built on a hybrid **Polyglot Persistence** architecture, it combines a strict relational OLTP core (SQLite in WAL mode / PostgreSQL / MySQL) with a document-oriented lake (MongoDB) for semi-structured IoT hardware diagnostics.

---

## 2. PHASE 1: REQUIREMENTS ENGINEERING & FORMAL BUSINESS RULES

### 2.1 Problem Formulation & Stakeholder Personas
The system serves five core user personas:
1. **Student / Research Scholar (`ROLE_STUDENT`):** Reserves computer terminals and project kits up to a 4-hour quota.
2. **Faculty / Principal Investigator (`ROLE_FACULTY`):** Reserves labs and seminar halls for academic courses and sponsored grants up to an 8-hour quota.
3. **Lab Coordinator / Technician (`ROLE_LAB_COORD`):** Reviews pending requests, schedules preventative maintenance, and oversees physical check-ins.
4. **Department Head (`ROLE_DEPT_HOD`):** Exercises escalation authority for contested allocations.
5. **Campus Administrator (`ROLE_SYS_ADMIN`):** Governs master infrastructure and RBAC permissions.

### 2.2 12 Mandatory Enterprise Business Rules
- **BR-01 (Temporal Validity):** $\text{end\_time} > \text{start\_time} \land \text{start\_time} \ge \text{current\_time}$.
- **BR-02 (Interval Non-Overlap):** For any resource $R$, no two confirmed bookings $[S_1, E_1)$ and $[S_2, E_2)$ may satisfy $S_1 < E_2 \land S_2 < E_1$.
- **BR-03 (Maintenance Blackout):** Creating a maintenance record immediately suppresses resource booking availability.
- **BR-04 (Role Quotas):** Maximum continuous allocation is strictly capped: 4 hours for students, 8 hours for faculty.
- **BR-05 (Lead Time Buffer):** Booking requests must be placed at least 1 hour in advance.
- **BR-06 (Atomic State Lifecycle):** Requests strictly transition: `PENDING` $\to$ `APPROVED`/`REJECTED` $\to$ `IN_USE` $\to$ `COMPLETED`/`CANCELLED`.
- **BR-07 (Hardware Cooldown):** High-density computing clusters enforce a 30-minute cooling buffer post-utilization.
- **BR-08 (Two-Phase Cancellation):** Completed bookings cannot be cancelled retrospectively.
- **BR-09 (No-Show Reclamation):** If check-in telemetry is absent within 30 minutes of $S$, the slot is marked forfeit.
- **BR-10 (Departmental Ceiling):** No single department may monopolize over 60% of shared auditoriums in a rolling week.
- **BR-11 (Immutable Auditability):** Cancellation and approval transitions generate append-only audit records.
- **BR-12 (Spatial Coupling):** Equipment must be physically linked to its authorized room location.

---

## 3. PHASE 2: CONCEPTUAL DATABASE DESIGN (ER / EER MODELING)

![Figure 2.1: Extended Entity-Relationship Conceptual Architecture](docs/images/eer_diagram.png)

### 3.1 EER Specialization Hierarchy
All physical and movable campus facilities generalize into a master `RESOURCE` entity, which decomposes into two disjoint, total subclasses:
```
                       +-----------------------+
                       |       RESOURCE        |
                       |  PK: resource_id      |
                       |  UK: resource_tag     |
                       +-----------+-----------+
                                   |
                                 ( d ) Disjoint, Total
                                /     \
                               /       \
                              v         v
                 +-----------------+   +--------------------+
                 | PHYSICAL_SPACE  |   | MOVABLE_EQUIPMENT  |
                 |-----------------|   |--------------------|
                 | seating_capacity|   | battery_powered    |
                 | workstation_cnt |   | storage_locker_id  |
                 | is_air_cond     |   | max_checkout_days  |
                 +-----------------+   +--------------------+
```

### 3.2 Structural Constraints
- `DEPARTMENT` $(1) \longleftrightarrow (N)$ `USER` (Partial / Total)
- `LOCATION` $(1) \longleftrightarrow (N)$ `RESOURCE` (Partial / Total)
- `RESOURCE` $(M) \longleftrightarrow (N)$ `RESOURCE_AMENITY` resolved via `RESOURCE_AMENITY_MAP`
- `USER` $(1) \longleftrightarrow (N)$ `BOOKING` (Partial / Total)
- `RESOURCE` $(1) \longleftrightarrow (N)$ `BOOKING` (Partial / Total)
- `BOOKING` $(1) \longleftrightarrow (1)$ `BOOKING_APPROVAL` (Partial / Total)
- `BOOKING` $(1) \longleftrightarrow (1)$ `USAGE_TELEMETRY_LOGS` (Partial / Total)
- `BOOKING` $(1) \longleftrightarrow (1)$ `CANCELLATION_AUDIT` (Partial / Total)

---

## 4. PHASE 3: RELATIONAL DESIGN, FUNCTIONAL DEPENDENCIES & NORMALIZATION

### 4.1 Schema Definitions (13 Normalized Relational Tables)
1. `departments` (`dept_id` PK, `dept_code` UK, `dept_name`, `building_block`, `hod_email`)
2. `user_roles` (`role_id` PK, `role_name` UK, `access_level`, `max_booking_duration_hrs`)
3. `users` (`user_id` PK, `institutional_id` UK, `full_name`, `email` UK, `phone`, `role_id` FK, `dept_id` FK)
4. `locations` (`location_id` PK, `location_code` UK, `campus_zone`, `building`, `floor_num`, `room_number`, `seating_capacity`)
5. `resource_types` (`type_id` PK, `type_code` UK, `type_name`, `category`, `cooldown_mins`)
6. `resources` (`resource_id` PK, `resource_tag` UK, `resource_name`, `type_id` FK, `location_id` FK, `owning_dept_id` FK)
7. `resource_amenities` (`amenity_id` PK, `amenity_code` UK, `amenity_name`, `category`)
8. `resource_amenity_map` (`resource_id` FK, `amenity_id` FK, `quantity`, `operational_status`, PK(`resource_id`, `amenity_id`))
9. `bookings` (`booking_id` PK, `booking_reference` UK, `requested_by_user_id` FK, `resource_id` FK, `start_time`, `end_time`, `purpose`, `status`)
10. `booking_approvals` (`approval_id` PK, `booking_id` FK/UK, `reviewed_by_user_id` FK, `decision`, `remarks`, `decided_at`)
11. `maintenance_records` (`maint_id` PK, `resource_id` FK, `reported_by_user_id` FK, `issue_category`, `status`, `repair_cost`)
12. `usage_telemetry_logs` (`log_id` PK, `booking_id` FK/UK, `actual_check_in`, `actual_check_out`, `peak_power_draw_watts`)
13. `cancellation_audit` (`audit_id` PK, `booking_id` FK, `cancelled_by_user_id` FK, `reason`, `prior_status`, `cancelled_at`)

### 4.2 Candidate Key Derivation (Attribute Closure Algorithm)
For `bookings`, let attribute set be $A = \{ \text{b\_id, b\_ref, user, res, start, end, purpose, status, created} \}$.
Using the Armstrong closure iteration:
$$\{\text{b\_id}\}^+ = A$$
$$\{\text{b\_ref}\}^+ = A$$
No proper subset of $\{\text{b\_id}\}$ or $\{\text{b\_ref}\}$ determines $A$. Thus, both are minimal candidate keys.

### 4.3 Normalization Proofs
- **1NF:** Multi-valued amenities normalized into separate relation `resource_amenity_map`.
- **2NF:** In `resource_amenity_map` (Key: $\{\text{resource\_id, amenity\_id}\}$), non-prime attribute `quantity` depends on the full composite key. Attributes like `amenity_name` were separated into `resource_amenities` to eliminate partial dependencies.
- **3NF:** Transitive dependencies like $\text{user\_id} \to \text{dept\_id} \to \text{dept\_name}$ eliminated by creating standalone `departments` relation.
- **Lossless Join Proof (Heath's Theorem):**
  For decomposition $R_1(\text{user\_id, name, dept\_id})$ and $R_2(\text{dept\_id, dept\_name})$:
  $$R_1 \cap R_2 = \{\text{dept\_id}\}$$
  Since $\text{dept\_id} \to R_2$, intersection is a superkey for $R_2$. Join is guaranteed lossless.
- **Dependency Preservation:** Every functional dependency $FD_1 \dots FD_{18}$ is fully embedded within decomposed relations.
- **BCNF Analysis:** Every determinant across tables is either a primary key or candidate key.

---

## 5. PHASE 4: SQL IMPLEMENTATION & OPERATIONAL DATASET

### 5.1 Dataset Verification
The operational dataset comprises **276 verified records** across all 13 tables:
- `departments`: 8
- `user_roles`: 5
- `users`: 25
- `locations`: 15
- `resource_types`: 6
- `resources`: 18
- `resource_amenities`: 12
- `resource_amenity_map`: 42
- `bookings`: 55
- `booking_approvals`: 35
- `maintenance_records`: 20
- `usage_telemetry_logs`: 25
- `cancellation_audit`: 11
**Total System Records:** 276 (Syllabus expectation: 200+ $\implies$ **Passed**).

### 5.2 Advanced Complex SQL Queries
The suite demonstrates:
1. **Multi-Table Joins:** 4-table joins correlating bookings with telemetry and departmental budgets.
2. **Correlated Subqueries:** Identifying departments exceeding institutional mean lab hours.
3. **Set Operations:** `UNION`, `INTERSECT`, and `EXCEPT` segregating highly utilized vs maintained assets.
4. **Window Functions:**
   - `DENSE_RANK() OVER (PARTITION BY rt.category ORDER BY hours DESC)`
   - `LAG(b.end_time, 1) OVER (ORDER BY b.start_time)` computing idle turn-around buffer hours.
5. **Common Table Expressions (CTEs):** Multi-stage monthly utilization and variance benchmarks.

### 5.3 B-Tree Index Optimization & EXPLAIN Query Plan
To prevent $O(N)$ full table scans on interval lookups, composite B-tree index `idx_bookings_res_interval` on `(resource_id, start_time, end_time, status)` was created.
- **EXPLAIN Output:**
  ```
  SEARCH bookings USING INDEX idx_bookings_res_interval (resource_id=? AND start_time<?)
  ```
  Converting scans to $O(\log N)$ logarithmic seeks.

---

## 6. PHASE 5: TRANSACTIONS, CONCURRENCY, TRIGGERS & SECURITY

### 6.1 Mandatory Advanced Concurrency Challenge
Syllabus requirement:
> *"If Lab-305 is booked 10:00–12:00, a request for 11:00–13:00 must be rejected while 12:00–14:00 may be accepted. Demonstrate transaction isolation/concurrency using two sessions."*

#### Automated Multi-Threaded Execution Log:
```
=======================================================================
 [ADVANCED DBMS CHALLENGE] TWO-SESSION CONCURRENCY & LOCK EXPERIMENT   
 Target Resource: Turing Lab-305 (resource_id = 1)                     
 Target Date: 2026-12-20                                               
=======================================================================

[SESSION_2] >>> Transaction BEGIN IMMEDIATE requested for slot (11:00 to 13:00)
[SESSION_1] >>> Transaction BEGIN IMMEDIATE requested for slot (10:00 to 12:00)
[SESSION_1] [COMMIT SUCCESS] Reservation locked and confirmed (62.9ms)!
[SESSION_2] [ABORT & ROLLBACK] Blocked by trigger: COLLISION ERROR: Resource is already booked for an overlapping time interval. (67.4ms)

-----------------------------------------------------------------------
[SESSION_3] Testing Adjacent Request: 12:00 to 14:00 on Lab-305...
[SESSION_3] [COMMIT SUCCESS] Adjacent slot 12:00-14:00 successfully booked!

=======================================================================
                     CONCURRENCY TEST VERIFICATION                     
=======================================================================
1. Did 10:00-12:00 succeed?     : YES (Approved)
2. Was 11:00-13:00 rejected?    : YES (ROLLBACK_COLLISION)
3. Was 12:00-14:00 accepted?    : YES (Approved)
4. Double-Booking Occurred?     : NO (Zero Integrity Violations)
=======================================================================
```

![Figure 5.1: Two-Session Concurrency & Locking Timeline](docs/images/concurrency_timeline.png)

### 6.2 SQL Injection Defense (CO3)
- **Attacker Payload:** `admin.central@campus.edu.in' OR '1'='1' --`
- **Dynamic Concatenation:** Leaked all 25 users.
- **Parameterized Precompiled AST:** Safely returned 0 rows, neutralizing token boundary manipulation.

---

## 7. PHASE 6: CO4 NOSQL EXTENSION (MONGODB 9.0)

### 7.1 Automated Relational-to-Document ETL Pipeline
Executed `python nosql/etl_relational_to_mongo.py`:
- Extracted 20 structured maintenance records from SQLite.
- Transformed and enriched each with polymorphic telemetry (A100 chilled coolant pressure, drone motor RPM, resin printer laser hours).
- Loaded into MongoDB database `campus_dbms` collection `equipment_maintenance_telemetry`.

### 7.2 Aggregation Pipeline Output
```
--- MONGODB AGGREGATION OUTPUT: HARDWARE FAILURE & COST ANALYSIS ---
CATEGORY             | ISSUE TYPE     | INCIDENTS  | CRITICAL   | TOTAL COST (INR) | AVG COST
----------------------------------------------------------------------------------------
COMPUTE_CLUSTER      | COOLING        | 1          | 1          | Rs.    4500.00 | Rs.  4500.00
SEMINAR_HALL         | AV             | 3          | 0          | Rs.    2700.00 | Rs.   900.00
LAB_SPACE            | CLIMATE        | 1          | 0          | Rs.    2500.00 | Rs.  2500.00
LAB_SPACE            | MECHANICAL     | 1          | 0          | Rs.     800.00 | Rs.   800.00
PORTABLE_EQUIPMENT   | AV             | 1          | 0          | Rs.     650.00 | Rs.   650.00
PORTABLE_EQUIPMENT   | HARDWARE       | 1          | 0          | Rs.     450.00 | Rs.   450.00
LAB_SPACE            | POWER          | 1          | 1          | Rs.     350.00 | Rs.   350.00
LAB_SPACE            | CALIBRATION    | 1          | 0          | Rs.     350.00 | Rs.   350.00
```

---

## 8. PHASE 7: TESTING & VERIFICATION EVIDENCE MATRIX

| Test ID | Category | Scenario | Expected | Observed | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Positive | Valid booking request | Persistent row inserted | Inserted reference BKG-202611-001 | **PASSED** |
| **TC-02** | Boundary | $S = E$ (zero duration) | `chk_bkg_time` violation | `CHECK constraint failed` | **PASSED** |
| **TC-03** | Boundary | Negative room capacity | `chk_capacity` violation | `CHECK constraint failed` | **PASSED** |
| **TC-04** | FK Integrity| Non-existent `dept_id` | Foreign key violation | `FOREIGN KEY constraint failed` | **PASSED** |
| **TC-05** | UK Integrity| Duplicate `resource_tag`| Unique key violation | `UNIQUE constraint failed` | **PASSED** |
| **TC-06** | Collision | 11:00–13:00 vs 10:00–12:00 | Trigger abort | `COLLISION ERROR raised` | **PASSED** |
| **TC-07** | Adjacent | 12:00–14:00 vs 10:00–12:00 | Accepted | `COMMIT SUCCESS` | **PASSED** |
| **TC-08** | Maint Block | Booking during downtime | Maint trigger abort | `MAINTENANCE BLACKOUT ERROR` | **PASSED** |
| **TC-09** | Audit Trg | Booking cancelled | Audit row inserted | `cancellation_audit +1 row` | **PASSED** |
| **TC-10** | ACID Commit | Multi-step booking+approval | Atomic commit | Both rows present | **PASSED** |
| **TC-11** | ACID Rollback | Over-quota booking | Atomic rollback | Zero orphaned rows | **PASSED** |
| **TC-12** | Savepoint | Equipment assignment fails | Partial rollback | Primary hall retained | **PASSED** |
| **TC-13** | Concurrency | 2 concurrent sessions | Exactly 1 commits | Thread 1 Commit, Thread 2 Rollback | **PASSED** |
| **TC-14** | Security | `' OR '1'='1' --` payload | 0 records leaked | 0 rows returned | **PASSED** |
| **TC-15** | NoSQL ETL | SQLite $\to$ MongoDB sync | Aggregation completes | 20 docs synced, analytics verified| **PASSED** |

---

## 9. PROJECT ENHANCEMENT: LIVE DEMONSTRATION PORTAL
An interactive web dashboard (`dashboard/app.py`) was engineered using Python standard library:
- **Port:** `http://127.0.0.1:8080`
- **Interactive Race Simulator:** Triggers two simultaneous threads with live status cards.
- **Interactive SQLi Defense Lab:** Demonstrates dynamic string leak vs parameterized AST security.
- **MongoDB Aggregation Explorer:** Visualizes hardware failure patterns in real time.

| Screenshot 7.1: Master Verification Suite (Terminal) | Screenshot 7.2: Live Demonstration Dashboard (Web UI) |
| :---: | :---: |
| ![Screenshot 7.1: Master Verification Suite](docs/images/terminal_test_suite_ss.png) | ![Screenshot 7.2: Live Demonstration Dashboard](docs/images/dashboard_overview_ss.png) |

---

## 10. CONCLUSION & FUTURE DIRECTIONS
The Smart Campus Resource & Lab Booking System demonstrates an end-to-end, high-integrity DBMS implementation adhering strictly to course outcomes CO1 through CO4.

By enforcing concurrency controls at both database transaction and trigger levels, the system guarantees zero scheduling collisions and provides institutional transparency.

Future enhancements include deploying the relational schema on Google Cloud SQL, integrating RFID hardware readers for physical tap-in check-in, and training predictive demand forecasting models on the MongoDB telemetry data lake.
