# Smart Campus Resource & Lab Booking System
**Course:** Database Management Systems (ETCCMS304)  
**Curriculum Alignment:** B.Tech. CSE / Cyber Security / Data Science – Semester III  
**Project Classification:** Real-Time DBMS Capstone Project (Project Brief 1)  

---

## 🏛️ Project Overview
The **Smart Campus Resource & Lab Booking System** is a production-grade, high-concurrency database ecosystem engineered to solve the complex resource allocation and scheduling challenges of modern universities.

The system centralizes computer laboratories (e.g., Turing Lab-305, Lovelace GPU Cluster), departmental seminar halls, additive 3D printing workshops, IoT testbenches, and specialized portable test equipment, providing:
- **Zero Double-Bookings:** Mathematical temporal interval overlap prevention ($S_{\text{new}} < E_{\text{existing}} \land S_{\text{existing}} < E_{\text{new}}$).
- **Strict ACID Transactions:** Multi-step reservation workflows with atomic `COMMIT`, `ROLLBACK`, and granular `SAVEPOINT` recoveries.
- **Polyglot Persistence (CO4):** Relational OLTP core paired with a **MongoDB** document lake for polymorphic IoT hardware telemetry and multi-stage aggregation analytics.
- **Role-Based Access Control (RBAC):** Principle of Least Privilege enforcement separating Student, Faculty, Lab Coordinator, and Campus Administrator permissions.

---

## 📊 Syllabus Outcome Mapping (Units 1–4)

| Unit / Course Outcome | Syllabus Requirement | Project Implementation & Proof |
| :--- | :--- | :--- |
| **Unit 1 / CO1** | ER/EER Modeling, Normalization, Functional Dependencies, BCNF | 13 normalized tables, complete Armstrong FD closure derivation, 1NF $\to$ 3NF decompositions with Lossless Join and Dependency Preservation proofs ([Phase 3 Doc](docs/PHASE3_RELATIONAL_DESIGN_NORMALIZATION.md)). |
| **Unit 2 / CO2** | DDL, DML, Joins, Subqueries, Set Ops, Views, Window Functions, CTEs | 276 realistic records, 4 relational views, multi-table joins, correlated subqueries, set operations (`UNION`, `INTERSECT`, `EXCEPT`), `RANK()`/`DENSE_RANK()`, `LAG()`/`LEAD()` buffer analysis, and recursive/multi-step CTEs ([03_advanced_queries.sql](sql/03_advanced_queries.sql)). |
| **Unit 3 / CO3** | ACID, Locking/Deadlocks, Concurrency, Procedures, Triggers, RBAC, SQLi Defense | 4 engine triggers (`trg_prevent_double_booking`, `trg_validate_maintenance_blackout`, `trg_audit_cancellation`), stored procedures, multi-step transaction scripts, 2-session concurrent race simulator, and parameterized query defense ([06_transactions_and_concurrency.sql](sql/06_transactions_and_concurrency.sql)). |
| **Unit 4 / CO4** | NoSQL Document Store, Aggregation Pipeline, ETL Pipeline, SQL vs NoSQL | Automated Python ETL pipeline syncing maintenance facts to MongoDB (`localhost:27017`), 4-stage aggregation pipeline calculating failure costs, and CAP theorem trade-off analysis ([nosql/](nosql/)). |

---

## 📁 Repository Directory Structure

```
campus-resource-dbms/
├── README.md                                  # Repository overview and execution manual
├── RUN_CAPSTONE_DEMO.bat                      # One-click Windows runner & dashboard launcher
├── VIVA_DEFENSE_GUIDE.md                      # Complete viva defense pitch & top 10 tough Q&As
├── campus_resource.db                         # Production SQLite database file (WAL mode)
├── docs/
│   ├── PHASE1_REQUIREMENTS_BUSINESS_RULES.md # Scope, stakeholders, 12 business rules, FSM
│   ├── PHASE2_CONCEPTUAL_ER_EER.md           # ER/EER diagrams, structural constraints, specialization
│   ├── PHASE3_RELATIONAL_DESIGN_NORMALIZATION.md # FDs, candidate key closure, 1NF->3NF, BCNF
│   └── PHASE7_TESTING_EVALUATION.md          # 15-point test matrix & concurrency trace evidence
├── sql/
│   ├── 01_schema_ddl.sql                     # 13 tables with PK, FK, CHECK, and UNIQUE constraints
│   ├── 02_seed_data_dml.sql                  # 276 realistic campus records
│   ├── 03_advanced_queries.sql               # Joins, subqueries, set ops, window functions, CTEs
│   ├── 04_views_and_indexing.sql             # 4 views, composite B-tree indexes, EXPLAIN plan
│   ├── 05_procedures_functions_triggers.sql  # Triggers, stored procedures, functions
│   ├── 06_transactions_and_concurrency.sql   # ACID scenarios, savepoint, concurrency analysis
│   └── 07_security_rbac.sql                  # Roles, least privilege grants, SQL injection defense
├── nosql/
│   ├── mongo_schema_models.js                # MongoDB collection JSON schema validation
│   ├── etl_relational_to_mongo.py            # Automated RDBMS-to-MongoDB ETL sync pipeline
│   ├── aggregation_pipeline.js               # Multi-stage aggregation pipeline for MTBF & costs
│   └── sql_vs_nosql_architecture.md          # Architectural trade-off analysis & CAP theorem
├── engine/
│   ├── db_manager.py                         # WAL mode database manager & SQLi test engine
│   ├── concurrency_simulator.py              # Multi-threaded 2-session concurrency test script
│   ├── test_triggers.py                      # Trigger enforcement verification script
│   ├── test_collision_logic.py               # Interval intersection logic verification script
│   └── run_suite.py                          # Master verification suite (runs in 0.32 seconds)
└── dashboard/                                 # [ENHANCEMENT] Live Interactive Demonstration Portal
    ├── app.py                                # Zero-dependency HTTP/REST server (Port 8080)
    └── templates/
        └── index.html                        # Real-time UI with race simulator & SQLi attack lab
```

---

## ⚡ Quick Start & Verification Instructions

### Method 1: One-Click Windows Launcher
Double-click `RUN_CAPSTONE_DEMO.bat` in the project root directory. It runs the entire verification suite and opens the interactive dashboard in your browser at `http://127.0.0.1:8080`.

### Method 2: Command-Line Execution

#### 1. Run the Master Verification Suite:
```bash
python engine/run_suite.py
```
*Validates all 13 tables, verifies 276 rows, tests all triggers, executes the 2-session concurrency challenge, demonstrates SQL injection defense, and runs the MongoDB aggregation pipeline in 0.32 seconds.*

#### 2. Run the Concurrency Challenge Specifically:
```bash
python engine/concurrency_simulator.py
```
*Demonstrates the syllabus requirement: Session 1 (10:00–12:00) COMMITS, Session 2 (11:00–13:00) ABORTS with trigger collision exception, and Session 3 (12:00–14:00) adjacent slot COMMITS.*

#### 3. Run the NoSQL ETL Sync Pipeline to MongoDB:
```bash
python nosql/etl_relational_to_mongo.py
```
*Extracts records from SQLite, enriches them with polymorphic IoT telemetry, and loads them into MongoDB `campus_dbms.equipment_maintenance_telemetry`.*

#### 4. Launch the Interactive Web Dashboard:
```bash
python dashboard/app.py
```
*Open [http://127.0.0.1:8080](http://127.0.0.1:8080) in any web browser to showcase the live interactive demonstration portal to examiners.*

---

## 🛡️ Mandatory Advanced DBMS Challenge Proof
> **Brief Specification:** *"If Lab-305 is booked 10:00–12:00, a request for 11:00–13:00 must be rejected while 12:00–14:00 may be accepted. Demonstrate transaction isolation/concurrency using two sessions and explain how lost updates or double allocation are prevented."*

### Observed Execution Log:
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

---

## 🎓 Oral Defense & Presentation Preparation
For complete answers to tough examiner questions on ACID, B-Tree indexes, normal forms, and CAP theorem, review:
👉 **[VIVA_DEFENSE_GUIDE.md](VIVA_DEFENSE_GUIDE.md)**
