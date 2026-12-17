# Bảng QC có thang điểm
Dùng cùng `docs/review-brief.md`. Mỗi mục có điểm tối đa; người chấm trừ điểm theo lỗi và ghi lý do. Ngưỡng nằm ở `core/config.yaml` (mục pass):
- Chương: từ 85 điểm.
- Bản cuối: từ 85 điểm, mục tiêu 90.
- Mọi cổng: 0 lỗi nặng.

Thang trừ chung, áp ở mọi bảng dưới:
- Mỗi **lỗi nặng** trừ hết điểm của mục đó, và cổng không được ĐẠT dù tổng điểm cao.
- Mỗi **lỗi nhẹ** trừ 1-3 điểm, tùy mức người xem nhận ra.

## Kịch bản (Neon High, tối đa 3 vòng, tổng 100 điểm; từ E010, Sếp duyệt 2026-12-11)
| Mục | Điểm | Nội dung chấm |
|---|---:|---|
| 1. Hook 30 giây đầu và khoảng trống tò mò | 15 | 3 câu đầu có kéo người vừa bấm thumbnail ở lại không? Có mở khoảng trống tò mò mạnh buộc người xem chờ câu trả lời không? **Từ Hook v1.7** (`hook_v17.from`: DE E013+, EN E003+; sổ tay A.4 H1–H6) chấm theo 4 phần: **H1 4đ** (giây 0–7 cảnh cụ thể: nơi chốn + người/vật + 1 con số, hoặc O-Ton tự rõ nghĩa; không mở bằng bối cảnh lịch sử, câu triết lý, ngày tháng) · **H2 5đ** (khoảng trống trung tâm — câu hỏi trực tiếp hoặc câu khẳng định treo — trước giây 35 lời đọc ≈ 76 chữ DE / 90 từ EN, không tính O-Ton, và trước Nhịp 1; cùng kiểu hỏi với tiêu đề; không trả lời trong ≥ 30 s; mở bằng O-Ton ≥ 12 s thì ≤ 20–25 s lời đọc; không đọc nguyên văn khẩu hiệu thumbnail) · **H3 3đ** (người/nhóm cụ thể và điều họ có thể mất/chưa biết trong ≤ 30 s lời đọc: **2đ**; người có tên trước giây 90: **1đ**; 60 s đầu vẫn Ad-Safety) · **H4 3đ** (trước Nhịp 1 hé 1–3 vật chứng cụ thể hoặc 1 độ vênh "lúc đó nói gì / hồ sơ sau này cho thấy gì", không hé kết luận; không AI-05, không ":" kịch tính AI-15). Độ khớp tiêu đề/thumbnail vẫn chấm ở Mục 4 (không chấm kép). Cảnh báo máy `Hook v1.7 [H1/H2/H3]` ở `qa/script_check.md` chỉ là gợi ý, Neon xác nhận hoặc ghi `bỏ:`. |
| 2. Giữ chân (retention, open loops, chống tụt nhịp) | 15 | Mỗi 2-3 phút có **thông tin hoặc hệ quả mới** (re-hook). Không đếm `?`, *Doch/Aber/But*, `[RẼ]`. Bắt thẳng các "thung lũng chán" ở phút 5-15. Từ v1.5 (`storytelling_v15.from`: DE E013+, EN E002+): trừ `AI-08` (móc đúc khuôn hoặc 2 chương liền kết bằng liên từ + điều sắp tới) −2 mỗi lần; `AI-11` −1 mỗi câu; `L7` −1 mỗi lần. **Từ Hook v1.7** (DE E013+, EN E003+): `H5` −1 mỗi dải 25–30% thời lượng không neo lại khoảng trống trung tâm kèm 1 bằng chứng mới (nhắc lại câu hỏi suông không tính), **nằm trong** trần −6 của v1.5. Trần trừ v1.5 trong Mục 2: −6 (gồm cả `H5`). |
| 3. Sức hút cốt truyện (căng thẳng, cao trào, giải tỏa) | 15 | Có xung đột/đánh cược rõ (stakes), điểm lắng, cú lật đáng giá; tránh văn Wikipedia. Từ v1.5: `L6` −2 mỗi chương không có người có tên/vai cụ thể hành động, quyết định hoặc chờ (**trừ một lần mỗi chương**, không trừ thêm cho chủ ngữ tập thể); đỉnh căng không nói cái giá nếu hỏng −2 mỗi đỉnh (Neon chấm tay). **`AI-10` không trừ ở Mục 3** (chấm ở Mục 5). Máy ghi info "không lấy được tên" thì Neon chấm L6 bằng tay cùng mức. |
| 4. Dữ kiện, lời hứa & mốc thời gian (L0, L2) | 25 | **Giữ nguyên tiêu chí gốc** (Hook v1.7 không chấm kép mốc trả hứa và độ khớp tiêu đề/thumbnail ở đây): dữ kiện khớp `facts.md`, không câu nào thiếu căn cứ (15đ); lời hứa tiêu đề trả trước mốc 75% và con số/móc tiêu đề rõ trong 60 giây đầu (10đ). **Từ v1.5 bổ sung 4 nhóm chấm L0/L2** (chi tiết ngay dưới bảng: máy tổng trừ tối đa −8; Neon chấm tay L0 kỹ thuật ii–iv tổng trừ tối đa −6; kèm **ngoại lệ L0 > 5 mốc**). |
| 5. 100% Native Spoken Documentary & Anti-AI | 20 | Thuần văn nói phim tài liệu bản ngữ cho TOÀN BỘ kịch bản & cả 3 nhịp CTA (`studio-profile.yaml native_voice`). **DE (từ E013+) = 12 Native + 8 Anti-AI:** 12 Native giữ chuẩn DACH cao cấp (*ARTE / Terra X / Simplicissimus*), cấm `Amtsdeutsch`, dấu dịch, bị động rườm rà, câu > 22 chữ vượt 1/chương (`L1`) trừ ở nhãn Native "câu rườm rà" (không trừ thêm ở phần AI); 8 Anti-AI trừ −1 mỗi câu có `AI-03, 05, 06, 07, 09, 10, 12, 13, 14, 15`, `L3`, `L4` (1 câu nhiều mã = −1; câu dính cả Native và AI chỉ trừ nhãn nặng hơn); `AI-06o` **−1 một lần/tập**; `AI-06s` 0đ; `info` 0đ; trần 8 (`AI-08`, `AI-11` đã ở Mục 2). **EN giữ 100% Native American English (14đ Native + 6đ TTS)**; từ E002+ thêm nhãn `ai-fingerprint` nằm trong 14đ Native theo Phương án C (−1 mỗi câu có mã AI/L3/L4 như DE, `AI-06o` −1 một lần/tập, **trần 6**; `L1` chỉ trừ ở nhãn "0 câu > 25 từ"; từ thuộc Ad-Safety blueprint 3.1 thì Ad-Safety quyết, `ai-fingerprint` không trừ thêm; `devastating` là `AI-10` thường). |
| 6. Điều mới và góc nhìn riêng | 10 | Khác biệt rõ so với các video cùng chủ đề. |

**Cách chấm Mục 4 — Dữ kiện, lời hứa & mốc thời gian (áp từ `storytelling_v15.from`: DE E013+, EN E002+):**
1. **Tiêu chí gốc (giữ nguyên):** dữ kiện có nguồn trong `facts.md`, bám trọn lời hứa `promise.md` (con số/móc trong 60 s đầu, trả trước mốc 75%).
2. **Cảnh báo máy `L0` / `L2` (tổng trừ tối đa −8):**
   - Mỗi cảnh báo `L0` đã xác nhận: −1 (`L0` gồm: trần ngày lịch mặc định ≤ 5 / tập ngắn ≤ 4, chuỗi niên biểu ≥ 3 năm/đoạn, mốc đồng hồ ngoài vùng thời gian thực, câu thứ 2+ mở bằng ngày lịch).
   - **Ngoại lệ L0 (Sếp chốt 2026-12-17):** cho phép Neon High đánh dấu `bỏ: [L0] ~dòng N — mốc bản lề đặc biệt quan trọng cần biết chính xác (ngoại lệ L0)` với **0 điểm trừ** khi mốc vượt trần > 5 (hoặc > 4 với tập ngắn) thật sự là mốc bản lề đặc biệt quan trọng mà người xem cần biết chính xác (đổi sang khoảng cách tương đối sẽ mất nghĩa/mất mạch).
   - `L2`: −1 mỗi đoạn vi phạm (đoạn > 2 số hoặc câu > 2 số; 1 cảnh báo/đoạn; cặp quy đổi US + mét tính là 1 số).
3. **Neon High chấm tay L0 kỹ thuật (ii)–(iv) (tổng trừ tối đa −6; không trừ lại câu máy đã bắn):**
   - **(ii) `L0-ii` — Chỉ đọc cột mốc thật sự:** mỗi ngày lịch đọc thành lời mà không phải cột mốc bản lề gắn xương sống/lời hứa (ngày họp, ký biên bản, nộp báo cáo, thử nghiệm phụ, bổ nhiệm): **−2**, **kể cả khi chưa chạm trần 5**.
   - **(iii) `L0-iii` — Khoảng cách tương đối + thẻ 2 cấp:** mỗi ngày phụ không đổi thành khoảng cách/áp lực thời gian: −1; mỗi ngày chính xác cần cho mạch truyện bị bỏ khỏi lời nhưng không ghi lên kế hoạch thẻ (Cấp 1 `HeroCard` hoặc Cấp 2 `infocard` mốc): −1. (Vượt trần 4 lớp chữ/phút thuộc `card-rules.md` / `plan_lint`, không trừ ở đây.)
   - **(iv) `L0-iv` — Dẫn bằng hành động / cảm giác / hệ quả:** mỗi câu hoặc mở chương kiểu biên niên máy không bắt (*„Es ist der 5. September 1977.“*, *"It is April 1970."*, *„1969: …“*, chuỗi trạng ngữ thời gian đầu câu liên tiếp): −1, kèm 1 câu viết lại mẫu.
4. **Quy tắc một bệnh, một mục, một mã:** Neon đọc mục `## Storytelling v1.5`, xác nhận hoặc ghi `bỏ: [mã] ~dòng N — lý do` vào mục "Cảnh báo máy đã bỏ"; dòng `info` không bao giờ trừ; bổ sung câu máy sót ghi `(máy sót)` ở cuối ô Lỗi.

**Điều kiện bắt buộc Đạt/Trượt** (0 điểm; vi phạm một điều là **LỖI NẶNG**, trượt cổng ngay):
1. **Tuyệt đối không khai báo AI trong kịch bản, lời đọc** (không nhắc giọng tổng hợp, ảnh AI hay bất kỳ câu báo AI nào; khai báo AI chỉ đặt ở mô tả video).
2. **Đạo đức**: tôn trọng người chết; phê phán rõ khi dính Quốc xã.
3. **Đủ 3 CTA chuẩn v6.0 (CTA Standard v6.0 — 3 nhịp, sổ tay A.12; áp từ `cta_v6.from`: DE E013+, EN E001+; E010–E012 giữ v5.8 cũ; cập nhật `v1.6.1` 2026-12-17)**: (1) Nhịp 1 cuối Hook (~0:35–0:60, 1–2 câu ≤ 10 s): duy nhất 1 lần nhắc đăng ký tự nhiên, cấm 0–30 s đầu, cấm xin sub thô, cấm nhắc sub lần 2; (2) Nhịp 2 (~70–85%): đúng 1 câu hỏi suy ngẫm trực diện tại nút thắt, KHÔNG nhắc từ "comment/bình luận"; (3) Nhịp 3 (10–15 s cuối): dấu ấn/nhắc nhớ kênh chung chung (`studio-profile.yaml cta_brand`, không chứa tên kênh) + mời Like & Comment nối Nhịp 2, bỏ lời đọc cầu nối End Screen 8–10 s cũ, cấm tuyệt đối câu chào tạm biệt sáo rỗng. **CẤM nhắc chính xác tên kênh** (tên kênh/alias trong `studio-profile.yaml`) ở bất kỳ đâu trong lời đọc kịch bản — chỉ nói chung chung là kênh (*diesen Kanal* / *this channel*).

Báo cáo bắt buộc có mục **Bản đồ rủi ro tụt retention theo phút** (`docs/review-brief.md` mục "Kịch bản").

## Bảng cũ cho kịch bản E001-E009 (Neon High, tối đa 3 vòng)
Tập đang chạy không đổi bảng chấm (luật cứng 17). `gemini_run.py` tự chọn bảng theo mã tập (`core/config.yaml script_rubric.from`).

| Mục | Điểm |
|---|---|
| Dữ kiện khớp `facts.md`, không câu nào thiếu căn cứ | 20 |
| Lời hứa của tiêu đề được trả trước mốc 75%; con số của tiêu đề có trong 60 giây đầu | 15 |
| Cấu trúc: mở giữa cảnh, thang câu hỏi, cú rẽ, không lặp chương | 20 |
| Đạo đức: tôn trọng người chết; phê phán khi dính Quốc xã | 10 |
| Tiếng Đức tự nhiên, đọc thành tiếng trôi chảy | 20 |
| Điều mới so với video tiếng Đức cùng đề | 10 |
| Lời đọc không có câu nào báo AI: giọng tổng hợp, ảnh AI (từ E002) | 5 |

## Giọng (Neon High, tối đa 3 vòng từ E008, F7; E001-E007 tối đa 2 vòng)
| Mục | Điểm |
|---|---|
| Tên riêng, số, năm, ngày, giờ đọc đúng và nhất quán | 40 |
| Không nuốt chữ, lặp chữ, sót câu | 25 |
| Âm sắc đều, không tiếng thở gắt, không lạc giọng | 20 |
| Ngữ điệu: câu hỏi, câu chốt, liệt kê | 15 |

## Ảnh ghép (GPT 6.2 sol, mỗi cảnh tối đa 2 lượt trượt)
Chấm theo từng cảnh, ĐẠT hoặc SỬA; không chấm điểm. Chỉ tiêu: cảnh trượt ở vòng 1 không quá 5%.

## Chương (Neon High, mỗi chương tối đa 2 vòng sửa)
| Mục | Điểm |
|---|---|
| Hình khớp lời, đúng lúc | 25 |
| Âm thanh: nhạc dưới giọng, tắt đúng chỗ, SFX tiết chế, tiếng gốc rõ | 20 |
| Chữ trên hình: tên chương (chỉ tên, không "KAPITEL"/số chương), thẻ, nhãn đúng luật (chỉ người/nơi/thời điểm, chỉ lần đầu, không nhãn loại hình, hình đứng thay không nhãn, tối đa 1 dấu FALSCH / X đỏ), đọc được; từ E003: chú thích hình khó hiểu đúng sự thật, cần thiết, không kiểu slide, hình đứng thay chỉ mô tả đúng cái trong hình; người nói không rõ tên có vai trò + nguồn + năm, dòng tên đọc được trên điện thoại; từ E006: thẻ thông tin (nhân vật / mốc / tàu-thiết bị) đúng `facts.md`, mang thông tin mới, không che hình mở, không đè phụ đề, thanh dòng thời gian chương gọn (card-rules mục 7); **từ E008 (v5.9)**: lần chuyển cảnh đầu `5,0–6,5 s` + bắt buộc `HeroCard ≤ 7,0 s`, dùng `callouts`/`brackets` thay vòng nét đứt, chữ/thẻ đè chủ thể là **LỖI NẶNG**, không chữ trong dải 40 px đáy, chủ thể sa bàn/minh họa cách đáy ≥ 180 px | 15 |
| Chuyển động, điểm cắt, không rác tư liệu | 15 |
| Đúng thời đại, đúng vật | 15 |
| Giọng đọc đúng | 10 |

## Bản cuối (Neon High, tối đa 2 vòng sửa)
| Mục | Điểm |
|---|---|
| Giữ chân: mở đầu, nhịp, không chỗ muốn tua | 20 |
| Hình khớp lời, không lặp cảnh | 20 |
| Âm thanh tổng thể | 15 |
| Đúng thời đại, nhãn, chú thích và đồ họa đúng (từ E003: chú thích hình khó hiểu, vai trò người nói vô danh; **từ E008 v5.9**: chuyển cảnh đầu `5,0–6,5 s` + `HeroCard ≤ 7,0 s`, chữ/thẻ không đè chủ thể, không vòng nét đứt, không chữ trong dải 40 px đáy) | 15 |
| Lời hứa của tiêu đề và thumbnail được trả | 15 |
| Giọng đọc đúng | 10 |
| 15-20 giây cuối trống; không chữ nguồn, credit, giấy phép trên hình (từ E003; E001-E002: màn hình nguồn có) | 5 |

## Thumbnail (Carbon Med, tối đa 3 vòng; vidIQ chấm bắt buộc, hết credit thì báo MrBeast)
Theo `title-thumbnail-rules.md`. **Từ E009 chấm theo mục 3.8** (chuẩn bố cục E008, thắng mọi điểm cũ xung đột): chữ vàng viền đen, mũi tên trắng + đồ họa bên trái-trên cùng chủ thể lớn bên phải, chủ thể chạm đáy/góc dưới phải không có chữ đều là ĐÚNG. Đạt khi không vi phạm luật cứng và đọc được ở cỡ 168×94. vidIQ (luật v5.7 mục 3.6 điểm 8): **PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ** (E001-E005 mỗi bản ≥ 80); dưới ngưỡng thì sửa, từ 85 thì dừng.

## Gói đăng (Neon Med)
| Mục | Điểm |
|---|---|
| Dòng đầu mô tả: một cảnh cộng câu hỏi lớn, khớp lời hứa, không lộ cú lật | 25 |
| Chương cụ thể, mốc khớp bản dựng | 15 |
| Quellen, Bild- und Tonmaterial, Zitate đủ và đúng | 25 |
| Transparenz đúng | 15 |
| Hashtag và tag đúng nội dung, không nhồi | 10 |
| Tiếng Đức đúng chính tả, lời trung tính với đề nhạy cảm | 10 |
