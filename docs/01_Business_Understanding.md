# PHẦN 1: BUSINESS UNDERSTANDING (THẤU HIỂU NGHIỆP VỤ)

> **Lưu ý minh bạch dữ liệu (Simulation Disclaimer):** Toàn bộ số liệu, kịch bản chi nhánh (~820 điểm giao dịch) và quy trình trong tài liệu này được xây dựng dựa trên **dữ liệu tổng hợp mô phỏng (Synthetic Data)** phục vụ mục đích phân tích nghiệp vụ và cải tiến quy trình (Business Process Improvement & Automation). Tài liệu **không sử dụng và không phản ánh số liệu nội bộ thực tế** của bất kỳ doanh nghiệp nào.

---

## 1. Thông Tin Dự Án (Project Charter Summary)

| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Tên dự án** | **POSM Allocation Analysis** — Phân tích & Tự động hóa Quy trình Phân bổ Vật phẩm Quảng cáo (POSM) |
| **Định hướng giải pháp** | Business Process Improvement & Automation (Cải tiến quy trình nghiệp vụ kết hợp tự động hóa) |
| **Vai trò thực hiện** | IT Business Analyst (IT BA) |
| **Bối cảnh mô phỏng** | Mạng lưới bán lẻ / tài chính tiêu dùng quy mô **> 800 chi nhánh** (mô phỏng **820 chi nhánh/PGD** trên 3 miền Bắc – Trung – Nam) |
| **Công cụ đề xuất** | Python (Pandas, OpenPyXL), SQL (SQLite), Excel Dashboard chuẩn hóa |
| **KPI trọng tâm (Primary KPI)** | Giảm **ít nhất 50%** thời gian xử lý cho một đợt phân bổ POSM |

---

## 2. Problem Statement (Phát Biểu Vấn Đề)

### 2.1. Bối cảnh nghiệp vụ (Context)
Trong các chiến dịch Trade Marketing định kỳ hoặc ra mắt sản phẩm mới, bộ phận Trade Marketing và Vận hành (Operations) cần phân bổ các vật phẩm quảng cáo tại điểm bán (**POSM** — *Point of Sale Materials* như Standee, Poster, Tờ rơi, Dangler) tới mạng lưới hơn **800 chi nhánh** trên toàn quốc.

### 2.2. Mô tả vấn đề (Problem Description)
Hiện tại, quy trình phân bổ POSM đang phụ thuộc hoàn toàn vào **nhiều file Excel rời rạc và thao tác thủ công** (tổng hợp qua email/chat, sử dụng `VLOOKUP`/`SUMIFS`, lọc tay và sao chép thủ công):
- **Who (Ai bị ảnh hưởng):** Chuyên viên Trade Marketing, Điều phối Kho trung tâm, Quản lý Vùng (Regional Manager) và hơn 800 Trưởng chi nhánh.
- **What (Vấn đề gì xảy ra):** Mất nhiều thời gian tổng hợp dữ liệu từ các chi nhánh, kiểm tra thủ công điều kiện hợp lệ (mã chi nhánh, trạng thái hoạt động, định mức theo hạng chi nhánh, giới hạn tồn kho), và xử lý các trường hợp ngoại lệ (dữ liệu thiếu, trùng lặp, số âm, đăng ký vượt định mức).
- **When / Where (Khi nào & ở đâu):** Xảy ra lặp lại ở mỗi đợt triển khai chiến dịch (hàng tháng/hàng quý) tại khâu lập bảng phân bổ trung tâm trước khi xuất lệnh điều phối kho.
- **Impact (Tác động):**
  1. **Lãng phí thời gian vận hành:** Một đợt phân bổ tốn trung bình ~4 giờ (240 phút) thao tác thủ công liên tục.
  2. **Rủi ro sai sót cao:** Dễ bỏ sót chi nhánh ngừng hoạt động, phân bổ trùng mã chi nhánh, hoặc tổng số lượng phân bổ vượt quá tồn kho khả dụng tại kho tổng.
  3. **Thiếu tính nhất quán và khả năng kiểm toán (Auditability):** Khó truy vết lý do vì sao một chi nhánh bị cắt giảm hoặc từ chối cấp phát; mỗi nhân viên xử lý một công thức Excel khác nhau.

### 2.3. Tuyên bố vấn đề chuẩn (Formal Problem Statement)
> *"Quy trình phân bổ POSM hiện tại cho hơn 800 chi nhánh đang phụ thuộc vào việc tổng hợp Excel và kiểm tra thủ công, khiến mỗi đợt phân bổ tốn nhiều thời gian (~240 phút), dễ phát sinh lỗi dữ liệu (trùng mã, sai trạng thái chi nhánh, vượt tồn kho) và thiếu cơ chế chuẩn hóa để phát hiện, cô lập các trường hợp ngoại lệ. Nếu không cải tiến và tự động hóa quy trình theo hệ thống quy tắc rõ ràng, đội ngũ vận hành sẽ tiếp tục gặp tắc nghẽn khi quy mô chiến dịch mở rộng và không đảm bảo được tính nhất quán của dữ liệu đầu ra."*

---

## 3. Business Objectives (Mục Tiêu Kinh Doanh)

### 3.1. Mục tiêu tổng quát
Thiết kế lại quy trình phân bổ POSM theo hướng **chuẩn hóa nghiệp vụ** và **tự động hóa xử lý**, đảm bảo mọi quyết định phân bổ đều tuân thủ hệ thống quy tắc rõ ràng (Business Rules), giảm tối đa thao tác thủ công và nâng cao độ tin cậy, tính nhất quán của dữ liệu.

### 3.2. Mục tiêu cụ thể (SMART Objectives)

| Mã mục tiêu | Mục tiêu cụ thể | Chỉ số đo lường (Metric) | Ngưỡng mục tiêu (Target) |
| :--- | :--- | :--- | :--- |
| **OBJ-01** | Rút ngắn thời gian xử lý một đợt phân bổ POSM cho >800 chi nhánh bằng cách tự động hóa khâu nạp, kiểm tra và tính toán | `Processing Time Reduction (%)` | **Giảm ≥ 50%** thời gian xử lý so với quy trình thủ công |
| **OBJ-02** | Đảm bảo 100% kết quả phân bổ tuân thủ đúng các quy tắc nghiệp vụ (định danh, trạng thái hoạt động, khu vực, Tier, trần tồn kho) | `Allocation Rule Compliance (%)` | **100%** bản ghi đầu ra hợp lệ không vi phạm quy tắc |
| **OBJ-03** | Tự động kiểm tra toàn bộ dữ liệu đầu vào trước khi tính toán phân bổ để ngăn lỗi lan truyền sang bước điều phối | `Data Validation Coverage (%)` | **100%** bản ghi được kiểm tra tự động qua bộ luật validation |
| **OBJ-04** | Minh bạch hóa và cô lập toàn bộ dữ liệu lỗi / bất thường để nhân viên nghiệp vụ xử lý có trọng tâm | `Exception Identification` | **100%** trường hợp ngoại lệ được ghi nhận vào **Exception Report** kèm mã lỗi & lý do |

---

## 4. Project Scope (Phạm Vi Dự Án)

### 4.1. Trong phạm vi (In-Scope)
1. **Phân tích nghiệp vụ & thiết kế quy trình:**
   - Khảo sát mô phỏng quy trình hiện tại (As-Is) và xác định điểm nghẽn, nguyên nhân gốc rễ.
   - Đặc tả yêu cầu nghiệp vụ (BRD), yêu cầu chức năng (FR) và bộ quy tắc phân bổ (Business Rules `BR01`–`BR06` và quy tắc bổ trợ).
   - Thiết kế quy trình mới (To-Be), Use Case Diagram, Use Case Descriptions và cơ chế xử lý ngoại lệ (Exception Handling).
2. **Mô hình hóa dữ liệu & tự động hóa (Prototype / Simulation):**
   - Tạo bộ dữ liệu mô phỏng (Synthetic Dataset) cho **820 chi nhánh** và **4 nhóm vật phẩm POSM**, có cài cắm các trường hợp dữ liệu lỗi thực tế.
   - Xây dựng công cụ xử lý tự động bằng **Python (Pandas)** kết hợp **SQL (SQLite)** để kiểm tra dữ liệu, áp dụng quy tắc phân bổ và cân đối tồn kho.
   - Xuất báo cáo kết quả chuẩn hóa gồm **Bảng phân bổ hợp lệ (Allocation Result)** và **Báo cáo ngoại lệ (Exception Report)** dưới định dạng Excel/CSV.
3. **Kiểm thử & đánh giá hiệu quả:**
   - Xây dựng kịch bản kiểm thử (Test Cases) kiểm chứng các quy tắc nghiệp vụ.
   - Đo lường và so sánh hiệu năng giữa kịch bản thủ công mô phỏng (As-Is) và quy trình đề xuất (To-Be).

### 4.2. Ngoài phạm vi (Out-of-Scope)
1. **Không sử dụng dữ liệu thật:** Không kết nối hay trích xuất dữ liệu nội bộ, số liệu kinh doanh thật của F88.
2. **Không xây dựng hệ thống ERP/WMS hoàn chỉnh:** Không phát triển giao diện web production, không tích hợp API thời gian thực với hệ thống kho vận hoặc phần mềm kế toán.
3. **Không bao gồm vận chuyển vật lý (Logistics Execution):** Không xử lý việc in ấn, đóng gói, theo dõi đơn vị vận chuyển (3PL) hoặc xác nhận giao nhận tại chi nhánh.
4. **Không dự báo hiệu quả bán hàng:** Không đánh giá ROI doanh số mang lại từ POSM sau khi trưng bày.
5. **Không loại bỏ bước duyệt của con người:** Hệ thống hỗ trợ tính toán và phân loại ngoại lệ; quyết định phê duyệt cuối cùng và xử lý ngoại lệ vẫn thuộc về bộ phận Trade Marketing / Quản lý.

---

## 5. Stakeholders & Actors (Các Bên Liên Quan & Tác Nhân)

### 5.1. Danh sách Stakeholders

| STT | Stakeholder / Nhóm đối tượng | Vai trò trong tổ chức (Mô phỏng) | Mối quan tâm chính (Key Interests) | Mức độ ảnh hưởng / Quan tâm |
| :--- | :--- | :--- | :--- | :--- |
| **SH01** | **Trade Marketing Specialist** *(Primary User)* | Điều phối chiến dịch POSM, trực tiếp tổng hợp và lập bảng phân bổ | Giảm thời gian xử lý Excel, có công cụ kiểm tra lỗi nhanh, bảng phân bổ chính xác theo Tier & vùng | Ảnh hưởng: Cao<br>Quan tâm: Rất cao |
| **SH02** | **Trade Marketing Manager** *(Sponsor / Approver)* | Phê duyệt kế hoạch phân bổ, ngân sách và xử lý các ngoại lệ vượt định mức | Minh bạch số lượng cấp phát, tối ưu tồn kho, không vượt ngân sách & nguồn cung | Ảnh hưởng: Rất cao<br>Quan tâm: Cao |
| **SH03** | **Central Warehouse Coordinator** *(Downstream User)* | Tiếp nhận bảng phân bổ đã duyệt để soạn hàng và xuất kho | Dữ liệu xuất kho sạch, không trùng mã, tổng xuất ≤ tồn kho thực tế | Ảnh hưởng: Trung bình<br>Quan tâm: Cao |
| **SH04** | **Regional Manager (Quản lý Vùng)** | Giám sát triển khai chiến dịch tại khu vực (Miền Bắc / Trung / Nam) | Phân bổ công bằng theo khu vực, ưu tiên các chi nhánh trọng điểm khi thiếu hàng | Ảnh hưởng: Trung bình<br>Quan tâm: Trung bình |
| **SH05** | **Branch Manager (Trưởng Chi nhánh / PGD)** *(Data Provider)* | Gửi đăng ký nhu cầu POSM và báo cáo tồn kho tại điểm bán | Nhận đủ POSM đúng thời hạn chiến dịch, biết lý do nếu bị điều chỉnh số lượng | Ảnh hưởng: Thấp<br>Quan tâm: Trung bình |
| **SH06** | **IT Business Analyst / Data Analyst** *(Project Owner)* | Phân tích quy trình, chuẩn hóa quy tắc, thiết kế giải pháp tự động hóa & kiểm thử | Quy tắc nghiệp vụ rõ ràng, pipeline chạy ổn định, đáp ứng 100% test cases & KPI | Ảnh hưởng: Cao<br>Quan tâm: Rất cao |

### 5.2. Ma trận trách nhiệm RACI (Theo giai đoạn quy trình To-Be)

*Quy ước: **R** = Responsible (Thực hiện), **A** = Accountable (Chịu trách nhiệm cuối cùng), **C** = Consulted (Tham vấn), **I** = Informed (Được thông báo).*

| Giai đoạn trong quy trình | Trade MKT Specialist | Trade MKT Manager | Warehouse Coordinator | Regional Manager | Branch Manager | IT BA / Automation Engine |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. Gửi nhu cầu & tồn kho điểm bán | I | I | I | C | **R/A** | I |
| 2. Định nghĩa & cập nhật Business Rules (Tier, Quota) | **R** | **A** | C | C | I | **R** (Cấu hình) |
| 3. Import & Validate dữ liệu đầu vào | **R** (Vận hành) | I | C (Tồn kho tổng) | I | I | **R/A** (Hệ thống tự động) |
| 4. Chạy thuật toán phân bổ & xuất Exception Report | **R** | I | I | I | I | **R** (Hệ thống tự động) |
| 5. Rà soát & xử lý ngoại lệ (Exception Handling) | **R** | **A** (Duyệt ngoại lệ) | C | C | C (Xác nhận lại lỗi) | I |
| 6. Phê duyệt & ban hành kết quả phân bổ | **R** | **A** | I (Nhận lệnh xuất) | I | I | I |

### 5.3. Phân loại Actors cho thiết kế hệ thống (System Actors)
Trong mô hình Use Case (Phần 4), các tác nhân tương tác trực tiếp với hệ thống được chuẩn hóa thành:
1. **Trade Marketing Specialist (Primary Actor):** Người vận hành chính — Import dữ liệu, kích hoạt kiểm tra & phân bổ, xem và xử lý Exception Report, xuất báo cáo.
2. **Trade Marketing Manager (Approver Actor):** Người phê duyệt — Rà soát tổng hợp phân bổ, phê duyệt ngoại lệ và chốt kết quả cuối cùng.
3. **Branch / Regional Data Source (External Data Actor):** Nguồn cung cấp dữ liệu đăng ký nhu cầu và tồn kho chi nhánh (dưới dạng file Excel/CSV chuẩn).
4. **Central Warehouse System / Inventory Data (External Data Actor):** Nguồn dữ liệu tồn kho khả dụng tại kho trung tâm và danh mục định mức POSM.
