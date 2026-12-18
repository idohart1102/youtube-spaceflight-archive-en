# Title & Thumbnail Rules — Spaceflight Archive (EN)

Tuân theo Hiến pháp Lõi (`core/rules/channel-dna.md`) và **Space Studio Thumbnail Standard v2.1** (`core/rules/title-thumbnail-rules.md`, khóa trong `space-studio-core v1.3.0`, áp ngay từ tập `E001`).

### 2.1 Luật cứng tiêu đề (Hard Title Rules — EN)
1. **Độ dài**: 45–70 ký tự (tới 75 ký tự chỉ khi có hậu tố `– Original Audio`).
2. **Đúng sự thật 100%**: mọi con số, mốc thời gian, lời trích radio NASA phải có nguồn xác minh trong `facts.md`.
3. **Không clickbait / giật gân**: cấm `NASA CONFIRMS`, `SHOCKING`, `INSANE`, `BREAKING`, `Horror`, `corpses`, `real footage`, `made no sense`.
4. **Không in hoa cả từ** (trừ viết tắt kỹ thuật hợp lệ như `NASA`, `ISS`, `SCE`, `AUX`, `CO2`, `JPL`, `CAPCOM`).
5. **Không emoji**, không dấu `|` hai tập liên tiếp cùng bộ áo.
6. **Luôn kèm ngữ cảnh — không tên riêng ít người biết, không mã kỹ thuật đứng trơ (`code_text_from: 1`; Sếp chốt 2026-12-07 và 2026-12-11)**: áp cho **cả tiêu đề lẫn chữ trên thumbnail (Hook text)**; người xem phải hiểu ngay đó là gì.
   - **Tên riêng ít người biết** (người, dự án, thiết bị không phổ thông với khán giả Mỹ) không đứng trơ: kèm vai trò/ngữ cảnh (bài học E008 kênh Đức: viết `the woman behind Hubble`/`NASA's first chief astronomer` thay vì chỉ `Nancy Grace Roman`). Tên neo phổ thông (`APOLLO 13`, `HUBBLE`, `NASA`) vẫn được dùng như mục 2.3.1.
   - **Mã kỹ thuật/số trơ** phải có chữ giải thích: viết `Alarm 1202` thay vì `1202`, `Switch SCE to AUX` thay vì `SCE/AUX` không ngữ cảnh.
7. **Xoay vòng khuôn (`rotation_from: 1`)**: ghi mã khuôn `K1–K10` vào `research/so-dong-goi.md` ngay khi chốt; không lặp lại khuôn trong 2 tập gần nhất cùng kênh.
8. **Duyệt đầu tập 2 bước (từ E001)**: Chốt Chủ đề → Chốt đồng thời **Tiêu đề (EN + nghĩa VI)**, **Hook text 2 dòng trên thumbnail (EN + nghĩa VI)** và **Khuôn dự kiến `T1–T5`** (kèm `portrait_approved` nếu dùng `T5`) với Sếp qua MrBeast trước khi viết kịch bản.

### 2.3 Ghép tiêu đề với Thumbnail & Hook text (Pairing Rules)
1. **Đủ ngữ cảnh 1 giây (`topic_anchor_allowed`)**: cho phép giữ từ khóa neo chủ đề (tên tàu/sứ mệnh/hành tinh như `APOLLO 12`, `HUBBLE`, `VOYAGER 1`) trong Hook để khán giả hiểu ngay trong 1 giây, nhưng cấm copy nguyên cụm 3 từ tiêu đề hay lặp câu tiêu đề.
2. **Lời hứa thống nhất (`promise.md`)**: câu hỏi lớn trong tiêu đề và tình huống trên thumbnail phải được đặt ra trong 30 giây đầu và giải quyết trọn vẹn trong kịch bản.
3. **Định vị kênh (*The Actual Mission Audio*)**: ưu tiên câu nói radio lịch sử từ băng gốc NASA làm hook text thumbnail (2–6 từ, IN HOA, ngắn gọn, có lực) khi phù hợp với sự kiện.
4. **Số phương án giao kho, Xoay khuôn & Thang điểm vidIQ**: luôn giao đúng **2 phương án khác khuôn thật (`PA1 != PA2` trừ `same_layout_reason`, PA1 không lặp tập liền trước cùng kênh)**; PA1 bắt buộc giữ đúng Hook text Sếp đã chốt ở Bước 2. Tầng 1 bắt buộc ĐẠT 100% (`thumb_layers.py` + `gpt_review.py thumb` + `qc-thumbnail` đính kèm mẫu DNA + mẫu đúng khuôn: điểm ≥ 85, 0 lỗi nặng, `Khớp DNA kênh ≥ 80/100`, `Khuôn hợp chuyện: PASS`, `Curiosity Gap: PASS`, `Phép thử 1 giây: PASS`, chặn Spoiler bằng hình). Tầng 2 vidIQ giữ nguyên ngưỡng v2.0: `≥ 80` Tốt, `70–79` Đạt, `65–69` chỉ ĐẠT khi là Hook Sếp chốt + đã tối ưu hình ≥ 1 vòng, `< 65` Trượt (làm lại hình giữ nguyên Hook); khi bỏ qua ghi rõ `vidiq: SKIPPED (<lý do>)`. Sếp chọn khi đăng.

### 3.8 Bộ 5 Khuôn Linh Hoạt `T1–T5` & `thumb_brand` Spaceflight Archive EN — Standard v2.1 (Áp ngay từ E001)
1. **Phần nền (`background` / `plate`) giàu chiều sâu**: ảnh thật NASA/ESA (cắt nền hoặc toàn khung `plate` ≥ 640 px, cấm upscale tạo sinh) HOẶC ảnh nền AI hợp bối cảnh (`origin: "ai_bg"`), ánh sáng đồng bộ chủ thể; máy **chặn cứng** nền phẳng/gradient trơn PowerPoint (`bg_left_std < 0.015`, `bg_local_hp_std < 0.006`).
2. **5 khuôn linh hoạt (`T1–T5`)**: `T1 Toàn cảnh` (`plate` toàn khung hoặc 1 chủ thể lớn trên nền thật/`ai_bg`) · `T2 Bằng chứng` (cắt cận chi tiết / tài liệu gốc + khung 4 góc `focus-bracket` hoặc cô lập màu `isolate`) · `T3 Đối chiếu` (2 ảnh thật, dải chuyển mượt 15–25%, cấm AI) · `T4 Con số` (con số khổng lồ bên trái là khối to nhất + chủ thể phải, hook ≤ 4 từ) · `T5 Nhân chứng` (ảnh lưu trữ PD người thật có `portrait_approved`, cấm mặt người AI).
3. **Phụ kiện tùy chọn — mặc định 0 mũi tên (tổng ≤ 1)**: mũi tên cong `thumb-kit` chỉ bật khi có `arrow_reason` thật (`T1/T3/T4`); ưu tiên khung 4 góc xanh băng `#38BDF8` (hoặc `#FF9F1C`) trên `T2`; cấm mũi tên thẳng PowerPoint, vòng tròn đỏ, clipart.
4. **Nhận diện riêng kênh EN (`thumb_brand` trong `studio-profile.yaml`) & Locale EN**:
   - Đúng **2 dòng chữ IN HOA** (`Barlow Condensed ExtraBold`), 2–6 từ (T4 ≤ 4 từ), tối đa 14 ký tự/dòng, dấu phẩy hàng nghìn (`22,500`), không `quote`, không nhãn AI, không logo.
   - **Vùng chữ linh hoạt:** ưu tiên `bl` / `tl` (cho phép `bl | tl | bc`, **cấm tuyệt đối `br`** ô thời lượng YouTube).
   - **Dòng 1**: màu trắng (`#FFFFFF`), cỡ nhỏ hơn dòng 2.
   - **Dòng 2**: màu nhấn riêng kênh EN **Hổ phách / Cam vàng ấm `#FF9F1C`** (`accent_name: amber_warm`, khác sắc thái với Vàng rực `#FFD400` của kênh DE Raumzeugen) + viền đen + đổ bóng; ngoại lệ đóng `accent: "ice"` dùng xanh băng `#7DD3FC` chỉ cho chủ đề băng/nước đá/cryo.
   - **Curiosity Gap & Zero Spoiler (chữ lẫn hình)**: bắt buộc câu hỏi/nghịch lý; máy tự chặn cụm tiết lộ đáp án (`THE ANSWER`, `ANSWER:`, `SOLVED`…), mã kỹ thuật khô đứng trơ, và copy nguyên cụm tiêu đề; không đánh rớt oan cách nói tự nhiên về sự cố phần cứng thật (`FUEL CELLS DEAD`).
5. **Góc dưới–phải (`br`) luôn trống** (chừa chỗ ô thời lượng YouTube). File xuất `< 2 MB`, kiểm đa thiết bị `168 px / 360 px / 1280 px` giữa 5 đối thủ tiếng Anh.
