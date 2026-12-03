-- ============================================================================
-- 03_allocation_and_kpi_queries.sql
-- SQL Verification & Analytical Views on Allocation Results (BR03, BR04, BR05)
-- ============================================================================

-- 1. BR05 Verification: Total Allocated vs Available Warehouse Stock per POSM
SELECT
    p.posm_id,
    p.posm_name,
    p.available_qty,
    COALESCE(SUM(a.capped_demand), 0) AS total_capped_demand,
    COALESCE(SUM(a.allocated_qty), 0) AS total_allocated_qty,
    p.available_qty - COALESCE(SUM(a.allocated_qty), 0) AS remaining_warehouse_stock,
    ROUND(100.0 * COALESCE(SUM(a.allocated_qty), 0) / NULLIF(SUM(a.capped_demand), 0), 2) AS demand_fulfillment_pct,
    CASE
        WHEN COALESCE(SUM(a.allocated_qty), 0) <= p.available_qty THEN 'COMPLIANT'
        ELSE 'VIOLATION'
    END AS br05_stock_cap_check
FROM raw_posm_catalog_supply p
LEFT JOIN allocation_result a ON p.posm_id = a.posm_id
GROUP BY p.posm_id, p.posm_name, p.available_qty
ORDER BY p.posm_id;

-- 2. BR03 Regional Summary: Allocation Breakdown by Region & POSM
SELECT
    a.region,
    a.posm_id,
    COUNT(DISTINCT a.branch_id) AS branch_count,
    SUM(a.requested_qty) AS total_requested,
    SUM(a.capped_demand) AS total_capped_demand,
    SUM(a.allocated_qty) AS total_allocated,
    SUM(a.total_cost) AS total_cost_vnd,
    ROUND(100.0 * SUM(a.allocated_qty) / NULLIF(SUM(a.capped_demand), 0), 2) AS fulfillment_rate_pct
FROM allocation_result a
GROUP BY a.region, a.posm_id
ORDER BY a.region, a.posm_id;

-- 3. BR04 Tier Compliance Verification: No allocated_qty or capped_demand > max_quota
SELECT
    COUNT(*) AS total_rows,
    SUM(CASE WHEN allocated_qty > max_quota THEN 1 ELSE 0 END) AS br04_quota_violations,
    SUM(CASE WHEN allocated_qty < 0 THEN 1 ELSE 0 END) AS negative_allocation_violations
FROM allocation_result;

-- 4. Allocation Status Distribution
SELECT
    allocation_status,
    COUNT(*) AS record_count,
    SUM(allocated_qty) AS total_units_allocated,
    SUM(total_cost) AS total_cost_vnd
FROM allocation_result
GROUP BY allocation_status
ORDER BY record_count DESC;

-- 5. Exception Summary by Error Code & Violated Business Rule
SELECT
    error_code,
    rule_violated,
    severity,
    COUNT(*) AS exception_count
FROM exception_report
GROUP BY error_code, rule_violated, severity
ORDER BY exception_count DESC;
