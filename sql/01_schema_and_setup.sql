-- ============================================================================
-- 01_schema_and_setup.sql
-- POSM Allocation Analysis - Database Schema (SQLite)
-- Covers Input Staging Tables, Validation / Exception Tables, and Output Tables
-- ============================================================================

PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS raw_branches_master;
DROP TABLE IF EXISTS raw_posm_catalog_supply;
DROP TABLE IF EXISTS raw_branch_posm_requests;
DROP TABLE IF EXISTS allocation_result;
DROP TABLE IF EXISTS exception_report;
DROP TABLE IF EXISTS kpi_benchmark_log;

-- 1. Raw Staging Table: Danh mục Chi nhánh
CREATE TABLE raw_branches_master (
    row_num         INTEGER PRIMARY KEY AUTOINCREMENT,
    branch_id       TEXT,
    branch_name     TEXT,
    region          TEXT,
    tier            TEXT,
    branch_type     TEXT,
    is_active       INTEGER
);

-- 2. Raw Staging Table: Danh mục POSM & Tồn kho Tổng
CREATE TABLE raw_posm_catalog_supply (
    posm_id         TEXT PRIMARY KEY,
    posm_name       TEXT NOT NULL,
    unit            TEXT NOT NULL,
    unit_cost       INTEGER NOT NULL,
    quota_tier1     INTEGER NOT NULL,
    quota_tier2     INTEGER NOT NULL,
    quota_tier3     INTEGER NOT NULL,
    available_qty   INTEGER NOT NULL,
    delivery_batch  TEXT NOT NULL,
    warehouse_location TEXT
);

-- 3. Raw Staging Table: Nhu cầu đăng ký & Tồn kho tại Chi nhánh
CREATE TABLE raw_branch_posm_requests (
    row_num         INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id      TEXT,
    branch_id       TEXT,
    posm_id         TEXT,
    requested_qty   REAL,
    current_stock   REAL,
    request_date    TEXT
);

-- 4. Output Table: Kết quả Phân bổ Hợp lệ
CREATE TABLE allocation_result (
    request_id          TEXT NOT NULL,
    branch_id           TEXT NOT NULL,
    branch_name         TEXT NOT NULL,
    region              TEXT NOT NULL,
    tier                TEXT NOT NULL,
    branch_type         TEXT,
    posm_id             TEXT NOT NULL,
    posm_name           TEXT NOT NULL,
    unit                TEXT NOT NULL,
    unit_cost           INTEGER NOT NULL,
    requested_qty       INTEGER NOT NULL,
    current_stock       INTEGER NOT NULL,
    net_demand          INTEGER NOT NULL,
    max_quota           INTEGER NOT NULL,
    capped_demand       INTEGER NOT NULL,
    allocated_qty       INTEGER NOT NULL,
    total_cost          INTEGER NOT NULL,
    allocation_status   TEXT NOT NULL,
    reason_code         TEXT NOT NULL,
    PRIMARY KEY (branch_id, posm_id)
);

-- 5. Output Table: Báo cáo Ngoại lệ (BR06)
CREATE TABLE exception_report (
    exception_id        TEXT PRIMARY KEY,
    source_table        TEXT NOT NULL,
    source_row_num      INTEGER,
    request_id          TEXT,
    branch_id           TEXT,
    posm_id             TEXT,
    requested_qty       REAL,
    current_stock       REAL,
    error_code          TEXT NOT NULL,
    rule_violated       TEXT NOT NULL,
    severity            TEXT NOT NULL,
    error_description   TEXT NOT NULL,
    recommended_action  TEXT NOT NULL,
    review_status       TEXT NOT NULL DEFAULT 'PENDING_REVIEW'
);

-- 6. Audit Log: KPI Benchmark Tracking
CREATE TABLE kpi_benchmark_log (
    run_id                      TEXT PRIMARY KEY,
    run_timestamp               TEXT NOT NULL,
    total_raw_requests          INTEGER NOT NULL,
    valid_allocated_records     INTEGER NOT NULL,
    exception_records           INTEGER NOT NULL,
    validation_coverage_pct     REAL NOT NULL,
    rule_compliance_pct         REAL NOT NULL,
    baseline_time_min           REAL NOT NULL,
    automated_script_sec        REAL NOT NULL,
    automated_total_time_min    REAL NOT NULL,
    time_reduction_pct          REAL NOT NULL
);
