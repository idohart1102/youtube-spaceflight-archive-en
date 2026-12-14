# Kho Ảnh Mẫu Chuẩn Thumbnail (`core/assets/thumb-golden-refs/`)
## Space Studio Thumbnail Standard v2.0

Các ảnh trong thư mục này là **chuẩn thị giác khóa cứng** cho toàn bộ chuỗi kênh vũ trụ (`Raumzeugen` DE, `Spaceflight Archive` EN, và các kênh mở rộng JA/ES).
Bước chấm thẩm mỹ (`gemini_run.py --role qc-thumbnail`) tự động đính kèm 2 ảnh mẫu chuẩn để chấm tiêu chí bắt buộc **"Độ giống phong cách ≥ 80/100"**.

---

## 1. `E009_PA1_was-blieb.jpg` (Chuẩn chính — Bố cục vật phụ + mũi tên + số liệu + chủ thể lớn)
- **Hook:** `WAS BLIEB` / `DAVON ÜBRIG?` *(Còn lại gì / sau cú đâm đó?)*
- **Điều ĐƯỢC HỌC:**
  - Nền không gian thật giàu kết cấu (Dải Ngân Hà / starfield) phủ liền mạch toàn khung 16:9, không chia đôi cứng, góc trái-dưới êm tối đỡ chữ.
  - Đúng 1 chủ thể chính cực lớn bên phải (~38–42% chiều ngang), tách nền 100% sắc nét, tràn sát mép trên–dưới.
  - Vùng trái-trên gồm 1 vật thể phụ tách nền sạch (`DART`) + mũi tên trắng cong mượt chuẩn `thumb-kit` (`arrow-arc-right-down`) + 1 mốc số liệu gọn (`22.500 KM/H`).
  - Thứ bậc cỡ chữ cực rõ: `DAVON ÜBRIG?` (vàng `#FFD400`) > `WAS BLIEB` (trắng) > `22.500 KM/H` > `DART` (≤ 60% chiều cao dòng 1).
  - Mở **Curiosity Gap** (câu hỏi chưa tiết lộ kết quả), đọc rõ trong 1 giây ở cỡ 168×94 px.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không lặp lại đúng nền Dải Ngân Hà hay góc tàu DART cho các tập khác.
  - Không nhồi thêm nhãn/biểu tượng thứ 5 (giữ trần ≤ 4 khối trên toàn ảnh).

## 2. `E009_PA2_was-hat-dart.jpg` (Chuẩn phương án 2 — Đổi chủ thể chính + sơ đồ quỹ đạo tối giản)
- **Hook:** `WAS HAT DART` / `AUSGELÖST?` *(DART đã kích hoạt / điều gì?)*
- **Điều ĐƯỢC HỌC:**
  - Cách làm phương án 2 **khác hướng thật**: đổi chủ thể chính sang tàu vũ trụ cận cảnh (tràn mép trên–dưới bên phải) và đổi cụm trái-trên sang sơ đồ quỹ đạo tối giản + mũi tên cong `arrow-arc-up-right` + mốc `-33 MIN`.
  - Nền sao xanh sâu giàu kết cấu, sắc nét, viền đen + bóng đổ giúp chữ trắng/vàng nổi bật tuyệt đối.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không làm phương án 2 chỉ bằng cách đổi màu nền hoặc đổi nhẹ cỡ chữ trên cùng một chủ thể.
  - Không dùng vòng tròn/biểu tượng clipart rườm rà; sơ đồ quỹ đạo phải cực tối giản và sắc nét.

## 3. `E010_PA1_merkur-430-eis.jpg` (Chuẩn bố cục sạch tối giản & ngoại lệ duy nhất cho `accent=ice`)
- **Hook:** `MERKUR: 430 °C` / `TROTZDEM EIS?` *(Sao Thủy: 430 °C / vẫn có băng?)*
- **Điều ĐƯỢC HỌC:**
  - Độ sạch thị giác tối đa: chủ thể hành tinh thật cực lớn bên phải, ánh sáng rim-light dịu tách khỏi nền vũ trụ có kết cấu sao mịn; áp dụng đúng **Luật 1 trong 2** (Hook đã có tên `MERKUR` và số `430 °C` nên vùng trái-trên bỏ trống sạch sẽ, không lặp lại).
  - Hook dạng **nghịch lý chưa giải đáp** mạnh mẽ (`430 °C` vs `EIS?`).
- **Điều KHÔNG ĐƯỢC HỌC:**
  - **TUYỆT ĐỐI KHÔNG tự ý lấy màu xanh băng (`#8FD3FF`)** cho các tập không có yếu tố *băng / nước đá / cryo*! Màu mặc định cho dòng 2 của toàn hệ thống luôn là **VÀNG RỰC `#FFD400`**; chỉ được dùng xanh băng khi khai rõ cờ `accent: "ice"` + `accent_reason` thuộc chủ đề băng/nước đá/cryo.
  - Nền vẫn phải có kết cấu sao/rim-light thực tế (`left_std >= 0.015`), cấm biến thành nền đen phẳng PowerPoint.

## 4. `E001_EN_PA1_apollo12-fuel-cells-dead.jpg` (Chuẩn kênh tiếng Anh EN — Câu ngắn gắt + phần cứng thật)
- **Hook:** `FUEL CELLS DEAD.` / `STILL FLYING?!` *(Pin nhiên liệu sập. / Vẫn bay được?!)*
- **Điều ĐƯỢC HỌC:**
  - Chuyển hóa chuẩn xác bố cục E009 sang tiếng Anh (`Spaceflight Archive`): tên lửa Saturn V tách nền sạch tràn trên–dưới bên phải, công tắc Apollo Panel 3 (`SCE / NORM / AUX`) tách nền bên trái-trên + nhãn `APOLLO 12` + mũi tên cong mượt + số liệu `2 STRIKES · 52s`.
  - Cách viết Hook **mở Curiosity Gap bằng nghịch lý kỹ thuật** (KHÔNG spoil đáp án kiểu `THE ANSWER: ONE TINY SWITCH`).
  - Cách diễn đạt tự nhiên mạnh về **hỏng hóc phần cứng** (`FUEL CELLS DEAD`) khi 3/3 pin nhiên liệu thật sự ngắt kết nối — KHÔNG giật tít chết chóc con người, không bị đánh rớt oan.
- **Điều KHÔNG ĐƯỢC HỌC:**
  - Không dùng nền đen phẳng hay dán ảnh khung chữ nhật có bầu trời/phòng điều khiển (lỗi vòng 1 E001 đã bị loại).
  - Không viết các câu lệnh/mã kỹ thuật khô đứng trơ thiếu nghịch lý (như `FLIGHT, TRY / SCE TO AUX`).
