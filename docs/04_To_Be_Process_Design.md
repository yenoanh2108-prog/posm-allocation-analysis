# PHẦN 4: TO-BE PROCESS DESIGN (THIẾT KẾ QUY TRÌNH ĐỀ XUẤT)

> **Lưu ý:** Đây là thiết kế quy trình đề xuất (**To-Be Process Design**) ở mức giải pháp nghiệp vụ và prototype tự động hóa phục vụ phân tích hiệu quả cải tiến, không phải hệ thống production đã triển khai thực tế.

---

## 1. Tổng Quan Quy Trình Đề Xuất (To-Be Overview)

Quy trình **TO-BE** thay thế toàn bộ các thao tác copy-paste, lọc tay và cân đối cảm tính trên Excel bằng một **Pipeline xử lý tự động hóa (Python + SQL)** gồm **5 giai đoạn khép kín**:

1. **Import dữ liệu chi nhánh và POSM:** Nạp đồng bộ danh mục chi nhánh, danh mục POSM/tồn kho tổng và file đăng ký nhu cầu vào hệ thống staging.
2. **Validate dữ liệu và phát hiện lỗi:** Kiểm tra tự động 100% bản ghi theo các quy tắc `BR01`, `BR02`, `BR06`; tách ngay bản ghi lỗi ra luồng Exception.
3. **Apply Business Rules và Allocation Logic:** Với tập dữ liệu sạch, tính `Net Demand`, áp trần theo `Tier` (`BR04`), gắn trọng số `Region` (`BR03`) và cân đối ràng buộc tồn kho tổng (`BR05`, `BR08`).
4. **Generate Allocation Result & Exception Report:** Tự động xuất file Excel đa sheet chuẩn hóa và lưu kết quả vào SQLite Database.
5. **Review và xác nhận kết quả phân bổ:** Chuyên viên Trade Marketing chỉ tập trung rà soát `Exception Report` (thay vì rà 3.280 dòng), trình Quản lý phê duyệt và ban hành lệnh xuất kho.

---

## 2. To-Be Process Flow (Lưu Đồ Quy Trình Đề Xuất - Swimlane Logic)

```mermaid
flowchart TD
    subgraph Input [1. Import Dữ Liệu]
        A1([Bắt đầu đợt phân bổ]) --> A2[Import dữ liệu chuẩn:<br/>- branches_master<br/>- posm_catalog_supply<br/>- branch_posm_requests]
    end

    subgraph Validate [2. Data Validation - Tự động]
        A2 --> B1[Kiểm tra Schema & Khóa chính<br/>BR01: Unique branch_id]
        B1 --> B2[Kiểm tra Trạng thái & Giá trị<br/>BR02: Active Branch<br/>BR06: Null, Âm, Duplicate, Outlier]
        B2 --> B3{Bản ghi<br/>hợp lệ?}
    end

    subgraph ExceptionFlow [Luồng Ngoại Lệ]
        B3 -- Không --> E1[Gắn Error Code & Rule Violated<br/>Gán allocated_qty = 0]
        E1 --> E2[Đưa vào Exception Report]
    end

    subgraph AllocationEngine [3. Allocation Engine - Tự động]
        B3 -- Có --> C1[Tính Net Demand = max 0, req - stock]
        C1 --> C2[BR04: Áp trần Max Quota theo Tier]
        C2 --> C3[Nhóm theo posm_id & kiểm tra BR05<br/>SUM Capped_Demand <= Available_Qty?]
        C3 -- Đủ cung --> C4[Cấp 100% Capped_Demand<br/>Status: VALID_FULL / ADJUSTED_OVER_QUOTA]
        C3 -- Thiếu cung --> C5[BR08 + BR03: Tính tỷ lệ Pro-Rata<br/>& phân bổ phần dư theo Tier + Region]
    end

    subgraph OutputReview [4 & 5. Generate Report & Human Review]
        C4 --> D1[4. Generate Allocation Result,<br/>Exception Report & KPI Dashboard]
        C5 --> D1
        E2 --> D1
        D1 --> D2[5. Trade MKT Specialist rà soát<br/>Exception Report & đối chiếu vùng]
        D2 --> D3{Cần bổ sung/sửa<br/>dữ liệu ngoại lệ?}
        D3 -- Có sửa input --> A2
        D3 -- Chốt đợt --> D4[Trade MKT Manager phê duyệt<br/>& gửi Warehouse xuất kho]
        D4 --> End([Kết thúc quy trình])
    end

    style E2 fill:#fff0f0,stroke:#d9534f
    style C5 fill:#eef6ff,stroke:#0275d8
    style D1 fill:#eefbee,stroke:#5cb85c
```

---

## 3. Use Case Diagram (Sơ Đồ Ca Sử Dụng)

```mermaid
flowchart LR
    TMS([Trade Marketing<br/>Specialist])
    TMM([Trade Marketing<br/>Manager])
    WH([Warehouse / Data<br/>Sources])

    subgraph System [POSM Allocation Automation System]
        UC01(UC-01: Import Branch &<br/>POSM Input Data)
        UC02(UC-02: Validate Input Data &<br/>Detect Exceptions)
        UC03(UC-03: Execute Rule-Based<br/>POSM Allocation)
        UC04(UC-04: Generate Allocation &<br/>Exception Reports)
        UC05(UC-05: Review Exceptions &<br/>Approve Final Allocation)
    end

    WH --> UC01
    TMS --> UC01
    TMS --> UC02
    TMS --> UC03
    TMS --> UC04
    TMS --> UC05
    TMM --> UC05
    UC02 -.->|include| UC04
    UC03 -.->|include| UC04
```

---

## 4. Use Case Descriptions (Đặc Tả Chi Tiết Các Use Case)

### UC-01: Import Branch & POSM Input Data
| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Use Case ID** | `UC-01` |
| **Tên Use Case** | Import dữ liệu chi nhánh, danh mục POSM và nhu cầu đăng ký |
| **Primary Actor** | Trade Marketing Specialist |
| **Supporting Actor** | Branch / Regional Data Source, Central Warehouse Data Source |
| **Pre-conditions** | Các file đầu vào (`branches_master`, `posm_catalog_supply`, `branch_posm_requests`) đã được đặt đúng thư mục chuẩn và tuân thủ cấu trúc cột quy định. |
| **Trigger** | Chuyên viên Trade Marketing khởi chạy quy trình phân bổ cho đợt chiến dịch mới. |
| **Main Flow** | 1. Người dùng chạy module nạp dữ liệu.<br>2. Hệ thống đọc 3 bảng dữ liệu nguồn từ CSV/Excel.<br>3. Hệ thống kiểm tra sự hiện diện của các cột bắt buộc (Schema Check).<br>4. Hệ thống nạp dữ liệu thô vào bảng staging trong SQLite Database và ghi nhận tổng số bản ghi đầu vào. |
| **Alternative / Exception Flow** | **A1 (Thiếu file hoặc sai tên cột bắt buộc):** Hệ thống dừng quy trình ngay lập tức, thông báo rõ tên file hoặc danh sách cột bị thiếu để người dùng bổ sung. |
| **Post-conditions** | Toàn bộ dữ liệu thô được nạp thành công vào bộ nhớ xử lý và database staging, sẵn sàng cho `UC-02`. |

---

### UC-02: Validate Input Data & Detect Exceptions
| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Use Case ID** | `UC-02` |
| **Tên Use Case** | Kiểm tra tính hợp lệ dữ liệu và phát hiện ngoại lệ (`BR01`, `BR02`, `BR06`) |
| **Primary Actor** | Trade Marketing Specialist (Kích hoạt) / Automation Engine (Thực thi) |
| **Pre-conditions** | `UC-01` hoàn thành thành công. |
| **Trigger** | Hệ thống tự động chuyển sang bước kiểm tra ngay sau khi Import. |
| **Main Flow** | 1. **Kiểm tra Master Chi nhánh (`BR01`):** Kiểm tra `branch_id` không rỗng, khớp định dạng `PGDxxx`, không trùng lặp trong `branches_master`, `region` và `tier` hợp lệ.<br>2. **Kiểm tra Trùng lặp Request (`BR01`/`BR06`):** Phát hiện các dòng trùng cặp `(branch_id, posm_id)` hoặc trùng `request_id`. Với dòng trùng y hệt, giữ 1 bản ghi gốc hợp lệ (nếu sạch) hoặc gắn cờ duplicate cho bản ghi dư vào Exception Report.<br>3. **Kiểm tra Khóa ngoại (`BR01`):** Kiểm tra `branch_id` và `posm_id` trong bảng request có tồn tại trong danh mục chuẩn hay không.<br>4. **Kiểm tra Trạng thái Hoạt động (`BR02`):** Đối chiếu `is_active = 1`. Các chi nhánh `is_active = 0` bị loại khỏi luồng cấp phát.<br>5. **Kiểm tra Miền giá trị (`BR06`):** Kiểm tra `requested_qty` và `current_stock` không NULL, là số nguyên không âm (`>= 0`), và kiểm tra ngưỡng outlier (`requested_qty > 3 * Max_Quota`).<br>6. **Phân luồng:** Chia dữ liệu thành `Clean_Valid_Requests` và `Exception_Records`. |
| **Alternative / Exception Flow** | **E1 (Phát hiện vi phạm bất kỳ quy tắc nào):** Hệ thống gắn mã lỗi (`ERR-01` đến `ERR-07`), mô tả chi tiết, quy tắc vi phạm (`BR01`/`BR02`/`BR06`) và đưa vào `Exception_Report`. |
| **Post-conditions** | 100% bản ghi đầu vào được kiểm tra; tập `Clean_Valid_Requests` sạch hoàn toàn để chuyển sang `UC-03`. |

---

### UC-03: Execute Rule-Based POSM Allocation
| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Use Case ID** | `UC-03` |
| **Tên Use Case** | Thực thi tính toán phân bổ POSM theo Business Rules (`BR03`, `BR04`, `BR05`, `BR07`, `BR08`) |
| **Primary Actor** | Trade Marketing Specialist (Kích hoạt) / Automation Engine (Thực thi) |
| **Pre-conditions** | `UC-02` đã hoàn tất phân tách tập dữ liệu sạch `Clean_Valid_Requests`. |
| **Trigger** | Tập dữ liệu hợp lệ sẵn sàng cho tính toán. |
| **Main Flow** | 1. Ghép thông tin `region`, `tier` từ `branches_master` và `quota_tier1..3`, `available_qty`, `unit_cost` từ `posm_catalog_supply`.<br>2. Tính nhu cầu ròng cho từng dòng: `net_demand = max(0, requested_qty - current_stock)`.<br>3. Áp dụng trần định mức theo Tier (`BR04`): `capped_demand = min(net_demand, max_quota)`.<br>4. Nếu `capped_demand == 0`, gán `allocated_qty = 0` và status `NO_ALLOCATION_HIGH_STOCK` (`BR07`).<br>5. Với từng `posm_id`, tính `total_capped_demand = SUM(capped_demand)`.<br>6. So sánh với `available_qty` (`BR05`):<br>   - Nếu `total_capped_demand <= available_qty`: gán `allocated_qty = capped_demand`.<br>   - Nếu `total_capped_demand > available_qty`: áp dụng Pro-Rata (`BR08`) tính `R = available_qty / total_capped_demand`, gán `floor(capped_demand * R)`, sau đó phân bổ phần dư theo thứ tự ưu tiên `Tier -> Region -> Net_Demand -> branch_id`.<br>7. Gắn `allocation_status`, `reason_code` và tính `total_cost = allocated_qty * unit_cost`. |
| **Alternative / Exception Flow** | **A1 (Chi nhánh yêu cầu vượt trần Tier `net_demand > max_quota`):** Hệ thống vẫn cấp theo `capped_demand` nhưng gắn trạng thái `ADJUSTED_OVER_QUOTA` để minh bạch lý do cắt giảm cho chi nhánh.<br>**A2 (Tồn kho tổng bằng 0):** Toàn bộ `allocated_qty = 0`, trạng thái `OUT_OF_STOCK`. |
| **Post-conditions** | Mọi bản ghi hợp lệ đều có số lượng phân bổ xác định; `SUM(allocated_qty) <= available_qty` được đảm bảo 100%. |

---

### UC-04: Generate Allocation & Exception Reports
| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Use Case ID** | `UC-04` |
| **Tên Use Case** | Tạo báo cáo kết quả phân bổ, báo cáo ngoại lệ và dashboard KPI |
| **Primary Actor** | Trade Marketing Specialist |
| **Pre-conditions** | `UC-02` và `UC-03` đã hoàn thành. |
| **Trigger** | Hệ thống hoàn tất tính toán phân bổ. |
| **Main Flow** | 1. Lưu các bảng kết quả (`allocation_result`, `exception_report`, `kpi_summary`) vào SQLite database.<br>2. Xuất dữ liệu CSV chuẩn hóa (`allocation_result.csv`, `exception_report.csv`).<br>3. Tạo workbook Excel `POSM_Allocation_Result_Report.xlsx` với định dạng chuyên nghiệp gồm 6 sheet: `Executive_Dashboard`, `Allocation_Result`, `Exception_Report`, `Regional_Summary`, `Stock_Balance`, `Before_After_KPI`.<br>4. Ghi nhận thời gian xử lý tự động (`execution_time_sec`) và các chỉ số kiểm tra tuân thủ quy tắc. |
| **Post-conditions** | Bộ báo cáo hoàn chỉnh sẵn sàng cho bước rà soát và phê duyệt (`UC-05`). |

---

### UC-05: Review Exceptions & Approve Final Allocation
| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Use Case ID** | `UC-05` |
| **Tên Use Case** | Rà soát báo cáo ngoại lệ và phê duyệt kết quả phân bổ cuối cùng |
| **Primary Actor** | Trade Marketing Specialist, Trade Marketing Manager |
| **Pre-conditions** | `UC-04` đã xuất báo cáo thành công. |
| **Trigger** | Chuyên viên mở file `POSM_Allocation_Result_Report.xlsx`. |
| **Main Flow** | 1. Trade Marketing Specialist kiểm tra sheet `Executive_Dashboard` và `Stock_Balance` để xác nhận tổng xuất kho hợp lệ.<br>2. Specialist mở sheet `Exception_Report`, lọc theo mức độ ưu tiên (`High` / `Medium` / `Low`) để liên hệ chi nhánh xác nhận lại các lỗi nhập liệu (nếu cần bổ sung vào đợt chạy lại hoặc đợt bổ sung sau).<br>3. Trade Marketing Manager xem xét tổng ngân sách, tỷ lệ đáp ứng theo Region và phê duyệt bảng phân bổ chính thức.<br>4. Gửi sheet `Allocation_Result` đã duyệt cho Warehouse Coordinator thực hiện xuất kho. |
| **Alternative / Exception Flow** | **A1 (Cần cập nhật ngay các bản ghi lỗi nghiêm trọng):** Specialist yêu cầu chi nhánh gửi lại số đúng, cập nhật file input và chạy lại pipeline (mất thêm <10 giây) trước khi chốt phê duyệt. |
| **Post-conditions** | Lệnh phân bổ POSM được phê duyệt chính thức và sẵn sàng triển khai giao vận. |

---

## 5. Exception Handling Design (Thiết Kế Xử Lý Ngoại Lệ)

Mọi ngoại lệ đều được phân loại rõ ràng để chuyên viên không phải tự phỏng đoán cách xử lý:

| Error Code | Tên ngoại lệ | Quy tắc liên quan | Mức độ (Severity) | Hành động tự động của Hệ thống | Hành động đề xuất cho BA / Ops (Recommended Action) |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **ERR-01** | `Missing / Invalid Branch ID` | BR01, BR06 | **Critical** | Loại khỏi luồng phân bổ (`allocated_qty = 0`), đẩy vào `Exception_Report` | Đối soát lại với danh sách chi nhánh gửi lên để bổ sung đúng mã `PGDxxx`. |
| **ERR-02** | `Duplicate Branch / Request` | BR01, BR06 | **High** | Giữ bản ghi hợp lệ đầu tiên (nếu là trùng lặp request), đẩy bản ghi trùng vào `Exception_Report` | Xác nhận với chi nhánh hoặc vùng để tránh gửi trùng đơn hàng. |
| **ERR-03** | `Inactive Branch Request` | BR02, BR06 | **High** | Chặn cấp phát (`allocated_qty = 0`), đẩy vào `Exception_Report` | Kiểm tra với Bộ phận Vận hành xem PGD đã đóng cửa hay chưa cập nhật trạng thái mở lại. |
| **ERR-04** | `Negative or Null Quantity` | BR06 | **Critical** | Không tính toán, đẩy vào `Exception_Report` | Liên hệ PGD nhập lại số lượng `requested_qty` và `current_stock` không âm (`>= 0`). |
| **ERR-05** | `Unknown POSM / Invalid Master` | BR01, BR03, BR06 | **Critical** | Không tính toán, đẩy vào `Exception_Report` | Kiểm tra mã `posm_id` hoặc thông tin `region`/`tier` bị sai lệch so với danh mục chuẩn. |
| **ERR-06** | `Extreme Quantity Outlier` | BR04, BR06 | **Medium** | Tạm giữ ở `Exception_Report` (khi `requested_qty > 3 × Max_Quota`) để tránh sai lệch thống kê | Xác minh với PGD xem có phải lỗi gõ nhầm (ví dụ: 25 thay vì 2) hoặc sự kiện khai trương đặc biệt cần Manager duyệt riêng. |
| **ERR-07** | `Over Quota (Auto-Capped)` *(Warning)* | BR04 | **Info / Low** | **Vẫn phân bổ** nhưng cắt giảm về mức `Max_Quota` của Tier, ghi status `ADJUSTED_OVER_QUOTA` | Thông báo lại chi nhánh về định mức trần áp dụng theo Tier trong đợt chiến dịch. |
