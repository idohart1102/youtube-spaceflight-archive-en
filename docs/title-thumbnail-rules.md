# Title & Thumbnail Rules — Spaceflight Archive (EN)

Tuân theo Hiến pháp Lõi (`core/rules/channel-dna.md`) và **Bộ luật Thumbnail Chuẩn Toàn Hệ Thống v2.0** (`core/rules/title-thumbnail-rules.md`, áp ngay từ tập `E001`, thay thế hoàn toàn các mục rời rạc cũ của E008 / E009 / E010).

### 2.1 Luật cứng tiêu đề (Hard Title Rules — EN)
1. **Độ dài**: 45–70 ký tự (tới 75 ký tự chỉ khi có hậu tố `– Original Audio`).
2. **Đúng sự thật 100%**: mọi con số, mốc thời gian, lời trích radio NASA phải có nguồn xác minh trong `facts.md`.
3. **Không clickbait / giật gân**: cấm `NASA CONFIRMS`, `SHOCKING`, `INSANE`, `BREAKING`, `Horror`, `corpses`, `real footage`, `made no sense`.
4. **Không in hoa cả từ** (trừ viết tắt kỹ thuật hợp lệ như `NASA`, `ISS`, `SCE`, `AUX`, `CO2`, `JPL`, `CAPCOM`).
5. **Không emoji**, không dấu `|` hai tập liên tiếp cùng bộ áo.
6. **Mã kỹ thuật kèm chữ giải thích (`code_text_from: 1`)**: không để số/mã đứng trơ một mình (viết `Alarm 1202` thay vì `1202`, `Switch SCE to AUX` thay vì `SCE/AUX` không ngữ cảnh).
7. **Xoay vòng khuôn (`rotation_from: 1`)**: ghi mã khuôn `K1–K10` vào `research/so-dong-goi.md` ngay khi chốt; không lặp lại khuôn trong 2 tập gần nhất cùng kênh.
8. **Duyệt đầu tập 2 bước (từ E001)**: Chốt Chủ đề → Chốt đồng thời **Tiêu đề (EN + nghĩa VI)** và **Hook text 2 dòng trên thumbnail (EN + nghĩa VI)** với Sếp qua MrBeast trước khi viết kịch bản.

### 2.3 Ghép tiêu đề với Thumbnail & Hook text (Pairing Rules)
1. **Không lặp từ**: tiêu đề và 2 dòng chữ Hook trên thumbnail phải bổ sung cho nhau (tạo khoảng trống tò mò giữa hình + hook và tiêu đề), không lặp nguyên cụm từ chính.
2. **Lời hứa thống nhất (`promise.md`)**: câu hỏi lớn trong tiêu đề và tình huống trên thumbnail phải được đặt ra trong 30 giây đầu và giải quyết trọn vẹn trong kịch bản.
3. **Định vị kênh (*The Actual Mission Audio*)**: ưu tiên câu nói radio lịch sử từ băng gốc NASA làm hook text thumbnail (2–6 từ, IN HOA, ngắn gọn, có lực) khi phù hợp với sự kiện.
4. **Số phương án giao kho & Thang điểm vidIQ v2.0**: luôn giao đúng **2 phương án khác hướng thật** (khác Hook hoặc khác chủ thể chính, cấm chỉ đổi màu nền); PA1 bắt buộc giữ đúng Hook text Sếp đã chốt ở Bước 2 (cấm tự đổi Hook chỉ để chạy điểm vidIQ). Tầng 1 bắt buộc ĐẠT 100% (`thumb_layers.py` + `thumb-kit` + `gpt_review.py thumb` + `qc-thumbnail` kèm 2 ảnh mẫu chuẩn: điểm ≥ 85, 0 lỗi nặng, Độ giống phong cách ≥ 80/100, Curiosity Gap PASS). Tầng 2 vidIQ: `≥ 80` Tốt, `70–79` Đạt, `65–69` chỉ ĐẠT khi là Hook Sếp chốt + đã tối ưu hình ≥ 1 vòng, `< 65` Trượt (làm lại hình giữ nguyên Hook); khi bỏ qua ghi rõ `vidiq: SKIPPED (<lý do>)`. Sếp chọn khi đăng.

### 3.8 Chuẩn bố cục 2 vùng bất đối xứng — Standard v2.0 (Áp ngay từ E001)
1. **Nền 16:9 có kết cấu thật**: starfield / Milky Way / Hubble / nebula + tối nhẹ góc dưới-trái; máy **chặn cứng** nền đen phẳng PowerPoint (`bg_left_std < 0.015`).
2. **Chủ thể bên PHẢI (~38–42%)**: 1 chủ thể ảnh thật tách nền (hoặc 3D Technical Studio Model tách nền sạch 100%) cỡ cực lớn tràn mép trên–dưới; máy **chặn cứng** dán ảnh khung chữ nhật còn nền trời/phòng. Cấm mặt người AI; cấm chân dung người thật trừ ngoại lệ có cờ `portrait_approved: "<YYYY-MM-DD>"`.
3. **Đồ họa chuyển đổi bên TRÁI–TRÊN**: 1 mũi tên trắng cong mượt khóa trong `core/assets/thumb-kit/` (cấm mũi tên ngoài kit / mũi tên thẳng PowerPoint / ≥ 2 mũi tên / clipart) + vật phụ/sơ đồ + nhãn sứ mệnh + mốc số liệu. Thứ bậc `Hook L2 > Hook L1 > Số liệu > Nhãn sứ mệnh (≤ 60% L1)`; luật 1 trong 2 và trần ≤ 4 khối toàn ảnh.
4. **Hook text 2 dòng góc DƯỚI–TRÁI & Locale EN**:
   - Đúng **2 dòng chữ IN HOA** (`Barlow Condensed ExtraBold`), 2–6 từ, tối đa 14 ký tự/dòng, dấu phẩy hàng nghìn (`22,500`), không `quote`, không nhãn AI, không logo.
   - **Dòng 1**: màu trắng (`#FFFFFF`), cỡ chữ nhỏ hơn dòng 2.
   - **Dòng 2**: mặc định màu **VÀNG RỰC (`#FFD400`)** + viền đen + bóng đổ; màu xanh băng (`accent: "ice"`) là danh sách đóng chỉ dùng cho chủ đề băng/nước đá/cryo.
   - **Curiosity Gap & Zero Spoiler**: bắt buộc câu hỏi/nghịch lý; máy tự chặn cụm tiết lộ đáp án (`THE ANSWER`, `ANSWER:`, `SOLVED`...), mã kỹ thuật khô đứng trơ, và từ trùng danh từ/động từ chính tiêu đề; không đánh rớt oan cách nói tự nhiên về hỏng hóc thiết bị có thật (`FUEL CELLS DEAD`).
5. **Góc dưới–phải trống** (chừa chỗ ô thời lượng YouTube). File xuất `< 2 MB`, kiểm đa thiết bị `168 px / 360 px / 1280 px` giữa 5 đối thủ tiếng Anh.
