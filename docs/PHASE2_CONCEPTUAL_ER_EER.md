# Phase 2: Conceptual Database Design (ER / EER Modeling)
**Course:** Database Management Systems (ETCCMS304)  
**Project:** Smart Campus Resource & Lab Booking System  
**Level:** B.Tech. Computer Science & Engineering (Semester III)  

---

## 1. Conceptual Modeling Overview
The conceptual schema models the organizational, spatial, technical, and transactional universe of discourse for an engineering university campus. The design adheres strictly to Extended Entity-Relationship (EER) modeling paradigms, capturing:
- **Strong & Weak Entities**
- **Composite, Derived, and Multivalued Attributes**
- **Structural Constraints (Cardinality & Participation)**
- **Specialization / Generalization Hierarchies** (Disjoint, Total)
- **Many-to-Many M:N Decompositions**

---

## 2. EER Diagram (Mermaid Representation)

```mermaid
erDiagram
    DEPARTMENT ||--o{ USER : employs_or_enrolls
    USER_ROLE ||--o{ USER : categorizes
    DEPARTMENT ||--o{ RESOURCE : owns_or_manages
    LOCATION ||--o{ RESOURCE : houses
    RESOURCE_TYPE ||--o{ RESOURCE : classifies
    RESOURCE ||--o{ RESOURCE_AMENITY_MAP : has_amenities
    RESOURCE_AMENITY ||--o{ RESOURCE_AMENITY_MAP : mapped_to
    
    USER ||--o{ BOOKING : requests
    RESOURCE ||--o{ BOOKING : booked_for
    BOOKING ||--o| BOOKING_APPROVAL : evaluated_by
    USER ||--o{ BOOKING_APPROVAL : reviews
    
    RESOURCE ||--o{ MAINTENANCE_RECORD : undergoes
    USER ||--o{ MAINTENANCE_RECORD : reported_by
    
    BOOKING ||--o| USAGE_TELEMETRY : logs
    BOOKING ||--o| CANCELLATION_AUDIT : cancels
    USER ||--o{ CANCELLATION_AUDIT : cancelled_by

    DEPARTMENT {
        int dept_id PK
        string dept_code UK
        string dept_name
        string building_block
        string hod_email
    }

    USER {
        int user_id PK
        string institutional_id UK
        string full_name
        string email UK
        string phone
        int role_id FK
        int dept_id FK
        string status
    }

    RESOURCE {
        int resource_id PK
        string resource_tag UK
        string resource_name
        int type_id FK
        int location_id FK
        int owning_dept_id FK
        boolean is_active
        string specs_summary
    }

    LOCATION {
        int location_id PK
        string location_code UK
        string building
        string campus_zone
        int floor_num
        string room_number
        int seating_capacity
    }

    BOOKING {
        int booking_id PK
        string booking_reference UK
        int requested_by_user_id FK
        int resource_id FK
        datetime start_time
        datetime end_time
        string purpose
        string status
        datetime created_at
    }

    MAINTENANCE_RECORD {
        int maint_id PK
        int resource_id FK
        int reported_by_user_id FK
        string issue_category
        string issue_description
        datetime scheduled_start
        datetime completed_at
        string status
        decimal repair_cost
    }
```

---

## 3. Structural Constraints (Cardinality & Participation)

| Relationship Name | Participating Entities | Cardinality | Participation (Entity 1 / Entity 2) | Semantic Description |
| :--- | :--- | :--- | :--- | :--- |
| **Enrolls / Employs** | `DEPARTMENT` : `USER` | $1 : N$ | Partial / Total | Every user must belong to exactly one department; a department contains many users. |
| **Categorizes** | `USER_ROLE` : `USER` | $1 : N$ | Partial / Total | Every user is assigned exactly one role; a role applies to multiple users. |
| **Houses** | `LOCATION` : `RESOURCE` | $1 : N$ | Partial / Total | Every resource must reside in a physical room/lab; a location can house multiple resources. |
| **Classifies** | `RESOURCE_TYPE` : `RESOURCE` | $1 : N$ | Partial / Total | Every resource must have a designated category/type (Lab, Cluster, Projector, Kit). |
| **Equips (M:N)** | `RESOURCE` : `RESOURCE_AMENITY` | $M : N$ | Partial / Partial | A resource possesses multiple amenities; an amenity can exist in multiple resources. Resolved via `RESOURCE_AMENITY_MAP`. |
| **Schedules** | `USER` : `BOOKING` | $1 : N$ | Partial / Total | A user can submit 0 or more bookings; each booking must be linked to exactly one requester. |
| **Allocates** | `RESOURCE` : `BOOKING` | $1 : N$ | Partial / Total | A resource has multiple bookings across time; each booking reserves exactly one resource. |
| **Evaluates** | `BOOKING` : `BOOKING_APPROVAL` | $1 : 1$ | Partial / Total | A booking receives at most one formal approval record; each approval references exactly one booking. |
| **Audits Cancellation**| `BOOKING` : `CANCELLATION_AUDIT`| $1 : 1$ | Partial / Total | A booking has at most one cancellation audit log if revoked. |
| **Logs Telemetry** | `BOOKING` : `USAGE_TELEMETRY` | $1 : 1$ | Partial / Total | An active booking produces exactly one usage telemetry log during check-in/out. |
| **Repairs** | `RESOURCE` : `MAINTENANCE_RECORD` | $1 : N$ | Partial / Total | A resource can have multiple maintenance incidents over its lifecycle. |

---

## 4. Extended ER (EER) Concepts: Specialization & Generalization

```
                          +------------------------+
                          |        RESOURCE        |
                          | (Generalized Entity)   |
                          | PK: resource_id        |
                          | tag, name, status      |
                          +-----------+------------+
                                      |
                                      v
                                    ( d )  Disjoint, Total
                                   /     \
                                  /       \
                                 /         \
                                v           v
        +-------------------------+       +-------------------------+
        |     PHYSICAL_SPACE      |       |    MOVABLE_EQUIPMENT    |
        |  (Specialized Subclass) |       |  (Specialized Subclass) |
        |-------------------------|       |-------------------------|
        | seating_capacity        |       | serial_number           |
        | projector_count         |       | battery_operated (bool) |
        | air_conditioned (bool)  |       | storage_locker_id       |
        | workstation_count       |       | max_checkout_days       |
        +-------------------------+       +-------------------------+
```

### Explanation of Constraints:
1. **Disjointness Constraint ($d$):** A resource cannot simultaneously be a physical lab space and a movable hardware kit. It must belong to one subclass exclusively.
2. **Completeness Constraint (Total):** Every cataloged resource on campus is either a `PHYSICAL_SPACE` or `MOVABLE_EQUIPMENT`. There is no unclassified third category.
3. **Relational Mapping Decision:** In the relational schema, this is mapped using the **Single Table with Type Discriminator** and foreign key references to `LOCATION` and `RESOURCE_TYPE`, preventing excessive `NULL` columns while maintaining high query performance for time-interval collision lookups.

---

## 5. Attribute Classification

- **Key Attributes:** `dept_id`, `institutional_id`, `location_code`, `resource_tag`, `booking_reference`, `maint_id`.
- **Composite Attributes:** 
  - `User Name`: decomposed into `first_name`, `last_name` (stored combined as `full_name` with indexing).
  - `Location`: `building`, `floor_num`, `room_number`.
- **Derived Attributes:**
  - `booking_duration_hours` = `(julianday(end_time) - julianday(start_time)) * 24`
  - `resource_utilization_rate` = `(total_booked_hours / total_operational_hours) * 100`
- **Multivalued Attributes:**
  - `Resource Amenities` (e.g., A lab has GPU, 10Gbps LAN, Dual Monitors, Smart Board) $\to$ Normalized into distinct `resource_amenities` and junction table `resource_amenity_map`.
