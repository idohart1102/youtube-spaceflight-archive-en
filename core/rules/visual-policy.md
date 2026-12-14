# Chính sách hình chung (luồng v3, từ E003)
Một trang, dùng chung cho mọi người soi hình: GPT 6.2 sol (ảnh ghép, bảng phủ tư liệu, danh mục cảnh, hình mở) và Gemini 4 Neon High (chấm chương, bản cuối). Không thêm luật mới; gom luật đã chốt (hiến pháp Điều 3, `AGENTS.md` luật cứng 1, 3, 12, 14, 15, sổ tay B.1, B.4) để hai người chấm không chấm ngược nhau (E002 cảnh s088s: GPT chê một cách, Neon chê cách khác).

## Ba loại hình
- **Đúng**: đúng vật, nơi, người và đúng thời điểm lời đang kể (hoặc có chú thích thời điểm). Phòng điều khiển, tổ bay, tàu của chính sứ mệnh đó trong cùng giai đoạn là đúng.
- **Đứng thay** (đúng loại, khác vật hoặc khác ngày; nội bộ khai `stand_in`): chỉ được dưới câu **không** khẳng định nơi, người hay sự việc cụ thể. Không có nhãn "Symbolbild" hay nhãn minh họa nào trên hình; tính chất ảnh ghi ở mô tả video. Từ 2026-12-06 (Sếp chốt, hiệu lực ngay) hình đứng thay **không mang nhãn nào**, kể cả nhãn thời điểm/nơi chốn hay tên sứ mệnh khác; lời ở cảnh đó không chỉ thẳng vào hình ("hier sehen wir", "dieses Foto").
- **Nhãn kiểu phim tài liệu** (Sếp chốt 2026-12-06): nhãn Mono chỉ ghi người/nơi/thời điểm, chỉ ở lần đầu người/nơi xuất hiện; không giải thích loại hình ("Fernsehbild", "Aufnahme", "Animation", "Visualisierung"); dấu FALSCH / X đỏ tối đa 1 mỗi tập. Thấy nhãn lặp, nhãn loại hình, nhãn trên hình đứng thay là lỗi nhẹ (lỗi nặng nếu nhãn làm hiểu sai hình là chính sự kiện).
- **Sai**: khác loại; khác phe (thiết bị Mỹ minh họa vụ thử Liên Xô); vật hiện đại trong cảnh cũ; thẻ chữ của phim gốc không liên quan lọt vào; người dễ nhận nhầm; hình đứng thay dưới câu khẳng định cụ thể ("300 đèn đường ở Honolulu tắt" trên cảnh sân bay Johnston).

## Sàn tư liệu thật (Sếp chốt 2026-12-06, mọi tập đang làm và về sau)
- Tư liệu thật = video tư liệu **cộng** ảnh chụp thật và trang tài liệu thật đúng vật, đúng năm/đúng sự kiện (ảnh gốc, bản ghi, tài liệu gốc) **có chuyển động camera**; **không cộng**: sa bàn (kể cả dựng từ ảnh thật cắt nền), đồ họa, minh họa, ảnh 9router/AI, thẻ chữ, ảnh đứng yên (`motion: "none"`), ảnh/tài liệu đứng thay. Sàn 75% cả tập và 6 phút đầu, 70% mỗi đoạn 6 phút sau (hoặc sàn riêng Sếp quyết theo tập, `floor_override`) tính trên tổng này; tỉ lệ video thuần vẫn in riêng để theo dõi. Người chấm ước tỉ lệ theo cùng định nghĩa: ảnh gốc đúng sự kiện có máy đẩy/trượt là tư liệu thật, không phải minh họa.

## Minh họa
- **Luật cứng CẤM SVG (Sếp chốt 2026-12-13, áp từ E011+; không sửa E010 trở về trước)**: **TUYỆT ĐỐI KHÔNG DÙNG `<svg>` / đồ họa vẽ bằng SVG trong video** (bỏ hoàn toàn `illus_method: "a"` thuần SVG; không vẽ hình tròn, hộp, path, đường nét phẳng bằng SVG thay cho vật thể). Mọi đối tượng trong cảnh minh họa / sa bàn **bắt buộc dùng PNG nền trong** theo thứ tự ưu tiên:
  1. **Ưu tiên #1 (Tốt nhất):** PNG nền trong **Mô hình 3D kỹ thuật có màu vật liệu chuẩn (`3D Technical Studio Model`) qua 9router**, lưu tái sử dụng cho các đối tượng dùng nhiều tập trong kho `asset_library` (`config.yaml paths.asset_library`).
  2. **Ưu tiên #2:** **Ảnh thật NASA/ESA đã xóa nền** (PNG nền trong).
  (Nếu 9router trượt trần 2/2 lượt: cấm rơi về nền đen + hình vẽ SVG/vòng tròn trống → chuyển sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền.)
- Lối thoát hợp lệ cho câu không có tư liệu đúng: cảnh sa bàn / minh họa dựng bằng **asset PNG nền trong** (ưu tiên #1 PNG 3D Technical Studio Model qua 9router → #2 ảnh thật NASA/ESA xóa nền; `kind: sabaan_abstract` đất sét trắng chỉ giữ cho khối trừu tượng không có màu thật) + chuyển động camera/lớp Remotion và chữ/khung/chú thích HTML/CSS thuần (0 thẻ `<svg>`).
- Phải **rõ 100% là minh họa / mô hình 3D kỹ thuật**: nền đồ họa hoặc lưới `#05080f`, chất liệu `matte-satin` + ánh sáng studio 2 nguồn + rim-light xanh băng `#8fd3ff`, không hạt phim giả, không lens flare, không nền ảnh chụp giả, không giả ảnh/phim thật. Trông như ảnh chụp người, nơi, sự kiện có thật là lỗi (người soi ghi `looks_photo`).
- Đúng vật (dáng tên lửa, vệ tinh đúng loại, màu vật liệu thật khớp tham chiếu), đúng địa lý và tỉ lệ, số liệu khớp `facts.md`. Chữ trong minh họa ngắn, tiếng Đức, không chép lời.
- **Sa bàn** (luật dựng sa bàn, Sếp chốt 2026-12-06; sổ tay B.5; **từ E011+ khóa CẤM SVG & chuẩn 3D có màu vật liệu Sếp chốt 2026-12-13**): chủ thể bắt buộc là **asset PNG nền trong** (`role != "bg"`, không tính lớp nền `role: "bg"`/`under`) theo thứ tự ưu tiên **#1 PNG 3D Technical Studio Model qua 9router (có lưu tái sử dụng vào kho `asset_library`) → #2 ảnh thật NASA/ESA xóa nền** (nền luôn 9router; với vật có tên qua 9router bắt buộc `refs` + bảng màu vật liệu thật + soi đúng chi tiết; chỉ giữ đất sét trắng/đơn sắc cho khối trừu tượng không có màu thật), Remotion chỉ lo chuyển động camera/lớp PNG và khung 4 góc / chú thích kỹ thuật HTML/CSS thuần. Tàu/thiết bị thật có tên phải **đúng chi tiết** so với ảnh gốc. Các lớp phải **đồng bộ** (hướng sáng, tỉ lệ, độ hạt, có lớp phủ màu + hạt chung), mép cắt sạch (không viền, không răng cưa).

## Chữ và dấu trên hình
- **Không có chữ nguồn, credit, giấy phép** ("Foto:", "Quelle:", "©", "CC BY", tên kho, mã ảnh lưu trữ, dòng chỉ gồm tên tổ chức). Không màn hình QUELLEN. Chú thích thời điểm/nơi chốn ("Kennedy, Pressekonferenz 23. Juli 1962") và tên người nói dưới tiếng gốc là hợp lệ.
- **Không có câu hay nhãn nào báo AI.**
- **Logo chữ R** của kênh ở góc phải trên, đậm 80%, là thành phần hợp lệ (không chấm là "logo, watermark"). Logo, watermark, chữ đài truyền hình **của bên khác** là lỗi.

## Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09; áp từ E008, `card-rules.md` mục 8)
- **Không chữ nào đè chủ thể** (vỏ tàu, người, thiết bị, chi tiết đang được nói tới), kể cả chạm mép: chữ đè vật là **lỗi nặng**.
- Chỉ dấu chi tiết bằng **chú thích neo + đường gập 45° + hộp nhãn ở vùng trống**, hoặc **khung 4 góc**. Vòng tròn nét đứt, khoanh tay thô, chữ đặt tay trên minh họa là **lỗi nặng**.
- (Mục này là luật khung video; thumbnail theo `title-thumbnail-rules.md`, từ E009 mục 3.8.)
- 40 px sát đáy khung không có chữ. Chủ thể sa bàn / minh họa cách đáy ≥ 180 px (thanh chương + thẻ Cấp 2 nằm dưới). Hai hộp chữ không chạm nhau.
- Thẻ Cấp 1 (Barlow Condensed lớn) cho thẻ hook ≤ 7,0 s và mốc trọng đại; thẻ Cấp 2 (Mono 38, đáy 104 px) cho thẻ thông tin và chú thích hình; thanh chương Mono 26 đáy 40 px.

## Nhịp mở đầu
- Cảnh mở là hình ấn tượng nhất, có tính hook nhất của tập; lần chuyển cảnh đầu nằm trong giây 5-8, sang cú máy khác (Sếp chốt 2026-12-06). **Từ E008 (v5.9)**: lần chuyển cảnh đầu 5,0-6,5 s và bắt buộc thẻ hook Cấp 1 ở cảnh thứ hai, bật chậm nhất 7,0 s.
- Không cảnh nào dưới 1 giây. Không quá 3 cảnh dưới 2 giây liền nhau, trừ đoạn dựng nhanh có chủ ý đã khai (`montage_ok`).

## Dấu hiệu khuôn mẫu (rà E002 2026-12-06, Fable 5.2 vòng 1)
- Chữ nước ngoài của phim nguồn chiếm > 15% khung: lỗi nhẹ (trừ ≤ 2 s khi lời kể đúng chữ đó). Dải đen sót ở mép: lỗi nhẹ.
- Quá 1 dấu X đỏ / FALSCH cả tập: lỗi. Hook 60 s đầu và nền tên chương phải nhận ra chủ thể.
- Tiếng gốc của người có tên mà không thấy người đó (3 s đầu khối): lỗi nhẹ, trừ khi khai lý do.

## Mức lỗi
- **Nặng**: hình làm người xem hiểu sai sự việc (sai vật, sai phe, sai nơi dưới câu khẳng định cụ thể), chữ nguồn/nhãn AI trên hình, cảnh tử nạn phô bày. Từ E008 (v5.9): chữ / thẻ / chú thích đè chủ thể, vòng tròn nét đứt hay khoanh thô, chữ trong 40 px đáy, hai hộp chữ chạm nhau. **Từ E011+ (cấm SVG, Sếp chốt 2026-12-13)**: vẽ vật thể / đồ họa bằng SVG hoặc hình tròn/hộp/nét phẳng thay vì PNG 3D 9router / ảnh thật tách nền là **LỖI NẶNG (CHẶN)** ở mọi cổng chấm (GPT soi ảnh ghép, Neon High `qc-chapter`, `qc-final`).
- **Nhẹ**: đứng thay đúng luật nhưng yếu, lặp cảnh, khung hơi mờ, viền.
- Không báo lỗi khi hình đứng thay đúng luật trên (câu không khẳng định cụ thể).
