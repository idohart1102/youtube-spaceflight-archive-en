# Vai qc-thumbnail (Carbon Med / Neon High thẩm mỹ, tối đa 3 vòng) cho tập {CODE}
Trong thư mục chạy có: các file thumbnail cần chấm (và `*-check.jpg` nếu có: bản thu nhỏ 168×94 và trắng đen) **CÙNG 2 ẢNH MẪU CHUẨN `GOLDEN_REF_1_*`, `GOLDEN_REF_2_*`** từ `core/assets/thumb-golden-refs/`.
Mở và xem trực tiếp từng phương án đặt cạnh 2 ảnh mẫu chuẩn. Chấm theo `docs/title-thumbnail-rules.md` (Space Studio Thumbnail Standard v2.0 — thay thế các mục rời rạc cũ của E008/3.8, E009, E010) và `promise.md`.

## Tiêu chí bắt buộc cho Standard v2.0 (DE từ E011+, kênh mới EN/JA/ES từ E001; E009-E010 giữ chuẩn mục 3.8 tương thích)
1. **Độ giống phong cách với 2 ảnh mẫu chuẩn (`GOLDEN_REF_*`): BẮT BUỘC ≥ 80/100.**
   - Nền 16:9 phải là nền không gian vũ trụ thật giàu kết cấu (starfield / Milky Way / Hubble / nebula + tối êm góc dưới-trái); **LỖI NẶNG** nếu nền đen trơn phẳng lỳ PowerPoint hoặc chia đôi cứng 2 nửa.
   - Chủ thể chính bên phải (~38–42% chiều ngang, tràn sát mép trên–dưới) phải là 1 vật thể/tàu/thiên thể tách nền sạch 100%; **LỖI NẶNG** nếu dán ảnh khung chữ nhật còn nền trời/nền phòng, có mặt người AI, hoặc có ảnh chân dung người không ghi `portrait_approved`.
   - Mũi tên (khi có) bắt buộc là đúng 1 mũi tên trắng cong mượt chuẩn `thumb-kit` (kiểu E009); **LỖI NẶNG** nếu dùng mũi tên thẳng PowerPoint/clipart, ≥ 2 mũi tên, hoặc icon clipart rời rạc.
   - Thứ bậc chữ: `Hook dòng 2 > Hook dòng 1 > Số liệu > Nhãn sứ mệnh (≤ 60% dòng 1)`, trần tối đa 4 khối trên toàn ảnh, áp luật 1 trong 2.
   - Màu nhấn dòng 2: mặc định **VÀNG RỰC `#FFD400`** (viền đen + đổ bóng đọc rõ ở 168×94); màu xanh băng (`accent=ice`) chỉ ĐẠT nếu chủ đề có yếu tố băng/nước đá/cryo và khai báo rõ.
2. **Curiosity Gap & Zero Spoiler: BẮT BUỘC PASS.**
   - Hook text 2 dòng (dòng 1 trắng, dòng 2 vàng to hơn) phải là **câu hỏi** hoặc **nghịch lý chưa giải đáp**; **LỖI NẶNG (Fail)** nếu tự tiết lộ đáp án (`THE ANSWER`, `SOLVED`, `LÖSUNG`, `RESPUESTA`, `答え`...) hoặc là câu lệnh/mã kỹ thuật khô đứng trơ (`FLIGHT, TRY / SCE TO AUX`, số `1202` đứng trơ) hoặc lặp lại danh từ/động từ chính của tiêu đề.
3. **KHÔNG được đánh rớt oan hay trừ điểm vì:**
   - Cách diễn đạt tự nhiên mạnh về **hỏng hóc phần cứng / sự cố thiết bị có thật** (ví dụ `FUEL CELLS DEAD` khi 3/3 pin nhiên liệu ngắt kết nối) — đây KHÔNG phải giật tít chết chóc con người.
   - Chữ vàng `#FFD400` / cam, viền đen; cặp "đồ họa + mũi tên cong bên trái-trên + chủ thể lớn bên phải"; chủ thể chạm mép trên/dưới hoặc góc dưới-phải khi không có chữ/chi tiết quan trọng; không có hình mờ; không xoay vòng biến thể A/B/C; 2 phương án dùng chung bố cục chuẩn (miễn khác Hook hoặc khác chủ thể chính, không chỉ đổi màu nền).

## Tập cũ E001-E008 (DE)
Chủ thể sáng, chiếm 45-55% khung; chữ trắng + xanh băng, tối đa 6 từ; góc dưới phải trống; khác bố cục tập trước.

## Định dạng báo cáo bắt buộc
Với mỗi phương án:
- Bảng `| Mục | Đạt? | Ghi chú/cách sửa |`
- Ghi rõ 2 dòng chỉ số bắt buộc:
  - `Độ giống phong cách (so GOLDEN_REF): <0-100>/100` (dưới 80 là LỖI NẶNG)
  - `Curiosity Gap: PASS|FAIL` (FAIL là LỖI NẶNG)
- Xếp hạng các phương án.
- Dòng cuối đúng dạng: `KẾT LUẬN: ĐẠT|KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>` (ĐẠT khi ĐIỂM ≥ 85, LỖI NẶNG = 0, Độ giống phong cách ≥ 80, Curiosity Gap = PASS).
