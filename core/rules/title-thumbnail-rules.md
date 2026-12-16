# Bộ Luật Tiêu Đề & Thumbnail Chuẩn Toàn Hệ Thống — Space Studio Thumbnail Standard v2.1
*(Căn cứ tham vấn Opus 5.5 + 3 mẫu duyệt thực tế + 4 chốt của Sếp 2026-12-16; khóa vào `space-studio-core v1.3.0`)*

> **Hiệu lực thay thế:** Bộ luật **v2.1** này nâng cấp và thay thế v2.0 (và mọi mục rời rạc cũ của E008 / E009 / E010) kể từ mốc `thumb_v2.from` (`DE: E011+`, kênh mới `EN / JA / ES: E001+`), gỡ bỏ hoàn toàn khuôn cứng "mũi tên + 2 ảnh" bằng **DNA 6 điểm + Bộ 5 khuôn linh hoạt (`T1–T5`) + Biến thể nhận diện riêng từng kênh (`thumb_brand`)**. Các tập đã mở/hoàn thành trước mốc giữ nguyên kiểm định của thời điểm phát hành.

---

## 1. DNA Cố Định 6 Điểm (Mọi Khuôn, Mọi Kênh, Mọi Ngôn Ngữ)

1. **Ảnh thật là chủ thể cốt lõi:**
   - Ưu tiên ảnh thật NASA / ESA / Public Domain (tách nền sạch `real_cutout` HOẶC ảnh toàn khung `role: "plate"` không bắt alpha), hoặc mô hình 3D kỹ thuật có màu vật liệu chuẩn (`3D Technical Studio Model`) khi không có ảnh thật đủ chất lượng.
   - **Cấm tuyệt đối:** mặt người do AI vẽ, ảnh chụp lịch sử bịa đặt (cảnh chưa từng xảy ra), upscale tạo sinh AI làm biến dạng chi tiết ảnh lưu trữ.
2. **Phần nền (`background`) giàu chiều sâu & hợp bối cảnh tập:**
   - Cho phép dùng **1 ảnh nền giàu chiều sâu phù hợp bối cảnh tập**: ảnh thật NASA/ESA (starfield, Milky Way, quỹ đạo, bề mặt hành tinh…) **HOẶC** ảnh nền do AI tạo qua 9router `cx/gpt-image-2.6-sunburst` (`origin: "ai_bg"` hoặc `origin: "ai"` trên vai `bg`) đồng bộ ánh sáng với chủ thể.
   - **Cấm tuyệt đối:** nền đen trơn phẳng lỳ PowerPoint (`bg_left_std < 0.015`, `bg_full_std < 0.020`), nền gradient đen→xám trơn thiếu kết cấu cục bộ (`bg_local_hp_std < 0.006`), mặt người AI, cảnh lịch sử bịa.
3. **Một ý thị giác duy nhất — qua Phép thử 1 giây:**
   - Ở cỡ thu nhỏ **168×94 px** và bản **trắng đen**, che tiêu đề vẫn nêu ra được ngay **chủ thể** và **câu hỏi/nghịch lý** trong 1 giây.
4. **Hook text 2 dòng đủ ngữ cảnh 1 giây + Zero Spoiler:**
   - Viền đen dày + đổ bóng chắc, chữ IN HOA (trừ JA), 2–6 từ (T4: hook ≤ 4 từ).
   - **Cho phép giữ từ khóa neo chủ đề (`topic_anchor_allowed`)** như tên tàu, hành tinh, sứ mệnh (`VOYAGER 1`, `HUBBLE`, `APOLLO 12`, `MERKUR`…) trong Hook để khán giả hiểu ngay bối cảnh trong 1 giây — **vẫn chặn** copy nguyên cụm tiêu đề hay lặp danh từ/động từ tường thuật ngoài từ khóa neo.
   - **Zero Spoiler (cả chữ lẫn hình) & Curiosity Gap:** bắt buộc là câu hỏi hoặc nghịch lý chưa giải đáp; cấm tiết lộ đáp án bằng chữ (`THE ANSWER`, `SOLVED`, `LÖSUNG`, `RESPUESTA`, `答え`…) **và cấm Spoiler bằng hình**.
5. **Chiều sâu điện ảnh & Trần sạch:**
   - Ánh sáng có hướng, hạt đồng bộ, scrim tối đi theo đúng vùng chữ `text_zone: bl | tl | bc` (**cấm tuyệt đối `br`** — góc dưới-phải để trống cho nhãn thời lượng YouTube `220×90 px`).
   - Trần **≤ 4 khối chữ/hình**, **≤ 1 con số**, **không logo**, **không nhãn AI / Symbolbild / ô thời điểm**.
6. **Phụ kiện tùy chọn — Tối đa 1 phụ kiện, mặc định KHÔNG mũi tên:**
   - Mũi tên cong mượt khóa SHA256 trong `core/assets/thumb-kit/` (`origin: "kit"`) **hạ xuống phụ kiện tùy chọn (mặc định 0 mũi tên)** — chỉ bật khi có `arrow_reason` (quan hệ quỹ đạo / biến đổi A→B thật có trong `facts.md`) và khuôn cho phép.
   - Bộ 3 phụ kiện hợp lệ (tổng **≤ 1** mỗi ảnh): mũi tên cong `thumb-kit` **hoặc** khung 4 góc kỹ thuật `focus-bracket` **hoặc** vệt sáng `spot` / cô lập màu `isolate`.
   - **Cấm tuyệt đối:** mũi tên ngoài `thumb-kit`, mũi tên thẳng PowerPoint, vòng tròn đỏ, clipart rời rạc, ≥ 2 phụ kiện.

---

## 2. Luật Tiêu Đề & Duyệt Đầu Tập 2 Bước

1. **Duyệt đầu tập 2 bước (DE từ `E011+`, kênh mới `EN / JA / ES` từ `E001+`):**
   - **Bước 1:** Duyệt Chủ đề (`quet-song`).
   - **Bước 2:** Duyệt đồng thời **Tiêu đề** (45–70 ký tự, có nghĩa VI) + **Hook text 2 dòng trên thumbnail** (kèm nghĩa VI) + **Khuôn dự kiến (`T1–T5`)** (và cờ `portrait_approved` nếu chọn khuôn `T5 Nhân chứng`) trước khi viết kịch bản; bắt buộc qua kiểm định **Curiosity Gap & Zero Spoiler** trước khi trình Sếp.
2. **Trả lời 1 câu để chọn khuôn ở Bước 2:** *"Điều lạ nhất của tập mà **nhìn thấy được** là gì?"* — câu trả lời quyết định khuôn `T1–T5`, không chọn máy móc theo vòng xoay.
3. **Đúng sự thật 100%:** Mọi con số, ngày tháng, lời trích có nguồn trong `facts.md`; không giật tít clickbait, không mã/số kỹ thuật đứng trơ (`1202` → `Alarm 1202`), xoay vòng khuôn tiêu đề `K1–K10` theo bộ áo.

---

### 3.8 Bộ 5 Khuôn Linh Hoạt (`T1–T5`) & Nhận Diện Riêng Từng Kênh (`thumb_brand`)

*(Mục 3.8 này thống nhất và thay thế khuôn cố định E008/v2.0 kể từ `thumb_v2.from`; tập DE E009–E010 giữ kiểm định mục 3.8 tương thích.)*

#### A. Bảng 5 khuôn `T1–T5`

| Khuôn | Dùng khi | Cấu trúc & Quy tắc máy (`thumb_layers.py`) | Phụ kiện được dùng |
|---|---|---|---|
| **T1 Toàn cảnh** | Bản thân cảnh / vật thể đã đủ gây choáng | `plate` ảnh thật toàn khung (cạnh ngắn ≥ 640 px, `upscale: none\|lanczos`, cấm upscale AI) **HOẶC** 1 chủ thể lớn trên nền bối cảnh thật/`ai_bg`; hook đặt ở vùng tối `bl \| tl \| bc` | Mặc định 0; `spot` hoặc mũi tên `thumb-kit` **chỉ khi** có `arrow_reason` quỹ đạo thật |
| **T2 Bằng chứng** | Một chi tiết lạ hoặc trang tài liệu / nhật ký gốc là chìa khóa | Cắt sát 1 điểm (lỗi, công tắc, vết sét, dòng nhật ký gốc; cạnh ngắn vùng cắt ≥ 640 px, cấm upscale tạo sinh) + bối cảnh mờ | Khung 4 góc `focus-bracket` **hoặc** cô lập màu `isolate` (hoặc `spot`); **không** dùng mũi tên |
| **T3 Đối chiếu** | Hai trạng thái (trước/sau) hoặc so kích thước (quy mô) | Bắt buộc **cả 2 ảnh thật** (cấm AI bịa trạng thái "sau"), chuyển mượt trong dải chuyển **15–25%** chiều ngang (`seam` nới trong dải chuyển, vẫn chặn vạch cắt cứng 1 px), khai `subject_group` | Mặc định 0; mũi tên `thumb-kit` **chỉ khi** có `arrow_reason` biến đổi A→B thật |
| **T4 Con số** | Một con số phi lý là cú móc mạnh nhất | Con số khổng lồ bên trái là khối **to nhất** (`stat > hook_l2 > hook_l1`, có trong `facts.md`) + chủ thể thật bên phải; Hook 2 dòng phía dưới **≤ 4 từ** | Mặc định 0; mũi tên `thumb-kit` chỉ khi có `arrow_reason` quỹ đạo thật |
| **T5 Nhân chứng** | Một con người thật là trung tâm câu chuyện | Ảnh lưu trữ PD người thật có cảm xúc thật (`people: "face"`, `origin: real\|real_cutout`) + 1 vật thể liên quan; bắt buộc `face_note` + `portrait_approved` (tự đọc từ `promise.md` duyệt ở Bước 2); **cấm tuyệt đối mặt người AI** | Không (0 phụ kiện) |

#### B. Biến thể nhận diện riêng từng kênh (`thumb_brand` trong `studio-profile.yaml`)

Lõi `thumb_layers.py` đọc `rz.thumb_brand()` từ `studio-profile.yaml` của từng kênh (có fallback mặc định nếu kênh chưa khai) để mỗi kênh mang bản sắc riêng rõ ràng trong cùng chuẩn v2.1:

| Thông số `thumb_brand` | Kênh Đức — **Raumzeugen** (`de`) | Kênh Anh — **Spaceflight Archive** (`en`) |
|---|---|---|
| Màu chữ nhấn dòng 2 (`accent_color`) | **Vàng rực `#FFD400`** (`yellow`) | **Hổ phách / Cam vàng ấm `#FF9F1C`** (`amber_warm`) |
| Ngoại lệ đóng băng/cryo (`ice_color`) | `#8FD3FF` (chỉ khi `accent: "ice"` + `accent_reason`) | `#7DD3FC` (chỉ khi `accent: "ice"` + `accent_reason`) |
| Màu phụ kiện khung 4 góc (`accessory_color`) | `#FFD400` | `#38BDF8` (xanh băng telemetry; hoặc `#FF9F1C`) |
| Vùng chữ mặc định / ưu tiên (`text_zone`) | `bl` (cho phép `bl \| tl \| bc`, cấm `br`) | `bl` / linh hoạt ưu tiên `bl \| tl` (cho phép `bl \| tl \| bc`, cấm `br`) |
| Font & viền | Barlow Condensed ExtraBold, `stroke_ratio: 0.062` | Barlow Condensed ExtraBold, `stroke_ratio: 0.06`, tinh thần phim tài liệu NASA |

#### C. Quy tắc xoay khuôn & vòng phản hồi CTR

1. **Khác hướng trong cùng tập:** `PA1` dùng khuôn trúng chuyện nhất; `PA2` bắt buộc **khác khuôn `PA1`** (`PA1 != PA2`) và khác chủ thể hoặc cảm xúc. Ngoại lệ trùng khuôn chỉ hợp lệ khi ghi rõ `same_layout_reason`.
2. **Xoay vòng theo kênh:** `PA1` **không lặp** khuôn `PA1` của tập liền trước cùng kênh; trong **5 tập gần nhất** cùng kênh, 1 khuôn làm `PA1` tối đa **2 lần**.
3. **Độc lập giữa các kênh ngôn ngữ:** Cùng một đề tài ở các kênh DE / EN / JA / ES có thể dùng chung nền/chủ thể với chữ bản địa và `thumb_brand` riêng, nhưng mỗi kênh tự áp luật xoay khuôn độc lập.
4. **Hiệu chỉnh theo CTR:** Ghi `layout` của từng thumbnail vào `-layers.json` và kho; sau 15–20 tập mỗi kênh, hiệu chỉnh `layout_weights` trong `studio-profile.yaml` theo CTR thực tế.

---

## 3. Luật Chữ Hook Text & Đa Ngôn Ngữ (`DE · EN · ES · JA`)

1. **Bắt buộc mở Khoảng Trống Tò Mò (Curiosity Gap):** Câu hỏi hoặc nghịch lý chưa giải đáp (`VOYAGER 1 · 49 JAHRE / NOCH AKTIV?`, `APOLLO 12: 2 STRIKES / STILL FLYING?!`, `0,002 MM · HUBBLE WAR BLIND / WEGEN 1 HAAR?`).
2. **Đủ ngữ cảnh 1 giây (`topic_anchor_allowed`):** Cho phép giữ từ khóa neo chủ đề (tên tàu/hành tinh/sứ mệnh) trong Hook ngay cả khi trùng tiêu đề; vẫn chặn cứng lặp nguyên cụm 3 từ của tiêu đề hoặc lặp ≥ 2 danh từ/động từ tường thuật ngoài từ khóa neo.
3. **Zero Spoiler (cả chữ lẫn hình):** Máy chặn tự động các cụm trả lời sẵn (`THE ANSWER`, `ANSWER:`, `SOLVED`, `LÖSUNG`, `DIE ANTWORT`, `RESPUESTA`, `答え`…), cấm câu lệnh/mã kỹ thuật khô đứng trơ (`FLIGHT, TRY / SCE TO AUX`, `1202` đứng trơ).
4. **Không đánh rớt oan sự cố phần cứng thật:** Chấp nhận cách diễn đạt mạnh cho hỏng hóc thiết bị có thật (`FUEL CELLS DEAD`), không giật tít chết chóc con người.
5. **Chuẩn hóa đa ngôn ngữ (`studio-profile.yaml` / `rz.thumb_locale`):**

| Ngôn ngữ | Giới hạn chữ Hook | Font chuẩn | Quy ước riêng |
|---|---|---|---|
| **EN** | 2–6 từ (T4 ≤ 4 từ), tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Dấu phẩy hàng nghìn (`22,500`) |
| **DE** | 2–6 từ (T4 ≤ 4 từ), tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Dấu chấm hàng nghìn (`22.500`); từ > 14 ký tự đổi từ ngắn hơn, cấm ngắt gạch nối |
| **ES** | 2–6 từ (T4 ≤ 4 từ), tối đa 14 ký tự/dòng | Barlow Condensed ExtraBold (IN HOA) | Giữ đủ dấu `¿¡`; dấu chấm hàng nghìn (`22.500`) |
| **JA** | Tối đa 12 ký tự/dòng × 2 dòng | Noto Sans JP Black / M PLUS 1 Black | Không áp luật IN HOA; dấu phẩy hàng nghìn (`22,500`) |

---

## 4. Quy Trình 2 Phương Án & Thang Điểm Kiểm Định 2 Tầng

1. **Luôn làm đúng 2 phương án khác hướng thật (`PA1 != PA2` về khuôn trừ `same_layout_reason`):** giao kho Drive đủ 2 bản mới nhất (xóa sạch bản cũ khi làm lại), Sếp tự chọn khi đăng.
2. **Tầng 1 — Cổng chặn cứng (Bắt buộc ĐẠT 100%):**
   - Máy (`thumb_layers.py`): DNA 6 điểm + luật khuôn `T1–T5` + `plate` (≥ 640 px, cấm upscale tạo sinh) + nền thật/`ai_bg` giàu kết cấu + mặc định 0 mũi tên (`arrow_reason` & khóa SHA256 `thumb-kit`) + tổng phụ kiện ≤ 1 + `text_zone` (`bl|tl|bc`, cấm `br`) + `thumb_brand` + Zero Spoiler + locale + xoay khuôn.
   - Soi hình (`gpt_review.py thumb`): đúng tàu/đúng chi tiết/đúng thời đại, không mặt người AI, không **Spoiler bằng hình**, không dấu vết upscale tạo sinh.
   - Chấm thẩm mỹ (`gemini_run.py --role qc-thumbnail`, đính kèm mẫu DNA + mẫu đúng khuôn từ `assets/thumb-golden-refs/`): điểm **≥ 85/100**, **0 lỗi nặng**, **`Khớp DNA kênh ≥ 80/100`**, **`Khuôn hợp chuyện: PASS`**, **`Curiosity Gap: PASS`**, **`Phép thử 1 giây: PASS`**.
3. **Tầng 2 — Chỉ số vidIQ (`status.py vidiq`, giữ nguyên ngưỡng v2.0):**
   - **`≥ 80`:** Tốt (ĐẠT).
   - **`70–79`:** Đạt (ĐẠT).
   - **`65–69`:** Chỉ ĐẠT khi là đúng câu Hook Sếp đã chốt (`--hook-approved`) **VÀ** đã tối ưu tương phản/bố cục ít nhất 1 vòng (`--opt-round ≥ 1`).
   - **`< 65`:** Trượt — bắt buộc làm lại hình (giữ nguyên câu Hook Sếp chốt).
   - **Nguyên tắc cứng:** **Cấm tuyệt đối tự ý đổi câu Hook Sếp đã chốt chỉ để chạy điểm vidIQ.** Muốn đổi Hook phải trình Sếp (`--sep-hook-change`).
   - Khi hết credit vidIQ (hoặc dưới sàn bảo vệ kênh Đức), ghi rõ **`vidiq: SKIPPED (<lý do>)`** trên trạng thái và bảng trình Sếp.
