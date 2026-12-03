"""
01_generate_synthetic_data.py
Sinh dữ liệu mô phỏng (Synthetic Data) cho dự án POSM Allocation Analysis.
Đảm bảo tái lập 100% (RANDOM_SEED = 42) và cài cắm đầy đủ edge cases để kiểm thử BR01-BR06.
"""

import os
import random
import numpy as np
import pandas as pd

RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)


def generate_branches(num_branches: int = 820) -> pd.DataFrame:
    """Sinh danh mục 820 chi nhánh (có active/inactive và 1 duplicate master để test BR01, BR02)."""
    regions = ["Miền Bắc", "Miền Trung", "Miền Nam"]
    region_weights = [0.45, 0.20, 0.35]

    tiers = ["Tier 1", "Tier 2", "Tier 3"]
    tier_weights = [0.20, 0.50, 0.30]

    branch_types = ["Mặt tiền phố lớn", "Ngõ / Hẻm", "Hub trung tâm"]
    type_weights = [0.60, 0.35, 0.05]

    branch_ids = [f"PGD{str(i).zfill(3)}" for i in range(1, num_branches + 1)]
    branch_regions = np.random.choice(regions, size=num_branches, p=region_weights)
    branch_tiers = np.random.choice(tiers, size=num_branches, p=tier_weights)
    branch_type_choices = np.random.choice(branch_types, size=num_branches, p=type_weights)

    # 15 chi nhánh ngừng hoạt động (is_active = 0) phân bố ngẫu nhiên để kiểm thử BR02
    inactive_indices = set(random.sample(range(num_branches), 15))
    is_active_list = [0 if i in inactive_indices else 1 for i in range(num_branches)]

    df_branches = pd.DataFrame({
        "branch_id": branch_ids,
        "branch_name": [f"Phòng Giao Dịch {b_id}" for b_id in branch_ids],
        "region": branch_regions,
        "tier": branch_tiers,
        "branch_type": branch_type_choices,
        "is_active": is_active_list,
    })

    # Cài cắm 1 dòng trùng branch_id trong master để kiểm thử BR01 (Unique Branch ID)
    dup_master = df_branches.iloc[[49]].copy()
    df_branches = pd.concat([df_branches, dup_master], ignore_index=True)

    return df_branches


def generate_posm_catalog() -> pd.DataFrame:
    """Sinh danh mục 4 loại POSM, định mức theo Tier (BR04) và tồn kho tổng (BR05)."""
    items_data = [
        {
            "posm_id": "POSM_STANDEE",
            "posm_name": "Standee cuốn 0.8x2m (Khung nhôm)",
            "unit": "Cái",
            "unit_cost": 150000,
            "quota_tier1": 2,
            "quota_tier2": 2,
            "quota_tier3": 1,
            "available_qty": 450,   # Thiếu cung có chủ đích (Capped demand ~586) -> kích hoạt Pro-Rata (BR05/BR08)
            "delivery_batch": "Batch_2026_Q4",
            "warehouse_location": "Kho Tổng Hà Nội & TP.HCM",
        },
        {
            "posm_id": "POSM_POSTER",
            "posm_name": "Bộ Poster A3 / Khung tranh quầy",
            "unit": "Bộ",
            "unit_cost": 80000,
            "quota_tier1": 4,
            "quota_tier2": 3,
            "quota_tier3": 2,
            "available_qty": 2800,  # Đủ cung 100%
            "delivery_batch": "Batch_2026_Q4",
            "warehouse_location": "Kho Tổng Hà Nội & TP.HCM",
        },
        {
            "posm_id": "POSM_FLYER_PACK",
            "posm_name": "Tờ rơi gói 500 tờ (Chương trình mới)",
            "unit": "Pack",
            "unit_cost": 65000,
            "quota_tier1": 5,
            "quota_tier2": 3,
            "quota_tier3": 2,
            "available_qty": 3500,  # Đủ cung 100%
            "delivery_batch": "Batch_2026_Q4",
            "warehouse_location": "Kho Tổng Hà Nội & TP.HCM",
        },
        {
            "posm_id": "POSM_DANGLER",
            "posm_name": "Dangler / Biển vẫy quầy giao dịch",
            "unit": "Cái",
            "unit_cost": 35000,
            "quota_tier1": 3,
            "quota_tier2": 2,
            "quota_tier3": 1,
            "available_qty": 480,   # Thiếu cung có chủ đích (Capped demand ~599) -> kích hoạt Pro-Rata (BR05/BR08)
            "delivery_batch": "Batch_2026_Q4",
            "warehouse_location": "Kho Tổng Hà Nội & TP.HCM",
        },
    ]
    return pd.DataFrame(items_data)


def generate_requests(df_branches: pd.DataFrame, df_catalog: pd.DataFrame) -> pd.DataFrame:
    """Sinh dữ liệu đăng ký nhu cầu & tồn kho điểm bán, kèm các lỗi dữ liệu thực tế."""
    # Lấy danh sách 820 chi nhánh duy nhất để sinh giao dịch gốc
    unique_branches = df_branches.drop_duplicates(subset=["branch_id"], keep="first")

    quota_map = {
        row["posm_id"]: {
            "Tier 1": row["quota_tier1"],
            "Tier 2": row["quota_tier2"],
            "Tier 3": row["quota_tier3"],
        }
        for _, row in df_catalog.iterrows()
    }

    requests_list = []
    req_counter = 1

    inactive_branches = set(unique_branches.loc[unique_branches["is_active"] == 0, "branch_id"])
    # Cho 4 chi nhánh ngừng hoạt động vẫn vô tình gửi request (16 dòng) để test BR02
    inactive_sending_requests = set(sorted(inactive_branches)[:4])

    for _, branch in unique_branches.iterrows():
        b_id = branch["branch_id"]
        tier = branch["tier"]
        is_active = branch["is_active"]

        # Chi nhánh inactive phần lớn không gửi request, chỉ 4 chi nhánh gửi nhầm
        if is_active == 0 and b_id not in inactive_sending_requests:
            continue

        for _, item in df_catalog.iterrows():
            posm_id = item["posm_id"]
            max_q = quota_map[posm_id][tier]

            # Sinh tồn kho điểm bán (current_stock)
            prob_s = random.random()
            if prob_s < 0.35:
                curr_stock = 0
            elif prob_s < 0.85:
                curr_stock = random.randint(1, max_q)
            else:
                curr_stock = max_q + random.randint(1, 2)  # High stock -> Net demand = 0 (BR07)

            # Sinh nhu cầu đăng ký (requested_qty)
            prob_r = random.random()
            if prob_r < 0.05:
                req_qty = 0
            elif prob_r < 0.82:
                req_qty = random.randint(1, max_q)
            else:
                req_qty = max_q + random.randint(1, 2)  # Over quota hợp lệ -> Auto-capped (BR04)

            requests_list.append({
                "request_id": f"REQ_{str(req_counter).zfill(5)}",
                "branch_id": b_id,
                "posm_id": posm_id,
                "requested_qty": float(req_qty),
                "current_stock": float(curr_stock),
                "request_date": "2026-11-05",
            })
            req_counter += 1

    df_requests = pd.DataFrame(requests_list)

    # ------------------------------------------------------------------
    # CÀI CẮM CÁC NGOẠI LỆ THỰC TẾ (EDGE CASES) ĐỂ KIỂM THỬ BR01 - BR06
    # Lưu ý: Cài trên các index cố định thuộc chi nhánh active để không chồng chéo
    # ------------------------------------------------------------------
    # 1. ERR-01: Missing / Malformed / Unknown branch_id (BR01, BR06)
    df_requests.loc[10, "branch_id"] = None
    df_requests.loc[25, "branch_id"] = ""
    df_requests.loc[40, "branch_id"] = "PGD999"    # Không tồn tại trong master
    df_requests.loc[55, "branch_id"] = "CN_HN01"   # Sai định dạng PGDxxx

    # 2. ERR-04: Negative or NULL quantities (BR06)
    df_requests.loc[80, "requested_qty"] = -3
    df_requests.loc[95, "requested_qty"] = -1
    df_requests.loc[110, "current_stock"] = -2
    df_requests.loc[125, "current_stock"] = -5
    df_requests.loc[140, "requested_qty"] = np.nan

    # 3. ERR-05: Unknown posm_id (BR06)
    df_requests.loc[160, "posm_id"] = "POSM_BANNER_OLD"
    df_requests.loc[175, "posm_id"] = "POSM_UNKNOWN"

    # 4. ERR-06: Extreme Outliers > 3 * Max_Quota (BR04, BR06)
    df_requests.loc[200, "requested_qty"] = 25
    df_requests.loc[220, "requested_qty"] = 40
    df_requests.loc[240, "requested_qty"] = 30

    # 5. ERR-02: Duplicate (branch_id, posm_id) rows (BR01, BR06)
    dup_rows = df_requests.iloc[[300, 350, 400, 450]].copy()
    df_requests = pd.concat([df_requests, dup_rows], ignore_index=True)

    return df_requests


def main() -> None:
    print("=== [STEP 1] GENERATING SYNTHETIC DATA FOR POSM ALLOCATION ANALYSIS ===")
    df_branches = generate_branches(820)
    df_catalog = generate_posm_catalog()
    df_requests = generate_requests(df_branches, df_catalog)

    # Xuất CSV & Excel vào data/raw
    df_branches.to_csv(os.path.join(RAW_DIR, "branches_master.csv"), index=False, encoding="utf-8-sig")
    df_branches.to_excel(os.path.join(RAW_DIR, "branches_master.xlsx"), index=False)

    df_catalog.to_csv(os.path.join(RAW_DIR, "posm_catalog_supply.csv"), index=False, encoding="utf-8-sig")

    df_requests.to_csv(os.path.join(RAW_DIR, "branch_posm_requests.csv"), index=False, encoding="utf-8-sig")
    df_requests.to_excel(os.path.join(RAW_DIR, "branch_posm_requests.xlsx"), index=False)

    print(f"-> branches_master: {len(df_branches)} rows (820 unique branches + 1 duplicate test row)")
    print(f"-> posm_catalog_supply: {len(df_catalog)} POSM items")
    print(f"-> branch_posm_requests: {len(df_requests)} request rows (incl. injected anomalies)")
    print(f"-> Saved raw data to: {RAW_DIR}")


if __name__ == "__main__":
    main()
