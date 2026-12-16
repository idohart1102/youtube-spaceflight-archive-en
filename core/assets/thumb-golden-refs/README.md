# Kho Ảnh Mẫu Chuẩn Thumbnail (`core/assets/thumb-golden-refs/`)
## Space Studio Thumbnail Standard v2.1 (`space-studio-core v1.3.0`)

Các ảnh trong thư mục này là **chuẩn DNA thị giác và chuẩn theo từng khuôn `T1–T5`** cho toàn bộ chuỗi kênh vũ trụ (`Raumzeugen` DE, `Spaceflight Archive` EN, và các kênh mở rộng JA/ES).
Bước chấm thẩm mỹ (`gemini_run.py --role qc-thumbnail`) tự động đính kèm **1 mẫu DNA kênh + mẫu đúng khuôn đang chấm** theo `refs.yaml` (`by_layout`) để chấm các tiêu chí bắt buộc: **`Khớp DNA kênh ≥ 80/100`**, **`Khuôn hợp chuyện: PASS`**, **`Curiosity Gap & Zero Spoiler: PASS`**, **`Phép thử 1 giây: PASS`**.

> **Lưu ý về nhận diện từng kênh (`thumb_brand` trong `studio-profile.yaml`):**
> - **Raumzeugen (DE):** màu nhấn Vàng rực `#FFD400` (ngoại lệ `ice`: `#8FD3FF`), khung 4 góc `#FFD400`, vùng chữ mặc định `bl`.
> - **Spaceflight Archive (EN):** màu nhấn Hổ phách/Cam vàng ấm `#FF9F1C` (ngoại lệ `ice`: `#7DD3FC`), khung 4 góc xanh băng `#38BDF8` (hoặc `#FF9F1C`), vùng chữ ưu tiên `bl`/`tl`.

---

## I. Bộ Ảnh Mẫu Chuẩn Theo Khuôn v2.1 (Sếp duyệt 2026-12-16)

### 1. `sample1_T1_toan_canh_voyager1.jpg` — Khuôn **T1 Toàn cảnh** (0 mũi tên)
- **Hook:** `VOYAGER 1 · 49 JAHRE` / `NOCH AKTIV?` *(Voyager 1 · 49 năm / Vẫn còn hoạt động?)*
- **Điều ĐƯỢC HỌC:**
  - Nền không gian liên sao giàu chiều sâu (nền AI hợp bối cảnh `ai_bg` hoặc ảnh NASA thật) đồng bộ ánh sáng với chủ thể 3D kỹ thuật/ảnh thật lớn, không mũi tên, không đồ họa thừa.
  - Hook giữ từ khóa neo chủ đề (`VOYAGER 1`) để khán giả hiểu ngay trong **1 giây** mà không lặp nguyên cụm tiêu đề.
  - Thứ bậc chữ sắc nét ở vùng tối `bl`, viền đen + đổ bóng đọc rõ ngay ở 168×94 px.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không dồn mọi tập về T1 vì dễ làm — phải chọn khuôn theo điều lạ nhìn thấy được của tập và tuân luật xoay khuôn (`PA1 ≠ PA2`, không lặp `PA1` tập liền trước).
  - Không dùng nền phẳng đơn sắc PowerPoint thiếu kết cấu sao/ánh sáng.

### 2. `sample2_T4_con_so_hubble.jpg` — Khuôn **T4 Con số khổng lồ** (0 mũi tên)
- **Hook + Stat:** `0,002 MM` (khối to nhất) · `HUBBLE WAR BLIND` / `WEGEN 1 HAAR?` *(0,002 mm · Hubble bị mù / chỉ vì 1 sợi tóc?)*
- **Điều ĐƯỢC HỌC:**
  - Thứ bậc riêng cho khuôn **T4**: con số phi lý (`0,002 MM`) là khối chữ **lớn nhất** bên trái, tách mạch rõ ràng khỏi chủ thể Hubble bên phải (không đè chạm), bên dưới là Hook 2 dòng ngắn gọn giải nghĩa nghịch lý.
  - Nền quỹ đạo giàu chiều sâu + scrim tối mượt bên trái tạo tương phản cao, 0 mũi tên, 0 khung thừa.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không nhồi thêm số thứ 2 phức tạp hay đồ họa trái-trên làm ngộp khung; mọi con số phải có nguồn trong `facts.md`.

### 3. `sample3_T2_bang_chung_apollo12.jpg` — Khuôn **T2 Bằng chứng / Chi tiết lạ** (khung 4 góc `focus-bracket`, 0 mũi tên)
- **Hook:** `APOLLO 12: 2 STRIKES` / `STILL FLYING?!` *(Apollo 12: 2 tia sét / Vẫn tiếp tục bay?!)*
- **Điều ĐƯỢC HỌC:**
  - Dùng phụ kiện **khung 4 góc `focus-bracket`** (+ nhãn đo xa gọn kiểu NASA `T+36.5s · STRIKE`) để khóa mắt vào đúng điểm xảy ra sự cố mà **không cần mũi tên**.
  - Nền bão sấm hợp bối cảnh phóng Apollo 12, đồng bộ ánh sáng tia sét + luồng lửa F-1 với chủ thể thật Saturn V, góc dưới-trái êm tối đỡ chữ Hook có từ khóa neo `APOLLO 12`.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không vẽ vòng tròn đỏ, mũi tên PowerPoint hay clipart; không dùng phụ kiện thứ 2 khi đã có `focus-bracket` (trần tổng phụ kiện ≤ 1).

---

## II. Ảnh Mẫu Tham Chiếu Phụ Kiện Mũi Tên & Ngoại Lệ (`E009` / `E010` / `E001 EN`)

### 4. `E009_PA1_was-blieb.jpg` — Mẫu phụ kiện **mũi tên cong `thumb-kit`** (khi có `arrow_reason` thật)
- **Hook:** `WAS BLIEB` / `DAVON ÜBRIG?` *(Còn lại gì / sau cú đâm đó?)*
- **Điều ĐƯỢC HỌC:**
  - Chỉ dùng mũi tên cong mượt khóa trong `core/assets/thumb-kit/` (`origin: "kit"`) khi thật sự có quan hệ vật lý A→B hoặc quỹ đạo va chạm có trong `facts.md` (`arrow_reason`).
  - Chủ thể lớn tách nền sạch 100%, nền starfield giàu kết cấu, Mở Curiosity Gap mạnh.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - **Không** coi bố cục mũi tên + 2 ảnh là khuôn mặc định bắt buộc cho mọi tập (v2.1 hạ mũi tên xuống phụ kiện tùy chọn, mặc định 0 mũi tên).

### 5. `E009_PA2_was-hat-dart.jpg` — Mẫu đối chiếu/quỹ đạo & cách làm PA2 khác hướng thật
- **Hook:** `WAS HAT DART` / `AUSGELÖST?` *(DART đã kích hoạt / điều gì?)*
- **Điều ĐƯỢC HỌC:**
  - Cách làm phương án 2 **khác hướng thật**: đổi hẳn chủ thể chính và khuôn, không chỉ đổi màu nền hay cỡ chữ.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không dùng vòng tròn/biểu tượng clipart rườm rà; không lạm dụng mũi tên khi không có quan hệ A→B thật.

### 6. `E010_PA1_merkur-430-eis.jpg` — Mẫu tối giản & ngoại lệ đóng `accent=ice`
- **Hook:** `MERKUR: 430 °C` / `TROTZDEM EIS?` *(Sao Thủy: 430 °C / vẫn có băng?)*
- **Điều ĐƯỢC HỌC:**
  - Độ sạch thị giác tối đa (0 mũi tên, 0 đồ họa thừa) và Hook dạng nghịch lý số liệu mạnh.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - **TUYỆT ĐỐI KHÔNG tự ý lấy màu xanh băng (`accent=ice`, `#8FD3FF` DE / `#7DD3FC` EN)** cho chủ đề không liên quan *băng / nước đá / cryo*. Mặc định luôn dùng `thumb_brand.accent_color` của kênh (`#FFD400` DE, `#FF9F1C` EN).

### 7. `E001_EN_PA1_apollo12-fuel-cells-dead.jpg` — Mẫu EN tham chiếu Hook phần cứng mạnh
- **Hook:** `FUEL CELLS DEAD.` / `STILL FLYING?!` *(Pin nhiên liệu sập. / Vẫn bay được?!)*
- **Điều ĐƯỢC HỌC:**
  - Mở Curiosity Gap bằng nghịch lý kỹ thuật ngắn gọn; chấp nhận cách diễn đạt tự nhiên mạnh về sự cố phần cứng thật (`FUEL CELLS DEAD`) mà không bị đánh rớt oan R2a.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không dùng nền đen phẳng hay dán ảnh khung chữ nhật còn nền trời/phòng; không viết câu lệnh/mã kỹ thuật khô đứng trơ (`FLIGHT, TRY / SCE TO AUX`).
