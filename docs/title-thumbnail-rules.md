# Title & Thumbnail Rules — Spaceflight Archive (EN)

Tuân theo Hiến pháp Lõi (`core/rules/channel-dna.md`) và chuẩn bố cục E008 áp từ tập `E001`.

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
4. **Số phương án giao kho**: luôn giao đúng **2 phương án** (`PA1` khuyên dùng dùng đúng Hook text Sếp đã chốt, vidIQ ≥ 80; `PA2` khác hướng rõ về chủ thể/bố cục/cảm xúc, vidIQ ≥ 70); Sếp chọn khi đăng.

### 3.8 Chuẩn bố cục E008 (Áp ngay từ E001)
1. **Chủ thể bên PHẢI**: ảnh thật tách nền (hoặc 3D Technical Studio Model rõ là mô hình) cỡ lớn bên phải, tràn mép trên–dưới, 1 chủ thể duy nhất, mép cắt sạch qua `check_cutout.py`.
2. **Đồ họa chuyển đổi bên TRÁI–TRÊN**: layer `role: "graphic"` (PNG nền trong) thể hiện sự chuyển đổi/sự cố kỹ thuật + mũi tên trắng dày + mốc năm/nhãn cực ngắn.
3. **Hook text 2 dòng góc DƯỚI–TRÁI**:
   - Đúng **2 dòng chữ IN HOA**, tổng 2–6 từ (khuyên 2–4 từ), không dùng câu trích nghiêng (`quote`), không nhãn AI, không logo kênh.
   - **Dòng 1**: màu trắng (`white`), cỡ chữ nhỏ hơn dòng 2.
   - **Dòng 2**: màu vàng rực (`#FFD400` / `#FFC800`, được phối vàng + trắng), cỡ chữ to hơn dòng 1 (điểm nhấn), viền đen + bóng đổ rõ trên màn hình nhỏ 168 px.
4. **Góc dưới–phải trống** (chừa chỗ cho đồng hồ thời lượng YouTube). File xuất `< 2 MB`, kiểm đa thiết bị `168 px / 360 px / 1280 px` giữa 5 đối thủ tiếng Anh.
