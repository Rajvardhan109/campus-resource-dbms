# Modern Database Architecture: Relational vs. NoSQL (CO4 Syllabus Alignment)
**Course:** Database Management Systems (ETCCMS304)  
**Project:** Smart Campus Resource & Lab Booking System  
**Level:** B.Tech. Computer Science & Engineering (Semester III)  

---

## 1. Executive Summary & Architectural Motivation
Enterprise systems rarely operate on a single homogenous database engine. Modern scalable software adopts **Polyglot Persistence**—the paradigm of leveraging distinct database architectures tailored specifically to the structural, transactional, and performance characteristics of each distinct subsystem.

In our Smart Campus ecosystem:
1. **Relational OLTP Core (SQLite / PostgreSQL / MySQL):** Serves as the transactional source of truth for resource catalogs, user roles, temporal intervals, approvals, and financial chargebacks.
2. **Document-Oriented NoSQL Store (MongoDB):** Serves as the high-throughput, semi-structured telemetry data lake capturing sensor diagnostics, IoT device states, maintenance work orders, and polymorphic failure metadata.

---

## 2. Comprehensive Architectural Comparison Matrix

| Architectural Dimension | Relational Database (SQL Core) | Document NoSQL (MongoDB Extension) |
| :--- | :--- | :--- |
| **Data Model** | Tabular, strictly typed tuples in 3NF/BCNF relations | Hierarchical, semi-structured BSON/JSON documents |
| **Schema Flexibility** | Static DDL; schema modifications require table migrations | Dynamic schema-on-read; fields adapt to varied hardware types |
| **Transaction Guarantee** | Strict **ACID** (Atomicity, Consistency, Isolation, Durability) | **BASE** (Basically Available, Soft state, Eventual consistency) |
| **Integrity Enforcement** | Declarative PK, FK referential actions (`ON DELETE RESTRICT`), CHECK | Application-level validation or JSON Schema validators |
| **Concurrency & Isolation**| Multi-Version Concurrency Control (MVCC), 2-Phase Locking | Document-level locking (WiredTiger engine) |
| **Query Mechanism** | Declarative SQL (Joins, CTEs, Window functions, Subqueries) | Aggregation Pipelines (`$match`, `$group`, `$unwind`, `$project`) |
| **Scaling Topology** | Vertical scaling (Scale-Up); read-replicas for scale-out | Native Horizontal Partitioning (Sharding) across commodity nodes |
| **Optimal Use-Case** | Temporal booking intervals, approval workflows, user authentication | IoT equipment telemetry, error logs, polymorphic sensor streams |

---

## 3. CAP Theorem & Trade-Off Analysis

```
                              Consistency (C)
                                   /\
                                  /  \
                                 /    \
                                /  CA  \
                  (Relational   /        \
                     OLTP)     /          \
                              /   PACELC   \
                             /              \
                            /                \
           Availability (A) ------------------ Partition Tolerance (P)
                                  (MongoDB)
```

### 3.1 Relational Core: Prioritizing Consistency (CP / CA)
- When two users attempt to reserve **Turing Lab-305** for the interval `10:00–12:00` and `11:00–13:00`, the system **cannot compromise on Consistency**.
- Allowing both bookings to succeed in the name of high availability creates a fatal operational failure in the physical world (two academic batches clashing in the same physical room).
- Therefore, the relational engine prioritizes **Strict Serializability** and ACID properties, immediately blocking or failing the second transaction.

### 3.2 MongoDB Telemetry: Prioritizing High Write-Throughput & Availability (AP / CP Tunable)
- Prototyping IoT testbenches, power meters, and supercomputer thermal sensors stream hundreds of telemetry metrics every minute.
- If a momentary network partition occurs between campus sensor gateways and the monitoring database, the ingestion pipeline must not halt operations; it buffers writes or continues accepting sensor packets.
- Telemetry analysis is read asynchronously by facility coordinators without demanding immediate multi-entity synchronization.

---

## 4. Why Polymorphic Hardware Demands Document Storage
In our university campus, the physical attributes of resources differ radically:
- An **AI Supercomputing Cluster (A100)** outputs:
  ```json
  {
    "coolant_pressure_bar": 2.4,
    "pcie_lane_saturation_pct": 94.2,
    "gpu_junction_temp_c": 68.5,
    "ecc_memory_corrected_errors": 0
  }
  ```
- An **Autonomous Research Drone (DJI Matrice)** outputs:
  ```json
  {
    "flight_battery_voltage_mv": 22400,
    "gps_rtk_lock_satellites": 18,
    "motor_esc_rpm": [6200, 6210, 6195, 6205],
    "barometric_altitude_m": 42.6
  }
  ```
- A **3D Resin Printer (Formlabs)** outputs:
  ```json
  {
    "resin_tank_temp_c": 31.0,
    "laser_galvo_hours": 1420,
    "z_axis_lead_screw_steps": 48000
  }
  ```

### The Relational Dilemma:
Storing these wildly heterogeneous sensor streams in a relational database would require either:
1. **Dozens of sparsely populated `NULL` columns** in a bloated table, or
2. **Entity-Attribute-Value (EAV) anti-patterns**, which destroy query performance, require endless joins, and ruin database readability.

### The Document Solution:
MongoDB accommodates polymorphic sensor schemas natively inside a single `equipment_maintenance_telemetry` collection while maintaining sub-millisecond document lookups via compound B-tree indexes.

---

## 5. Automated ETL Synchronization Architecture

```
+--------------------+                     +-------------------------+
|   SQLite RDBMS     |                     |    MongoDB Database     |
| (Relational OLTP)  |                     |  (Semi-Structured Lake) |
+--------------------+                     +-------------------------+
| maintenance_records| -- (Python ETL) --> | equipment_maintenance_  |
| resources          |   Reads relational  | telemetry               |
| locations          |   facts & joins     |                         |
| users              |   dimension tables  | Rich JSON documents     |
+--------------------+                     | with embedded telemetry |
                                           +-------------------------+
                                                        |
                                                        v
                                           +-------------------------+
                                           |  Aggregation Pipeline   |
                                           | - Mean Time To Repair   |
                                           | - Category Cost Matrix  |
                                           +-------------------------+
```
