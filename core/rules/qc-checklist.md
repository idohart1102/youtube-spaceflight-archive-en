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
| 1. Hook 30 giây đầu và khoảng trống tò mò | 15 | 3 câu đầu có kéo người vừa bấm thumbnail ở lại không? Có mở khoảng trống tò mò mạnh buộc người xem chờ câu trả lời không? |
| 2. Giữ chân (retention, open loops, chống tụt nhịp) | 15 | Mỗi 2-3 phút có đóng vòng cũ và mở vòng tò mò mới (re-hook) không? Bắt thẳng các "thung lũng chán" (tiểu sử khô, đọc số liệu dài) dễ làm người xem tua hoặc tắt ở phút 5-15. |
| 3. Sức hút cốt truyện (căng thẳng, cao trào, giải tỏa) | 15 | Có xung đột hoặc đánh cược rõ (stakes), điểm lắng cảm xúc, cú lật đáng giá; tránh văn phong đọc bài Wikipedia. |
| 4. Dữ kiện khớp `facts.md` và trả lời hứa của tiêu đề | 25 | Dữ kiện đúng `facts.md`, không câu nào thiếu căn cứ (15đ); lời hứa của tiêu đề trả trước mốc 75% và con số hoặc móc của tiêu đề rõ trong 60 giây đầu (10đ). |
| 5. 100% Native Spoken Documentary, nhịp nói cuốn | 20 | Thuần văn nói phim tài liệu bản ngữ cho TOÀN BỘ kịch bản & cả 3 nhịp CTA (cấu hình theo kênh tại `studio-profile.yaml native_voice`): DE chuẩn DACH cao cấp (*ARTE / Terra X / Simplicissimus*), sắc gọn, gần gũi mà nghiêm túc, **cấm tuyệt đối `Amtsdeutsch`** (kiểu *"Wer ..., kann ... abonnieren"*), cấm dấu vết dịch Anh/Việt, cấm bị động rườm rà, dùng ngôi `du` tự nhiên; EN giữ chuẩn **100% Native American English** (14đ Native + 6đ TTS). |
| 6. Điều mới và góc nhìn riêng | 10 | Khác biệt rõ so với các video tiếng Đức cùng chủ đề. |

**Điều kiện bắt buộc Đạt/Trượt** (0 điểm; vi phạm một điều là **LỖI NẶNG**, trượt cổng ngay):
1. **Tuyệt đối không khai báo AI trong kịch bản, lời đọc** (không nhắc giọng tổng hợp, ảnh AI hay bất kỳ câu báo AI nào; khai báo AI chỉ đặt ở mô tả video).
2. **Đạo đức**: tôn trọng người chết; phê phán rõ khi dính Quốc xã.
3. **Đủ 3 CTA chuẩn v6.0 (CTA Standard v6.0 — 3 nhịp, sổ tay A.12; áp từ `cta_v6.from`: DE E013+, EN E001+; E010–E012 giữ v5.8 cũ)**: (1) Nhịp 1 cuối Hook (~0:35–0:60, 1–2 câu ≤ 10 s): duy nhất 1 lần nhắc đăng ký tự nhiên, cấm 0–30 s đầu, cấm xin sub thô, cấm nhắc sub lần 2; (2) Nhịp 2 (~70–85%): đúng 1 câu hỏi suy ngẫm trực diện tại nút thắt, KHÔNG nhắc từ "comment/bình luận"; (3) Nhịp 3 (10–15 s cuối): chữ ký nhớ tên kênh (`studio-profile.yaml cta_brand`) + mời Like & Comment nối Nhịp 2, bỏ lời đọc cầu nối End Screen 8–10 s cũ, cấm tuyệt đối câu chào tạm biệt sáo rỗng.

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
