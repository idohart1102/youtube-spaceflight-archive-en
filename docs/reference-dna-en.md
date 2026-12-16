# Reference DNA — Spaceflight Archive (EN)

Tài liệu đối chiếu cho vai `vs-reference` và đóng gói kênh tiếng Anh **Spaceflight Archive** (Final v7.0).

## 1. Định vị khác biệt: *"The Actual Mission Audio"*
Khác với các kênh không gian tiếng Anh thiên về hoạt hình CGI mượt hoặc giải thích thuần lý thuyết, **Spaceflight Archive** đứng trên ba trụ cột riêng:
1. **Băng ghi âm gốc của NASA làm xương sống**: Cold Open 0:00–0:45: 30 giây đầu đã có móc tình huống thật (mốc giờ tại điểm vỡ / thông số mất kiểm soát) và mốc vỡ hoặc băng gốc `[O-TON]`; được mở bằng `[O-TON]` hoặc bằng mốc giờ rồi vào `[O-TON]` trong 30 giây đầu (phát nguyên bản `1.00x`, không đọc đè, phụ đề EN sạch gọn).
2. **Sàn tư liệu thật ≥ 75%**: phim 16 mm / 70 mm gốc NASA, NARA, ESA kết hợp ảnh lưu trữ gốc có chuyển động máy chậm; phần ≤ 25% còn lại là **3D Technical Studio Model có màu vật liệu chuẩn** (0% SVG, không giả ảnh chụp).
3. **Nhịp phim tài liệu Mỹ gọn 12–18 phút**: tốc độ đọc ~155 WPM (giọng Brian), câu ngắn, mỗi chương có cú rẽ kỹ thuật rõ ràng, không câu giờ, không sáo rỗng.

## 2. Ba kênh tham chiếu tiếng Anh (Học cấu trúc & nhịp, KHÔNG chép)
- **Primal Space** — Mạnh ở cấu trúc kể chuyện sứ mệnh kỹ thuật ngắn gọn (10–16 phút), mở thẳng vào tình huống trục trặc, giải thích cơ chế bằng sa bàn 3D sạch dễ hiểu. *Điểm mình làm khác:* dùng tư liệu thật ≥ 75% và băng radio gốc làm cao trào thay vì CGI chiếm đa số.
- **Astrum** — Mạnh ở chất phim tài liệu vũ trụ điềm tĩnh, giọng đọc trầm uy tín, chiều sâu dữ liệu sứ mệnh và thumbnail có độ tương phản cao trên nền không gian tối. *Điểm mình làm khác:* tập trung sâu vào **con người & sự cố lịch sử có thật trên quỹ đạo** kèm âm thanh buồng điều khiển thay vì thiên văn thuần túy.
- **Real Engineering** — Mạnh ở lập luận nhân–quả kỹ thuật chặt chẽ (tại sao một công tắc, một gioăng cao su hay một dòng mã lại quyết định số phận cả sứ mệnh) và tiêu đề tò mò cao không giật gân. *Điểm mình làm khác:* giữ đúng văn phong kể chuyện tài liệu lịch sử, tránh bài giảng công thức kéo dài.

## 3. Tiêu chí chấm đối chiếu (`vs-reference`)
- **Cold Open 0:00–0:45 (30 giây đầu đã có móc tình huống thật và mốc vỡ/băng gốc `[O-TON]`)**: có móc tình huống thật + âm thanh sứ mệnh/cảnh mở ấn tượng nhất (chuyển cảnh đầu 5,0–6,5 giây, thẻ Cấp 1 giây 5,0–7,0).
- **Mật độ bằng chứng**: tư liệu thật và băng gốc NASA giữ nhịp, không để đoạn minh họa kéo quá 30 giây liền, không dùng SVG hay đồ họa phẳng.
- **Tiếng Anh tự nhiên chuẩn tài liệu Mỹ**: không dịch sát kiểu tiếng Đức (tránh câu phụ dài nhiều tầng), cho phép dùng đơn vị Mỹ (`miles`, `feet`, `°F`) tự nhiên kèm số hệ mét khi tăng độ rõ kỹ thuật.
- **Thương hiệu sạch**: không lặp khuôn câu đối thủ, không nhãn AI trên hình/lời, minh bạch đầy đủ ở mục `Transparency` trong mô tả.

## 4. DNA điều tra thảm họa (học nguyên lý, không chép)
Chi tiết triển khai xem `docs/script-blueprint-en.md`.

| Nguyên lý | Học từ (tinh thần) | Áp vào kênh như thế nào |
|---|---|---|
| Chuỗi lỗ hổng xếp thẳng hàng (Swiss Cheese Model, James Reason) | Kiểu phim điều tra tai nạn hàng không | Hồi 2 dựng 3–5 "lát pho mát": quyết định thiết kế, lịch sử sự cố cũ, dữ liệu bị diễn giải sai, quy trình, áp lực lịch trình. Mỗi lát là một bậc câu hỏi |
| Dramatic irony | Phim tài liệu thảm họa nói chung | Khán giả biết kết cục từ Cold Open; kịch tính chuyển sang câu hỏi **"vì sao không ai dừng lại"** |
| Lập luận nhân–quả vật lý | Real Engineering | Hồi 4 giải bằng lực, nhiệt độ, vận tốc, vật liệu, có số đo và mô hình 3D |
| Băng gốc làm nhân chứng | Định vị *"The Actual Mission Audio"* | `[O-TON]` đặt đúng chỗ trả một bậc câu hỏi hoặc ở cú lật |
| Nhịp thời gian thực | Phim đếm ngược | Hồi 3: mốc MET/giờ Houston, câu 5–12 từ, cắt chéo tàu ↔ Houston |

- **Tiêu chí `vs-reference` bổ sung cho đề thảm họa/sự cố sinh tử:** Cold Open vào đúng điểm vỡ; chuỗi cảnh báo có người, quyết định và bối cảnh lúc đó; Hồi 3 đếm ngược sắc nhịp; cú lật Hồi 4 giải mã bằng mô hình 3D (0% SVG); kết lắng nhân văn, không tragedy porn.

## 5. DNA giọng kể Native American English
Học tinh thần giọng kể chuẩn phim tài liệu Mỹ, **không chép câu/khuôn**:
- **NOVA / PBS:** điềm tĩnh, chuẩn xác, để dữ kiện vật lý tự tạo sức nặng; câu chủ động, rõ ràng.
- **Frontline:** điều tra chuỗi quyết định con người, công bằng với người trong cuộc, câu cụt chốt đúng nhịp.
- **Mayday (Air Crash Investigation):** nhịp thời gian thực ở cao trào, cắt chéo buồng lái ↔ đài kiểm soát, giải mã nguyên nhân kỹ thuật theo trình tự rõ ràng.
- **Real Engineering:** lập luận nhân–quả kỹ thuật chặt chẽ, đơn vị đo cụ thể, không bài giảng dài dòng.
- **MERIDIAN:** câu ngắn chủ động, động từ cụ thể, ví von đời thường quen với khán giả Mỹ, đơn vị Mỹ làm chính.
- **Tiêu chí `vs-reference`:** Lời dẫn có nghe như phim tài liệu Mỹ bản xứ không? Có câu nào lộ dấu dịch-từ-Đức (`German-calque`) hoặc giọng sách giáo khoa không?
