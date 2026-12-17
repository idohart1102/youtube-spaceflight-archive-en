# Đo thực nghiệm & hiệu chỉnh Storytelling v1.5 (Mục 6.5)

- **Ngày đo:** 2026-12-17
- **Phiên bản lõi:** `space-studio-core v1.5.0` (`storytelling_v15.py` + `script_check.py`)
- **Phạm vi đo:** 3 kịch bản thật (chạy chỉ đọc trên bản sao tạm trong `/tmp`, không chạm `episodes/`):
  - **E011 DE** (`E011_voyager1-lichttag/script.de.md`)
  - **E012 DE** (`E012_starliner-iss/script.de.md`)
  - **E001 EN** (`E001_apollo-12-lightning/script.en.md`)

## 1. Bảng số đo & đối chiếu v1.4.0 vs v1.5.0

| Tập | Số câu (ngoài RT) | TB chữ/câu | CV (tham chiếu) | ≤ 5 chữ | Mở liên từ | Mốc ngày lịch / mở ngày | Câu dài (>22 DE / >25 EN) | Cảnh báo v1.5 (đưa Neon) | `self_fix` | Thời gian `script_check.py` | Lỗi chặn v1.4.0 → v1.5.0 | Kết luận khớp v1.4.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **E011 DE** | 277 | 9,8 | 0,41 (≈ 0,35) | 15% (≤ 15%) | 16% (≤ 12%) | 24 / 5 | 1 | 32 (≤ 60, cắt 0) | 28 | 239 ms (< 1 s) | 0 → 0 (**+0 errs**) | ĐẠT = ĐẠT |
| **E012 DE** | 298 | 9,2 | 0,48 (≈ 0,35) | 21% (≤ 15%) | 12% (≤ 12%) | 33 / 6 | 2 | 51 (≤ 60, cắt 0) | 44 | 235 ms (< 1 s) | 1 → 1 (**+0 errs**) | KHÔNG ĐẠT = KHÔNG ĐẠT |
| **E001 EN** | 218 | 10,5 | 0,48 (≈ 0,33) | 18% (≤ 12%) | 11% (≤ 10%) | 4 / 1 | 2 | 20 (≤ 60, cắt 0) | 14 | 193 ms (< 1 s) | 0 → 0 (**+0 errs**) | ĐẠT = ĐẠT |

## 2. Phân bố cảnh báo theo mã (tổng hits thô)

| Tập | `L0` | `L1` | `L2` | `L3` | `L4` | `AI-03` | `AI-06` | `AI-06o` | `AI-06s` | `AI-07` | `AI-08` | `AI-09` | `AI-10` | `AI-11` | `AI-14` | `AI-15` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **E011 DE** | 25 | 0 | 5 | 0 | 0 | 0 | 3 | 1 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| **E012 DE** | 34 | 0 | 3 | 1 | 2 | 1 | 6 | 1 | 7 | 2 | 1 | 0 | 0 | 1 | 1 | 0 |
| **E001 EN** | 0 | 2 | 5 | 0 | 0 | 0 | 0 | 1 | 4 | 3 | 0 | 4 | 0 | 2 | 0 | 0 |

## 3. Lỗi thực tế phát hiện & đã vá trước khi đóng tag `v1.5.0`

1. **Header ghi chú A.11 phía trên dòng `---` bị đọc thành lời thoại:** đã vá trong `storytelling_v15.parse()` (xóa trống dòng tới hết `---` đầu tiên, giữ nguyên đánh số dòng 1-based, khớp `rz.parse_script()`), kèm test hồi quy `test_a11_header_before_hr_ignored_and_lines_preserved`.
2. **Ngoại lệ L0 > 5 mốc ngày lịch (Sếp duyệt 2026-12-17):** cảnh báo mềm `L0` từ mốc thứ 6 (tập ngắn EN 12–18p: thứ 5) ghi rõ ngoại lệ cho mốc bản lề đặc biệt quan trọng cần biết chính xác.

## 4. Kết luận nghiệm thu Mục 6.5 & 6.6

- **0 `errs` mới** so với `v1.4.0` trên cả 3 tập thật; kết luận ĐẠT/KHÔNG ĐẠT khớp 100%.
- Thời gian chạy toàn bộ `script_check.py`: **193–239 ms** (`< 1 s`).
- Số cảnh báo gửi Neon High: **20–51** (`≤ 60`, không cắt mục nào).
