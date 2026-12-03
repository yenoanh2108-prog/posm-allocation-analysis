# POSM ALLOCATION ANALYSIS — BUSINESS PROCESS IMPROVEMENT & AUTOMATION

> **Thông tin minh bạch (Portfolio Disclaimer):** Đây là **bài toán mô phỏng phục vụ phân tích nghiệp vụ (Simulated Business Analyst Case Study)** sử dụng **100% dữ liệu tổng hợp (Synthetic Data)** cho quy mô mạng lưới >800 chi nhánh (820 chi nhánh × 4 loại POSM). Tài liệu **không sử dụng và không phản ánh số liệu nội bộ thực tế của F88**. Toàn bộ hiệu quả đo lường đều gắn rõ giữa phần *đo thực tế từ công cụ thử nghiệm* và phần *giả định quy trình mô phỏng*.

---

## 1. Tóm Tắt Dự Án (Executive Summary)

- **Tên dự án:** POSM Allocation Analysis
- **Định hướng giải pháp:** Business Process Improvement & Automation
- **Vấn đề nghiệp vụ:** Quy trình phân bổ POSM cho >800 chi nhánh hiện phụ thuộc nhiều vào Excel thủ công (~240 phút/đợt), dễ bỏ sót chi nhánh ngừng hoạt động, trùng lặp mã, vượt tồn kho và không có cơ chế cô lập dữ liệu lỗi.
- **Giải pháp đề xuất:** Thiết kế lại quy trình To-Be chuẩn hóa với bộ **Business Rules (`BR01`–`BR08`)** rõ ràng và xây dựng **Automation Pipeline (Python + SQLite + Excel Dashboard)** tự động hóa khâu kiểm tra dữ liệu, áp trần theo Tier, cân đối tồn kho Pro-Rata và tách riêng `Exception Report`.
- **Kết quả chạy thử nghiệm trên dữ liệu mô phỏng (3,240 dòng yêu cầu):**
  - **Thời gian xử lý:** Giảm từ **240.0 phút** (As-Is mô phỏng) xuống **45.17 phút** (gồm **10.435 giây** chạy script đo thực tế + 45 phút giả định rà soát ngoại lệ & phê duyệt) → **Giảm 81.18%** (đạt mục tiêu **≥ 50%**).
  - **Data Validation Coverage:** **100%** (3,240/3,240 bản ghi được kiểm tra; cô lập 35 ngoại lệ gồm 34 request lỗi + 1 duplicate master).
  - **Allocation Rule Compliance:** **100%** (0 vi phạm `BR04` & `BR05`, kiểm chứng qua cả 14 Test Cases tự động và SQL Audit).

---

## 2. Cấu Trúc Tài Liệu Theo 6 Phần Chuẩn BA

| Phần | Nội dung chính & Deliverables | Tài liệu |
| :---: | :--- | :--- |
| **1** | **Business Understanding:** Problem Statement, SMART Business Objectives, Scope (In/Out), Stakeholders & RACI | [01_Business_Understanding.md](docs/01_Business_Understanding.md) |
| **2** | **As-Is Process Analysis:** Lưu đồ quy trình thủ công, Baseline Effort Breakdown (240p), Pain Points, Fishbone & 5 Whys | [02_As_Is_Process_Analysis.md](docs/02_As_Is_Process_Analysis.md) |
| **3** | **Business Requirements (BRD):** BRQ, FR, NFR, **Business Rules (`BR01`–`BR08`)**, Data Dictionary & RTM | [03_Business_Requirements_BRD.md](docs/03_Business_Requirements_BRD.md) |
| **4** | **To-Be Process Design:** Lưu đồ quy trình tự động hóa, Use Case Diagram, Use Case Descriptions (`UC-01`–`UC-05`), Exception Matrix | [04_To_Be_Process_Design.md](docs/04_To_Be_Process_Design.md) |
| **5** | **Data & Automation:** Kiến trúc Python/SQL, Synthetic Dataset (820 chi nhánh), Validation & Pro-Rata Allocation Logic | [05_Data_and_Automation_Guide.md](docs/05_Data_and_Automation_Guide.md) |
| **6** | **Testing & Evaluation:** 14 Test Cases (`TC-01`–`TC-14`), Kết quả chạy thực nghiệm, KPI Measurement, Before/After & Roadmap | [06_Testing_and_Evaluation.md](docs/06_Testing_and_Evaluation.md) |

---

## 3. Tóm Tắt Bộ Quy Tắc Nghiệp Vụ (`BR01`–`BR06` & Mở Rộng)

| Rule ID | Quy tắc nghiệp vụ | Cơ chế thực thi tự động |
| :---: | :--- | :--- |
| **BR01** | Mỗi chi nhánh có một mã định danh duy nhất | Kiểm tra regex `PGDxxx`, không NULL, không trùng lặp ở Master & cặp `(branch_id, posm_id)` |
| **BR02** | Chi nhánh phải có trạng thái hoạt động | Chỉ phân bổ khi `is_active = 1`; chi nhánh ngừng hoạt động bị chặn vào `Exception_Report` (`ERR-03`) |
| **BR03** | Phân bổ theo khu vực (`Region`) | Kiểm tra hợp lệ 3 miền (`Miền Bắc`, `Miền Trung`, `Miền Nam`) & xuất `Regional_Summary` theo dõi tỷ lệ đáp ứng |
| **BR04** | Số lượng POSM phụ thuộc vào `Tier` | Tính `Net Demand = max(0, Requested - Stock)` và áp trần `Capped Demand = min(Net, Max_Quota[Tier])` |
| **BR05** | Tổng số lượng phân bổ không vượt quá tồn kho | Đảm bảo `SUM(allocated_qty) <= available_qty` theo từng `posm_id` |
| **BR06** | Dữ liệu không hợp lệ đưa vào `Exception Report` | Cô lập 100% lỗi (`ERR-01`..`ERR-06`: null, âm, trùng, sai mã, inactive, outlier) khỏi luồng cấp phát |
| **BR07** | Kiểm tra tồn kho điểm bán cao | Nếu `current_stock >= requested_qty` -> `allocated_qty = 0` (`NO_ALLOCATION_HIGH_STOCK`) |
| **BR08** | Phân bổ Pro-Rata khi thiếu cung | Chia tỷ lệ `floor(Capped * R)` và phân bổ phần dư `+1` theo ưu tiên `Tier -> Region -> Unmet -> branch_id` |

---

## 4. Hướng Dẫn Chạy Lại Pipeline & Kiểm Thử (How to Run)

```powershell
# 1. Sinh dữ liệu tổng hợp mô phỏng (820 chi nhánh + edge cases)
python src/01_generate_synthetic_data.py

# 2. Chạy Automation Engine (Import -> Validate -> Allocate -> Export Excel & SQLite)
python src/02_posm_allocation_engine.py

# 3. Chạy bộ kiểm thử tự động 14 Test Cases (UAT & SQL Audit)
python src/03_run_test_cases.py
```

### Danh mục tệp kỹ thuật & báo cáo đầu ra
- **Scripts:** [01_generate_synthetic_data.py](src/01_generate_synthetic_data.py), [02_posm_allocation_engine.py](src/02_posm_allocation_engine.py), [03_run_test_cases.py](src/03_run_test_cases.py)
- **SQL:** [01_schema_and_setup.sql](sql/01_schema_and_setup.sql), [02_data_validation_checks.sql](sql/02_data_validation_checks.sql), [03_allocation_and_kpi_queries.sql](sql/03_allocation_and_kpi_queries.sql)
- **Outputs:**
  - [POSM_Allocation_Result_Report.xlsx](output/POSM_Allocation_Result_Report.xlsx) (Workbook 6 sheets hoàn chỉnh)
  - [allocation_result.csv](output/allocation_result.csv)
  - [exception_report.csv](output/exception_report.csv)
  - [kpi_benchmark_summary.json](output/kpi_benchmark_summary.json)
  - [posm_allocation.db](data/processed/posm_allocation.db)
