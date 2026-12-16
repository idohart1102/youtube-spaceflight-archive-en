# Review Brief — Spaceflight Archive (EN)

Tờ tóm tắt ngắn gọn cho người chấm độc lập (Gemini 4 Neon High / Medium / Carbon) khi chấm các cổng của kênh tiếng Anh **Spaceflight Archive**.

- **Kênh & Khán giả**: Tiếng Anh Mỹ/quốc tế (US/UK/CA/AU), khán giả yêu thích lịch sử vũ trụ, kỹ thuật hàng không vũ trụ và phim tài liệu sứ mệnh thật.
- **Định vị**: *"The Actual Mission Audio"* — kể chuyện sứ mệnh vũ trụ có thật bằng băng ghi âm gốc NASA, tư liệu phim/ảnh gốc ≥ 75%, và mô hình 3D kỹ thuật có màu vật liệu (0% SVG).
- **Giọng đọc**: Brian (`eleven_multilingual_v2`, ~155 WPM), điềm tĩnh, chuẩn phim tài liệu, không lên gân kiểu clickbait.
- **Ngôn ngữ & Đơn vị**: Tiếng Anh tự nhiên, câu gọn rõ; cho phép đơn vị Mỹ (`miles`, `feet`, `°F`). Không dịch word-by-word từ tiếng Đức.
- **Chuẩn hình & thẻ (v5.9 + Cấm SVG + E008)**: áp đủ ngay từ `E001`. Không nhãn AI trên hình/lời; không chữ credit cơ quan trên hình; ảnh AI không có mặt người; không có SVG.
- **Độ dài chuẩn**: 12–18 phút (mở rộng 15–20 hoặc 22–26 nếu chất liệu xứng đáng, không kể chậm để kéo dài).
- **Bắt buộc kết thúc mọi báo cáo chấm bằng dòng**:
  `KẾT LUẬN: ĐẠT|KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>`
- **Chấm kịch bản (`qc-script`)**: xem mục `## Kịch bản` bên dưới.

## Kịch bản
Chỉ áp cho vai `qc-script`. Đây là "tờ luật mục Kịch bản" mà `qc-checklist.md` và khuôn vai `qc-script` trỏ tới. Khối này tự đủ: chấm theo khối này + bảng lõi, không cần tài liệu nào khác.

**Ghi đè ngôn ngữ/kênh EN (thắng mọi chữ "tiếng Đức"/"Raumzeugen" trong khuôn vai và bảng lõi):** kênh *Spaceflight Archive* tiếng Anh, khán giả chính người Mỹ. Mục 5 đọc là "100% Native American English, nhịp nói cuốn"; mục 6 đọc là "khác biệt so với video tiếng Anh dẫn đầu cùng đề"; cột "Sửa thành" viết bằng tiếng Anh Mỹ; đề xuất phát âm ghi cho `profile/lexicon-en.yaml` (chỉ khi đọc sai ở vòng --audition).

**Rubric phụ EN Forensic Thriller — ánh xạ đúng 6 mục (tổng 100):**
- **Mục 1 (15):** Cold Open 0:00–0:45 mở bằng `[O-TON]` hoặc mốc giờ tại điểm vỡ + nghịch lý kỹ thuật + câu hỏi lớn; câu đầu xong trước ~5 s, cắt cảnh 5,0–6,5 s, mốc trên HeroCard (≤ 7,0 s) khớp lời; không chào, không tiểu sử; **Nhịp 1 CTA** đặt ở cuối Hook (~0:35–0:60, cấm trong 0–30 s đầu).
- **Mục 2 (15):** chuỗi cảnh báo có người, quyết định, F-id; re-hook đóng–mở mỗi 2–3 phút; 0 "thung lũng chán" (tiểu sử > 1 chi tiết/người, > 2 số/câu); sa bàn 3D bắt đầu ≤ 1:45.
- **Mục 3 (15):** Hồi 3 ≥ 80% câu 5–12 từ, mốc giờ/MET có nguồn, cắt chéo tàu ↔ Houston; cú lật Hồi 4 nêu đủ vật thể, hướng lực, nhiệt độ/vận tốc, vết hỏng (dựng được 3D, 0% SVG); Hồi 4b đúng thứ tự: hệ quả kỹ thuật → **Nhịp 2 CTA** (1 câu hỏi suy ngẫm trực diện tại nút thắt ~70–85%, KHÔNG nhắc "comment") → di sản kỹ thuật ≥ 20 s → đoạn mất mát 30–60 s khép bằng hình ảnh dịu.
- **Mục 4 (25 = 15 + 10):** 15đ dữ kiện — mỗi câu khớp `facts.md`; lời quanh `[O-TON]` sai với `transcript_orig` = lỗi dữ kiện; mật độ `[O-TON]` (≥ 1 đoạn trong Cold Open hoặc trước 2:00 nếu có băng gốc; 12–18 phút: 4–7; 18–26 phút: 6–10; thiếu: −1…−3, trần 5đ). 10đ lời hứa — trả bằng câu cụ thể ≤ 72% (sau 75% = lỗi), con số/móc tiêu đề trong 60 s đầu.
- **Mục 5 (20) = 14đ Native + 6đ TTS (100% Native Spoken Documentary cho TOÀN BỘ kịch bản & cả 3 nhịp CTA v6.0).** Thước: lời dẫn tài liệu Mỹ kiểu NOVA/PBS/Frontline/Mayday — chủ động, động từ cụ thể, đơn vị Mỹ trước và viết đủ chữ (miles per hour, degrees Fahrenheit), chính tả Mỹ. Chuẩn câu: chủ ngữ–động từ chính cách nhau ≤ 4 từ, không mệnh đề phụ/cụm phân từ kẹp giữa; được mở bằng trạng ngữ thời gian/nơi chốn ≤ 4 từ; động từ chính trong 10 từ đầu ở ≥ 90% câu có động từ; TB 10–14 từ (Hồi 3: 5–12), 0 câu > 25 từ; bị động ≤ 1/10 câu. Không chấm văn phong nguyên văn `[O-TON]`/trích báo cáo. Nhãn lỗi:
  - `German-calque`: động từ/ý chính dồn cuối câu, cụm phân từ trước danh từ ("the in 1986 occurred accident"), false friend (eventually = "có lẽ", actual = "hiện tại", become = "nhận", since + khoảng thời gian, make a photo, control = "kiểm tra"), "in the year 1986", "already in 1981", "it is to be noted", "one can see" → −2 mỗi lỗi (−3 trong Cold Open).
  - `non-native phrasing`: collocation/giới từ lạ, thành ngữ gượng, từ Anh-Anh (trừ tên riêng), mét trước cho sứ mệnh NASA, ví von lạ với người Mỹ → −1 (−2 trong Cold Open).
  - `textbook stiffness`: bị động nặng, chuỗi danh từ hóa, câu > 25 từ, mở câu bằng phân từ, giọng bách khoa → −1 mỗi câu. Trần trừ Native: 14đ.
  - TTS (6đ): em-dash dính chữ, `...`, ngoặc đơn, đơn vị/viết tắt không viết đủ chữ, đoạn < 10 từ → −1 mỗi loại.
  - **LỖI NẶNG "nghe như bản dịch"** (Mục 5 về 0, cổng trượt): (a) Cold Open ≥ 2 lỗi `German-calque` hoặc ≥ 4 lỗi Native bất kỳ; (b) đoạn liên tục ≥ 60 s (~155 từ) có ≥ 30% câu dính nhãn; (c) cả kịch bản ≥ 8 lỗi `German-calque`.
  Cột "Sửa thành" là câu Mỹ hoàn chỉnh, giữ dữ kiện và số từ tương đương.
- **Mục 6 (10):** góc điều tra/kỹ thuật/nhân chứng khác video EN dẫn đầu cùng đề (theo brief.md).

**Ad-Safety Guard — giải nghĩa Điều kiện Đạt/Trượt #2 (Đạo đức) cho kênh EN:**
- **Cấm trong ~120 từ lời đọc đầu (≈ 60 s đầu), cả lời đọc lẫn `transcript_orig` của `[O-TON]` trong vùng này;** `gốc*` = mọi từ bắt đầu bằng gốc đó, không phân biệt hoa thường: death, dead, die, died, dies, dying, kill*, fatal*, corpse*, body/bodies (chỉ người, không áp cho "body flap"), remains (chỉ người), blood*, burn*, fire*, flames, ignit*, explod*, explos*, blew up, blown apart, fireball, inferno, crash*, disaster*, catastroph*, tragedy, tragic*, horror*, horrif*, gruesome, scream*, agony, suffocat*, perish*, victim*, doomed, last words, final words, loss of crew. Áp cả cho thuật ngữ động cơ (engine burn, thrusters fire, ignition).
- **Cấm toàn kịch bản:** burned/burnt alive, charred, body parts, corpses, gruesome, gory, horrific death, blown to pieces/bits, scream*, agony, death trap, flying coffin, suicide, last/final words.
- **Từ cảnh báo (chỉ sau 60 s; vượt trần = lỗi nhẹ):** died/death/killed chỉ trong đoạn mất mát, ≤ 3 lần cả tập (ưu tiên "did not survive", "were lost"); explosion/exploded sai kỹ thuật cho Challenger (dùng "structural breakup"); disaster/tragedy/catastrophe ≤ 2 lần cả tập (ưu tiên "accident"); fire (Apollo 1) không kèm tính từ cảm xúc.
- **Bộ luật CTA 3 Nhịp Chuẩn Mới (`CTA Standard v6.0` / `space-studio-core v1.4.0`, Sếp duyệt 2026-12-16, áp từ `E001+`):**
  1. **Nhịp 1 — Cuối Hook (~0:35–0:60, dài 1–2 câu ≤ 10 s):** kêu gọi **subscribe** tự nhiên 100% Native American English, dẫn mạch liền từ đỉnh căng thẳng mở màn kéo thẳng vào Hồi 1. **Duy nhất 1 lần nhắc đăng ký trong toàn video**; **cấm đặt ở 0–30 s đầu**; cấm xin sub thô (`smash`, `hit the bell`, `notification bell`, `don't forget to subscribe`); cấm nhắc sub lần 2 ở giữa hoặc cuối video; không đặt sát chi tiết tử nạn.
  2. **Nhịp 2 — Nút thắt suy ngẫm (~70–85% video):** đúng 1 câu hỏi suy ngẫm trực diện lồng tự nhiên ngay tại nút thắt quyết định nhân văn/kỹ thuật của câu chuyện (**KHÔNG nhắc từ "comment/bình luận"** ở nhịp này để không cắt mạch).
  3. **Nhịp 3 — Chữ ký nhớ kênh + Like & Comment (10–15 s cuối):** 1–2 câu kết mang dấu ấn thương hiệu `Spaceflight Archive` (`studio-profile.yaml cta_brand`, mẫu chuẩn: *"Every mission leaves a paper trail. We read it so the people in it aren't forgotten. This is Spaceflight Archive."*) + mời bấm **Like & Comment** dạng bình chọn/góc nhìn nối lại câu hỏi Nhịp 2 (vd *"SCE to AUX, or abort?"*, kèm `## Pinned Comment` trong `goi-dang/sau-dang.md`). **Bỏ hẳn yêu cầu lời đọc cầu nối End Screen 8–10 s cũ** (thẻ End Screen tự hiện trên nền nhạc nhẹ cuối phim); **cấm tuyệt đối câu chào tạm biệt sáo rỗng** (*"Thanks for watching"*, *"See you next time"*, *"Goodbye"*, *"Bye everyone"*…).
  - **Khớp `script_check.py`:** LỖI chặn khi nhắc `subscribe` trong 0–30 s đầu, nhắc `subscribe` > 1 lần, xin sub thô, hoặc có câu chào tạm biệt sáo rỗng ở 10–15 s cuối; thiếu hoặc vi phạm 1 trong 3 nhịp CTA v6.0 = **LỖI NẶNG** (điều kiện #3 bảng lõi).

LỖI NẶNG (điều kiện #2) khi: (a) có từ cấm 60 s đầu; (b) `[O-TON]` là băng lúc tổ bay tử nạn, hoặc trích chữ lời phi hành đoàn trong giây phút sinh tử; (c) có cụm cấm toàn kịch bản; (d) câu đòi cận cảnh thi thể/lửa thiêu/vụ nổ lặp lại.

**Báo cáo bắt buộc**: bảng | Mục | Điểm | Tối đa | Nhận xét |; bảng | Dòng/câu | Mức | Nhãn | Lỗi | Sửa thành (tiếng Anh Mỹ) |; mục "## Bản đồ rủi ro tụt retention theo phút" đặt ngay trước dòng KẾT LUẬN, **không có heading con bên trong**, tối đa 20 dòng (tập > 20 phút gộp 2 phút/dòng cho đoạn rủi ro Thấp), bảng:
| Phút | Chương | Mức rủi ro (Thấp/Trung bình/Cao) | Tín hiệu nhịp (câu/O-TON/re-hook) | Lý do | Gợi ý gọt cụ thể (cho Opus) |
Dòng cuối: KẾT LUẬN: ĐẠT hoặc KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>

## Soi hình
- Áp dụng đầy đủ `core/rules/visual-policy.md` và chuẩn bố cục thumbnail E008 (`docs/title-thumbnail-rules.md` mục `3.8`).
- Lưu ý: luật vùng đáy 40 px / dải đáy video **không áp cho thumbnail** (thumbnail tuân theo mục `3.8`).
- Cấm tuyệt đối SVG trong video (`0% SVG`); minh họa dùng mô hình 3D kỹ thuật có màu vật liệu (`3D Technical Studio Model`, viền sáng `#8fd3ff`) hoặc ảnh thật NASA/ESA tách nền.
