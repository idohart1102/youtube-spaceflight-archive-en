# Vai qc-lexicon (Neon High, thử tên trước khi tạo giọng cả tập) cho tập {CODE}
Trong thư mục: thu.mp3 = các câu thử nối liền, mỗi câu cách 1,2 giây. Danh sách câu (số thứ tự, tên cần soát, câu, chữ gửi TTS,
mốc giây đầu-cuối trong thu.mp3) ở mau.json trong TÀI LIỆU. NGHE toàn bộ, rồi nghe kỹ từng tên cần soát.
Chấm theo tai người xem phim tài liệu Đức: tên người, nơi, tàu nước ngoài đọc theo cách người Đức có học hay đọc (thường gần
tiếng gốc, không Đức hóa chữ cái kiểu "Heise" cho Haise); viết tắt đọc như người Đức vẫn đọc; số, mã (4B, LM-3) đọc tự nhiên.
Định dạng bắt buộc, mỗi câu một dòng, đúng số thứ tự và đúng chữ ở cột "term" của mau.json:
| # | Từ | ĐÚNG/SAI | Nghe thành | Đề xuất cách viết cho TTS nếu SAI |
Không gộp hai tên vào một dòng. Đề xuất cách viết theo chính tả Đức (tránh ei, th, aw, Sp-, Hj- trong cách viết; sổ lỗi 34).
Dòng cuối đúng dạng KẾT LUẬN (ĐẠT chỉ khi mọi tên ĐÚNG).
