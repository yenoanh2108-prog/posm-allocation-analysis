# PHẦN 3: BUSINESS REQUIREMENTS DOCUMENT (BRD - ĐẶC TẢ YÊU CẦU NGHIỆP VỤ)

> **Mục đích tài liệu:** Chuyển hóa các vấn đề và mục tiêu kinh doanh ở Phần 1 & 2 thành hệ thống yêu cầu nghiệp vụ (Business Requirements), yêu cầu chức năng (Functional Requirements), quy tắc nghiệp vụ (Business Rules) và yêu cầu dữ liệu (Data Requirements) đủ rõ ràng để đội ngũ kỹ thuật/phân tích triển khai tự động hóa và kiểm thử.

---

## 1. Business Requirements (Yêu Cầu Nghiệp Vụ Cấp Cao)

| Mã BRQ | Yêu cầu nghiệp vụ | Liên kết Mục tiêu | Độ ưu tiên |
| :--- | :--- | :---: | :---: |
| **BRQ-01** | Hệ thống phải hỗ trợ nạp tập trung dữ liệu danh mục chi nhánh, danh mục POSM/tồn kho tổng và nhu cầu đăng ký từ >800 chi nhánh theo định dạng chuẩn. | OBJ-01 | Must-Have |
| **BRQ-02** | Hệ thống phải tự động kiểm tra tính hợp lệ và toàn vẹn của 100% bản ghi đầu vào trước khi tính toán phân bổ, cô lập mọi bản ghi lỗi sang báo cáo ngoại lệ. | OBJ-03, OBJ-04 | Must-Have |
| **BRQ-03** | Hệ thống phải tự động tính toán số lượng POSM phân bổ tuân thủ nghiêm ngặt quy tắc trạng thái hoạt động, khu vực (Region), phân hạng (Tier) và giới hạn tồn kho tổng. | OBJ-02 | Must-Have |
| **BRQ-04** | Hệ thống phải xuất đồng thời kết quả phân bổ chi tiết, báo cáo ngoại lệ kèm mã lý do và bảng tổng hợp chỉ số KPI để phục vụ rà soát và phê duyệt. | OBJ-01, OBJ-04 | Must-Have |
| **BRQ-05** | Hệ thống phải lưu vết lịch sử xử lý dữ liệu và cung cấp truy vấn SQL/bảng tổng hợp theo khu vực và vật phẩm để phục vụ kiểm toán (Audit). | OBJ-02 | Should-Have |

---

## 2. Functional Requirements (Yêu Cầu Chức Năng)

| Mã FR | Tên chức năng | Mô tả chi tiết chức năng hệ thống cần đáp ứng | BRQ liên quan |
| :--- | :--- | :--- | :---: |
| **FR-01** | **Import dữ liệu đầu vào** | Đọc dữ liệu từ các file CSV/Excel chuẩn (`branches_master`, `posm_catalog_supply`, `branch_posm_requests`) và nạp vào cơ sở dữ liệu staging (SQLite). Kiểm tra sự tồn tại của các cột bắt buộc (schema check). | BRQ-01 |
| **FR-02** | **Kiểm tra tính duy nhất & hợp lệ chi nhánh** | Kiểm tra mã `branch_id` không rỗng, đúng định dạng, không trùng lặp trong danh mục chi nhánh, tồn tại trong `branches_master` và có `is_active = 1`. | BRQ-02 |
| **FR-03** | **Kiểm tra tính hợp lệ nhu cầu & tồn kho** | Phát hiện bản ghi trùng lặp yêu cầu (`branch_id + posm_id`), giá trị âm (`requested_qty < 0` hoặc `current_stock < 0`), giá trị null/sai kiểu số, `posm_id` không tồn tại hoặc nhu cầu bất thường (outlier). | BRQ-02 |
| **FR-04** | **Áp dụng định mức theo Tier & Khu vực** | Tính nhu cầu ròng (`Net Demand = max(0, requested_qty - current_stock)`), áp dụng hạn mức trần (`Max Quota`) theo `Tier` của chi nhánh (`Tier 1`, `Tier 2`, `Tier 3`) và gắn thông tin khu vực (`Region`) để tổng hợp/ưu tiên. | BRQ-03 |
| **FR-05** | **Cân đối ràng buộc tồn kho tổng** | So sánh tổng nhu cầu sau trần với `available_qty` tại kho tổng cho từng `posm_id`. Nếu đủ cung -> cấp 100% nhu cầu hợp lệ. Nếu thiếu cung -> kích hoạt phân bổ theo tỷ lệ (Pro-Rata) kết hợp ưu tiên theo Tier & Region trọng điểm, đảm bảo `SUM(allocated_qty) <= available_qty`. | BRQ-03 |
| **FR-06** | **Phân tách & xuất Exception Report** | Mọi bản ghi vi phạm điều kiện validation hoặc trường hợp đặc biệt (chi nhánh ngừng hoạt động, tồn kho vượt định mức, bị cắt giảm vượt trần) phải được ghi vào `Exception Report` kèm `error_code`, `severity` và `recommended_action`. | BRQ-02, BRQ-04 |
| **FR-07** | **Xuất báo cáo Excel & Dashboard KPI** | Tự động tạo file Excel tổng hợp nhiều sheet (`Executive_Dashboard`, `Allocation_Result`, `Exception_Report`, `Regional_Summary`, `Stock_Balance`, `Before_After_KPI`) và lưu bảng kết quả vào SQLite DB. | BRQ-04, BRQ-05 |

---

## 3. Non-Functional Requirements (Yêu Cầu Phi Chức Năng)

| Mã NFR | Nhóm yêu cầu | Chỉ tiêu yêu cầu |
| :--- | :--- | :--- |
| **NFR-01** | **Performance (Hiệu năng)** | Thời gian chạy toàn bộ pipeline xử lý & xuất báo cáo cho ≥ 3.200 dòng (820 chi nhánh × 4 POSM) phải **≤ 30 giây** trên máy tính văn phòng tiêu chuẩn. |
| **NFR-02** | **Reproducibility (Khả năng tái lập)** | Cùng một bộ dữ liệu đầu vào và bộ cấu hình quy tắc phải cho ra kết quả phân bổ **giống nhau 100%** ở mọi lần chạy (deterministic tie-breaking). |
| **NFR-03** | **Auditability & Traceability (Truy vết)** | Mọi quyết định phân bổ (`allocated_qty`) hoặc loại bỏ đều phải có `allocation_status` và `reason_code` giải thích rõ ràng, truy xuất được qua SQL. |
| **NFR-04** | **Maintainability (Khả năng bảo trì)** | Các tham số như `Max Quota theo Tier`, ngưỡng outlier, trọng số khu vực và tồn kho tổng phải được tách ở bảng cấu hình/dữ liệu đầu vào, không hard-code cứng trong logic tính toán. |

---

## 4. Business Rules (Hệ Thống Quy Tắc Nghiệp Vụ)

Đây là phần cốt lõi chuyển hóa chính sách vận hành thành logic có thể kiểm chứng bằng SQL/Python.

### 4.1. Bảng Quy Tắc Nghiệp Vụ Chính (BR01 – BR06 & Quy Tắc Mở Rộng)

| Rule ID | Tên quy tắc | Mô tả Logic Nghiệp Vụ (Business Logic) | Xử lý khi vi phạm / Điều kiện rẽ nhánh |
| :---: | :--- | :--- | :--- |
| **BR01** | **Unique Branch ID** | Mỗi chi nhánh trong danh mục `branches_master` phải có một mã định danh duy nhất (`branch_id` không NULL, đúng pattern `^PGD\d{3}$`, không trùng lặp). Trong bảng yêu cầu, mỗi cặp `(branch_id, posm_id)` chỉ được xuất hiện 1 lần hợp lệ trong cùng đợt phân bổ. | - Nếu `branch_id` bị NULL, sai định dạng, không tồn tại trong master, hoặc trùng lặp ở master/request -> Đánh dấu lỗi `ERR_INVALID_BRANCH_ID` / `ERR_DUPLICATE_RECORD` và chuyển vào **Exception Report** (không đưa vào phân bổ tự động). |
| **BR02** | **Active Branch Status** | Chỉ các chi nhánh đang ở trạng thái hoạt động (`is_active = 1`) mới đủ điều kiện tham gia phân bổ POSM. | - Nếu chi nhánh có `is_active = 0` nhưng vẫn phát sinh dòng yêu cầu -> Không cấp phát (`allocated_qty = 0`), gắn mã `ERR_INACTIVE_BRANCH` và đưa vào **Exception Report**. |
| **BR03** | **Region-based Allocation & Balance** | Mọi bản ghi phân bổ phải thuộc một khu vực hợp lệ (`Miền Bắc`, `Miền Trung`, `Miền Nam`). Khi tổng cầu vượt nguồn cung kho tổng, phân bổ phần dư làm tròn (remainder) ưu tiên theo thứ tự trọng điểm khu vực/Tier và báo cáo tổng hợp bắt buộc bóc tách theo từng `Region` để Regional Manager kiểm soát tỷ lệ đáp ứng. | - Nếu `region` rỗng hoặc ngoài danh mục chuẩn -> Chuyển vào **Exception Report** (`ERR_INVALID_MASTER_DATA`).<br>- Báo cáo kết quả phải hiển thị tỷ lệ đáp ứng (`Fulfillment Rate %`) theo từng Region. |
| **BR04** | **Tier-based POSM Quantity** | Số lượng POSM tối đa một chi nhánh được nhận trong một đợt phụ thuộc trực tiếp vào `tier` của chi nhánh (`Tier 1`: quy mô lớn, `Tier 2`: vừa, `Tier 3`: nhỏ) và loại vật phẩm (`posm_id`). Cụ thể:<br>- **Nhu cầu ròng:** `Net_Demand = max(0, requested_qty - current_stock)`<br>- **Áp trần theo Tier:** `Capped_Demand = min(Net_Demand, Max_Quota[posm_id, tier])` | - Nếu `requested_qty > Max_Quota` -> Hệ thống tự động cắt giảm về mức `Max_Quota` (hoặc gắn cảnh báo nếu vượt ngưỡng bất thường/Outlier `ERR_EXTREME_OUTLIER` để đưa vào Exception Report trước).<br>- Dòng bị cắt giảm theo trần ghi nhận trạng thái `ADJUSTED_OVER_QUOTA`. |
| **BR05** | **Warehouse Stock Cap Constraint** | Tổng số lượng phân bổ của tất cả chi nhánh cho mỗi loại `posm_id` **không được vượt quá** tồn kho khả dụng tại kho trung tâm:<br>`SUM(allocated_qty for posm_id) <= available_qty[posm_id]`. | - **Nếu `SUM(Capped_Demand) <= available_qty`:** Cấp 100% `Capped_Demand` (`VALID_FULL`).<br>- **Nếu `SUM(Capped_Demand) > available_qty`:** Kích hoạt **BR08 (Pro-Rata Allocation)** theo tỷ lệ `R = available_qty / SUM(Capped_Demand)` và làm tròn xuống `floor(Capped_Demand * R)`. |
| **BR06** | **Invalid Data to Exception Report** | Mọi bản ghi đầu vào có dữ liệu không hợp lệ (thiếu trường bắt buộc, giá trị âm `requested_qty < 0` hoặc `current_stock < 0`, `posm_id` không tồn tại, trùng lặp bản ghi, sai `branch_id`, chi nhánh `inactive`, hoặc outlier cực đoan `requested_qty > 3 * Max_Quota`) phải được cô lập hoàn toàn khỏi luồng tính toán chính và xuất ra **Exception Report** kèm mã lỗi, mô tả và hướng xử lý. | - Tuyệt đối không tự ý sửa số liệu âm thành 0 hay đoán mã chi nhánh bị thiếu.<br>- Ghi nhận đầy đủ vào `Exception_Report` với `allocated_qty = 0` và `review_status = 'PENDING_REVIEW'`. |
| **BR07** | **Zero Net Demand / High Stock Check** *(Hỗ trợ BR04)* | Nếu chi nhánh có tồn kho tại điểm bán đã đủ hoặc vượt nhu cầu (`current_stock >= requested_qty` hoặc `current_stock >= Max_Quota`), chi nhánh không phát sinh nhu cầu cấp thêm (`allocated_qty = 0`). | - Ghi nhận trạng thái `NO_ALLOCATION_HIGH_STOCK` (hoặc đưa vào danh sách theo dõi tồn kho cao tại điểm bán nếu `current_stock > Max_Quota`) để tránh tồn đọng POSM tại chi nhánh. |
| **BR08** | **Pro-Rata & Priority Remainder Rule** *(Chi tiết hóa BR03 + BR04 + BR05)* | Khi thiếu tồn kho tổng (`SUM(Capped_Demand) > available_qty`), sau khi cấp phần nguyên `floor(Capped_Demand * R)`, phần dư `Remaining = available_qty - SUM(floor)` sẽ được phân bổ mỗi chi nhánh `+1` đơn vị (không vượt quá `Capped_Demand`) theo thứ tự ưu tiên:<br>1. `Tier` cao hơn (`Tier 1` -> `Tier 2` -> `Tier 3`)<br>2. Khu vực trọng điểm (`Miền Bắc` -> `Miền Nam` -> `Miền Trung` — theo tỷ trọng mạng lưới) hoặc nhu cầu thiếu hụt lớn hơn<br>3. `branch_id` tăng dần (đảm bảo tính tất định - deterministic). | - Đảm bảo sử dụng tối đa tồn kho khả dụng khi thiếu hàng mà vẫn tuân thủ 100% **BR05** (`SUM(allocated_qty) <= available_qty`). |

### 4.2. Bảng Định Mức POSM Theo Tier (Tier Quota Matrix - Dữ Liệu Tham Chiếu BR04)

| Mã POSM | Tên vật phẩm | Đơn vị | Đơn giá (VNĐ) | Tier 1 (Lớn) | Tier 2 (Vừa) | Tier 3 (Nhỏ) | Ngưỡng Outlier (`> 3×Max`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `POSM_STANDEE` | Standee cuốn 0.8x2m (Khung nhôm) | Cái | 150,000 | **2** | **2** | **1** | > 6 cái |
| `POSM_POSTER` | Bộ Poster A3 / Khung tranh quầy | Bộ | 80,000 | **4** | **3** | **2** | > 12 bộ |
| `POSM_FLYER_PACK` | Tờ rơi gói 500 tờ | Pack | 65,000 | **5** | **3** | **2** | > 15 pack |
| `POSM_DANGLER` | Dangler / Biển vẫy quầy giao dịch | Cái | 35,000 | **3** | **2** | **1** | > 9 cái |

---

## 5. Data Requirements (Yêu Cầu Dữ Liệu & Data Dictionary)

### 5.1. Yêu cầu dữ liệu đầu vào (Input Tables)

#### Bảng 1: `branches_master` (Danh mục Chi nhánh)
| Tên cột | Kiểu dữ liệu | Bắt buộc | Ràng buộc (Constraints) | Mô tả |
| :--- | :--- | :---: | :--- | :--- |
| `branch_id` | VARCHAR(10) | Có | Primary Key, Unique, Pattern `PGDxxx` | Mã định danh duy nhất của chi nhánh (BR01) |
| `branch_name` | VARCHAR(100) | Có | Not Null | Tên chi nhánh / Phòng giao dịch |
| `region` | VARCHAR(30) | Có | Enum: `Miền Bắc`, `Miền Trung`, `Miền Nam` | Khu vực quản lý (BR03) |
| `tier` | VARCHAR(10) | Có | Enum: `Tier 1`, `Tier 2`, `Tier 3` | Phân hạng quy mô chi nhánh (BR04) |
| `branch_type` | VARCHAR(50) | Không | `Mặt tiền phố lớn` / `Ngõ / Hẻm` / `Hub trung tâm` | Loại hình mặt bằng |
| `is_active` | INTEGER | Có | `1` (Hoạt động) hoặc `0` (Ngừng hoạt động) | Trạng thái hoạt động (BR02) |

#### Bảng 2: `posm_catalog_supply` (Danh mục POSM & Tồn kho Tổng)
| Tên cột | Kiểu dữ liệu | Bắt buộc | Ràng buộc | Mô tả |
| :--- | :--- | :---: | :--- | :--- |
| `posm_id` | VARCHAR(30) | Có | Primary Key, Unique | Mã vật phẩm POSM |
| `posm_name` | VARCHAR(100) | Có | Not Null | Tên vật phẩm |
| `unit` | VARCHAR(20) | Có | Not Null | Đơn vị tính (`Cái`, `Bộ`, `Pack`) |
| `unit_cost` | INTEGER | Có | `>= 0` | Đơn giá ước tính (VNĐ) |
| `quota_tier1` | INTEGER | Có | `>= 0` | Định mức tối đa cho Tier 1 (BR04) |
| `quota_tier2` | INTEGER | Có | `>= 0` | Định mức tối đa cho Tier 2 (BR04) |
| `quota_tier3` | INTEGER | Có | `>= 0` | Định mức tối đa cho Tier 3 (BR04) |
| `available_qty` | INTEGER | Có | `>= 0` | Tổng tồn kho khả dụng tại kho trung tâm (BR05) |
| `delivery_batch` | VARCHAR(30) | Có | Not Null | Mã đợt phân bổ (VD: `Batch_2026_Q4`) |

#### Bảng 3: `branch_posm_requests` (Đăng ký nhu cầu & Tồn kho tại chi nhánh)
| Tên cột | Kiểu dữ liệu | Bắt buộc | Ràng buộc | Mô tả |
| :--- | :--- | :---: | :--- | :--- |
| `request_id` | VARCHAR(20) | Có | Not Null | Mã bản ghi yêu cầu |
| `branch_id` | VARCHAR(10) | Có | Foreign Key -> `branches_master.branch_id` | Mã chi nhánh đăng ký |
| `posm_id` | VARCHAR(30) | Có | Foreign Key -> `posm_catalog_supply.posm_id` | Mã vật phẩm POSM |
| `requested_qty` | NUMERIC | Có | Số nguyên `>= 0` (lỗi nếu âm/null/outlier) | Số lượng chi nhánh đăng ký |
| `current_stock` | NUMERIC | Có | Số nguyên `>= 0` (lỗi nếu âm/null) | Tồn kho thực tế tại chi nhánh |
| `request_date` | DATE | Có | `YYYY-MM-DD` | Ngày gửi đăng ký |

### 5.2. Yêu cầu dữ liệu đầu ra (Output Schemas)
1. **`allocation_result`:** Chứa các bản ghi hợp lệ đã qua bước Validation (`BR01`, `BR02`, `BR06`), gồm: `request_id`, `branch_id`, `branch_name`, `region`, `tier`, `posm_id`, `requested_qty`, `current_stock`, `net_demand`, `max_quota`, `capped_demand`, `allocated_qty`, `allocation_status`, `reason_code`, `total_cost`.
2. **`exception_report`:** Chứa toàn bộ bản ghi không hợp lệ hoặc cần rà soát đặc biệt, gồm: `exception_id`, `source_table`, `request_id`, `branch_id`, `posm_id`, `requested_qty`, `current_stock`, `error_code`, `rule_violated`, `severity`, `error_description`, `recommended_action`, `review_status`.

---

## 6. Requirements Traceability Matrix (RTM - Ma Trận Truy Vết Yêu Cầu)

| Business Objective | BRQ | Functional Req | Business Rule | Use Case | Test Case (Dự kiến) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| OBJ-01 (Giảm ≥50% thời gian) | BRQ-01, BRQ-04 | FR-01, FR-07 | - | UC-01, UC-04 | TC-01, TC-14 |
| OBJ-03 (100% Validation Coverage) | BRQ-02 | FR-02, FR-03 | BR01, BR02, BR06 | UC-02 | TC-02, TC-03, TC-04, TC-05, TC-06, TC-07 |
| OBJ-02 (100% Rule Compliance) | BRQ-03, BRQ-05 | FR-04, FR-05 | BR03, BR04, BR05, BR07, BR08 | UC-03 | TC-08, TC-09, TC-10, TC-11, TC-12 |
| OBJ-04 (Exception Identification) | BRQ-02, BRQ-04 | FR-06, FR-07 | BR06 | UC-02, UC-04, UC-05 | TC-02..TC-07, TC-13 |
