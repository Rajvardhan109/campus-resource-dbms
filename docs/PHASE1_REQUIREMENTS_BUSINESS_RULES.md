# Phase 1: Requirement Analysis & Enterprise Business Rules
**Course:** Database Management Systems (ETCCMS304)  
**Project:** Smart Campus Resource & Lab Booking System  
**Level:** B.Tech. Computer Science & Engineering / Data Science / Cyber Security (Semester III)  

---

## 1. Problem Statement
Modern academic institutions host a wide array of specialized, high-value computational and scientific facilities:
- Advanced computing labs (e.g., Turing Lab-305, Lovelace GPU Cluster, Von Neumann Embedded Lab)
- Departmental seminar halls and smart amphitheaters
- Shared IoT prototyping equipment, 3D additive manufacturing printers, and digital oscilloscopes
- High-performance computing nodes and licensed specialized engineering software workstations

Traditionally, university resource allocation has relied on decentralized email chains, paper logs, or ad-hoc shared spreadsheets. This manual paradigm leads to critical institutional bottlenecks:
1. **Double-Booking & Interval Collisions:** Concurrent requests for the same lab slot go undetected until two faculty members or student batches show up simultaneously.
2. **Invisible Resource Downtime:** Damaged equipment (e.g., burned-out GPU nodes or faulty projectors) is booked repeatedly because maintenance states are disconnected from reservation tables.
3. **Shadow Allocation & Zero Auditability:** Unauthorized personnel block high-demand resources without formal departmental approval, skewing institutional capacity metrics.
4. **Distorted Capacity Planning:** Administrators lack visibility into true resource utilization, average idle times, peak booking hours, and inter-departmental resource demand.

This project designs and implements a centralized, ACID-compliant **Smart Campus Resource & Lab Booking Database System** that models the complete lifecycle of educational resources—from discovery, multi-tier approval, conflict-free scheduling, and telemetry tracking, to preventative maintenance and analytical reporting.

---

## 2. System Objectives & Scope
The system provides a robust, relational transaction core combined with a NoSQL telemetry store to achieve:
- **Zero Double-Bookings:** Enforce strict mathematical interval overlap validation at both database engine and transaction boundary levels.
- **Role-Based Workflow Automation:** Differentiate privileges across Students, Faculty, Lab Coordinators, HODs, and Central Administrators.
- **Maintenance-Aware Availability:** Automatically mark resources as bookable only if all physical dependencies and active maintenance tickets are cleared.
- **Comprehensive Audit Trail:** Immutable logging of state transitions (`REQUESTED` -> `APPROVED` / `REJECTED` -> `CHECKED_IN` -> `COMPLETED` / `CANCELLED`).
- **Data-Driven Institutional Analytics:** Provide complex analytical SQL reports (Window functions, CTEs, multi-table aggregation) evaluating departmental utilization against institutional benchmarks.

---

## 3. Stakeholders & User Roles

| Role Code | Role Name | Scope of Responsibility & Privileges |
| :--- | :--- | :--- |
| `ROLE_STUDENT` | Student / Research Scholar | Search available resources, request single-session bookings (max 4 hours), view self booking history, submit cancellation requests. |
| `ROLE_FACULTY` | Faculty Member / PI | Book labs, classrooms, and seminar halls for academic lectures, exams, or sponsored research (max 8 hours). Instant approval for standard slots. |
| `ROLE_LAB_COORD`| Lab Coordinator / Technician | Review pending lab requests within assigned department, manage equipment availability, trigger maintenance downtime, verify physical check-in/check-out. |
| `ROLE_DEPT_HOD` | Department Head (HOD) | Final escalation authority for contested lab allocations, inter-departmental resource sharing approvals, and departmental utilization review. |
| `ROLE_SYS_ADMIN`| Central Campus Admin | Full CRUD permissions across all master tables (departments, locations, resources, user roles), manage RBAC policies, and execute institutional analytics. |

---

## 4. Functional & Non-Functional Requirements

### 4.1 Functional Requirements
- **FR-01 (Catalog Discovery):** Search resources filtered by building, campus zone, room capacity, equipment type, and active status.
- **FR-02 (Interval Booking):** Create reservation requests with designated start and end timestamps.
- **FR-03 (Collision Prevention):** System must atomically reject overlapping bookings for the same physical resource.
- **FR-04 (Multi-Level Approval):** Bookings requiring supervisor approval must transition through approval workflows with audit comments.
- **FR-05 (Maintenance Blocking):** Creating a maintenance downtime window must automatically suppress resource availability and alert affected pending requests.
- **FR-06 (Telemetry Tracking):** Capture actual check-in and check-out timestamps, reporting no-shows and slot overstays.
- **FR-07 (Analytical Reporting):** Compute resource utilization rates, peak reservation hours, and departmental consumption rankings.

### 4.2 Non-Functional Requirements
- **NFR-01 (Data Integrity):** Strict referential integrity (`ON DELETE RESTRICT` for audited entities) and field-level CHECK constraints.
- **NFR-02 (ACID Guarantee):** All state updates (booking + approval + notification/audit) must execute in atomic transactions.
- **NFR-03 (High Concurrency & Isolation):** Under `REPEATABLE READ` or `SERIALIZABLE` isolation, concurrent attempts to reserve the same slot must never produce double allocation.
- **NFR-04 (Security & Least Privilege):** Enforce Role-Based Access Control (RBAC); prevent SQL injection via 100% parameterized queries.
- **NFR-05 (Extensibility):** Support hybrid architecture—relational OLTP for scheduling transactions and NoSQL document store for semi-structured IoT hardware telemetry.

---

## 5. Formal Enterprise Business Rules

```
+---------------------------------------------------------------------------------------------+
|                                    BUSINESS RULES MATRIX                                    |
+---------+----------------------------+------------------------------------------------------+
| Rule ID | Rule Title                 | Formal Logic / Condition                             |
+---------+----------------------------+------------------------------------------------------+
| BR-01   | Temporal Validity          | end_time > start_time AND start_time >= current_time |
| BR-02   | Non-Overlapping Bookings   | NOT EXISTS (active booking where S1 < E2 AND S2 < E1)|
| BR-03   | Maintenance Blackout       | Resource unavailable if maintenance.status = 'ACTIVE'|
| BR-04   | Role Duration Quota        | Student <= 4 hrs, Faculty <= 8 hrs                   |
| BR-05   | Lead Time & Advance Limit  | 1 hr <= (start_time - created_at) <= 30 days         |
| BR-06   | Atomic State Lifecycle     | Strict FSM: PENDING -> APPROVED -> COMPLETED         |
| BR-07   | Cooldown Buffer            | High-spec hardware requires 30m post-booking cooling  |
| BR-08   | Two-Phase Cancellation     | Only PENDING or APPROVED can be CANCELLED            |
| BR-09   | No-Show Flagging           | Check-in required within 30 min of start_time        |
| BR-10   | Department Quota Cap       | Department cannot monopolize > 60% of shared halls   |
| BR-11   | Immutable Audit Trail      | Approval & cancellation records cannot be deleted    |
| BR-12   | Equipment Pairing          | Resource must belong to location where it is housed  |
+---------+----------------------------+------------------------------------------------------+
```

### 5.1 Business Rule 02: Interval Collision Detection (Mathematical Proof)
Let two booking requests for the same physical resource $R$ be defined by temporal intervals:
$$I_A = [S_A, E_A) \quad \text{and} \quad I_B = [S_B, E_B)$$
Where $S$ denotes `start_time` and $E$ denotes `end_time`, with the integrity invariant $S < E$.

Two intervals intersect ($I_A \cap I_B \neq \emptyset$) if and only if:
$$\max(S_A, S_B) < \min(E_A, E_B)$$
Equivalently:
$$S_A < E_B \quad \land \quad S_B < E_A$$

Any booking transition to `APPROVED` or `CONFIRMED` must verify:
```sql
SELECT COUNT(*) FROM bookings b
WHERE b.resource_id = :target_resource_id
  AND b.status IN ('CONFIRMED', 'APPROVED', 'IN_USE')
  AND b.start_time < :new_end_time
  AND b.end_time > :new_start_time;
```
If the count $> 0$, the reservation attempt is rejected with an `INTERVAL_COLLISION_EXCEPTION`.

---

## 6. Finite State Machine (Booking Lifecycle)

```
       [ Draft / Request ]
                |
                v
         +--------------+
         |   PENDING    |
         +--------------+
           /          \
  (Reject)/            \(Approve)
         v              v
  +--------------+  +--------------+
  |   REJECTED   |  |   APPROVED   |
  +--------------+  +--------------+
                      /          \
            (Cancel) /            \(Check-in)
                    v              v
             +--------------+  +--------------+
             |  CANCELLED   |  |   IN_USE     |
             +--------------+  +--------------+
                                      |
                                      |(Check-out)
                                      v
                               +--------------+
                               |  COMPLETED   |
                               +--------------+
```
