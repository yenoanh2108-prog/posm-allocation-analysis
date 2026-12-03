# PHẦN 6: TESTING & EVALUATION (KIỂM THỬ & ĐÁNH GIÁ HIỆU QUẢ)

> **Lưu ý trung thực (Evaluation & Simulation Note):** Toàn bộ kết quả kiểm thử dưới đây được thực hiện trên **bộ dữ liệu tổng hợp mô phỏng (Synthetic Dataset)** gồm 820 chi nhánh (821 dòng master) và 3,240 dòng yêu cầu POSM. Thời gian chạy script được **đo lường thực tế** trên máy thực thi; thời gian quy trình As-Is (240 phút) và thời gian rà soát ngoại lệ của con người trong To-Be (45 phút) là **giả định mô phỏng có cơ sở theo từng bước nghiệp vụ**, không phải số liệu sản xuất thực tế của F88.

---

## 1. Kế Hoạch & Kịch Bản Kiểm Thử (Test Cases: TC-01 – TC-14)

Bộ kiểm thử tự động ([03_run_test_cases.py](../src/03_run_test_cases.py)) được thiết kế bám sát 100% Ma trận Truy vết Yêu cầu (RTM) ở Phần 3, bao phủ đầy đủ `BR01`–`BR08`, `FR-01`–`FR-07`, `NFR-01`–`NFR-02` và `OBJ-01`–`OBJ-04`.

| Test Case ID | Mô tả kịch bản kiểm thử | Quy tắc / Yêu cầu | Kết quả kỳ vọng (Expected) | Kết quả thực tế đo được (Actual) | Trạng thái |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **TC-01** | Kiểm tra nạp dữ liệu nguồn & schema bắt buộc (`> 800` chi nhánh) | FR-01, UC-01 | Đủ 820 chi nhánh duy nhất, 4 POSM, đủ 5 cột request bắt buộc | 820 unique `branch_id`, 4 POSM items, schema hợp lệ | **PASS** |
| **TC-02** | Phát hiện trùng lặp `branch_id` trong `branches_master` | BR01, ERR-02 | Bắt được bản ghi trùng ở `branches_master` vào `Exception_Report` | Bắt được 1 dòng trùng `PGD050` (`ERR-02`) | **PASS** |
| **TC-03** | Phát hiện `branch_id` null, rỗng, sai định dạng hoặc không tồn tại | BR01, BR06, ERR-01 | 4 dòng lỗi bị loại hoàn toàn khỏi `Allocation_Result` | 4 bản ghi `ERR-01` (`PGD999`, `CN_HN01`, null, rỗng) bị cô lập | **PASS** |
| **TC-04** | Phát hiện trùng lặp cặp `(branch_id, posm_id)` trong requests | BR01, BR06, ERR-02 | Giữ 1 dòng hợp lệ đầu tiên, dòng trùng đẩy sang `Exception_Report` | 4 bản ghi `ERR-02` bị cô lập; 0 dòng trùng ở `Allocation_Result` | **PASS** |
| **TC-05** | Chặn chi nhánh có trạng thái ngừng hoạt động (`is_active = 0`) | BR02, ERR-03 | Chi nhánh `is_active = 0` không được cấp phát (`allocated = 0`), ghi ngoại lệ | 16 dòng `ERR-03` bị chặn; 0 chi nhánh inactive trong kết quả phân bổ | **PASS** |
| **TC-06** | Cô lập bản ghi có `requested_qty` hoặc `current_stock` âm / null | BR06, ERR-04 | 5 dòng âm/null bị chuyển sang `Exception_Report`, `allocated_qty >= 0` | 5 bản ghi `ERR-04` bị cô lập; 0 giá trị âm đầu ra | **PASS** |
| **TC-07** | Cô lập mã POSM lạ và nhu cầu Outlier (`> 3 × Max_Quota`) | BR04, BR06, ERR-05/06 | 2 mã POSM lạ và 3 outlier bị chuyển sang `Exception_Report` | 2 dòng `ERR-05`, 3 dòng `ERR-06` bị cô lập chính xác | **PASS** |
| **TC-08** | Áp trần định mức theo Tier (`Tier 1`, `Tier 2`, `Tier 3`) | BR04, FR-04 | Không bản ghi nào có `capped_demand` hoặc `allocated_qty > max_quota` | 0 vi phạm `BR04`; các dòng vượt trần gắn `ADJUSTED_OVER_QUOTA` | **PASS** |
| **TC-09** | Chi nhánh tồn kho đã đủ (`current_stock >= requested_qty`) | BR07 | `allocated_qty = 0` và trạng thái `NO_ALLOCATION_HIGH_STOCK` | 1,469 dòng tồn kho cao có `allocated_qty = 0` | **PASS** |
| **TC-10** | Kiểm soát trần tồn kho tổng cho từng `posm_id` | BR05, FR-05 | `SUM(allocated_qty) <= available_qty` với mọi POSM | 4/4 POSM đạt trạng thái `COMPLIANT` | **PASS** |
| **TC-11** | Logic Pro-Rata & ưu tiên `Tier` + `Region` khi thiếu tồn kho | BR03, BR05, BR08 | Khi cung < cầu, chia tỷ lệ `floor` + cấp phần dư ưu tiên `Tier 1` | Unit test (`PGD001 Tier 1 = 2`, `PGD002 Tier 3 = 1`) & 3 miền đủ | **PASS** |
| **TC-12** | Tính tái lập tất định khi chạy lại pipeline nhiều lần | NFR-02 | Hai lần chạy liên tiếp trên cùng input cho output giống nhau 100% | `assert_frame_equal` cho cả `Allocation` & `Exception` giống 100% | **PASS** |
| **TC-13** | Độ phủ kiểm tra dữ liệu đầu vào (`Data Validation Coverage`) | OBJ-03, OBJ-04 | `len(allocation_result) + len(request_exceptions) == len(raw_requests)` | `3,206 + 34 = 3,240` (Đạt **100.0%**) | **PASS** |
| **TC-14** | Hiệu năng chạy script (`<= 30s`), giảm thời gian (`>= 50%`) & SQL audit | OBJ-01, NFR-01 | Script <= 30s, giảm >= 50% thời gian, SQLite audit pass 100% | Script **10.435s**, giảm **81.18%**, SQLite audit 0 lỗi | **PASS** |

> **Kết quả thực thi bộ Test Suite:** Chạy lệnh `python src/03_run_test_cases.py` sau lần cập nhật cuối: **`Ran 14 tests in 1.230s — OK (14/14 PASS)`**.

---

## 2. Kết Quả Phân Tích Dữ Liệu Thực Nghiệm (Measured Run Results)

*Số liệu trích xuất trực tiếp từ SQLite Database (`posm_allocation.db`) và file `kpi_benchmark_summary.json` sau lần chạy `RUN_20261203_234143`:*

### 2.1. Cân đối tồn kho kho tổng theo Vật phẩm (`BR05 Verification`)

| Mã POSM | Tên vật phẩm | Tồn kho tổng (`available_qty`) | Tổng cầu sau trần (`capped_demand`) | Tổng duyệt cấp (`allocated_qty`) | Tồn kho còn lại | Tỷ lệ đáp ứng | Tuân thủ BR05 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `POSM_DANGLER` | Dangler / Biển vẫy quầy | 480 | 599 | **480** | 0 | 80.13% | **COMPLIANT** |
| `POSM_FLYER_PACK` | Tờ rơi gói 500 tờ | 3,500 | 944 | **944** | 2,556 | 100.00% | **COMPLIANT** |
| `POSM_POSTER` | Bộ Poster A3 / Khung tranh | 2,800 | 859 | **859** | 1,941 | 100.00% | **COMPLIANT** |
| `POSM_STANDEE` | Standee cuốn 0.8x2m | 450 | 586 | **450** | 0 | 76.79% | **COMPLIANT** |
| **Tổng cộng** | | **7,230** | **2,988** | **2,733** | **4,497** | **91.47%** | **100% COMPLIANT** |

### 2.2. Phân bổ theo Khu vực (`BR03 Regional Summary`)

| Khu vực | POSM ID | Số chi nhánh hợp lệ | Tổng cầu đăng ký | Tổng cầu sau trần | Tổng cấp phát | Giá trị (VNĐ) | Tỷ lệ đáp ứng (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Miền Bắc** | `POSM_DANGLER` | 360 | 620 | 242 | 198 | 6,930,000 | 81.82% |
| **Miền Bắc** | `POSM_FLYER_PACK` | 362 | 870 | 425 | 425 | 27,625,000 | 100.00% |
| **Miền Bắc** | `POSM_POSTER` | 360 | 842 | 401 | 401 | 32,080,000 | 100.00% |
| **Miền Bắc** | `POSM_STANDEE` | 359 | 603 | 280 | 228 | 34,200,000 | 81.43% |
| **Miền Nam** | `POSM_DANGLER` | 271 | 481 | 225 | 192 | 6,720,000 | 85.33% |
| **Miền Nam** | `POSM_FLYER_PACK` | 271 | 665 | 336 | 336 | 21,840,000 | 100.00% |
| **Miền Nam** | `POSM_POSTER` | 272 | 647 | 277 | 277 | 22,160,000 | 100.00% |
| **Miền Nam** | `POSM_STANDEE` | 269 | 443 | 185 | 153 | 22,950,000 | 82.70% |
| **Miền Trung** | `POSM_DANGLER` | 171 | 296 | 132 | 90 | 3,150,000 | 68.18% |
| **Miền Trung** | `POSM_FLYER_PACK` | 170 | 407 | 183 | 183 | 11,895,000 | 100.00% |
| **Miền Trung** | `POSM_POSTER` | 171 | 372 | 181 | 181 | 14,480,000 | 100.00% |
| **Miền Trung** | `POSM_STANDEE` | 170 | 275 | 121 | 69 | 10,350,000 | 57.02% |

### 2.3. Phân loại Trạng thái Phân bổ & Tổng hợp Ngoại lệ (`BR06`)

**Phân bổ hợp lệ (3,206 bản ghi — Tổng 2,733 đơn vị — Tổng giá trị: 214,380,000 VNĐ):**
- `NO_ALLOCATION_HIGH_STOCK`: **1,469** dòng (0 đơn vị — Chi nhánh đã đủ tồn kho tại điểm bán)
- `VALID_FULL`: **778** dòng (1,446 đơn vị — 104,280,000 VNĐ)
- `VALID_PRO_RATA`: **678** dòng (729 đơn vị — 65,650,000 VNĐ)
- `ADJUSTED_OVER_QUOTA_PRO_RATA`: **155** dòng (201 đơn vị — 18,650,000 VNĐ)
- `ADJUSTED_OVER_QUOTA`: **126** dòng (357 đơn vị — 25,800,000 VNĐ)

**Báo cáo Ngoại lệ (35 bản ghi được cô lập tự động = 34 request + 1 master duplicate):**
- `ERR-03` (`BR02, BR06` — High): **16** dòng yêu cầu từ chi nhánh ngừng hoạt động (`is_active = 0`)
- `ERR-02` (`BR01, BR06` — High): **5** dòng trùng lặp (1 trùng `branch_id` ở master + 4 trùng `(branch_id, posm_id)` ở request)
- `ERR-04` (`BR06` — Critical): **5** dòng số lượng âm hoặc null
- `ERR-01` (`BR01, BR06` — Critical): **4** dòng thiếu/sai định dạng/không tồn tại `branch_id`
- `ERR-06` (`BR04, BR06` — Medium): **3** dòng outlier vượt 3 lần định mức Tier
- `ERR-05` (`BR06` — Critical): **2** dòng mã POSM không hợp lệ

---

## 3. KPI Measurement & Before – After Comparison

### 3.1. Phân tích chi tiết thời gian xử lý (Baseline vs. To-Be)

| Giai đoạn | As-Is Thủ công (Mô phỏng) | To-Be Đề xuất (Đo lường + Giả định review) | Chênh lệch / Cải thiện |
| :--- | :---: | :---: | :---: |
| 1. Thu thập & Import dữ liệu | 45.0 phút | ~0.02 phút *(Đo: Nạp tự động)* | -44.98 phút |
| 2. Ghép bảng & Kiểm tra lỗi (Validation) | 110.0 phút *(50p ghép + 60p lọc tay)* | ~0.03 phút *(Đo: Validation tự động)* | -109.97 phút |
| 3. Tính toán & Cân đối tồn kho | 55.0 phút | ~0.02 phút *(Đo: Allocation Engine)* | -54.98 phút |
| 4. Tạo Excel & Dashboard báo cáo | ~10.0 phút *(trong bước 5)* | ~0.10 phút *(Đo: Export 6 sheets + SQLite)* | -9.90 phút |
| 5. Rà soát ngoại lệ & Phê duyệt Manager | 20.0 phút *(duyệt sau sửa tay)* | **45.0 phút** *(Giả định: Rà soát 35 ngoại lệ + Manager duyệt)* | +25.0 phút *(tăng thời gian review có kiểm soát)* |
| **Tổng thời gian 1 đợt phân bổ** | **240.0 phút (~4 giờ)** | **45.17 phút** *(10.435 giây chạy máy + 45 phút review)* | **Giảm 194.83 phút (-81.18%)** |

### 3.2. Bảng đối chiếu KPI mục tiêu dự án

| KPI Đánh giá | Mục tiêu đề ra (Target) | Trước cải tiến (As-Is Mô phỏng) | Sau cải tiến (To-Be Thực nghiệm) | Đánh giá |
| :--- | :---: | :---: | :---: | :---: |
| **Processing Time Reduction** *(Primary KPI)* | **≥ 50%** | 240.0 phút / đợt | **45.17 phút / đợt (Giảm 81.18%)** | **Vượt mục tiêu** *(vẫn đạt ≥ 50% ngay cả khi review kéo dài tới 115 phút)* |
| **Allocation Rule Compliance** | **100%** | ~92–95% *(rủi ro sót chi nhánh đóng, vượt kho)* | **100.0%** *(0 vi phạm BR01–BR08 theo SQL audit)* | **Đạt 100%** |
| **Data Validation Coverage** | **100%** | Kiểm tra thủ công không toàn diện | **100.0%** *(3,240/3,240 dòng được kiểm tra)* | **Đạt 100%** |
| **Exception Identification** | Có báo cáo ngoại lệ | Sửa đè hoặc lọc rời rạc trên Excel | **35/35 ngoại lệ** được cô lập vào `Exception_Report` kèm mã lỗi & hướng dẫn | **Đạt 100%** |

---

## 4. Hạn Chế & Rủi Ro Cần Lưu Ý (Limitations & Insights)

1. **Tác động của làm tròn Pro-Rata lên Khu vực ưu tiên sau (`Miền Trung`):**
   - Trong bảng `Regional Summary` ở mục 2.2, khi `POSM_STANDEE` thiếu nguồn cung (76.79%), tỷ lệ đáp ứng của `Miền Bắc` (81.43%) và `Miền Nam` (82.70%) cao hơn `Miền Trung` (57.02%).
   - **Nguyên nhân (BA Insight):** Khi phân bổ phần dư làm tròn (`Remainder`) theo thứ tự ưu tiên `Tier 1 -> Miền Bắc -> Miền Nam -> Miền Trung`, các chi nhánh `Tier 3` ở `Miền Trung` có `capped_demand = 1` và `floor(1 * 0.768) = 0` thường nằm cuối hàng đợi nhận phần dư `+1`.
   - **Khuyến nghị điều chỉnh nghiệp vụ:** Ở kỳ sau, Trade Marketing Manager có thể cân nhắc đặt **hạn mức tối thiểu theo vùng (Regional Floor)** hoặc **xoay vòng ưu tiên vùng (Round-robin)** giữa các chiến dịch để đảm bảo công bằng vùng miền.
2. **Chất lượng đầu vào vẫn phụ thuộc file chi nhánh gửi lên:** Automation Engine giúp phát hiện 100% lỗi sau khi nhận file, nhưng vẫn cần 25–45 phút để con người liên hệ các chi nhánh có lỗi (`ERR-01`..`ERR-06`) xác nhận lại số liệu.
3. **Kịch bản mô phỏng:** Hiệu quả giảm 81.18% thời gian dựa trên giả định thời gian review ngoại lệ là 45 phút; trong thực tế triển khai, cần đo thời gian thật (Time-Motion Study) qua 2–3 đợt chạy thử nghiệm (Pilot) trước khi công bố thành tích chính thức.

---

## 5. Final Recommendations & Roadmap (Đề Xuất Triển Khai)

### 5.1. Đề xuất ngắn hạn (0 – 1 tháng: Pilot Phase)
- **Áp dụng song song (Parallel Run):** Chạy thử nghiệm Automation Engine song song với quy trình Excel trong 1–2 đợt phân bổ thực tế để đối chiếu kết quả và tinh chỉnh ngưỡng Outlier (`3 × Max_Quota`) hoặc thứ tự ưu tiên `BR08`.
- **Chuẩn hóa Template nhập liệu:** Khóa định dạng (Data Validation trên Excel/Google Form) tại đầu chi nhánh để chặn ngay lỗi gõ số âm (`ERR-04`) và mã chi nhánh sai (`ERR-01`) ngay từ nguồn.

### 5.2. Đề xuất trung hạn (1 – 3 tháng: Process Stabilization)
- **Tích hợp nguồn Master tự động:** Kết nối trực tiếp danh mục chi nhánh (`is_active`, `tier`, `region`) từ hệ thống HR/Operations Master Data thay vì nhận file Excel rời, triệt tiêu hoàn toàn lỗi `ERR-02` và `ERR-03`.
- **Bổ sung Regional Fairness Quota (`BR03` Enhancement):** Cập nhật rule phân bổ phần dư Pro-Rata sao cho phân bổ tỷ lệ đều theo từng khu vực trước khi xét đến `Tier` nếu chiến dịch mang tính phủ sóng toàn quốc.

### 5.3. Đề xuất dài hạn (3 – 6 tháng: System Automation)
- **Đóng gói thành Web App nội bộ / Power Automate:** Xây dựng giao diện upload file đơn giản cho Trade Marketing Specialist (1-click Run) và luồng phê duyệt trực tuyến cho Manager, kết nối thẳng lệnh xuất kho đã duyệt sang hệ thống WMS của Kho trung tâm.
