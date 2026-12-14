# Bộ Luật Tiêu Đề & Thumbnail Chuẩn Toàn Hệ Thống — Space Studio Thumbnail Standard v2.0
*(Đã qua Opus 5.5 Medium phản biện & Sếp duyệt 2026-12-14; khóa vào `space-studio-core v1.1.0`)*

> **Hiệu lực thay thế:** Bộ luật v2.0 này **thay thế hoàn toàn** các quy định rời rạc trước đây về bố cục, mũi tên, màu nhấn và ngưỡng vidIQ của E008 / E009 / E010 (mục 3.1–3.8 cũ) kể từ mốc `thumb_v2.from` (`DE: E011+`, kênh mới `EN / JA / ES: E001+`), để toàn bộ chuỗi kênh dùng chung lõi `space-studio-core` chỉ còn **1 bộ luật thống nhất duy nhất**. Các tập trước mốc giữ nguyên kiểm định cũ của thời điểm phát hành.

---

## 1. Khóa Phong Cách Bằng Kho Tài Sản & Ảnh Mẫu Chuẩn

1. **Kho ảnh mẫu chuẩn (`core/assets/thumb-golden-refs/`):**
   - Lưu cố định các mẫu chuẩn (`E009_PA1_was-blieb.jpg`, `E009_PA2_was-hat-dart.jpg`, `E010_PA1_merkur-430-eis.jpg`, `E001_EN_PA1_apollo12-fuel-cells-dead.jpg`), kèm `README.md` ghi rõ từng ảnh **điều được học** và **điều không được học** (vd E010 chỉ học bố cục sạch, cấm tự ý lấy màu xanh băng nếu không có cờ `accent=ice`).
   - Bước chấm thẩm mỹ (`gemini_run.py --role qc-thumbnail`) tự động đính kèm **2 ảnh mẫu chuẩn** theo ngôn ngữ kênh và chấm tiêu chí bắt buộc **"Độ giống phong cách ≥ 80/100"**.
2. **Thư viện tài sản khóa (`core/assets/thumb-kit/`):**
   - Khóa cứng 5 mũi tên trắng cong mượt chuẩn E009 dạng PNG nền trong (`arrows/arrow-arc-*.png`), danh sách preset nền vũ trụ/starfield và preset chữ/viền/đổ bóng trong `thumb-kit.yaml` kèm SHA256.
   - **Cổng máy chặn cứng (`thumb_layers.py`):**
     - Từ chối ngay mọi mũi tên không lấy từ `thumb-kit` (chặn tuyệt đối mũi tên thẳng PowerPoint/clipart hoặc ≥ 2 mũi tên).
     - Từ chối ngay nền phẳng đơn sắc PowerPoint (`bg_left_std < 0.015` hoặc `bg_full_std < 0.020`).
     - Từ chối ngay chủ thể chính không phải PNG nền trong sạch viền alpha (chặn dán ảnh khung chữ nhật còn nền trời/nền phòng).

---

## 2. Luật Tiêu Đề & Duyệt Đầu Tập 2 Bước

1. **Duyệt đầu tập 2 bước (từ `E011+` DE / `E001+` EN-JA-ES):**
   - **Bước 1:** Duyệt Chủ đề (`quet-song`).
   - **Bước 2:** Duyệt đồng thời **Tiêu đề** (45–70 ký tự, có nghĩa VI) + **Hook text 2 dòng trên thumbnail** (kèm nghĩa VI) trước khi viết kịch bản; bắt buộc qua kiểm định **Curiosity Gap & Zero Spoiler** trước khi trình Sếp.
2. **Không lặp tiêu đề:** Tiêu đề và Hook text phải bổ sung cho nhau (tạo khoảng trống tò mò); máy kiểm tự động chặn trùng danh từ/động từ chính của tiêu đề (bỏ qua mạo từ/stopword).
3. **Đúng sự thật 100%:** Mọi con số, mốc năm, lời trích có nguồn trong `facts.md`; không giật tít clickbait, không mã/số kỹ thuật đứng trơ (`1202` → `Alarm 1202`), xoay vòng khuôn `K1–K10` theo bộ áo.

---

### 3.8 Chuẩn Bố Cục 2 Vùng Bất Đối Xứng (Thống Nhất E008 / E009 / E010 → Standard v2.0)

1. **Nền toàn khung 16:9 (1280×720):**
   - Nền không gian vũ trụ thật giàu kết cấu (starfield / Milky Way / Hubble / nebula + hạt mịn + rim-light dịu sau chủ thể, tối êm góc trái-dưới đỡ chữ).
   - **Cấm:** nền đen trơn phẳng lỳ PowerPoint, khung ảnh vuông còn nền trời/phòng, chia đôi cứng 2 nửa (`seam_jump > 0.05`).
2. **Vùng phải (~38–42% khung) — Đúng 1 chủ thể chính:**
   - 1 chủ thể phần cứng/tàu/tên lửa/thiên thể thật (ảnh thật NASA/ESA tách nền sạch 100%, hoặc mô hình kỹ thuật 3D vật liệu chuẩn tách nền sạch 100%) cỡ cực lớn, tràn sát mép trên–dưới; không để chi tiết quan trọng lọt vào ô thời lượng góc dưới-phải.
   - **Cấm:** mặt người AI; **cấm** ảnh chân dung người tách nền trừ trường hợp đặc biệt có cờ `portrait_approved: "<YYYY-MM-DD>"` do Sếp duyệt.
3. **Vùng trái-trên (~55–58% khung) — Thứ bậc & Trần 4 khối:**
   - 1 mũi tên trắng cong mượt khóa trong `thumb-kit` đi từ nguyên nhân → hệ quả: đuôi là 1 vật thể phụ tách nền sắc nét (hoặc sơ đồ quỹ đạo tối giản) + nhãn sứ mệnh ngắn; đầu là 1 mốc số liệu/thời gian cực gọn chữ trắng viền đen.
   - **Thứ bậc cỡ chữ bắt buộc:** `Hook dòng 2 > Hook dòng 1 > Số liệu > Nhãn sứ mệnh (≤ 60% chiều cao Hook dòng 1)`.
   - **Luật 1 trong 2:** Nếu Hook đã có tên sứ mệnh hoặc số liệu thì bỏ khối tương ứng ở vùng trên-trái (kiểu E010 `no_arrow: true`). **Tối đa 4 khối chữ/hình trên toàn ảnh.**
   - **Cấm:** icon clipart rời rạc, dùng từ 2 mũi tên trở lên.
4. **Vùng trái-dưới (góc an toàn) — Chữ Hook 2 dòng:**
   - 2 dòng dày không chân, viền đen dày + đổ bóng:
     - **Dòng 1:** nhỏ hơn, màu **TRẮNG (`#FFFFFF`)**.
     - **Dòng 2:** to nhấn, mặc định màu **VÀNG RỰC (`#FFD400`)**.
   - **Danh sách đóng cho màu nhấn xanh băng (`accent: "ice"`, `#8FD3FF`):** chỉ được dùng khi kịch bản có yếu tố *băng / nước đá / cryo* (như E010 Sao Thủy) và phải khai báo rõ `accent: "ice"` + `accent_reason`; mọi chủ đề khác bắt buộc dùng **VÀNG RỰC `#FFD400`**.

---

## 3. Luật Chữ Hook Text & Đa Ngôn Ngữ (`DE · EN · ES · JA`)

1. **Bắt buộc mở Khoảng Trống Tò Mò (Curiosity Gap):** Câu hỏi hoặc nghịch lý chưa giải đáp (`WAS BLIEB / DAVON ÜBRIG?`, `MERKUR: 430 °C / TROTZDEM EIS?`, `FUEL CELLS DEAD. / STILL FLYING?!`).
2. **Zero Spoiler (cấm tuyệt đối tiết lộ đáp án — cả chữ lẫn hình):**
   - Máy chặn tự động các cụm trả lời sẵn (`THE ANSWER`, `ANSWER:`, `SOLVED`, `LÖSUNG`, `DIE ANTWORT`, `RESPUESTA`, `答え`...) trước khi dựng ảnh.
   - Cấm câu lệnh/mã kỹ thuật khô đứng trơ không tạo nghịch lý (như `FLIGHT, TRY / SCE TO AUX` hay `1202` đứng trơ).
3. **Đúng sự thật, không đánh rớt oan cách diễn đạt thiết bị mạnh:** Không giật tít chết chóc con người; chấp nhận cách diễn đạt tự nhiên mạnh cho sự cố phần cứng/thiết bị có thật (như `FUEL CELLS DEAD` khi 3/3 pin nhiên liệu ngắt kết nối).
4. **Chuẩn hóa đa ngôn ngữ (`studio-profile.yaml` / `rz.thumb_locale`):**

| Ngôn ngữ | Giới hạn chữ Hook | Font chuẩn | Quy ước riêng |
|---|---|---|---|
| **EN** | 2–6 từ, tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Dấu phẩy hàng nghìn (`22,500`) |
| **DE** | 2–6 từ, tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Dấu chấm hàng nghìn (`22.500`); từ > 14 ký tự đổi từ ngắn hơn, cấm ngắt gạch nối |
| **ES** | 2–6 từ, tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Giữ đủ dấu `¿¡`; dấu chấm hàng nghìn (`22.500`) |
| **JA** | Tối đa 12 ký tự/dòng × 2 dòng | Noto Sans JP Black / M PLUS 1 Black | Không áp luật IN HOA; dấu phẩy hàng nghìn (`22,500`) |

---

## 4. Quy Trình 2 Phương Án & Thang Điểm Kiểm Định 2 Tầng

1. **Luôn làm đúng 2 phương án khác hướng thật** (khác Hook hoặc khác chủ thể chính, cấm chỉ đổi màu nền); giao kho Drive đủ 2 bản mới nhất (xóa sạch bản cũ khi làm lại), Sếp tự chọn khi đăng.
2. **Tầng 1 — Cổng chặn cứng (Bắt buộc ĐẠT 100%):**
   - Máy kiểm bố cục (`thumb_layers.py` + `thumb-kit` + alpha chủ thể + nền có kết cấu + Zero Spoiler regex + chống lặp tiêu đề + locale).
   - Soi hình (`gpt_review.py thumb`) + Chấm thẩm mỹ & Curiosity Gap (`qc-thumbnail`: điểm **≥ 85/100**, **0 lỗi nặng**, **Độ giống phong cách ảnh mẫu chuẩn ≥ 80/100**, **Curiosity Gap: PASS**).
3. **Tầng 2 — Chỉ số vidIQ (`status.py vidiq`):**
   - **`≥ 80`:** Tốt (ĐẠT).
   - **`70–79`:** Đạt (ĐẠT).
   - **`65–69`:** Chỉ ĐẠT khi là đúng câu Hook Sếp đã chốt (`--hook-approved`) **VÀ** đã tối ưu tương phản/bố cục ít nhất 1 vòng (`--opt-round ≥ 1`).
   - **`< 65`:** Trượt — bắt buộc làm lại hình (giữ nguyên câu Hook Sếp chốt).
   - **Nguyên tắc cứng:** **Cấm tuyệt đối tự ý đổi câu Hook Sếp đã chốt sang câu khô khan chỉ để chạy theo điểm vidIQ.** Muốn đổi Hook phải trình Sếp (`--sep-hook-change`).
   - Khi hết credit vidIQ (hoặc dưới sàn bảo vệ kênh Đức), ghi rõ **`vidiq: SKIPPED (<lý do>)`** trên trạng thái và bảng trình Sếp.
