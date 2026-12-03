# PHẦN 2: AS-IS PROCESS ANALYSIS (PHÂN TÍCH QUY TRÌNH HIỆN TẠI)

> **Ghi chú:** Kịch bản quy trình As-Is dưới đây được mô phỏng dựa trên thực tế phổ biến của các tổ chức bán lẻ/tài chính có mạng lưới phân tán (>800 điểm bán) khi chưa áp dụng tự động hóa.

---

## 1. Mô Tả Quy Trình Hiện Tại (As-Is Overview)

Trong quy trình hiện tại (**AS-IS – Quy trình thủ công**), mỗi khi có đợt cấp phát POSM, chuyên viên Trade Marketing phải thực hiện thủ công qua **4 bước chính** trên nền tảng Excel và email/chat nội bộ:

1. **Bước 1 – Nhận dữ liệu từ các chi nhánh:** Thu thập file đăng ký nhu cầu và báo cáo tồn kho từ các vùng/chi nhánh qua email hoặc Google Sheet tách lẻ, đồng thời xin file tồn kho kho tổng từ bộ phận Kho.
2. **Bước 2 – Tổng hợp Excel và kiểm tra thủ công:** Ghép dữ liệu vào một file Excel tổng, dùng `VLOOKUP`/`XLOOKUP` để đối chiếu danh sách chi nhánh (~820 dòng x 4 loại POSM = >3.200 dòng), lọc tay để tìm dòng thiếu mã, trùng lặp, chi nhánh đã đóng cửa hoặc nhập sai định dạng.
3. **Bước 3 – Xác định số lượng POSM cần phân bổ:** Tự tính nhu cầu thực tế (`Đăng ký - Tồn kho`), tự áp định mức theo Tier chi nhánh, và khi kho tổng thiếu hàng thì tự điều chỉnh giảm số lượng bằng tay trên từng dòng theo cảm tính hoặc theo từng khu vực.
4. **Bước 4 – Kiểm tra, chỉnh sửa và xuất báo cáo:** Kiểm tra lại tổng số lượng phân bổ so với tồn kho kho tổng (`SUMIF`), chỉnh sửa thủ công các dòng bị lố, tách riêng các trường hợp cần hỏi lại chi nhánh, gửi quản lý duyệt và chuyển file cho kho.

---

## 2. As-Is Process Flow (Lưu Đồ Quy Trình Hiện Tại)

```mermaid
flowchart TD
    Start([Bắt đầu đợt phân bổ POSM]) --> Step1[1. Nhận dữ liệu rời rạc từ 800+ chi nhánh<br/>& file tồn kho từ Kho tổng]
    Step1 --> Step2[2. Copy-paste & gộp dữ liệu vào Excel tổng<br/>~3.280 dòng giao dịch]
    Step2 --> Step3[3. Kiểm tra thủ công:<br/>- VLOOKUP mã chi nhánh & trạng thái<br/>- Lọc dòng trống, trùng lặp, số âm]
    Step3 --> CheckErr{Phát hiện lỗi<br/>nhập liệu?}
    CheckErr -- Có --> ManualFix[Nhắn tin/Email hỏi lại chi nhánh<br/>hoặc sửa tay trực tiếp trên file]
    ManualFix --> Step4
    CheckErr -- Không --> Step4[4. Tính số lượng phân bổ thủ công:<br/>- Tra cứu định mức theo Tier<br/>- Đối chiếu tồn kho tại điểm bán]
    Step4 --> CheckStock{Tổng phân bổ ≤<br/>Tồn kho tổng?}
    CheckStock -- Không --> ManualCut[Chỉnh sửa giảm số lượng bằng tay<br/>cho từng chi nhánh/khu vực]
    ManualCut --> CheckStock
    CheckStock -- Có --> Step5[5. Rà soát lại toàn bảng & định dạng<br/>tạo báo cáo gửi Quản lý duyệt]
    Step5 --> Approve{Quản lý<br/>phê duyệt?}
    Approve -- Cần sửa --> ManualCut
    Approve -- Đồng ý --> Export[Xuất file Excel gửi Kho trung tâm]
    Export --> End([Kết thúc - Thời gian TB: ~240 phút])

    style ManualFix fill:#ffe6e6,stroke:#cc0000
    style ManualCut fill:#ffe6e6,stroke:#cc0000
    style Step3 fill:#fff4e5,stroke:#e67e22
```

---

## 3. Phân Tích Chi Tiết Từng Bước & Thời Gian Thực Hiện (Baseline Effort Breakdown)

*Ước tính thời gian mô phỏng trên 1 đợt phân bổ gồm **820 chi nhánh × 4 loại POSM (~3.280 bản ghi)**:*

| Bước | Hoạt động chi tiết | Người thực hiện | Công cụ | Thời gian ước tính (Phút) | Tỷ trọng | Rủi ro thường gặp |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| **1** | Thu thập & tải xuống file đăng ký từ các vùng/chi nhánh, đồng bộ cột dữ liệu không đồng nhất | Trade MKT Specialist | Email, Chat, Excel | **45 phút** | 18.8% | Sai tên cột, thiếu file chi nhánh, lệch format ngày/số |
| **2** | Gộp dữ liệu vào file tổng, viết `VLOOKUP` ghép Region, Tier, trạng thái hoạt động & tồn kho | Trade MKT Specialist | Excel | **50 phút** | 20.8% | Công thức lỗi `#N/A`, kéo thiếu dòng, file nặng dễ treo |
| **3** | Rà soát thủ công lỗi dữ liệu (trùng mã, bỏ trống `branch_id`, số âm, chi nhánh ngừng hoạt động), nhắn hỏi & sửa tay | Trade MKT Specialist | Excel, Chat | **60 phút** | 25.0% | Bỏ sót lỗi ẩn, sửa tay làm mất dấu vết dữ liệu gốc |
| **4** | Áp định mức theo Tier, cân đối tồn kho kho tổng, cắt giảm thủ công khi thiếu hàng và kiểm tra lại công thức | Trade MKT Specialist | Excel | **55 phút** | 22.9% | Cắt giảm thiếu công bằng, tổng xuất vẫn lệch tồn kho tổng |
| **5** | Tổng hợp bảng tóm tắt theo Miền/Vật phẩm, trình Quản lý duyệt, chỉnh sửa nếu có phản hồi và xuất file gửi Kho | Trade MKT Specialist & Manager | Excel, Email | **30 phút** | 12.5% | Phải làm lại công thức khi sửa số liệu, dễ sai version file |
| **Tổng** | **Toàn bộ quy trình As-Is (1 đợt phân bổ)** | | | **240 phút (~4 giờ)** | **100%** | |

---

## 4. Pain Points (Các Điểm Nghẽn Nghiệp Vụ)

| Mã Pain Point | Nhóm vấn đề | Mô tả chi tiết | Hậu quả nghiệp vụ |
| :--- | :--- | :--- | :--- |
| **PP-01** | **Tốn thời gian thao tác lặp lại** | Nhân viên mất ~240 phút/đợt chỉ để copy-paste, viết lại công thức Excel và lọc tay trên >3.200 dòng. | Giảm năng suất đội ngũ Trade Marketing; chậm tiến độ ra hàng cho chiến dịch. |
| **PP-02** | **Kiểm soát điều kiện phân bổ thiếu triệt để** | Dễ bỏ sót các chi nhánh đã ngừng hoạt động (`is_active = 0`), chi nhánh trùng mã hoặc sai định dạng mã PGD. | Gửi nhầm hàng đến chi nhánh đã đóng cửa hoặc cấp phát trùng lặp gây lãng phí ngân sách. |
| **PP-03** | **Khó cân đối khi thiếu tồn kho (Supply Bottleneck)** | Khi tổng nhu cầu vượt tồn kho kho tổng, việc cắt giảm thủ công không theo công thức chuẩn mà dựa vào chỉnh tay cảm tính. | Mất công bằng giữa các khu vực/Tier; mất nhiều vòng kiểm tra lại xem tổng cấp phát có vượt kho không. |
| **PP-04** | **Không tách biệt dữ liệu sạch và dữ liệu ngoại lệ** | Dữ liệu lỗi (nhu cầu âm, vượt trần quá mức, thiếu mã) nằm lẫn trong bảng tính chính và thường bị sửa đè trực tiếp. | Không có danh sách ngoại lệ tập trung để theo dõi nguyên nhân hoặc phản hồi lại các vùng; mất khả năng audit. |
| **PP-05** | **Tính nhất quán dữ liệu thấp (Data Inconsistency)** | Mỗi nhân viên hoặc mỗi đợt chiến dịch tạo một file Excel khác nhau; công thức dễ bị hỏng khi copy-paste. | Không thể tái sử dụng quy trình chuẩn; khó đối chiếu lịch sử phân bổ giữa các quý. |

---

## 5. Root Cause Analysis (Phân Tích Nguyên Nhân Gốc Rễ)

### 5.1. Sơ đồ phân tích nguyên nhân (Ishikawa / Fishbone Summary)

```mermaid
flowchart LR
    subgraph People [Con người - People]
        P1[Phụ thuộc kỹ năng Excel cá nhân]
        P2[Thao tác thủ công dễ mệt mỏi/nhầm lẫn]
    end
    subgraph Process [Quy trình - Process]
        PR1[Chưa có bộ Business Rules chuẩn hóa bằng văn bản]
        PR2[Thiếu cơ chế tách luồng Exception riêng biệt]
    end
    subgraph Data [Dữ liệu - Data]
        D1[File đầu vào từ các vùng thiếu validation]
        D2[Không có khóa định danh & kiểm tra toàn vẹn tự động]
    end
    subgraph Technology [Công cụ - Tools]
        T1[Dùng Excel rời rạc thay vì Pipeline tự động]
        T2[Không có SQL/Script kiểm tra ràng buộc kho tổng]
    end

    People --> Problem[Quy trình phân bổ POSM<br/>chậm ~240 phút, nhiều lỗi<br/>& thiếu nhất quán]
    Process --> Problem
    Data --> Problem
    Technology --> Problem
```

### 5.2. Phân tích 5 Whys cho vấn đề cốt lõi

1. **Why 1:** Tại sao một đợt phân bổ POSM cho >800 chi nhánh mất tới ~4 giờ và dễ sai sót?  
   → *Vì chuyên viên phải tổng hợp, kiểm tra và tính toán số lượng phân bổ hoàn toàn thủ công trên Excel.*
2. **Why 2:** Tại sao phải kiểm tra và chỉnh sửa thủ công nhiều như vậy trên Excel?  
   → *Vì dữ liệu đầu vào từ chi nhánh thường có lỗi (thiếu mã, trùng dòng, số âm, vượt định mức) và khi thiếu tồn kho kho tổng phải tự cân đối từng dòng.*
3. **Why 3:** Tại sao dữ liệu lỗi không được phát hiện và phân loại ngay từ đầu?  
   → *Vì chưa có bước Data Validation tự động dựa trên bộ quy tắc kiểm tra chuẩn (Unique ID, Active status, Value range) trước khi chạy tính toán.*
4. **Why 4:** Tại sao chưa có bước kiểm tra và phân bổ tự động?  
   → *Vì các quy tắc nghiệp vụ (cách tính theo Tier, theo Region, ưu tiên khi thiếu kho) chưa được hệ thống hóa thành Business Rules rõ ràng để lập trình hóa.*
5. **Why 5 (Root Cause):** **Nguyên nhân gốc rễ** là sự kết hợp của hai yếu tố: **(a) Thiếu chuẩn hóa quy tắc nghiệp vụ & quy trình xử lý ngoại lệ** và **(b) Thiếu công cụ tự động hóa (Python/SQL)** thay thế thao tác xử lý bảng tính thủ công lặp đi lặp lại.

---

## 6. Kết Luận & Hướng Cải Tiến Sang Giai Đoạn To-Be

Từ phân tích As-Is, bài toán không đòi hỏi xây dựng một hệ thống ERP cồng kềnh mà cần:
1. **Chuẩn hóa 100% đầu vào & bộ Business Rules** (`BR01`–`BR06` + quy tắc phân bổ theo tỷ lệ/ưu tiên).
2. **Tách riêng 2 luồng đầu ra:** Luồng dữ liệu sạch đủ điều kiện xuất kho (`Allocation Result`) và luồng dữ liệu cần kiểm tra lại (`Exception Report`).
3. **Tự động hóa khâu Validate & Allocation** bằng Python/SQL để rút ngắn thời gian xử lý từ **240 phút xuống ≤ 90–120 phút** (phần lớn thời gian còn lại dành cho con người rà soát ngoại lệ và phê duyệt có giá trị gia tăng cao).
