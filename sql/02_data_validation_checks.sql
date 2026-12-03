-- ============================================================================
-- 02_data_validation_checks.sql
-- SQL Audit Queries corresponding to BR01, BR02, BR03, BR06
-- Purpose: Independent SQL verification of raw data anomalies before allocation
-- ============================================================================

-- CHECK 1 (BR01): Duplicate branch_id in branches_master
SELECT
    branch_id,
    COUNT(*) AS occurrence_count
FROM raw_branches_master
GROUP BY branch_id
HAVING COUNT(*) > 1 OR branch_id IS NULL OR TRIM(branch_id) = '';

-- CHECK 2 (BR01 & BR06): Missing, Malformed, or Unknown branch_id in Requests
SELECT
    r.row_num,
    r.request_id,
    r.branch_id,
    r.posm_id,
    'ERR-01' AS error_code,
    'BR01, BR06' AS rule_violated
FROM raw_branch_posm_requests r
LEFT JOIN (
    SELECT DISTINCT branch_id FROM raw_branches_master WHERE branch_id IS NOT NULL
) b ON r.branch_id = b.branch_id
WHERE r.branch_id IS NULL
   OR TRIM(r.branch_id) = ''
   OR b.branch_id IS NULL;

-- CHECK 3 (BR01 & BR06): Duplicate (branch_id, posm_id) in Requests
SELECT
    branch_id,
    posm_id,
    COUNT(*) AS duplicate_count
FROM raw_branch_posm_requests
WHERE branch_id IS NOT NULL AND posm_id IS NOT NULL
GROUP BY branch_id, posm_id
HAVING COUNT(*) > 1;

-- CHECK 4 (BR02 & BR06): Requests from Inactive Branches (is_active = 0)
SELECT
    r.row_num,
    r.request_id,
    r.branch_id,
    b.branch_name,
    b.is_active,
    r.posm_id,
    r.requested_qty,
    'ERR-03' AS error_code,
    'BR02, BR06' AS rule_violated
FROM raw_branch_posm_requests r
INNER JOIN raw_branches_master b ON r.branch_id = b.branch_id
WHERE b.is_active = 0;

-- CHECK 5 (BR06): Negative or NULL Quantities
SELECT
    row_num,
    request_id,
    branch_id,
    posm_id,
    requested_qty,
    current_stock,
    'ERR-04' AS error_code,
    'BR06' AS rule_violated
FROM raw_branch_posm_requests
WHERE requested_qty IS NULL
   OR current_stock IS NULL
   OR requested_qty < 0
   OR current_stock < 0;

-- CHECK 6 (BR06): Unknown posm_id
SELECT
    r.row_num,
    r.request_id,
    r.branch_id,
    r.posm_id,
    'ERR-05' AS error_code,
    'BR06' AS rule_violated
FROM raw_branch_posm_requests r
LEFT JOIN raw_posm_catalog_supply p ON r.posm_id = p.posm_id
WHERE r.posm_id IS NULL OR p.posm_id IS NULL;

-- CHECK 7 (BR03): Invalid Region or Tier in Master
SELECT
    row_num,
    branch_id,
    region,
    tier,
    'ERR-05' AS error_code,
    'BR03, BR04, BR06' AS rule_violated
FROM raw_branches_master
WHERE region NOT IN ('Miền Bắc', 'Miền Trung', 'Miền Nam')
   OR region IS NULL
   OR tier NOT IN ('Tier 1', 'Tier 2', 'Tier 3')
   OR tier IS NULL;
