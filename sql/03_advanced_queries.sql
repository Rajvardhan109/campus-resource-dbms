-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- ADVANCED SQL QUERY SUITE (CO2 Alignment)
-- Demonstrating Joins, Correlated Subqueries, Set Operations, Window Functions,
-- and Common Table Expressions (CTEs)
-- ============================================================================

-- ============================================================================
-- 1. INTERVAL AVAILABILITY & COLLISION DETECTION
-- ============================================================================

-- Query 1.1: Find all Lab Spaces currently available for a requested interval
-- Target Window: 2026-12-01 12:00:00 to 2026-12-01 14:00:00
-- Concept: Anti-Join / Subquery with temporal non-overlap logic (BR-02)
SELECT 
    r.resource_id,
    r.resource_tag,
    r.resource_name,
    l.building,
    l.room_number,
    l.seating_capacity,
    d.dept_code AS host_department
FROM resources r
JOIN locations l ON r.location_id = l.location_id
JOIN departments d ON r.owning_dept_id = d.dept_id
JOIN resource_types rt ON r.type_id = rt.type_id
WHERE r.is_active = 1
  AND rt.category = 'LAB_SPACE'
  AND r.resource_id NOT IN (
      -- Exclude resources with overlapping active bookings
      SELECT b.resource_id
      FROM bookings b
      WHERE b.status IN ('APPROVED', 'CONFIRMED', 'IN_USE')
        AND b.start_time < '2026-12-01 14:00:00'
        AND b.end_time > '2026-12-01 12:00:00'
  )
  AND r.resource_id NOT IN (
      -- Exclude resources currently undergoing active maintenance
      SELECT m.resource_id
      FROM maintenance_records m
      WHERE m.status IN ('SCHEDULED', 'IN_PROGRESS')
        AND m.scheduled_start < '2026-12-01 14:00:00'
        AND (m.completed_at IS NULL OR m.completed_at > '2026-12-01 12:00:00')
  )
ORDER BY l.seating_capacity DESC;


-- Query 1.2: Detect potential scheduling collisions for pending booking requests
-- Demonstrates Self-Join with interval intersection condition: S1 < E2 AND S2 < E1
SELECT 
    b1.booking_reference AS pending_ref,
    b1.resource_id,
    r.resource_name,
    b1.start_time AS pending_start,
    b1.end_time AS pending_end,
    b2.booking_reference AS conflicting_ref,
    b2.status AS conflict_status,
    b2.start_time AS conflict_start,
    b2.end_time AS conflict_end
FROM bookings b1
JOIN bookings b2 ON b1.resource_id = b2.resource_id AND b1.booking_id <> b2.booking_id
JOIN resources r ON b1.resource_id = r.resource_id
WHERE b1.status = 'PENDING'
  AND b2.status IN ('APPROVED', 'IN_USE')
  AND b1.start_time < b2.end_time
  AND b1.end_time > b2.start_time;


-- ============================================================================
-- 2. COMPLEX MULTI-TABLE JOINS (INNER, LEFT OUTER, AGGREGATION)
-- ============================================================================

-- Query 2.1: Departmental Resource Consumption & Approval Turnaround
-- Evaluates total bookings, approved hours, and average approval lead time per department
SELECT 
    d.dept_code,
    d.dept_name,
    COUNT(DISTINCT b.booking_id) AS total_requests_submitted,
    SUM(CASE WHEN b.status IN ('COMPLETED', 'APPROVED', 'IN_USE') THEN 1 ELSE 0 END) AS approved_requests,
    ROUND(SUM(CASE 
        WHEN b.status IN ('COMPLETED', 'APPROVED', 'IN_USE') 
        THEN (JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0 
        ELSE 0.0 
    END), 2) AS total_approved_hours,
    ROUND(AVG(CASE 
        WHEN ba.decided_at IS NOT NULL 
        THEN (JULIANDAY(ba.decided_at) - JULIANDAY(b.created_at)) * 24.0 
        ELSE NULL 
    END), 2) AS avg_approval_latency_hrs
FROM departments d
LEFT JOIN users u ON d.dept_id = u.dept_id
LEFT JOIN bookings b ON u.user_id = b.requested_by_user_id
LEFT JOIN booking_approvals ba ON b.booking_id = ba.booking_id
GROUP BY d.dept_id, d.dept_code, d.dept_name
ORDER BY total_approved_hours DESC;


-- Query 2.2: 4-Table Join with Telemetry Energy Efficiency Breakdown
-- Correlates equipment bookings with physical power consumption and attendee densities
SELECT 
    r.resource_tag,
    r.resource_name,
    l.room_number,
    COUNT(t.log_id) AS logged_sessions,
    ROUND(AVG(t.attendee_count), 1) AS avg_attendees,
    ROUND(AVG(t.peak_power_draw_watts), 2) AS avg_peak_power_watts,
    ROUND(MAX(t.peak_power_draw_watts), 2) AS max_power_draw_watts
FROM resources r
JOIN locations l ON r.location_id = l.location_id
JOIN bookings b ON r.resource_id = b.resource_id
JOIN usage_telemetry_logs t ON b.booking_id = t.booking_id
GROUP BY r.resource_id, r.resource_tag, r.resource_name, l.room_number
HAVING logged_sessions > 0
ORDER BY avg_peak_power_watts DESC;


-- ============================================================================
-- 3. CORRELATED SUBQUERIES & NESTED QUERIES
-- ============================================================================

-- Query 3.1: Identify Departments whose Total Lab Hours exceed Campus Average
-- Concept: Correlated scalar aggregate comparison
SELECT 
    d.dept_code,
    d.dept_name,
    ROUND(SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0), 2) AS dept_booked_hours
FROM departments d
JOIN users u ON d.dept_id = u.dept_id
JOIN bookings b ON u.user_id = b.requested_by_user_id
WHERE b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
GROUP BY d.dept_id, d.dept_code, d.dept_name
HAVING dept_booked_hours > (
    -- Subquery: Institutional average booked hours per active department
    SELECT AVG(sub.total_dept_hrs)
    FROM (
        SELECT SUM((JULIANDAY(b2.end_time) - JULIANDAY(b2.start_time)) * 24.0) AS total_dept_hrs
        FROM departments d2
        JOIN users u2 ON d2.dept_id = u2.dept_id
        JOIN bookings b2 ON u2.user_id = b2.requested_by_user_id
        WHERE b2.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
        GROUP BY d2.dept_id
    ) sub
)
ORDER BY dept_booked_hours DESC;


-- Query 3.2: High-Demand Resources with zero maintenance downtime recorded
-- Concept: Correlated NOT EXISTS subquery
SELECT 
    r.resource_tag,
    r.resource_name,
    rt.type_name,
    (SELECT COUNT(*) FROM bookings b WHERE b.resource_id = r.resource_id) AS total_lifetime_bookings
FROM resources r
JOIN resource_types rt ON r.type_id = rt.type_id
WHERE NOT EXISTS (
    SELECT 1 
    FROM maintenance_records m 
    WHERE m.resource_id = r.resource_id
)
ORDER BY total_lifetime_bookings DESC;


-- ============================================================================
-- 4. SET OPERATIONS (UNION, INTERSECT, EXCEPT)
-- ============================================================================

-- Query 4.1: Compare Resources that have experienced Bookings vs Maintenance
-- UNION: Complete set of active campus facilities
-- INTERSECT: Resources heavily utilized that also required repair
-- EXCEPT: Highly reliable resources booked with zero repairs
SELECT resource_id, resource_name, 'BOOKED_AND_MAINTAINED' AS classification
FROM resources
WHERE resource_id IN (
    SELECT resource_id FROM bookings
    INTERSECT
    SELECT resource_id FROM maintenance_records
)
UNION
SELECT resource_id, resource_name, 'ZERO_DEFECT_HIGH_UTILIZATION' AS classification
FROM resources
WHERE resource_id IN (
    SELECT resource_id FROM bookings
    EXCEPT
    SELECT resource_id FROM maintenance_records
);


-- ============================================================================
-- 5. WINDOW FUNCTIONS (RANK, DENSE_RANK, ROW_NUMBER, LAG, LEAD)
-- ============================================================================

-- Query 5.1: Rank Resources by Booked Duration (Overall and Partitioned by Type)
-- Concept: DENSE_RANK() OVER (PARTITION BY category ORDER BY hours DESC)
SELECT 
    rt.category,
    r.resource_tag,
    r.resource_name,
    ROUND(SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0), 2) AS total_hours_booked,
    DENSE_RANK() OVER (
        PARTITION BY rt.category 
        ORDER BY SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0) DESC
    ) AS rank_within_category,
    RANK() OVER (
        ORDER BY SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0) DESC
    ) AS campus_overall_rank
FROM resources r
JOIN resource_types rt ON r.type_id = rt.type_id
JOIN bookings b ON r.resource_id = b.resource_id
WHERE b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
GROUP BY r.resource_id, rt.category, r.resource_tag, r.resource_name
ORDER BY rt.category, rank_within_category;


-- Query 5.2: Sequential Lead/Lag Analysis for Turing Lab-305
-- Computes the buffer interval (in hours) between consecutive lab reservations
SELECT 
    b.booking_reference,
    b.start_time,
    b.end_time,
    LAG(b.end_time, 1) OVER (ORDER BY b.start_time) AS prev_booking_end,
    ROUND((JULIANDAY(b.start_time) - JULIANDAY(LAG(b.end_time, 1) OVER (ORDER BY b.start_time))) * 24.0, 2) AS idle_buffer_hours,
    LEAD(b.start_time, 1) OVER (ORDER BY b.start_time) AS next_booking_start
FROM bookings b
WHERE b.resource_id = 1 -- Alan Turing Advanced Computing Lab (Lab-305)
  AND b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
ORDER BY b.start_time;


-- ============================================================================
-- 6. COMMON TABLE EXPRESSIONS (CTEs)
-- ============================================================================

-- Query 6.1: Monthly Utilization & Revenue/Cost Analysis via Multi-Step CTE
WITH monthly_resource_summary AS (
    SELECT 
        STRFTIME('%Y-%m', b.start_time) AS booking_month,
        r.resource_id,
        r.resource_tag,
        r.hourly_cost_internal,
        COUNT(b.booking_id) AS total_bookings,
        SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0) AS total_hours
    FROM bookings b
    JOIN resources r ON b.resource_id = r.resource_id
    WHERE b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
    GROUP BY STRFTIME('%Y-%m', b.start_time), r.resource_id
),
benchmark_cte AS (
    SELECT 
        booking_month,
        AVG(total_hours) AS avg_hours_per_resource,
        MAX(total_hours) AS peak_resource_hours
    FROM monthly_resource_summary
    GROUP BY booking_month
)
SELECT 
    mrs.booking_month,
    mrs.resource_tag,
    ROUND(mrs.total_hours, 2) AS hours_utilized,
    ROUND(bch.avg_hours_per_resource, 2) AS campus_benchmark_avg_hours,
    ROUND(mrs.total_hours - bch.avg_hours_per_resource, 2) AS variance_from_benchmark,
    ROUND(mrs.total_hours * mrs.hourly_cost_internal, 2) AS internal_chargeback_val
FROM monthly_resource_summary mrs
JOIN benchmark_cte bch ON mrs.booking_month = bch.booking_month
ORDER BY mrs.booking_month DESC, hours_utilized DESC;
