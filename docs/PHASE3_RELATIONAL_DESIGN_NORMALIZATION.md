# Phase 3: Relational Design, Functional Dependencies & Normalization Proofs
**Course:** Database Management Systems (ETCCMS304)  
**Project:** Smart Campus Resource & Lab Booking System  
**Level:** B.Tech. Computer Science & Engineering (Semester III)  

---

## 1. Relational Schema Representation
The database comprises **12 normalized relational schemas**. Primary keys are designated with **(PK)**, foreign keys with **(FK)**, and unique candidate keys with **(UK)**.

1. **`departments`**  
   (`dept_id` **PK**, `dept_code` **UK**, `dept_name`, `building_block`, `hod_email`)

2. **`user_roles`**  
   (`role_id` **PK**, `role_name` **UK**, `access_level`, `max_booking_duration_hrs`)

3. **`users`**  
   (`user_id` **PK**, `institutional_id` **UK**, `full_name`, `email` **UK**, `phone`, `role_id` **FK**, `dept_id` **FK**, `status`, `created_at`)

4. **`locations`**  
   (`location_id` **PK**, `location_code` **UK**, `campus_zone`, `building`, `floor_num`, `room_number`, `seating_capacity`)

5. **`resource_types`**  
   (`type_id` **PK**, `type_code` **UK**, `type_name`, `category`, `requires_supervisor_approval`, `cooldown_mins`)

6. **`resources`**  
   (`resource_id` **PK**, `resource_tag` **UK**, `resource_name`, `type_id` **FK**, `location_id` **FK**, `owning_dept_id` **FK**, `is_active`, `specs_summary`)

7. **`resource_amenities`**  
   (`amenity_id` **PK**, `amenity_code` **UK**, `amenity_name`, `specifications`)

8. **`resource_amenity_map`**  
   (`resource_id` **FK**, `amenity_id` **FK**, `quantity`, `operational_status`, **PRIMARY KEY (`resource_id`, `amenity_id`)**)

9. **`bookings`**  
   (`booking_id` **PK**, `booking_reference` **UK**, `requested_by_user_id` **FK**, `resource_id` **FK**, `start_time`, `end_time`, `purpose`, `status`, `created_at`)

10. **`booking_approvals`**  
    (`approval_id` **PK**, `booking_id` **FK, UK**, `reviewed_by_user_id` **FK**, `decision`, `remarks`, `decided_at`)

11. **`maintenance_records`**  
    (`maint_id` **PK**, `resource_id` **FK**, `reported_by_user_id` **FK**, `issue_category`, `issue_description`, `scheduled_start`, `completed_at`, `status`, `repair_cost`)

12. **`usage_telemetry_logs`**  
    (`log_id` **PK**, `booking_id` **FK, UK**, `actual_check_in`, `actual_check_out`, `peak_power_draw_watts`, `log_notes`)

---

## 2. Functional Dependencies (FD Set)
Let us formally define the set of functional dependencies $F$ governing the enterprise domain:

### Departments & Locations
- $FD_1: \text{dept\_id} \to \{\text{dept\_code, dept\_name, building\_block, hod\_email}\}$
- $FD_2: \text{dept\_code} \to \{\text{dept\_id, dept\_name, building\_block, hod\_email}\}$
- $FD_3: \text{location\_id} \to \{\text{location\_code, campus\_zone, building, floor\_num, room\_number, seating\_capacity}\}$
- $FD_4: \text{location\_code} \to \{\text{location\_id, campus\_zone, building, floor\_num, room\_number, seating\_capacity}\}$
- $FD_5: \{\text{building, room\_number}\} \to \{\text{location\_id, location\_code, floor\_num, seating\_capacity}\}$

### Users & Roles
- $FD_6: \text{user\_id} \to \{\text{institutional\_id, full\_name, email, phone, role\_id, dept\_id, status, created\_at}\}$
- $FD_7: \text{institutional\_id} \to \{\text{user\_id, full\_name, email, phone, role\_id, dept\_id, status, created\_at}\}$
- $FD_8: \text{email} \to \{\text{user\_id, institutional\_id, full\_name, phone, role\_id, dept\_id, status, created\_at}\}$
- $FD_9: \text{role\_id} \to \{\text{role\_name, access\_level, max\_booking\_duration\_hrs}\}$

### Resources & Amenities
- $FD_{10}: \text{resource\_id} \to \{\text{resource\_tag, resource\_name, type\_id, location\_id, owning\_dept\_id, is\_active, specs\_summary}\}$
- $FD_{11}: \text{resource\_tag} \to \{\text{resource\_id, resource\_name, type\_id, location\_id, owning\_dept\_id, is\_active, specs\_summary}\}$
- $FD_{12}: \{\text{resource\_id, amenity\_id}\} \to \{\text{quantity, operational\_status}\}$

### Bookings, Approvals & Telemetry
- $FD_{13}: \text{booking\_id} \to \{\text{booking\_reference, requested\_by\_user\_id, resource\_id, start\_time, end\_time, purpose, status, created\_at}\}$
- $FD_{14}: \text{booking\_reference} \to \{\text{booking\_id, requested\_by\_user\_id, resource\_id, start\_time, end\_time, purpose, status, created\_at}\}$
- $FD_{15}: \text{approval\_id} \to \{\text{booking\_id, reviewed\_by\_user\_id, decision, remarks, decided\_at}\}$
- $FD_{16}: \text{booking\_id} \to \{\text{approval\_id, reviewed\_by\_user\_id, decision, remarks, decided\_at}\}$ (Strict 1:1 workflow invariant)
- $FD_{17}: \text{log\_id} \to \{\text{booking\_id, actual\_check\_in, actual\_check\_out, peak\_power_draw_watts, log\_notes}\}$
- $FD_{18}: \text{booking\_id} \to \{\text{log\_id, actual\_check\_in, actual\_check\_out, peak\_power_draw_watts, log\_notes}\}$

---

## 3. Candidate Key Derivation (Attribute Closure Algorithm)

To prove candidate keys mathematically, we compute the closure $X^+$ with respect to $F$ using Armstrong's Axioms:
$$\text{Closure Algorithm: } X^{(0)} = X; \quad X^{(i+1)} = X^{(i)} \cup \{ Y \mid (W \to Y) \in F \land W \subseteq X^{(i)} \}$$

### Case Study: Relation `BOOKINGS`
Let attributes be $A = \{ \text{b\_id, b\_ref, req\_user, res\_id, start, end, purpose, status, created} \}$.
1. Closure of $\{\text{b\_id}\}$:
   $$\{\text{b\_id}\}^+ = \{ \text{b\_id, b\_ref, req\_user, res\_id, start, end, purpose, status, created} \} = A$$
   Since $\{\text{b\_id}\}$ derives all attributes and no proper subset of $\{\text{b\_id}\}$ does, **`b\_id` is a minimal Candidate Key**.
2. Closure of $\{\text{b\_ref}\}$:
   $$\{\text{b\_ref}\}^+ = A$$
   Hence, **`b\_ref` is an alternate Candidate Key**.

---

## 4. Normalization Walkthrough (1NF -> 2NF -> 3NF)

### 4.1 Unnormalized Universal Relation ($R_{UNF}$)
Suppose an ad-hoc system stored reservations in a single unnormalized spreadsheet:
$$R_{UNF}(\underline{\text{booking\_ref}}, \text{student\_name}, \text{student\_email}, \text{dept\_name}, \text{building}, \text{lab\_name}, \text{amenities\_list}, \text{start}, \text{end}, \text{approval\_status}, \text{approver\_name})$$

### 4.2 First Normal Form (1NF)
- **Violation in $R_{UNF}$:** `amenities_list` contains multi-valued, non-atomic attributes (e.g., `"GPU: 4, SmartBoard: 1, LAN: 10Gbps"`).
- **Transformation to 1NF:** All attribute domains are rendered strictly atomic. Every field holds an indivisible value.

### 4.3 Second Normal Form (2NF)
- **Definition:** A relation is in 2NF if it is in 1NF and no non-prime attribute is partially dependent on any candidate key of the relation.
- **Violation in Compound Entity:** Consider the unnormalized amenity mapping:
  $$R_{AMENITY\_MAP}(\underline{\text{resource\_id}, \text{amenity\_id}}, \text{quantity}, \text{amenity\_name}, \text{amenity\_code})$$
  Candidate Key is $\{\text{resource\_id}, \text{amenity\_id}\}$.
  Notice: $\text{amenity\_id} \to \{\text{amenity\_name}, \text{amenity\_code}\}$.
  Here, `amenity_name` and `amenity_code` depend solely on a proper subset of the key (`amenity_id`). This is a **partial functional dependency**.
- **2NF Decomposition:**
  Decompose into:
  1. `resource_amenities`$(\underline{\text{amenity\_id}}, \text{amenity\_code}, \text{amenity\_name})$
  2. `resource_amenity_map`$(\underline{\text{resource\_id}, \text{amenity\_id}}, \text{quantity})$
  Now, every non-prime attribute is fully functionally dependent on the primary key.

### 4.4 Third Normal Form (3NF)
- **Definition:** A relation $R$ is in 3NF if for every non-trivial functional dependency $X \to Y \in F^+$:
  1. $X$ is a superkey of $R$, OR
  2. $Y$ is a prime attribute of $R$ (contained within a candidate key).
- **Violation in Unnormalized Booking Schema:**
  Suppose `bookings` contained:
  $$R_{BOOKING\_TEMP}(\underline{\text{b\_id}}, \text{res\_id}, \text{req\_user}, \text{dept\_id}, \text{dept\_name}, \text{building\_block}, \text{start}, \text{end})$$
  Here, $\text{b\_id} \to \text{req\_user} \to \text{dept\_id} \to \text{dept\_name}$.
  The dependency $\text{dept\_id} \to \text{dept\_name}$ violates 3NF because $\text{dept\_id}$ is not a superkey, and $\text{dept\_name}$ is not prime. This is a **transitive dependency**, producing update anomalies (if CSE changes its building block, multiple booking rows require updating).
- **3NF Decomposition:**
  Extract `departments` into its own relation:
  1. `departments`$(\underline{\text{dept\_id}}, \text{dept\_name}, \text{building\_block})$
  2. `users`$(\underline{\text{user\_id}}, \text{full\_name}, \text{dept\_id})$
  3. `bookings`$(\underline{\text{booking\_id}}, \text{requested\_by\_user\_id}, \text{resource\_id}, \text{start\_time}, \text{end\_time})$
  Now every transitive dependency is eliminated.

---

## 5. Lossless Join & Dependency Preservation Proofs

### 5.1 Lossless Join Decomposition Proof
By Heath's Theorem, a decomposition of relation $R$ into $R_1$ and $R_2$ is lossless with respect to $F$ if and only if:
$$(R_1 \cap R_2) \to R_1 \quad \text{OR} \quad (R_1 \cap R_2) \to R_2$$
Consider decomposing $R(\text{user\_id}, \text{full\_name}, \text{email}, \text{dept\_id}, \text{dept\_name})$ into:
- $R_1(\text{user\_id}, \text{full\_name}, \text{email}, \text{dept\_id})$
- $R_2(\text{dept\_id}, \text{dept\_name})$

Intersection:
$$R_1 \cap R_2 = \{\text{dept\_id}\}$$
Since $FD_1: \text{dept\_id} \to \text{dept\_name}$ holds in $F$, we have:
$$\{\text{dept\_id}\} \to R_2$$
Thus, $(R_1 \cap R_2)$ forms a superkey for $R_2$. The decomposition is **guaranteed Lossless**:
$$R_1 \bowtie R_2 \equiv R$$

### 5.2 Dependency Preservation Proof
A decomposition $D = \{R_1, R_2, \dots, R_k\}$ preserves dependencies if:
$$\left( \bigcup_{i=1}^k \pi_{R_i}(F) \right)^+ = F^+$$
In our schema, every functional dependency $FD_1$ through $FD_{18}$ is localized within a single decomposed relation (e.g., $FD_1$ in `departments`, $FD_6$ in `users`, $FD_{10}$ in `resources`, $FD_{13}$ in `bookings`).
Therefore:
$$\bigcup \pi_{R_i}(F) = F$$
**Dependency preservation is 100% satisfied.**

---

## 6. Boyce-Codd Normal Form (BCNF) Analysis
A relation is in BCNF if for every non-trivial functional dependency $X \to Y$, $X$ is a superkey.
- **Why our 12 tables satisfy BCNF:** In all master and transactional relations (`departments`, `locations`, `resources`, `bookings`, `users`), every determinant is either the primary key or a unique candidate key (`dept_code`, `institutional_id`, `resource_tag`, `booking_reference`).
- **Design Trade-off Discussion:** In real-world enterprise databases, strict BCNF decomposition of multi-attribute reservation combinations can sometimes eliminate dependency preservation for cross-resource schedules. Here, by anchoring bookings to a single atomic `resource_id` and isolating many-to-many amenities to a pure associative table (`resource_amenity_map`), all relations achieve **both 3NF and BCNF simultaneously without sacrificing any functional dependencies**.
