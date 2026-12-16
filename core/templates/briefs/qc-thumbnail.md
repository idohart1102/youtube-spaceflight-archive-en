# Vai qc-thumbnail (Carbon Med / Neon High thẩm mỹ, tối đa 3 vòng) cho tập {CODE}
Trong thư mục chạy có: các file thumbnail cần chấm (và `*-check.jpg` nếu có: bản thu nhỏ 168×94 và trắng đen) **CÙNG ẢNH MẪU CHUẨN `GOLDEN_REF_*`** từ `core/assets/thumb-golden-refs/` (gồm **1 mẫu DNA kênh** + **mẫu đúng khuôn `T1–T5`** nếu có).
Mở và xem trực tiếp từng phương án đặt cạnh ảnh mẫu chuẩn. Chấm theo `docs/title-thumbnail-rules.md` (**Space Studio Thumbnail Standard v2.1** — DNA 6 điểm + Bộ 5 khuôn `T1–T5` + `thumb_brand` riêng theo kênh) và `promise.md`.

## Tiêu chí bắt buộc cho Standard v2.1 (DE từ E011+, kênh mới EN/JA/ES từ E001; E009–E010 giữ chuẩn mục 3.8 tương thích)
1. **Khớp DNA kênh (so `GOLDEN_REF_1_*` DNA): BẮT BUỘC ≥ 80/100.**
   - Chấm theo **chất lượng DNA** (chất ảnh thật, chiều sâu điện ảnh, ánh sáng có hướng, chữ rõ, màu nhận diện `thumb_brand` của kênh, độ sạch), **KHÔNG chấm theo khuôn mũi tên cũ**.
   - **Phần nền (`background`):** cho phép 1 ảnh nền giàu chiều sâu hợp bối cảnh tập (ảnh thật NASA/ESA HOẶC ảnh nền AI tạo qua 9router `ai_bg`) đồng bộ ánh sáng với chủ thể; **LỖI NẶNG** nếu nền đen trơn phẳng lỳ / gradient trơn PowerPoint hoặc chia đôi cứng 1 px.
   - **Chủ thể:** ảnh thật NASA/ESA/PD (tách nền sạch hoặc `plate` toàn khung), hoặc mô hình 3D kỹ thuật có màu vật liệu chuẩn; với `T3 Đối chiếu` cả 2 trạng thái bắt buộc là ảnh thật; với `T5 Nhân chứng` bắt buộc ảnh lưu trữ PD người thật có `portrait_approved` (tuyệt đối cấm mặt người AI).
   - **Màu nhận diện kênh (`thumb_brand`):** DE `Raumzeugen` dùng vàng rực `#FFD400` (`ice`: `#8FD3FF` chỉ cho chủ đề băng/cryo), EN `Spaceflight Archive` dùng hổ phách ấm `#FF9F1C` (`ice`: `#7DD3FC`), viền đen + đổ bóng đọc sắc nét ở 168×94 px; vùng chữ `bl | tl | bc` (góc dưới-phải `br` luôn trống).
   - **Phụ kiện (mặc định 0 mũi tên, tổng ≤ 1):** chỉ dùng tối đa 1 phụ kiện hợp khuôn (mũi tên cong `thumb-kit` khi có quan hệ quỹ đạo / A→B thật, khung 4 góc `focus-bracket`, hoặc vệt sáng `spot` / cô lập màu `isolate`).
2. **Khuôn hợp chuyện (`T1–T5`): BẮT BUỘC PASS.**
   - Đối chiếu với ảnh mẫu đúng khuôn (`GOLDEN_REF_*`) nếu có: khuôn đang chọn (`T1 Toàn cảnh`, `T2 Bằng chứng`, `T3 Đối chiếu`, `T4 Con số`, `T5 Nhân chứng`) có thể hiện đúng *"điều lạ nhất của tập mà nhìn thấy được"* không?
   - `T4 Con số`: con số khổng lồ phải là khối chữ to nhất bên trái, hook ≤ 4 từ. `PA1 != PA2` về khuôn (trừ ngoại lệ có lý do).
3. **Curiosity Gap & Zero Spoiler (cả chữ lẫn hình): BẮT BUỘC PASS.**
   - Hook text 2 dòng phải là **câu hỏi** hoặc **nghịch lý chưa giải đáp**; **được giữ từ khóa neo chủ đề** (tên tàu/hành tinh/sứ mệnh như `VOYAGER 1`, `HUBBLE`, `APOLLO 12`) để hiểu ngay trong 1 giây, nhưng không copy nguyên cụm tiêu đề.
   - **LỖI NẶNG (Fail)** nếu tự tiết lộ đáp án bằng chữ (`THE ANSWER`, `SOLVED`, `LÖSUNG`, `RESPUESTA`, `答え`…), hoặc câu lệnh/mã kỹ thuật khô đứng trơ (`FLIGHT, TRY / SCE TO AUX`, `1202`), hoặc **Spoiler bằng hình** (ảnh lộ luôn kết cục mà câu Hook đang hỏi).
4. **Phép thử 1 giây (cỡ 168×94 & bản trắng đen): BẮT BUỘC PASS.**
   - Che tiêu đề, nhìn ảnh ở 168×94 px và bản trắng đen: có nêu được ngay **chủ thể** và **câu hỏi/nghịch lý** trong 1 giây không?
5. **Danh sách LỖI NẶNG bắt buộc loại ngay:**
   - Mũi tên hoặc phụ kiện không có quan hệ vật lý/sự kiện thật; mũi tên thẳng PowerPoint/clipart; vòng tròn đỏ; ≥ 2 phụ kiện.
   - Hình kiểu PowerPoint (nền đen trơn / gradient trơn, khối phẳng nổi trên nền, nhiều mảnh rời, không có ánh sáng chung).
   - **Spoiler bằng hình** (ảnh tự lộ đáp án mà Hook đang hỏi) hoặc Spoiler bằng chữ.
   - Phóng to (`plate` / cắt cận `T2`) có dấu hiệu chi tiết giả do AI upscale tạo sinh; hoặc mặt người AI; hoặc cảnh lịch sử bịa đặt.
6. **KHÔNG được đánh rớt oan hay trừ điểm vì:**
   - Cách diễn đạt tự nhiên mạnh về **hỏng hóc phần cứng / sự cố thiết bị có thật** (ví dụ `FUEL CELLS DEAD` khi 3/3 pin nhiên liệu ngắt kết nối) — đây KHÔNG phải giật tít chết chóc con người.
   - Không có mũi tên (mặc định v2.1 là **0 mũi tên**), dùng `plate` ảnh thật toàn khung, dùng nền AI hợp bối cảnh có chiều sâu ánh sáng thật, dùng màu nhấn đúng `thumb_brand` của kênh (vàng `#FFD400` DE hoặc hổ phách `#FF9F1C` EN), đặt chữ ở `tl` hoặc `bc` khi ảnh sáng ở góc dưới-trái, giữ từ khóa neo chủ đề trong Hook, hoặc không có hình mờ.

## Tập cũ E001–E008 (DE)
Chủ thể sáng, chiếm 45-55% khung; chữ trắng + xanh băng, tối đa 6 từ; góc dưới phải trống; khác bố cục tập trước.

## Định dạng báo cáo bắt buộc
Với mỗi phương án:
- Bảng `| Mục | Đạt? | Ghi chú/cách sửa |`
- Ghi rõ 4 dòng chỉ số bắt buộc:
  - `Khớp DNA kênh (so GOLDEN_REF): <0-100>/100` (dưới 80 là LỖI NẶNG)
  - `Khuôn hợp chuyện (<T1-T5>): PASS|FAIL` (FAIL là LỖI NẶNG)
  - `Curiosity Gap & Zero Spoiler: PASS|FAIL` (FAIL là LỖI NẶNG)
  - `Phép thử 1 giây (168×94 & trắng đen): PASS|FAIL` (FAIL là LỖI NẶNG)
- Xếp hạng các phương án.
- Dòng cuối đúng dạng: `KẾT LUẬN: ĐẠT|KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>` (ĐẠT khi ĐIỂM ≥ 85, LỖI NẶNG = 0, Khớp DNA kênh ≥ 80, Khuôn hợp chuyện = PASS, Curiosity Gap = PASS, Phép thử 1 giây = PASS).
