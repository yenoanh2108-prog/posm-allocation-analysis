# PHẦN 5: DATA & AUTOMATION (MÔ HÌNH DỮ LIỆU & TỰ ĐỘNG HÓA)

> **Mục tiêu:** Hiện thực hóa toàn bộ các yêu cầu ở Phần 3 (`BRD`) và thiết kế ở Phần 4 (`To-Be`) bằng bộ công cụ **Python (Pandas, OpenPyXL) + SQL (SQLite) + Excel Dashboard**, chạy trên bộ dữ liệu tổng hợp mô phỏng (**820 chi nhánh × 4 loại POSM**).

---

## 1. Kiến Trúc Giải Pháp Tự Động Hóa (Solution Architecture)

```mermaid
flowchart LR
    subgraph Raw [1. Input Layer - data/raw]
        F1[branches_master.csv/.xlsx]
        F2[posm_catalog_supply.csv]
        F3[branch_posm_requests.csv/.xlsx]
    end

    subgraph Engine [2. Python & SQL Pipeline - src/ & sql/]
        S1[01_generate_synthetic_data.py<br/>Seed = 42, 820 Branches + Edge Cases]
        S2[02_posm_allocation_engine.py<br/>UC-01..UC-04 Engine]
        SQL1[(SQLite DB<br/>posm_allocation.db)]
        SQL2[02_data_validation_checks.sql<br/>03_allocation_and_kpi_queries.sql]
    end

    subgraph Output [3. Output Layer - output/]
        O1[POSM_Allocation_Result_Report.xlsx<br/>6 Sheets + Executive Dashboard]
        O2[allocation_result.csv]
        O3[exception_report.csv]
        O4[kpi_benchmark_summary.json]
    end

    S1 --> Raw
    Raw --> S2
    S2 <--> SQL1
    SQL1 --> SQL2
    S2 --> Output
```

---

## 2. Thiết Kế Bộ Dữ Liệu Tổng Hợp (Synthetic Dataset Design)

File sinh dữ liệu: [01_generate_synthetic_data.py](../src/01_generate_synthetic_data.py)  
Cố định `RANDOM_SEED = 42` để đảm bảo **100% tính tái lập (Reproducibility - NFR-02)**.

### 2.1. Quy mô & Phân bố dữ liệu mô phỏng
1. **`branches_master.csv` (821 dòng):**
   - Gồm **820 chi nhánh duy nhất** (`PGD001` – `PGD820`), phân bố theo trọng số thực tế:
     - **Khu vực (`BR03`):** Miền Bắc (45%), Miền Trung (20%), Miền Nam (35%).
     - **Phân hạng (`BR04`):** Tier 1 (20%), Tier 2 (50%), Tier 3 (30%).
     - **Trạng thái (`BR02`):** 805 chi nhánh hoạt động (`is_active = 1`) và **15 chi nhánh ngừng hoạt động (`is_active = 0`)**.
   - **Cài cắm lỗi kiểm thử:** Thêm 1 dòng trùng `branch_id` (`PGD050`) để kiểm thử quy tắc duy nhất `BR01` ngay từ bảng danh mục.
2. **`posm_catalog_supply.csv` (4 vật phẩm POSM):**
   - `POSM_STANDEE` (`available_qty = 450`) & `POSM_DANGLER` (`available_qty = 480`): Thiết lập **thiếu nguồn cung có chủ đích** để kích hoạt thuật toán Pro-Rata (`BR05` & `BR08`).
   - `POSM_POSTER` (`available_qty = 2,800`) & `POSM_FLYER_PACK` (`available_qty = 3,500`): Nguồn cung dồi dào, đáp ứng 100% nhu cầu hợp lệ sau trần Tier.
3. **`branch_posm_requests.csv` (3,240 dòng giao dịch):**
   - Sinh từ 805 chi nhánh hoạt động + 4 chi nhánh ngừng hoạt động gửi nhầm yêu cầu (`16` dòng test `BR02`).
   - Cài cắm các ngoại lệ đại diện cho toàn bộ bảng mã lỗi `ERR-01` đến `ERR-06` (`BR01`, `BR02`, `BR04`, `BR06`):
     - `ERR-01` (4 dòng): `branch_id` bị `NULL`, rỗng `""`, không tồn tại (`PGD999`), sai định dạng (`CN_HN01`).
     - `ERR-02` (4 dòng ở Request + 1 dòng ở Master): Trùng lặp cặp `(branch_id, posm_id)` hoặc trùng mã chi nhánh.
     - `ERR-03` (16 dòng): Chi nhánh có `is_active = 0` gửi yêu cầu cấp phát.
     - `ERR-04` (5 dòng): Số lượng `requested_qty` âm (`-3`, `-1`), `current_stock` âm (`-2`, `-5`), hoặc `requested_qty` bị `NaN`.
     - `ERR-05` (2 dòng): Mã POSM không tồn tại (`POSM_BANNER_OLD`, `POSM_UNKNOWN`).
     - `ERR-06` (3 dòng): Nhu cầu bất thường vượt 3 lần định mức Tier (`requested_qty = 25, 30, 40`).

---

## 3. Logic Kiểm Tra Dữ Liệu (Data Validation - Python & SQL)

Quy trình Validation được triển khai song song ở cả tầng **Python Engine** (phân luồng xử lý chính) và **SQL Audit Queries** ([02_data_validation_checks.sql](../sql/02_data_validation_checks.sql)) để kiểm chứng độc lập:

| Thứ tự kiểm tra | Điều kiện kiểm tra | Mã lỗi | Quy tắc liên quan |
| :---: | :--- | :---: | :---: |
| **1** | Kiểm tra `branch_id` trong `branches_master`: không null, khớp regex `^PGD\d{3}$`, không trùng lặp | `ERR-01` / `ERR-02` | `BR01`, `BR06` |
| **2** | Kiểm tra `region` và `tier` trong `branches_master` thuộc tập giá trị chuẩn | `ERR-05` | `BR03`, `BR04`, `BR06` |
| **3** | Kiểm tra `branch_id` trong `branch_posm_requests` hợp lệ & tồn tại trong master | `ERR-01` | `BR01`, `BR06` |
| **4** | Kiểm tra `posm_id` tồn tại trong `posm_catalog_supply` | `ERR-05` | `BR06` |
| **5** | Kiểm tra trạng thái chi nhánh `is_active == 1` | `ERR-03` | `BR02`, `BR06` |
| **6** | Kiểm tra duy nhất cặp `(branch_id, posm_id)` trong cùng đợt | `ERR-02` | `BR01`, `BR06` |
| **7** | Kiểm tra `requested_qty` và `current_stock` là số nguyên không âm (`>= 0`) | `ERR-04` | `BR06` |
| **8** | Kiểm tra ngưỡng outlier (`requested_qty > 3 × Max_Quota`) | `ERR-06` | `BR04`, `BR06` |

> **Nguyên tắc toàn vẹn:** Mọi bản ghi không vượt qua bất kỳ bước nào từ (1)–(8) đều **dừng ngay lập tức**, gán `allocated_qty = 0` và chuyển sang `Exception_Report` (`BR06`).

---

## 4. Thuật Toán Phân Bổ POSM (Allocation Logic)

Triển khai trong hàm `run_allocation_engine()` tại [02_posm_allocation_engine.py](../src/02_posm_allocation_engine.py):

1. **Tính nhu cầu ròng (Net Demand):**
   $$\text{Net Demand} = \max(0, \text{Requested Qty} - \text{Current Stock})$$
2. **Áp trần định mức theo Tier (`BR04`):**
   $$\text{Capped Demand} = \min(\text{Net Demand}, \text{Max Quota}_{\text{Tier}})$$
   - Nếu `Capped Demand = 0` -> `allocated_qty = 0`, trạng thái `NO_ALLOCATION_HIGH_STOCK` (`BR07`).
3. **Kiểm tra cân đối kho tổng theo từng `posm_id` (`BR05`):**
   - **Trường hợp 1 (`SUM(Capped Demand) <= Available Qty`):**
     - `allocated_qty = Capped Demand` (cấp đủ 100%).
     - Trạng thái: `VALID_FULL` hoặc `ADJUSTED_OVER_QUOTA` (nếu `Net Demand > Max Quota`).
   - **Trường hợp 2 (`SUM(Capped Demand) > Available Qty` — Thiếu cung):**
     - Tính hệ số phân bổ: $R = \frac{\text{Available Qty}}{\sum \text{Capped Demand}}$
     - Cấp phần nguyên: $\text{Base Alloc} = \lfloor \text{Capped Demand} \times R \rfloor$
     - Phần dư: $\text{Remainder} = \text{Available Qty} - \sum \text{Base Alloc}$
     - Phân bổ `+1` đơn vị từ `Remainder` cho các chi nhánh còn thiếu (`Capped Demand > Base Alloc`) theo thứ tự ưu tiên tất định (**BR08 + BR03 + BR04**):
       1. `Tier` cao hơn (`Tier 1` → `Tier 2` → `Tier 3`)
       2. `Region` trọng điểm theo quy mô mạng lưới (`Miền Bắc` → `Miền Nam` → `Miền Trung`)
       3. Lượng thiếu hụt (`Capped Demand - Base Alloc`) lớn hơn
       4. `branch_id` tăng dần (đảm bảo chạy lại luôn cho kết quả giống nhau 100%).

---

## 5. Cấu Trúc Đầu Ra (Generated Deliverables)

Sau khi chạy [02_posm_allocation_engine.py](../src/02_posm_allocation_engine.py), hệ thống tự động tạo các tệp sau:

| Thành phần | Đường dẫn | Nội dung |
| :--- | :--- | :--- |
| **Excel Workbook Tổng hợp** | `output/POSM_Allocation_Result_Report.xlsx` | 6 sheets: `Executive_Dashboard`, `Allocation_Result`, `Exception_Report`, `Regional_Summary`, `Stock_Balance`, `Before_After_KPI` |
| **CSV Phân bổ chi tiết** | `output/allocation_result.csv` | Toàn bộ các dòng phân bổ sạch kèm `allocation_status`, `reason_code`, `total_cost` |
| **CSV Báo cáo ngoại lệ** | `output/exception_report.csv` | Danh sách toàn bộ bản ghi lỗi/bất thường kèm `error_code`, `rule_violated`, `severity`, `recommended_action` |
| **SQLite Database** | `data/processed/posm_allocation.db` | Lưu cả 3 bảng raw staging, `allocation_result`, `exception_report`, `kpi_benchmark_log` để truy vấn SQL |
| **KPI Benchmark JSON** | `output/kpi_benchmark_summary.json` | Thông số đo lường thực tế của lần chạy pipeline |
