# HƯỚNG DẪN LÝ THUYẾT & THỰC HÀNH ĐƯA DỰ ÁN LÊN GITHUB (CHI TIẾT TỪNG LỆNH)

> **Ghi chú cá nhân:** Tài liệu tổng hợp lý thuyết cốt lõi về Git/GitHub, **giải thích chi tiết từng câu lệnh + từng tham số** (dùng lệnh nào có chú thích ngay lệnh đó), và quy trình thực hành trên Windows PowerShell cho dự án `POSM Allocation Analysis` (`https://github.com/yenoanh2108-prog/posm-allocation-analysis`).

---

## 1. Lý Thuyết Cốt Lõi: Phân Biệt Git & GitHub

- **Git:** Là **công cụ quản lý phiên bản (Version Control System)** chạy trực tiếp trên **máy tính cá nhân (Local)**. Git ghi lại toàn bộ lịch sử thay đổi của thư mục dự án (ai sửa, sửa gì, vào lúc nào) và cho phép quay lại các mốc trước đó.
- **GitHub:** Là **nền tảng lưu trữ trên đám mây (Remote Server)** chứa các kho Git. GitHub giúp sao lưu dự án trực tuyến, chia sẻ portfolio cho nhà tuyển dụng và hỗ trợ làm việc nhóm.

> **Tóm tắt:** **Git** tạo và lưu lịch sử ở máy bạn; **GitHub** là nơi lưu bản sao lịch sử đó trên Internet.

---

## 2. Mô Hình 4 Vùng Khi Đẩy Dự Án Lên GitHub

Dữ liệu từ máy tính đi lên GitHub qua **4 vùng** theo trình tự sau:

```mermaid
flowchart LR
    W["1. Working Directory<br/>(Thư mục làm việc trên máy)"] -->|"git add ."| S["2. Staging Area<br/>(Giỏ hàng chọn file)"]
    S -->|"git commit -m '...' "| L["3. Local Repository (.git)<br/>(Lưu mốc lịch sử trên máy)"]
    L -->|"git push"| R["4. Remote Repository<br/>(Kho trên GitHub)"]
```

| Vùng | Tên gọi | Ý nghĩa thực tế |
| :---: | :--- | :--- |
| **1** | **Working Directory** | Thư mục dự án bình thường trên máy nơi bạn tạo, chỉnh sửa file (`.md`, `.py`, `.sql`, `.xlsx`). |
| **2** | **Staging Area (Index)** | "Giỏ hàng" tạm để chọn lọc các file muốn đóng gói vào lần lưu này. File nằm trong `.gitignore` sẽ tự động bị bỏ qua. |
| **3** | **Local Repository (`.git`)** | Kho lưu lịch sử cục bộ trên máy. Mỗi lần `commit` tạo ra một mốc ảnh chụp (snapshot) vĩnh viễn kèm mã định danh (VD: `a0ab8b9`). |
| **4** | **Remote Repository** | Kho lưu trữ trên GitHub (`origin`), nhận các mốc `commit` từ máy khi bạn chạy `git push`. |

---

## 3. Từ Điển Giải Thích Chi Tiết Từng Câu Lệnh & Tham Số

Mỗi lệnh bạn gõ trong hướng dẫn này đều gồm: **Tên lệnh chính** + **Lệnh con / Hành động** + **Cờ tùy chọn (flags bắt đầu bằng `-` hoặc `--`)** + **Giá trị đầu vào**.

### 3.1. Nhóm lệnh PowerShell chuẩn bị môi trường (Trước khi dùng Git)

#### 1) `winget install --id Git.Git -e --source winget`
- **Công dụng:** Tải và cài đặt phần mềm Git cho Windows từ kho phần mềm chính thức của Microsoft.
- **Giải nghĩa từng phần:**
  - `winget`: Trình quản lý cài đặt phần mềm tích hợp sẵn trên Windows 10/11.
  - `install`: Yêu cầu cài đặt ứng dụng.
  - `--id Git.Git`: Chỉ định đúng mã định danh duy nhất của phần mềm Git (`Git.Git`).
  - `-e` (`--exact`): Khớp chính xác tuyệt đối mã `Git.Git` để không cài nhầm phần mềm khác có tên gần giống.
  - `--source winget`: Lấy bộ cài từ nguồn chính thức `winget`.

#### 2) `$env:Path += ";C:\Program Files\Git\cmd"`
- **Công dụng:** Nạp tạm thời đường dẫn chứa `git.exe` vào cửa sổ PowerShell đang mở (dùng khi mới cài Git xong mà lười tắt mở lại PowerShell).
- **Giải nghĩa từng phần:**
  - `$env:Path`: Biến môi trường chứa danh sách các thư mục mà Windows sẽ tìm kiếm khi bạn gõ một lệnh bất kỳ.
  - `+=`: Nối thêm vào cuối danh sách hiện có (không xóa đường dẫn cũ).
  - `";C:\Program Files\Git\cmd"`: Dấu `;` để ngăn cách với mục trước đó, theo sau là thư mục cài đặt của Git.

#### 3) `cd "C:\Oanh project\BA\Project _f88\POSM Allocation Analysis"`
- **Công dụng:** Di chuyển con trỏ làm việc của PowerShell vào đúng thư mục gốc của dự án.
- **Giải nghĩa từng phần:**
  - `cd` (`Change Directory`): Lệnh chuyển thư mục.
  - `"..."`: Bắt buộc phải bọc trong dấu ngoặc kép vì tên thư mục có dấu cách (`Oanh project`, `POSM Allocation Analysis`).

---

### 3.2. Nhóm lệnh kiểm tra & cấu hình danh tính Git

#### 4) `git --version`
- **Công dụng:** Kiểm tra xem máy đã nhận lệnh `git` chưa và đang dùng phiên bản nào.
- **Giải nghĩa từng phần:**
  - `git`: Gọi chương trình Git.
  - `--version`: Hỏi số phiên bản hiện tại (VD: `git version 2.47.1.windows.1`).

#### 5) `git config --global user.name "yenoanh2108-prog"`
#### 6) `git config --global user.email "nguyenthiyenoanh1997@gmail.com"`
- **Công dụng:** Khai báo tên và email tác giả để Git gắn vào mọi mốc lịch sử (commit) bạn tạo trên máy.
- **Giải nghĩa từng phần:**
  - `git config`: Lệnh xem hoặc sửa cấu hình của Git.
  - `--global`: Áp dụng cấu hình này cho **toàn bộ mọi dự án Git** trên tài khoản Windows của bạn (nếu không có `--global`, chỉ áp dụng cho dự án hiện tại).
  - `user.name` / `user.email`: Tên biến cấu hình lưu tên hiển thị và email (email nên khớp với email đăng ký GitHub để hiện chấm xanh đóng góp trên profile).

---

### 3.3. Nhóm lệnh khởi tạo & kết nối kho lưu trữ

#### 7) `git init`
- **Công dụng:** Biến một thư mục bình thường trên máy thành một kho Git (**Local Repository**).
- **Giải nghĩa từng phần:**
  - `init` (*Initialize*): Khởi tạo. Sau khi chạy, Git tạo ra một thư mục ẩn tên `.git` bên trong thư mục dự án để lưu toàn bộ lịch sử phiên bản. Chỉ chạy **1 lần duy nhất** khi bắt đầu dự án.

#### 8) `git branch -M main`
- **Công dụng:** Đổi tên nhánh làm việc chính hiện tại thành `main`.
- **Giải nghĩa từng phần:**
  - `branch`: Quản lý các nhánh (dòng thời gian phát triển song song của dự án).
  - `-M` (*Move / Rename forcefully*): Ép đổi tên nhánh hiện tại (kể cả nếu trùng tên thì ghi đè tên nhánh).
  - `main`: Tên nhánh chính theo chuẩn hiện nay của GitHub (trước đây hay gọi là `master`).

#### 9) `git remote add origin https://github.com/yenoanh2108-prog/posm-allocation-analysis.git`
- **Công dụng:** Kết nối kho Git trên máy với kho lưu trữ trên GitHub.
- **Giải nghĩa từng phần:**
  - `remote`: Quản lý địa chỉ các kho từ xa (trên Internet).
  - `add`: Thêm một địa chỉ kho từ xa mới.
  - `origin`: Tên gọi tắt (biệt danh) do ta đặt cho địa chỉ GitHub đó — theo quy ước chung luôn đặt là `origin` cho kho chính, để sau này chỉ cần gõ `origin` thay vì gõ lại cả đường link dài.
  - `https://...git`: Đường dẫn HTTPS tới repository bạn vừa tạo trên GitHub.

---

### 3.4. Nhóm lệnh theo dõi, đóng gói & đồng bộ dữ liệu (Dùng thường xuyên)

#### 10) `git status`
- **Công dụng:** "Khám sức khỏe" thư mục dự án — cho biết file nào mới tạo, file nào đã sửa, file nào đã vào "giỏ hàng" Staging và nhánh hiện tại là gì.
- **Màu sắc dễ nhớ khi xem kết quả:**
  - **Màu đỏ:** File có thay đổi/mới tạo nhưng **chưa** đưa vào Staging Area (`git add`).
  - **Màu xanh lá:** File **đã** đưa vào Staging Area, sẵn sàng để `commit`.
  - `nothing to commit, working tree clean`: Mọi thứ đã lưu gọn gàng, không còn file nào chưa commit.

#### 11) `git add .` (hoặc `git add ten_file.md`)
- **Công dụng:** Đưa các file thay đổi từ **Working Directory** vào **Staging Area ("giỏ hàng")** để chuẩn bị chốt phiên bản.
- **Giải nghĩa từng phần:**
  - `add`: Thêm vào danh sách chuẩn bị lưu (Staging).
  - `.` (dấu chấm): Đại diện cho **tất cả** file mới, file đã sửa và file đã xóa trong thư mục hiện tại (trừ các file bị loại trong `.gitignore`).
  - *Biến thể:* Nếu chỉ muốn đưa 1 file cụ thể, thay dấu `.` bằng tên file, ví dụ: `git add upload_gifhub.md`.

#### 12) `git commit -m "feat: add POSM Allocation Analysis BA project"`
- **Công dụng:** Đóng gói toàn bộ những gì đã bỏ vào Staging Area thành **1 mốc lịch sử chính thức (Commit)** trong **Local Repository (`.git`)**.
- **Giải nghĩa từng phần:**
  - `commit`: Chốt lưu phiên bản (tạo ảnh chụp snapshot tại thời điểm đó kèm mã hash duy nhất như `a0ab8b9`).
  - `-m` (*Message*): Cờ báo hiệu theo sau là lời nhắn mô tả nội dung thay đổi của mốc lưu này. Nếu quên `-m`, Git sẽ mở trình soạn thảo văn bản khó dùng trên terminal.
  - `"..."`: Nội dung mô tả ngắn gọn bạn đã làm gì (nên viết rõ ràng để sau này đọc lại lịch sử biết ngay mình sửa gì ở mốc đó).

#### 13) `git push -u origin main` (và `git push`)
- **Công dụng:** Đẩy (upload) toàn bộ các commit mới từ **Local Repo trên máy** lên **Remote Repo trên GitHub**.
- **Giải nghĩa từng phần:**
  - `push`: Đẩy dữ liệu từ máy lên máy chủ GitHub.
  - `-u` (`--set-upstream`): Thiết lập liên kết mặc định giữa nhánh `main` trên máy và nhánh `main` trên `origin`. **Chỉ cần dùng `-u` ở lần push đầu tiên**; từ lần thứ 2 trở đi bạn chỉ cần gõ ngắn gọn `git push`.
  - `origin`: Tên kho đích trên GitHub (đã khai báo ở lệnh `git remote add`).
  - `main`: Tên nhánh cần đẩy lên.

#### 14) `git pull` (hoặc `git pull origin main --rebase`)
- **Công dụng:** Kéo (download) các thay đổi mới nhất từ GitHub về máy (dùng khi bạn sửa file trực tiếp trên web GitHub hoặc khi đồng nghiệp vừa đẩy code mới lên).
- **Giải nghĩa từng phần:**
  - `pull`: Lấy dữ liệu mới từ GitHub về và tự động gộp vào thư mục trên máy (`pull = fetch + merge`).
  - `--rebase`: Xếp các commit bạn vừa làm ở máy lên **sau** commit mới lấy từ GitHub về (giúp lịch sử thẳng hàng, hay dùng khi sửa lỗi `rejected - fetch first`).

#### 15) `git log -n 1 --oneline` (hoặc `git log`)
- **Công dụng:** Xem danh sách lịch sử các lần đã `commit`.
- **Giải nghĩa từng phần:**
  - `log`: In ra nhật ký các commit từ mới nhất đến cũ nhất.
  - `-n 1`: Chỉ hiển thị `1` commit gần nhất (có thể đổi thành `-n 5` để xem 5 commit).
  - `--oneline`: Hiển thị mỗi commit gọn trên 1 dòng gồm `[mã commit] + [lời nhắn]`.

---

## 4. Quy Trình Thực Hành Đầy Đủ (Áp Dụng Thực Tế)

### Kịch bản A: Đưa một dự án MỚI HOÀN TOÀN lên GitHub (Làm 1 lần)
```powershell
# 1. Di chuyển vào thư mục dự án
cd "C:\Oanh project\BA\Project _f88\POSM Allocation Analysis"

# 2. Khởi tạo kho Git cục bộ
git init

# 3. Kiểm tra danh sách file sẽ theo dõi
git status

# 4. Đưa toàn bộ file hợp lệ vào giỏ hàng Staging
git add .

# 5. Chốt mốc lịch sử đầu tiên trên máy
git commit -m "feat: add POSM Allocation Analysis BA project"

# 6. Đặt tên nhánh chính là main
git branch -M main

# 7. Gắn địa chỉ kho GitHub (tạo repo trống trên web GitHub trước)
git remote add origin https://github.com/yenoanh2108-prog/posm-allocation-analysis.git

# 8. Đẩy lên GitHub và ghim liên kết (-u)
git push -u origin main
```

### Kịch bản B: Cập nhật khi bạn sửa hoặc thêm file sau này (Dùng hằng ngày)
```powershell
# 1. Vào đúng thư mục dự án
cd "C:\Oanh project\BA\Project _f88\POSM Allocation Analysis"

# 2. (Tùy chọn) Kiểm tra xem mình đã sửa/thêm những file nào
git status

# 3. Đưa thay đổi vào Staging Area
git add .

# 4. Chốt mốc lịch sử mới kèm lời nhắn rõ ràng
git commit -m "docs: update analysis report"

# 5. Đẩy lên GitHub (không cần -u origin main nữa)
git push
```

> **Quy ước đặt Commit Message chuyên nghiệp:**
> - `feat: ...` — Thêm tính năng, script, hoặc nội dung mới
> - `docs: ...` — Thêm/sửa tài liệu (`README.md`, `BRD`, `docs/`)
> - `fix: ...` — Sửa lỗi code, sửa lỗi chính tả hoặc đường dẫn
> - `refactor: ...` — Sắp xếp, tối ưu code mà không đổi kết quả

---

## 5. Các Lỗi Thường Gặp & Cách Xử Lý Nhanh

| Lỗi gặp phải | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| `git : The term 'git' is not recognized...` | Chưa cài Git hoặc cửa sổ PowerShell mở **trước khi** cài Git nên chưa nhận `PATH`. | Đóng PowerShell cũ và mở lại PowerShell mới, hoặc chạy `$env:Path += ";C:\Program Files\Git\cmd"`. |
| Dán 2 lệnh bị dính trên 1 dòng | Copy nhiều lệnh không có xuống dòng (VD: `...com"git config...`). | Luôn bấm **Enter** sau mỗi lệnh riêng lẻ. |
| `rejected - fetch first` khi `git push` | Trên GitHub đã có file (do lỡ tích tạo `README` khi tạo repo) chưa có ở máy. | Chạy `git pull origin main --rebase` rồi `git push -u origin main`. |
| `nothing to commit` khi chạy `git commit` | Bạn quên chưa chạy `git add .` trước khi `commit`, hoặc chưa có file nào thay đổi. | Chạy `git status` để kiểm tra, rồi chạy `git add .` trước khi `git commit`. |

---

## 6. Nguyên Tắc An Toàn Khi Dùng GitHub (Cho BA / DA)

1. **Không bao giờ push dữ liệu nhạy cảm lên repo Public:** Tuyệt đối không đưa dữ liệu nội bộ thật của doanh nghiệp, thông tin khách hàng (PII), mật khẩu, hoặc API Key. Nếu lỡ commit rồi xóa ở commit sau, lịch sử commit cũ **vẫn còn lưu vết**.
2. **Luôn tạo `.gitignore` trước khi `git add .`:** Chặn sẵn `__pycache__/`, `.venv/`, file tạm Excel (`~$*.xlsx`), file hệ thống (`Thumbs.db`, `.DS_Store`).
3. **Giới hạn dung lượng file:** GitHub giới hạn file đơn lẻ tối đa **100 MB** (nếu dữ liệu quá lớn cần nén, cắt mẫu đại diện hoặc lưu trữ ngoài).
4. **Dùng đường dẫn tương đối trong Markdown:** Khi chèn link giữa các file trong `README.md` hay `docs/`, dùng đường dẫn tương đối (ví dụ `docs/01_Business_Understanding.md`) thay vì `C:\...` để bấm mở trực tiếp được trên web GitHub.
