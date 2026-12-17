# Script Blueprint — Spaceflight Archive (EN)
> Lệnh nạp cho người viết (Opus): `.venv/bin/python core/scripts/pack.py E0XX --session viet-kich-ban --add docs/script-blueprint-en.md` (khi sửa: `--session sua-kich-ban --add docs/script-blueprint-en.md`).
> **Phạm vi:** Phụ lục tầng 2 riêng kênh EN; thay các điểm DE của Sổ tay A (A.1 mục 2 & 4, A.2, A.3 số đo tiếng Đức, A.4 bảng số chữ 130 WPM, A.7, phụ đề DE ở A.8); mọi điểm khác của Sổ tay A, B, H giữ nguyên; Hiến pháp Điều 3 thắng tất cả.

---

## 1. Khung 4 hồi `Forensic Thriller Blueprint`

### 1.1 Nguyên lý (học tinh thần, không chép khuôn)
- **Swiss Cheese Model:** Hồi 2 dựng 3–5 "lát pho mát" (thiết kế, sự cố cũ, diễn giải sai, quy trình, áp lực lịch trình); mỗi lát = 1 bậc câu hỏi.
- **Dramatic irony:** khán giả biết kết cục từ Cold Open; kịch tính chuyển sang *"vì sao không ai dừng lại"*.
- **Nhân–quả vật lý:** Hồi 4 giải bằng lực, nhiệt độ, vận tốc, vật liệu có F-id + mô hình 3D (0% SVG).
- **Băng gốc làm nhân chứng:** `[O-TON]` đặt đúng chỗ trả bậc câu hỏi hoặc ở cú lật.
- **Nhịp thời gian thực:** Hồi 3 dùng mốc MET/giờ Houston, câu 5–12 từ, cắt chéo tàu ↔ Houston.

### 1.2 Công thức số từ & vùng chết thời lượng (`155 WPM`, giọng Brian)
- `W = (T_video − 18 − ΣO_TON − ΣPAUSE − G) × 155 / 60`, với `G ≈ 0.8 + 1.3×(số chương − 1) + 0.45×(cặp đoạn liền nhau) + 0.7×(số O-TON)`, `endscreen_dur = 18 s`.
- **Hai đồng hồ:** `script_check.py` không cộng lead-in/khoảng hở/endscreen và đếm số (`2003`) = 1 token → video thật **dài hơn ước tính ~55–90 s**.
- **Chọn nhóm theo ước tính máy** (`12-18`, `15-20`, `22-26`, biên ±0,5p): **≤ 20,3p → `15-20`** (thật 18:00–21:30, an toàn ≤ 21:10); **≥ 21,7p → `22-26`** (thật 23:00–27:00, an toàn ≥ 23:15); **vùng chết (20,5; 21,5)p** = LỖI chặn (thật ~21:25–23:00, tâm ~21:45–22:50).

### 1.3 Khung chuẩn `12–18` phút (bản 15:00 ≈ 1.950 từ, 7 chương, 7 O-TON ~11 s, ~15 s PAUSE → ước ≈ 14,1p)
*(13:00 ≈ 1.700 từ, 6 chương, 5–6 O-TON; 17:00 ≈ 2.200 từ, 8 chương, 7 O-TON. Thang câu hỏi 4–6 bậc; re-hook 5–7 lần; cú rẽ = thông tin hoặc hệ quả mới mỗi 30–90 s đo bằng nội dung, `[RẼ]` chỉ là dấu cho người dựng, không đếm để chấm.)*

| Hồi | % | Giờ (15:00) | Từ | Ch | O-TON | TB từ/câu | Bắt buộc |
|---|---|---|---|---|---|---|---|
| Cold Open | 0–5% | 0:00–0:45 | ~95 | ch00 | 1 | 6–10 | Mốc giờ điểm vỡ + nghịch lý; `hook_cut` 5,0–6,5 s; HeroCard ≤ 7,0 s; số tiêu đề; cuối Hook (~0:35–0:60) chốt **CTA Nhịp 1** |
| Hồi 1 | 5–20% | 0:45–3:00 | ~300 | ch01 | 1 | 10–13 | **Sa bàn 3D ≤ 1:45** (`depth_dur 6–15 s`); thang câu hỏi; cài P1 |
| Hồi 2 | 20–48% | 3:00–7:15 | ~580 | ch02–03 | 2 | 11–14 | 3–5 lát pho mát; re-hook mỗi 2–3p; cài P2; 0 thung lũng tiểu sử |
| Hồi 3 | 48–64% | 7:15–9:45 | ~300 | ch04 | 2 | **5–12** | Mốc giờ/MET có F-id; cắt chéo tàu ↔ Houston; `[PAUSE]` có chủ đích; 0 băng tử nạn |
| Hồi 4a | 64–74% | 9:45–11:06 | ~200 | ch05 | 0 (3D) | 10–14 | **Trả hứa tiêu đề ≤ 72% (≤ 10:48)**; trả P2; lặng 1–1,5 s sau cú lật |
| Hồi 4b | 74–94% | 11:06–14:06 | ~400 | ch06 | 1 | 10–13 | **Trình tự cố định:** hệ quả (~60–90 từ) → **CTA Nhịp 2** (1 câu hỏi suy ngẫm trực diện 70–85%, KHÔNG nhắc "comment") → di sản ≥ 20 s (~50–100 từ, trả P1) → mất mát 30–60 s (~80–155 từ) khép hình dịu |
| Kết | 94–100% | 14:06–15:00 | ~75 | ch07 | 0 | 9–12 | **CTA Nhịp 3** (10–15 s cuối: dấu ấn kênh chung chung *this channel*, KHÔNG nhắc tên kênh + mời Like & Comment nối Nhịp 2, kèm `## Pinned Comment`; bỏ lời đọc cầu nối End Screen cũ; 0 chào tạm biệt); endscreen 18 s |

### 1.4 Khung mở rộng `18–26` phút (bản 24:00 nhóm `22-26` ≈ 3.150 từ, 10 chương, 9 O-TON ~13 s, ~26 s PAUSE → ước ≈ 22,7p)
*(19:00 nhóm `15-20` ≈ 2.490 từ, 8 chương, 7 O-TON; 26:00 ≈ 3.400 từ, 10 O-TON. Thang câu hỏi 6–8 bậc; re-hook 9–11 lần.)*

| Hồi | % | Giờ (24:00) | Từ | Ch | O-TON | TB từ/câu | Bắt buộc |
|---|---|---|---|---|---|---|---|
| Cold Open | 0–3% | 0:00–0:45 | ~95 | ch00 | 1 | 6–10 | Như 1.3 (cuối Hook ~0:35–0:60 chốt **CTA Nhịp 1**) |
| Hồi 1 | 3–19% | 0:45–4:30 | ~520 | ch01–02 | 2 | 10–13 | Sa bàn ≤ 1:45; 1–3 nhân vật (≤ 1 chi tiết/người) |
| Hồi 2 | 19–48% | 4:30–11:30 | ~930 | ch03–05 | 3 | 11–14 | 4–6 lát pho mát; ≤ 1 kết thúc giả |
| Hồi 3 | 48–64% | 11:30–15:20 | ~440 | ch06 | 2 | **5–12** | Như 1.3; có thể chia 2 nhịp (tàu → Houston → lặng) |
| Hồi 4a | 64–73% | 15:20–17:30 | ~300 | ch07 | 0 | 10–14 | **Trả hứa ≤ 72% (≤ 17:17)** |
| Hồi 4b | 73–96,5% | 17:30–23:10 | ~790 | ch08–09 | 1 | 10–13 | **Trình tự cố định:** hệ quả + điều tra ngắn (≤ ~230 từ) → **CTA Nhịp 2** (1 câu hỏi suy ngẫm trực diện 70–85%, KHÔNG nhắc "comment") → di sản + người còn sống ≥ 20 s → mất mát 30–60 s khép hình dịu |
| Kết | 96,5–100% | 23:10–24:00 | ~75 | ch10 | 0 | 9–12 | **CTA Nhịp 3** (dấu ấn kênh chung chung *this channel*, KHÔNG nhắc tên kênh + Like & Comment; bỏ cầu nối End Screen cũ; 0 chào) + endscreen 18 s |

### 1.5 Luật từng hồi & Bộ luật CTA 3 Nhịp Chuẩn Mới (`CTA Standard v6.0`)
- **Cold Open (0:00–0:45) + CTA Nhịp 1 (~0:35–0:60):** Mở bằng mốc giờ điểm vỡ hoặc `[O-TON]` (0 chào, 0 tiểu sử, **cấm tuyệt đối nhắc đăng ký trong 0–30 s đầu**). 4 nhịp: mốc giờ + vị trí + khoảng cách an toàn → thông số mất kiểm soát → `[O-TON]` điềm tĩnh → nghịch lý + câu hỏi lớn. v5.9: câu đầu 8–12 từ (~3,1–4,6 s) xong trước 5,0 s; `hook_cut` 5,0–6,5 s; HeroCard ≤ 28 ký tự bắt đầu ≥ cut + 0,3 s và ≤ 7,0 s, lặp đúng mốc giờ lời đọc. Ngay cuối Hook (~0:35–0:60), chèn **CTA Nhịp 1** (1–2 câu ≤ 10 s, ≤ 28 từ, 100% Native American English) kêu gọi **subscribe** tự nhiên kéo thẳng vào Hồi 1 — **duy nhất 1 lần nhắc subscribe trong toàn video**, cấm xin sub thô (`smash`, `hit the bell`), cấm nhắc sub lần 2 ở giữa/cuối video.
- **Hook Standard v1.7 (từ `E003+`, Sếp duyệt 2026-12-17; sổ tay A.4 H1–H6, nhãn [S]):** Cold Open đi theo **H1 → H3 → H2 → H4 → CTA Nhịp 1**, gọn trong 0:60. **H1** giây 0–7: cảnh cụ thể (nơi chốn + người/vật + 1 con số) hoặc `[O-TON]` tự rõ nghĩa (đại từ mơ hồ cần 1 câu dẫn, A.8); không mở bằng năm/ngày, bối cảnh Chiến tranh Lạnh, câu triết lý. **H3** ≤ 30 s lời đọc (≈ 78 từ): người hoặc nhóm cụ thể và điều họ có thể mất/chưa biết (*"seven families"*); người có tên trước 1:30 (≈ 232 từ); Ad-Safety 60 s đầu giữ nguyên. **H2** trước 0:35 lời đọc (≈ 90 từ, không tính `[O-TON]`) và trước Nhịp 1: 1 câu hỏi trực tiếp cùng kiểu tiêu đề, hoặc 1 câu khẳng định treo (đặt `<!-- H2 -->` ngay sau câu); mở bằng `[O-TON]` ≥ 12 s thì ≤ 20–25 s lời đọc; treo ≥ 30 s (L4). **H4** trước Nhịp 1: hé 1–3 vật chứng hoặc 1 độ vênh "what they said then / what the record later showed", không hé kết luận. **H5** thân bài: neo lại câu hỏi trung tâm ít nhất 1 lần mỗi 25–30% thời lượng, mỗi lần kèm 1 bằng chứng mới; lời giải dùng lại chữ khóa tiêu đề, **trả hứa ≤ 72%**, được giữ 1 vật chứng "trả sau" ở 85–95%. **H6** bỏ hook dài 95–140 s: phần liệt kê điều lạ dời sang mở Hồi 1 bằng câu khẳng định; lộ trình (*"we'll trace it from… to…"*) chỉ gộp vào câu Nhịp 1 và dùng hết suất meta AI-09 cả tập. Máy `hook_v17.py` (trong `script_check.py`) chỉ cảnh báo. Mẫu hook (E002 Hubble, cấu trúc tham khảo, không chép nguyên): mở bằng người có tên + cái giá → `[O-TON]` → khuyết điểm cụ thể bằng con số → câu hỏi "How does…" → 2 vật chứng (gương dự phòng, ống kính không chui vào được) → Nhịp 1 kèm lộ trình.
- **Hồi 1–2:** Mỗi lát cảnh báo có F-id, tên + vai người quyết định, và vì sao quyết định hợp lý lúc đó. Dramatic irony ≤ 1 câu/chương. Re-hook đóng–mở mỗi 2–3 phút (ưu tiên câu khẳng định); cuối chương 1 câu móc. 1–2 cặp setup–payoff (P2 trả ở 4a). Sa bàn 3D ≤ 1:45 (0% SVG). Không > 2 số/câu; tiểu sử ≤ 1 chi tiết/người.
- **Hồi 3:** ≥ 80% câu 5–12 từ, ≤ 1 câu > 16 từ/phút, hiện tại. Mốc giờ/MET có F-id mỗi 20–40 s. Cắt chéo tàu ↔ Houston (1–3 câu/khối; vị trí + tên lần đầu). 1–2 `[O-TON]` điềm tĩnh; `[PAUSE 0.8s]` giữa khối, `[PAUSE 1.2s]` trước mất tín hiệu, `[PAUSE 1.5s]` sau câu chốt (≤ 6 `[PAUSE]`). Dừng lời tại mốc mất tín hiệu/dữ liệu. Comment `<!-- act3 -->` là **tùy chọn**; máy `storytelling_v15.py` tự nhận Hồi 3 (≥ 2 mốc giờ/MET và ≥ 60% câu ≤ 12 từ).
- **Hồi 4a:** Trả hứa tiêu đề bằng 1 câu cụ thể ≤ 72%. Đủ 4 thông số 3D: vật thể & vị trí, hướng lực/dòng chảy, nhiệt độ/vận tốc/thời gian có F-id, vết hỏng. Kèm `<!-- 3D: F12, F14 — ... -->` (parser gỡ trước TTS, `bang-phu` đọc được).
- **Hồi 4b (trình tự 4 bước):** (1) Giải tỏa & hệ quả kỹ thuật (~60–90 từ bản 15p / ≤ ~230 từ bản 24p) → (2) **CTA Nhịp 2 (~70–85%)**: đúng 1 câu hỏi suy ngẫm trực diện ngay tại nút thắt quyết định nhân văn/kỹ thuật (**KHÔNG nhắc từ "comment/bình luận"** ở nhịp này để không cắt mạch, KHÔNG lặp subscribe) → (3) **Đệm di sản kỹ thuật ≥ 20 s (~50 từ)** → (4) **Mất mát 30–60 s (~80–155 từ)** toàn dữ kiện, gọi tên từng người, không nhạc bi, khép hình dịu.
- **Kết — CTA Nhịp 3 (10–15 s cuối):** 1–2 câu chữ ký nhắc nhớ kênh **chung chung** (`studio-profile.yaml cta_brand`, mẫu chuẩn: *"Every mission leaves a paper trail. On this channel, we read it so the people in it aren't forgotten."*) + mời bấm **Like & Comment** dạng bình chọn/góc nhìn nối lại câu hỏi Nhịp 2 (*vd: "SCE to AUX, or abort?"*, kèm `## Pinned Comment`). **LUẬT CỨNG 2026-12-17 (`v1.6.1`): TUYỆT ĐỐI KHÔNG nhắc chính xác tên kênh** (*Spaceflight Archive* hoặc alias trong `studio-profile.yaml`) ở bất kỳ đâu trong lời đọc kịch bản — chỉ nói chung chung *this channel* / *the channel*. **Bỏ hẳn yêu cầu lời đọc cầu nối End Screen 8–10 s cũ** (thẻ End Screen tự hiện trên nền nhạc nhẹ cuối phim); **cấm tuyệt đối câu chào tạm biệt sáo rỗng** (*"Thanks for watching"*, *"See you next time"*, *"Goodbye"*…). Toàn bộ cả 3 nhịp CTA tuân thủ **100% Native American English**.

### 1.6 Hai chế độ sản xuất & Khuôn `EN-D1/D2/D3`
- **Độc lập EN:** chạy `pack.py` kèm `--add docs/script-blueprint-en.md`; không cần `[BEAT_XX]`.
- **Nhân bản DE → EN:** giữ nguyên văn `transcript_orig` NASA. **Luật "viết lại mù" (chống calque):** mỗi beat DE chỉ rút dữ kiện (F-id), mục đích kịch tính, `[O-TON]` rồi viết tiếng Anh **từ đầu**, không nhìn câu Đức. **Neo `[BEAT_XX]` (`edl_auto_remap.py`):** (1) 1 `[BEAT_XX]` đầu dòng mỗi đoạn; (2) không lặp neo ở 2 đoạn; (3) không đặt `[PAUSE]` trong 1 beat (đặt giữa 2 beat); (4) chạy `edl_auto_remap.py E0XX --dry-run` trước khi đưa Neon.
- **Khuôn `EN-D` (không 2 tập liền nhau cùng mã; ghi đầu kịch bản):**
  - **EN-D1 (Thảm họa điều tra đếm ngược):** điểm vỡ → cảnh báo → đếm ngược (48–64%) → giải mã → di sản (Columbia, Challenger).
  - **EN-D2 (Suýt tử nạn / Giải cứu):** sự cố → 3–4 vấn đề nối tiếp → chuỗi giải quyết → cú lật là lời giải/nguyên nhân phát hiện muộn → hôm nay (Apollo 13, Gemini 8, Apollo 12, Skylab, STS-27).
  - **EN-D3 (Ẩn số lỗi hệ thống):** chi tiết lạ → đếm ngược ngắn sớm (20–30%) → loại trừ giả thuyết → bằng chứng quyết định (60–70%) → đổi hệ thống (Soyuz 11, Apollo 1).
- **Chống trùng câu:** `script_check.py` chặn chuỗi 5 từ trùng > 6% hoặc ≥ 3 câu ≥ 8 từ trùng tập khác — cấm câu chuyển cảnh "chữ ký" lặp lại; ví dụ trong file này chỉ để minh họa.

---

## Native American English

**Mục tiêu:** nghe như lời dẫn phim tài liệu điều tra chuẩn Mỹ (NOVA / PBS / Frontline / Mayday / Real Engineering / MERIDIAN — không chép khuôn ai). Phép thử: *"Một narrator NOVA có đọc câu này nguyên văn không?"* Miễn chấm văn phong cho nguyên văn `[O-TON]`/`transcript_orig` NASA và trích dẫn báo cáo chính thức.

### 2.1 Cấu trúc câu (đo được)
| Quy tắc | Ngưỡng | Ghi chú |
|---|---|---|
| Khoảng cách S–V | ≤ 4 từ chen giữa chủ ngữ chính & động từ chính; 0 mệnh đề phụ/cụm phân từ kẹp giữa; được mở bằng trạng ngữ thời gian/nơi chốn ≤ 4 từ; động từ chính trong ≤ 10 từ đầu (số = 1 từ) | ≥ 90% câu có động từ (câu mốc giờ không động từ không tính) |
| Độ dài câu ngoài Hồi 3 | TB 10–14 từ; **0 câu > 25 từ** (trừ trích nguyên văn) | Hồi 3: 5–12 từ |
| Mệnh đề phụ | ≤ 1 mệnh đề phụ/câu; không lồng `which … that …` | Dài thì tách 2 câu |
| Bị động / Danh từ hóa | Bị động ≤ 1/10 câu; ≤ 1 danh từ `-tion/-ment/-ance` làm chủ ngữ/câu | Chuyển về động từ chủ động |
| Phân từ mở / Câu chẻ | 0 câu `Having been…` / `Given that…`; `It is… that…` ≤ 1/chương | Tránh văn sách giáo khoa |
| Phrasal verbs / Thì / Rút gọn | Ưu tiên *call off, drop out, sign off on*; cảnh đang diễn ra = hiện tại, bối cảnh = quá khứ; rút gọn (*it's, didn't*) ~1 mỗi 2–3 câu (không ở câu số liệu) | Nhất quán trong một đoạn |

### 2.2 Từ vựng, chính tả, false friend Đức → Anh
- **Động từ ngắn, cụ thể:** *hit, slam, crack, climb, drop, fail, call off, sign off*; tránh *occur, utilize, commence, sustain damage, in order to*.
- **Chính tả Mỹ:** *program, center, maneuver, aluminum, gray, color, liftoff, launch pad, Mission Control*. Cấm *whilst, fortnight, programme, centre, maths, in hospital* (trừ tên riêng chính thức).
- **Thành ngữ tài liệu Mỹ:** *red flag, on paper, by the book, a judgment call, the margin for error, signed off on, the numbers didn't add up* — ≤ 1/phút, **0 trong Hồi 3**, không lặp tập liền kề. Cấm: *little did they know, what happened next will shock you, a recipe for disaster, the rest is history, against all odds*.
- **False friend Đức → Anh (bắt buộc soát khi nhân bản):** *eventually* (≠ có lẽ), *actual* (≠ hiện tại), *become* (≠ nhận), *since 16 days* (→ *for 16 days*), *also* đầu câu nghĩa "vậy nên", *make a photo* (→ *take*), *control* nghĩa "kiểm tra" (→ *check*), *in the year 1986* (→ *in 1986*), *already in 1981* (→ *as early as 1981*).

### 2.3 Đơn vị Mỹ làm chính (viết đủ chữ trong kịch bản)
| Đại lượng | Chính (viết đủ chữ cho Brian) | Khi kẹp mét (Liên Xô/Nga, ESA, JAXA, nguồn gốc mét) |
|---|---|---|
| Khoảng cách / độ cao | `miles`; `feet` (< ~100,000 ft dùng feet) | US trước, kẹp mét 1 lần ("about 140 miles — roughly 225 kilometers") |
| Vận tốc / Khối lượng | `miles per hour`, `Mach`; `pounds`, `tons` (`metric tons` nếu tấn mét) | Như trên |
| Nhiệt độ / Áp suất | `degrees Fahrenheit`; `pounds per square inch` | "about 2,900 degrees Fahrenheit — 1,600 Celsius" |

Cấm hệ mét đứng trước cho sứ mệnh NASA; mọi quy đổi phải có trong `facts.md`; viết tắt (`mph`, `°F`) chỉ dùng trên hình/thẻ.

### 2.4 Ví von Mỹ & Nhịp nhấn
- **Kho ví von (cần F-id, ≤ 1/phút, 0 trong Hồi 3 & đoạn mất mát):** *a briefcase / carry-on suitcase*, *a pizza box*, *a school bus*, *a pickup truck*, *a soda can*, *a football field* (100 yards = 300 feet), *a city block*, *a jetliner at cruising altitude* (~35,000 feet), *highway speed* (65–70 mph), *a rifle bullet*, *a kitchen oven tops out around 500 degrees* (đặt cạnh nhau, không nhân/chia °F).
- **Nhịp nhấn Mỹ:** từ quan trọng đứng cuối câu (end-weight); nhịp dài–ngắn–cụt (sau câu 12–16 từ chốt câu 2–5 từ); bộ ba ≤ 1/chương (tính vào ngân sách L3); câu hỏi tu từ ≤ 1/chương (ngoài Cold Open), ≤ 18 từ, **treo ≥ 30 s (≈ 78 từ) và không tự đáp** (L4). **Cảnh báo nhịp câu (chuẩn vidIQ):** tránh để mọi câu liên tiếp đều rơi vào cùng một nhịp cụt; dồn câu ngắn ở Cold Open & Hồi 3, giãn nhịp ở thân bài.

### 2.5 Mẫu Sai → Đúng tiêu biểu
| Nhãn | ✗ Sai | ✓ Đúng |
|---|---|---|
| German-calque | "The engineers, after they the film analyzed had, a request submitted." | "Engineers study the film. Then they ask for pictures." |
| German-calque / AI-03 | "The in the year 1986 occurred accident changed everything." (`changed everything` là từ sáo AI-03) | "After the 1986 accident, the shuttle fleet stayed grounded for 32 months." *(chỉ minh họa; dùng thật cần F-id)* |
| German-calque | "With this, the problem was however not yet solved." | "That didn't fix the problem." |
| German-calque | "It is to be noted that… / One can see that the temperature rises." | "The temperature climbs." |
| German-calque | "The engineers became no photos. / Already in 1981… Since 16 days…" | "The engineers never got their photos. / As early as 1981… for sixteen days." |
| textbook stiffness | "A decision was made by management not to pursue the acquisition of imagery." | "Managers call off the request for pictures." |
| non-native phrasing | "The foam made a strong impact at 877 km/h near the programme centre." | "The foam slams into the wing at more than 500 miles per hour." |
| non-native phrasing | "How does foam break an edge built for 3,000 degrees?" | "How does foam punch a hole in a heat shield rated for nearly 3,000 degrees Fahrenheit?" |

### 2.6 Tự kiểm trước khi đưa Neon (ghi 1 dòng vào nhật ký tập)
1. Đọc to Cold Open & câu > 18 từ: phải lấy hơi giữa chừng → tách.
2. Kiểm bị động ≤ 1/10, 0 câu > 25 từ, 0 mở phân từ, ≥ 90% câu đạt luật S–V (2.1).
3. Soát false friend 2.2 (bắt buộc khi nhân bản); kiểm 0 hệ mét đứng trước cho NASA, mọi đơn vị viết đủ chữ.

---

## 3. Bộ luật giữ cờ xanh quảng cáo `Ad-Safety Guard`

### 3.1 Vùng 60 giây đầu (~120 từ đầu, gồm cả `transcript_orig` `[O-TON]` trong vùng này)
Vi phạm = LỖI NẶNG.
- **Cấm trong ~120 từ lời đọc đầu (≈ 60 s đầu), cả lời đọc lẫn `transcript_orig` của `[O-TON]` trong vùng này;** `gốc*` = mọi từ bắt đầu bằng gốc đó, không phân biệt hoa thường: death, dead, die, died, dies, dying, kill*, fatal*, corpse*, body/bodies (chỉ người, không áp cho "body flap"), remains (chỉ người), blood*, burn*, fire*, flames, ignit*, explod*, explos*, blew up, blown apart, fireball, inferno, crash*, disaster*, catastroph*, tragedy, tragic*, horror*, horrif*, gruesome, scream*, agony, suffocat*, perish*, victim*, doomed, last words, final words, loss of crew. Áp cả cho thuật ngữ động cơ (engine burn, thrusters fire, ignition).
- Thay bằng thông số mất kiểm soát (*"seventeen minutes from landing"*, *"At 73 seconds, the data stops."*). Apollo 1: chữ "fire" chỉ dùng sau 1:00.

### 3.2 Toàn kịch bản
- **Cấm toàn kịch bản:** burned/burnt alive, charred, body parts, corpses, gruesome, gory, horrific death, blown to pieces/bits, scream*, agony, death trap, flying coffin, suicide, last/final words.
  *(Thay: loss of crew, the crew did not survive, structural breakup, thermal breach, cabin depressurization, last transmission.)*
- **Từ cảnh báo (chỉ sau 60 s):** `died / death / killed` chỉ trong đoạn mất mát 30–60 s, ≤ 3 lần cả tập; `explosion / exploded` sai kỹ thuật cho Challenger (dùng *structural breakup*); `disaster / tragedy / catastrophe` ≤ 2 lần cả tập (ưu tiên *accident*); `fire` (Apollo 1) không tính từ cảm xúc (*"a fire in a cabin filled with pure oxygen"*).

### 3.3 Băng gốc `[O-TON]` & hình theo vụ
Luật chung: cấm phát audio lúc tổ bay tử nạn và cấm trích chữ lời phi hành đoàn trong giây phút sinh tử; không đòi cận cảnh thi thể/lửa thiêu/vụ nổ lặp lại; đoạn mất mát 30–60 s không nhạc bi, khép bằng hình dịu PD.
- **Columbia STS-107:** Được phát CAPCOM 8:59:15 EST, MMACS ↔ Flight trước 8:59:32, CAIB. Cấm phát/trích lượt trả lời bị cắt 8:59:32; "comm check" chỉ sau 60 s, ≤ 1 lần ≤ 8 s. Vệt mảnh vỡ Texas: ngoài 60 s đầu, ≤ 1 lần, toàn cảnh xa ≤ 4 s.
- **Challenger STS-51-L:** Được phát tới *"Roger, go at throttle up"* (T+70 s); PAO ≤ 1 lần sau 60 s. Cấm phát & cấm trích chữ băng khoang lái (crew cabin / OIS tape — NASA chỉ có transcript). Mây khói T+73 s: ≤ 1 lần toàn cảnh, không slow-motion, ngoài 60 s đầu, không thumbnail.
- **Apollo 1 (AS-204):** Được phát băng thử nghiệm trước sự cố, điều trần 1967. Cấm mọi băng và trích chữ trong lúc cháy. Ảnh khoang sau sự cố: ≤ 1 ảnh toàn cảnh ≤ 3 s.
- **Soyuz 11:** Liên lạc thường lệ trước tách khoang (`lang: non_en`); không dựng âm thanh giả, cấm footage thu hồi khoang có tổ bay.
- **Tier A (Apollo 12, Gemini 8, Apollo 13, Skylab, STS-27):** băng gốc chuyên môn dùng đầy đủ.

---

## 4. Tối ưu kịch bản cho giọng Brian (`eleven_multilingual_v2`, 155 WPM, `min_match 0.95`)

### 4.1 Dấu câu & Độ dài đoạn (1 đoạn = 1 lượt TTS, không SSML)
- **Em-dash `—`:** luôn cách hai bên (`edge — and`), ≤ 1 cặp/câu. **Cấm `...` / `…` và `( )`** — dùng dấu chấm hoặc `[PAUSE 0.8s/1.2s/1.5s]` dòng riêng.
- **Gạch nối từ ghép:** hạn chế (`left wing`, `real time`). **`[O-TON id]`:** dòng riêng, `id` là token đầu (`[O-TON o01]`).
- **Độ dài đoạn:** thường 2–4 câu (35–65 từ); Hồi 3: 1–2 câu (10–28 từ); **sàn ≥ 10 từ/đoạn** (tránh tụt < 85%).

### 4.2 Viết số, mốc giờ, đơn vị, viết tắt & Khớp giọng Mỹ
- **Giờ/Ngày:** `8:59 a.m.`, `8:59 and 32 seconds`, `Eastern time` lần đầu rồi bỏ (cấm `08:59 EST`, `08:59:32`); `February 1st, 2003` (cấm `2/1/2003`, `1st of February`).
- **Số & Đơn vị:** `Mach 18.3`, `1.67 pounds`, `200,700 feet`, `40 percent`; viết đủ chữ đơn vị Mỹ (`pounds`, `feet`, `miles per hour`, `degrees Fahrenheit`), cấm `lb/ft/mph/°F`.
- **Mã sứ mệnh (`STS-107`):** đưa vào `qa/lexicon-test/terms.txt`. Whisper có thể tách `STS-107` thành 2 token (`sts` + `107`); nếu tụt gần 85%, giảm tần suất mã (dùng *"Columbia"*, *"the shuttle"*).
- **Viết tắt (`RCC`, `TPS`, `MMT`, `CAIB`):** lần đầu kèm tên đầy đủ; **không thêm trước** vào `profile/lexicon-en.yaml` (chỉ thêm khi đọc sai ở `--audition`).
- **Khớp giọng Brian:** end-weight (từ khóa cuối câu); nhấn bằng câu cụt & vị trí từ (0 IN HOA/in nghiêng); câu hỏi ≤ 18 từ một mệnh đề; chính tả Mỹ khớp Whisper `en`.

---

## 5. Cinema Storytelling & Anti-AI Fingerprint Standard (v1.5, áp từ `E002+`, MrBeast/Sếp duyệt 2026-12-17)

Áp từ `profile/config.yaml storytelling_v15.from: E002` (tập E001 giữ chuẩn cũ theo luật cứng 16/17). Máy `storytelling_v15.py` chỉ trả `warns` + `rows` + `info`, **0 `errs` mới**.
- **Miễn trừ tự động:** `[O-TON …]` (tạo ranh giới `seg`, cắt hỏi–đáp & chuỗi câu cụt); trích dẫn `"…" “…”` (giữ dấu kết câu); 25 s chữ ký `cta_brand`; câu hỏi Nhịp 2; Hồi 3 (máy tự nhận khi ≥ 2 mốc giờ/MET và ≥ 60% câu ≤ 12 từ, hoặc `<!-- act3 -->` tùy chọn). Cold Open: ~95 từ đầu.

### 5.1 Bộ luật kể chuyện điện ảnh L0–L7 (EN)
- **L0 — Mốc thời gian điện ảnh (4 kỹ thuật bắt buộc):** *lời đọc gánh cảm giác thời gian, màn hình gánh ngày tháng chính xác.*
  1. **Trần mốc ngày lịch tuyệt đối trong lời thoại:** trần mặc định **≤ 5 mốc/tập** (nhóm ngắn EN `12–18` phút: **≤ 4**). **Ngoại lệ L0 (Sếp chốt 2026-12-17):** **chấp nhận > 5 mốc (hoặc > 4 với tập ngắn) nếu mốc thời gian đó thực sự rất quan trọng và người xem cần biết chính xác** (đổi sang khoảng cách tương đối sẽ mất nghĩa/mất mạch). Máy vẫn cảnh báo mềm `[L0]` từ mốc thứ 6 (thứ 5 với tập ngắn); Neon High đánh dấu `bỏ: [L0] ~dòng N — mốc bản lề đặc biệt quan trọng cần biết chính xác (ngoại lệ L0)` (0 điểm trừ) khi xứng đáng. Chuỗi niên biểu cấm ≥ 3 năm khác nhau trong 1 đoạn. Mốc đồng hồ (giờ/MET/T-minus): ngoài Hồi 3 ≤ 1/chương; trong Hồi 3 không giới hạn.
  2. **Chỉ đọc thành lời khi là cột mốc bản lề thật sự** gắn xương sống & `promise.md` (ngày phóng, biến cố, hạ cánh/mất tín hiệu, bước ngoặt lớn). **Cấm tuyệt đối đọc thành lời** ngày họp, ký biên bản, nộp báo cáo, thử nghiệm phụ, bổ nhiệm — **kể cả khi chưa chạm trần 5** (Neon trừ −2 ở `L0-ii`).
  3. **Ngày phụ — làm đồng thời:** lời đọc đổi sang khoảng cách hoặc áp lực thời gian (*"four months after…"*, *"by the next morning"*, *"with 45 hours of power left"*) **và** màn hình gánh ngày chính xác qua thẻ 2 cấp (`HeroCard` Cấp 1 ở Cold Open/cao trào; `infocard` mốc Cấp 2 cho ngày phụ, tôn trọng trần 4 lớp chữ/phút, không lặp ngày đã đọc).
  4. **Dẫn bằng hành động / cảm giác / hệ quả, không mở bằng *"On <date>…"*:** tối đa 1 câu mở bằng ngày lịch ngoài Hồi 3 (`date_open_re`); câu thứ 2+ bị máy cảnh báo `[L0]` (vào `self_fix`). Biến thể máy không bắt (*"It is April 1970."*, *"1969: …"*) do Neon chấm tay ở `L0-iv`.
- **L1 (Nhịp câu):** câu cụt (≤ 5 từ; Cold Open / Hồi 3: ≤ 4 từ) đứng sau câu dài hơn (khuyến nghị ≥ 10 từ). Không để ≥ 3 câu cụt liền nhau (`AI-06`; 2 câu liền ngoài vùng đặc biệt = `AI-06s`, 0đ). Mở bằng liên từ (*And, But, Then, So, Yet, Or*) ≤ 10% (`AI-06o`, −1 một lần/tập). **0 câu > 25 từ** (`L1`, chỉ trừ ở nhãn Native "0 câu > 25 từ"). TB 10–14 từ, CV (~0,33) và ≤ 5 từ (≤ 12%) chỉ là số đo.
- **L2 (Một đoạn, một con số chủ):** 1 số chủ + hệ quả cảm nhận được; ≤ 2 số/đoạn và ≤ 2 số/câu (không tính năm, giờ, ngày, mã tàu/động cơ, số thứ tự; cặp quy đổi US + mét = 1 số). Miễn trừ: Hồi 3, `[O-TON]`.
- **L3 (Câu chốt, bộ ba, châm ngôn — ngân sách 1/chương):** tổng `AI-01`, `AI-02`, `AI-04` ≤ 1 câu/chương (câu 1 = `info`, không trừ, không tự sửa; từ câu 2 = `[L3]`). *No…×3* / *without…×3* ≤ 1/tập.
- **L4 (Không tự hỏi tự đáp, không chỉ đường):** câu hỏi chỉ hợp lệ khi trả lời sau ≥ 30 s (≈ 78 từ) hoặc không trả lời thẳng; ngoài Cold Open ≤ 1 câu/chương (Nhịp 2 được miễn, nhưng câu kế không được trả lời ngay). Lời dặn meta (*Remember…*, *Keep … in mind*) ≤ 1/tập (lần 1 = `info`).
- **L5 (Móc cuối chương luân phiên):** xoay vòng 3 kiểu: hình ảnh cụ thể / `[O-TON]` / sự thật chưa giải thích. Không 2 chương liền kết bằng *But/And/Then/Yet* + điều sắp tới (`AI-08`); cấm khuôn đúc sẵn.
- **L6 (Người có tên hành động, cái giá thay tính từ):** mỗi chương (≥ 80 từ) có ≥ 1 người có tên/vai cụ thể hành động, quyết định hoặc chờ (`L6`, −2 Mục 3, một lần/chương). Mỗi đỉnh căng nói cái giá nếu hỏng (60 s đầu: cái giá bằng thông số mất kiểm soát theo Ad-Safety). Cấm nhãn cảm xúc rỗng (`AI-10`, Mục 5) khi ±1 câu không có điều kiện/hạn chót.
- **L7 (Bối cảnh đẩy chuyện; giải thích một lần):** cắt lối nói đi đường vòng (*interestingly, incidentally, by the way, has nothing to do with, that's another story*) và tóm tắt thừa (`AI-11`).

### 5.2 Danh mục chống dấu vân tay AI — EN (`AI-01`…`AI-15`, thước NOVA / PBS / Frontline)
- `AI-01` (ngân sách L3): *X is not just A. It is B.*; *It is A. But it is B.*; *isn't about X — it's about Y*; *not just X — Y* (≤ 13 từ, loại *not only… but also*); *Not a bug. A hardware failure.*; cặp lặp chủ ngữ (*Apollo 12 wasn't lucky. Apollo 12 was prepared.*); *less about X and more about Y*; *not because of X, but because of Y*.
- `AI-02` (ngân sách L3): *No×3*, *without×3* (≤ 1/tập); 3 câu liền mở cùng một từ (trừ mạo từ, đại từ).
- `AI-03` (Mục 5 `ai-fingerprint`): hạng A (*delve, testament, tapestry, seamless, pivotal, profound, unassuming, fateful, haunting, stark reminder/contrast/warning, underscore, in the annals, changed everything, game-changer, nothing short of, a reminder that, beacon, unwavering, meticulous, intricate, embark, realm, crucially, inevitably, at its core/heart, razor-thin, against all odds, (far) more than just*, *navigate* nghĩa bóng, *the political/media/competitive landscape*); hạng B ≤ 1/gốc/tập (*quietly, silently, silence* trừ *radio silence*, *relentless, chilling, crucial, vital* trừ *vital signs*, *paramount, grim, eerie, ominous, cascading*).
- `AI-04` (ngân sách L3): *Space doesn't forgive*, *physics doesn't negotiate*, *becomes the trap*, *refuses to die*, *a quiet killer*, *ticking time bomb*, *hidden in plain sight*, kết chương *Sometimes / In the end / Ultimately…*.
- `AI-05` (Mục 5 `ai-fingerprint`): *At first glance, On the surface, In reality, The truth is, seemingly*, cặp *On paper… → But/In reality…* (*on paper* đứng riêng hợp lệ), *looks harmless. But…*.
- `AI-06` (Mục 5 `ai-fingerprint`): ≥ 3 câu cụt liền; `AI-06o` (> 10% mở liên từ, −1 một lần/tập); `AI-06s` (2 câu cụt liền, 0đ).
- `AI-07` (Mục 5 `ai-fingerprint`): *Why…? Because…; The answer?; What does this mean?*
- `AI-08` (Mục 2): *And then everything changed; Nobody saw it coming; The worst was yet to come; It was only the beginning; Little did they know…*
- `AI-09` (Mục 5 `ai-fingerprint`): lời dặn meta lần 2+ (*Here is why/the puzzle/the thing, ^Remember…, keep … in mind, Let's look, It is going to matter*) & mở công thức (*To understand why…, we have to go back; Fast forward to…; Our story begins…; This is the story of…; Let's go back/rewind*).
- `AI-10` (Mục 5 `ai-fingerprint`): *nerve-wracking, devastating, terrifying, tense, harrowing, heart-stopping, nail-biting, nightmare, desperately, on edge, held their breath, dramatic* khi ±1 câu không có điều kiện/hạn chót. Từ thuộc Ad-Safety 3.1 thì Ad-Safety quyết; `devastating` là `AI-10` thường.
- `AI-11` (Mục 2): *So that is why/the answer; In other words; Put simply; In short; To sum up*.
- `AI-12` (Mục 5 `ai-fingerprint`, gộp với `textbook stiffness` trừ 1 lần): mở *Having, Given that, Driven by, Armed with, Faced with, Fueled by*; đuôi phân từ essay (*, sealing their fate / underscoring / highlighting / cementing / paving the way / setting the stage / forever altering / ushering in / marking a turning point / leaving [người] stunned*); chuỗi danh từ hóa *the X-tion of the Y-tion* với ≥ 3 danh từ trừu tượng ngoài danh từ kỹ thuật.
- `AI-13` (Mục 5 `ai-fingerprint`): *The clock is ticking; race against time; time stood still; deafening silence; history was made; the world held its breath; the stakes couldn't be higher; the rest is history*.
- `AI-14` (Mục 5 `ai-fingerprint`): phó từ đệm ≤ 1/gốc/tập (*literally, truly, incredibly, absolutely, utterly, genuinely, remarkably*).
- `AI-15` (Mục 5 `ai-fingerprint`): *The result:; The culprit:; There was just one problem:; One thing was missing:; — and then, silence.*

### 5.3 Kỹ thuật viết thay (cho Opus)
1. Động từ của người có tên, đặt cạnh một đồng hồ, thay cho tính từ.
2. Tương phản bằng 2 hành động đặt cạnh nhau, không bằng 2 danh từ.
3. Mỗi con số phải trả lời câu "rồi sao?".
4. Kết chương bằng thứ quay được: màn hình, một câu `[O-TON]`, một vật.
5. Không nói thành lời bài học; không thêm mệnh đề phân từ `-ing` gắn đuôi để "giải thích ý nghĩa" sự kiện.
6. Nhịp đến từ độ dài câu khác nhau, không từ việc câu nào cũng ngắn.
7. Ad-Safety trước, văn hay sau.
