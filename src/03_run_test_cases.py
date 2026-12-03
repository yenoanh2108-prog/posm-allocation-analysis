"""
03_run_test_cases.py
Automated UAT & Business Rule Verification Suite (TC-01 to TC-14).
Tests both isolated rule edge-cases and full synthetic dataset + SQLite audit outputs.
"""

import json
import os
import sqlite3
import sys
import unittest
import pandas as pd

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SRC_DIR)
sys.path.insert(0, SRC_DIR)

from importlib import import_module
engine = import_module("02_posm_allocation_engine")


class TestPOSMAllocationRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_dir = os.path.join(BASE_DIR, "data", "raw")
        cls.out_dir = os.path.join(BASE_DIR, "output")
        cls.db_path = os.path.join(BASE_DIR, "data", "processed", "posm_allocation.db")

        cls.df_branches = pd.read_csv(os.path.join(cls.raw_dir, "branches_master.csv"))
        cls.df_catalog = pd.read_csv(os.path.join(cls.raw_dir, "posm_catalog_supply.csv"))
        cls.df_requests = pd.read_csv(os.path.join(cls.raw_dir, "branch_posm_requests.csv"))
        cls.df_alloc = pd.read_csv(os.path.join(cls.out_dir, "allocation_result.csv"))
        cls.df_exc = pd.read_csv(os.path.join(cls.out_dir, "exception_report.csv"))
        with open(os.path.join(cls.out_dir, "kpi_benchmark_summary.json"), "r", encoding="utf-8") as f:
            cls.kpi = json.load(f)

    def test_tc01_import_and_schema_completeness(self):
        """TC-01: Kiểm tra dữ liệu nguồn nạp đầy đủ cột bắt buộc & quy mô > 800 chi nhánh."""
        self.assertGreaterEqual(self.df_branches["branch_id"].nunique(), 800)
        self.assertEqual(len(self.df_catalog), 4)
        for col in ["request_id", "branch_id", "posm_id", "requested_qty", "current_stock"]:
            self.assertIn(col, self.df_requests.columns)

    def test_tc02_br01_duplicate_master_branch_detected(self):
        """TC-02 (BR01): Phát hiện trùng lặp branch_id trong branches_master và đưa vào Exception Report."""
        master_dups = self.df_exc[
            (self.df_exc["source_table"] == "branches_master") & (self.df_exc["error_code"] == "ERR-02")
        ]
        self.assertGreaterEqual(len(master_dups), 1)
        self.assertIn("BR01", master_dups.iloc[0]["rule_violated"])

    def test_tc03_br01_invalid_missing_unknown_branch_id(self):
        """TC-03 (BR01): Phát hiện branch_id null, sai định dạng, hoặc không tồn tại trong master."""
        err01 = self.df_exc[self.df_exc["error_code"] == "ERR-01"]
        self.assertEqual(len(err01), 4)
        self.assertNotIn("PGD999", set(self.df_alloc["branch_id"]))
        self.assertNotIn("CN_HN01", set(self.df_alloc["branch_id"]))

    def test_tc04_br01_duplicate_request_isolated(self):
        """TC-04 (BR01 & BR06): Phát hiện dòng trùng cặp (branch_id, posm_id) và không cấp phát trùng."""
        req_dups = self.df_exc[
            (self.df_exc["source_table"] == "branch_posm_requests") & (self.df_exc["error_code"] == "ERR-02")
        ]
        self.assertGreaterEqual(len(req_dups), 4)
        self.assertEqual(self.df_alloc.duplicated(subset=["branch_id", "posm_id"]).sum(), 0)

    def test_tc05_br02_inactive_branch_blocked(self):
        """TC-05 (BR02): Chi nhánh có is_active = 0 bị chặn phân bổ và đưa vào Exception Report (ERR-03)."""
        inactive_ids = set(self.df_branches.loc[self.df_branches["is_active"] == 0, "branch_id"])
        self.assertGreater(len(inactive_ids), 0)
        self.assertTrue(set(self.df_alloc["branch_id"]).isdisjoint(inactive_ids))
        err03 = self.df_exc[self.df_exc["error_code"] == "ERR-03"]
        self.assertGreaterEqual(len(err03), 1)

    def test_tc06_br06_negative_and_null_quantities_isolated(self):
        """TC-06 (BR06): Số lượng âm hoặc null bị loại sang Exception Report (ERR-04)."""
        err04 = self.df_exc[self.df_exc["error_code"] == "ERR-04"]
        self.assertEqual(len(err04), 5)
        self.assertTrue((self.df_alloc["allocated_qty"] >= 0).all())

    def test_tc07_br06_unknown_posm_and_extreme_outliers_isolated(self):
        """TC-07 (BR06): Mã POSM lạ (ERR-05) và Outlier > 3*Max_Quota (ERR-06) bị cô lập."""
        err05 = self.df_exc[self.df_exc["error_code"] == "ERR-05"]
        err06 = self.df_exc[self.df_exc["error_code"] == "ERR-06"]
        self.assertEqual(len(err05), 2)
        self.assertEqual(len(err06), 3)

    def test_tc08_br04_tier_quota_capping(self):
        """TC-08 (BR04): Không có bản ghi hợp lệ nào có capped_demand hoặc allocated_qty > max_quota."""
        self.assertTrue((self.df_alloc["capped_demand"] <= self.df_alloc["max_quota"]).all())
        self.assertTrue((self.df_alloc["allocated_qty"] <= self.df_alloc["max_quota"]).all())
        over_quota_rows = self.df_alloc[self.df_alloc["net_demand"] > self.df_alloc["max_quota"]]
        self.assertGreater(len(over_quota_rows), 0)
        self.assertTrue(
            over_quota_rows["allocation_status"].isin(["ADJUSTED_OVER_QUOTA", "ADJUSTED_OVER_QUOTA_PRO_RATA"]).all()
        )

    def test_tc09_br07_high_stock_zero_allocation(self):
        """TC-09 (BR07): Chi nhánh tồn kho đủ hoặc vượt nhu cầu nhận allocated_qty = 0."""
        high_stock = self.df_alloc[self.df_alloc["current_stock"] >= self.df_alloc["requested_qty"]]
        self.assertGreater(len(high_stock), 0)
        self.assertTrue((high_stock["allocated_qty"] == 0).all())
        self.assertTrue((high_stock["allocation_status"] == "NO_ALLOCATION_HIGH_STOCK").all())

    def test_tc10_br05_warehouse_stock_cap_compliance(self):
        """TC-10 (BR05): Tổng phân bổ cho mỗi POSM <= available_qty tại kho tổng."""
        supply_map = self.df_catalog.set_index("posm_id")["available_qty"].to_dict()
        alloc_by_posm = self.df_alloc.groupby("posm_id")["allocated_qty"].sum().to_dict()
        for pid, total_alloc in alloc_by_posm.items():
            self.assertLessEqual(total_alloc, supply_map[pid], msg=f"POSM {pid} vượt tồn kho!")

    def test_tc11_br08_br03_prorata_and_region_breakdown(self):
        """TC-11 (BR08 & BR03): Kiểm thử unit logic Pro-Rata & ưu tiên Tier khi thiếu tồn kho."""
        df_b = pd.DataFrame([
            {"branch_id": "PGD001", "branch_name": "B1", "region": "Miền Bắc", "tier": "Tier 1", "branch_type": "Hub", "is_active": 1},
            {"branch_id": "PGD002", "branch_name": "B2", "region": "Miền Trung", "tier": "Tier 3", "branch_type": "Ngõ", "is_active": 1},
        ])
        df_c = pd.DataFrame([{
            "posm_id": "POSM_TEST", "posm_name": "Test Item", "unit": "Cái", "unit_cost": 10000,
            "quota_tier1": 2, "quota_tier2": 2, "quota_tier3": 2, "available_qty": 3,
        }])
        df_r = pd.DataFrame([
            {"request_id": "R1", "branch_id": "PGD001", "posm_id": "POSM_TEST", "requested_qty": 2, "current_stock": 0},
            {"request_id": "R2", "branch_id": "PGD002", "posm_id": "POSM_TEST", "requested_qty": 2, "current_stock": 0},
        ])
        _, clean, exc = engine.validate_master_and_requests(df_b, df_c, df_r)
        self.assertEqual(len(exc), 0)
        res = engine.run_allocation_engine(clean, df_c)
        # Tổng cầu = 4, Cung = 3 -> floor(2*0.75)=1 mỗi nhánh -> dư 1 ưu tiên cho Tier 1 (PGD001 = 2, PGD002 = 1)
        alloc_map = res.set_index("branch_id")["allocated_qty"].to_dict()
        self.assertEqual(alloc_map["PGD001"], 2)
        self.assertEqual(alloc_map["PGD002"], 1)
        self.assertEqual(set(self.df_alloc["region"].unique()), {"Miền Bắc", "Miền Trung", "Miền Nam"})

    def test_tc12_nfr02_deterministic_reproducibility(self):
        """TC-12 (NFR-02): Chạy validation + allocation 2 lần liên tiếp cho kết quả giống hệt nhau."""
        _, clean1, exc1 = engine.validate_master_and_requests(self.df_branches, self.df_catalog, self.df_requests)
        res1 = engine.run_allocation_engine(clean1, self.df_catalog)

        _, clean2, exc2 = engine.validate_master_and_requests(self.df_branches, self.df_catalog, self.df_requests)
        res2 = engine.run_allocation_engine(clean2, self.df_catalog)

        pd.testing.assert_frame_equal(res1, res2)
        pd.testing.assert_frame_equal(exc1, exc2)

    def test_tc13_validation_coverage_100_percent(self):
        """TC-13 (OBJ-03): 100% bản ghi request đều được phân loại vào Allocation Result hoặc Exception Report."""
        req_exc = self.df_exc[self.df_exc["source_table"] == "branch_posm_requests"]
        self.assertEqual(len(self.df_alloc) + len(req_exc), len(self.df_requests))
        self.assertEqual(self.kpi["validation_coverage_pct"], 100.0)
        self.assertEqual(self.kpi["rule_compliance_pct"], 100.0)

    def test_tc14_kpi_performance_and_sqlite_audit(self):
        """TC-14 (OBJ-01 & NFR-01): Giảm >= 50% thời gian, script <= 30s, SQLite audit pass 100%."""
        self.assertLessEqual(self.kpi["automated_script_sec"], 30.0)
        self.assertGreaterEqual(self.kpi["time_reduction_pct"], 50.0)
        self.assertTrue(os.path.exists(os.path.join(self.out_dir, "POSM_Allocation_Result_Report.xlsx")))

        conn = sqlite3.connect(self.db_path)
        sql_path = os.path.join(BASE_DIR, "sql", "03_allocation_and_kpi_queries.sql")
        with open(sql_path, "r", encoding="utf-8") as f:
            statements = [s.strip() for s in f.read().split(";") if s.strip()]
        # Query 1: BR05 Stock Cap Check
        df_q1 = pd.read_sql_query(statements[0], conn)
        self.assertTrue((df_q1["br05_stock_cap_check"] == "COMPLIANT").all())
        # Query 3: BR04 Quota Violation Check
        df_q3 = pd.read_sql_query(statements[2], conn)
        self.assertEqual(int(df_q3.iloc[0]["br04_quota_violations"]), 0)
        self.assertEqual(int(df_q3.iloc[0]["negative_allocation_violations"]), 0)
        conn.close()


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestPOSMAllocationRules)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
