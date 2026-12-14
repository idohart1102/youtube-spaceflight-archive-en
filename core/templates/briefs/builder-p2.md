# Vai builder-p2 (Neon Med) sửa gộp kế hoạch cảnh tập {CODE} sau ảnh ghép
Đọc qa/sheet_review.md (lỗi GPT 6.2 sol theo id cảnh) và qa/plan_lint.md. Sửa edl.json một lượt cho mọi lỗi:
đổi đoạn tư liệu (src/in) sang đoạn sạch trong footage.yaml, dời mốc vào để tránh nhiễu, khai "stand_in": "<năm/vật thật của hình>" cho hình đứng thay (từ E002 không có nhãn Symbolbild trên hình),
sửa prompt ảnh AI (ghi đề xuất, không tự tạo ảnh). Không đổi lời, không đổi thứ tự chương, không bỏ cảnh nếu không cần.
Nếu lỗi cần sửa code chung hoặc thiết kế lại cảnh: ghi "LEO THANG OPUS" kèm lý do, không tự làm.
Trả về: (1) bảng | Cảnh | Lỗi | Đã sửa thế nào |; (2) TOÀN BỘ edl.json mới trong một khối ```json ... ``` (người điều phối kiểm lint rồi mới thay).
