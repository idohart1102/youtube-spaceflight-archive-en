# Bộ mẫu dựng Remotion dùng chung (Raumzeugen)

Dựng **hình** (không tiếng) cho mọi tập theo phong cách B (`docs/craft-playbook.md` B.1-B.3), từ một file dữ liệu `episode.json`. Mẫu gốc là bản thử Apollo 13 (đã gỡ khỏi repo, còn trong lịch sử Git), chuyển thành dạng chạy theo dữ liệu. Bộ áo theo kênh: `src/skins.ts` (`docs/bo-ao.md`).

## Làm gì
- Composition duy nhất `Episode`; độ dài = `round(duration*fps)` (tính trong `calculateMetadata` từ inputProps).
- Cảnh: `clip` (OffthreadVideo tắt tiếng, phóng chậm 1,03→1,07, giảm bão hòa nhẹ), `still`/`ai` (máy quay chậm theo `motion`), `doc` (tờ tài liệu trên nền tối, `focus` đẩy vào một điểm), `sabaan` (lưới xanh băng, vật thể hiện theo `at`, `moveTo`, dấu cross/ring/arrow/dashed-rect), `black`.
- Lớp phủ: viền tối, hạt phim (`grain`, mặc định 0,06), nhãn `KI-Illustration` (trên phải, mờ 70%; chỉ E001, khi `legacyAiLabel`), `Symbolbild` (chỉ E001, khi `legacySymbolbild`) và `caption` (dưới trái, xếp chồng; dời lên trên trái khi có phụ đề tiếng gốc), tên chương (3,2 giây mặc định; chỉ tên chương, không dòng "KAPITEL n", Sếp chốt 2026-12-06), thẻ, lời trích, phụ đề tiếng gốc, màn nguồn.
- Từ `endscreen.start` tới hết: không chữ, không lớp phủ (chỉ tối nhẹ viền) để gắn màn hình kết lúc đăng.
- Logo góc phải trên (`components/LogoBug.tsx`, Sếp chốt 2026-12-06, từ E002): thông số ở bộ áo (`skins.ts` ô `logo`), hiện liên tục cả video (Sếp sửa 2026-12-06, không ẩn); cảnh cần quầng tối ở `episode.json` ô `logo` do `core/scripts/logo.py` tính; ảnh ở `public/brand/` (nối tắt vào `build/public/brand` của tập). Mọi dòng chạm tới logo ở file khác mang dấu `[logo]`: chữ ký cổng chương bỏ qua lớp này (`render.code_sha(neutral=True)`), nên chỉ thêm/sửa logo không làm mất ĐẠT của chương. Giữ quy ước này khi sửa.
- Font OFL trong `public/fonts/`, nạp bằng FontFace + `delayRender`: không khung nào dùng font dự phòng. Thiếu font thì render báo lỗi.
- Mọi thứ tính từ số khung và dữ liệu, nên render từng đoạn cho kết quả giống render liền.

## Hợp đồng
`src/types.ts` (đừng đổi tên trường). Đường dẫn tương đối với publicDir = `<tập>/build/public`; thời gian là giây tuyệt đối trong tập.
- `doc.focus.x/y`: tỉ lệ 0..1 **của khung hình** (không phải của ảnh).
- `sabaan` item `x/y/w`: tâm và bề rộng theo tỉ lệ khung; mark `w` theo bề ngang, `h` theo bề dọc (thiếu `h` = vuông).
- Trường tùy chọn thêm: `Card.tone` (`'info'` | `'danger'`): viền thẻ xanh băng hoặc đỏ.
- Mẫu chỉ vẽ; luật (thẻ không trùng tiếng gốc, ngân sách thẻ, ...) do `plan_lint.py` kiểm.

## render_chunks.mjs
`core/scripts/render.py` gọi: `node core/remotion/render_chunks.mjs <jobs.json>` với

```json
{"comp": "Episode",
 "publicDir": "<tập>/build/public",
 "propsFile": "<tập>/build/episode.json",
 "opts": {"scale": 0.5, "crf": 20, "preset": "medium", "gop": 15, "concurrency": null},
 "chunks": [{"id": "s001", "from": 0, "to": 149, "out": "<tập>/build/chunks/s001.mp4"}]}
```
- Một lần bundle, nhiều đoạn (from/to là khung, gồm hai đầu). Mỗi đoạn ghi `.part.mp4` rồi đổi tên.
- h264, không tiếng, yuv420p, bt709. `crf` hoặc `videoBitrate`/`maxRate`/`bufSize` (không ghi gì = crf 18). `scale` 0,5 cho bản nháp.
- GOP đóng (mặc định nửa giây, `gop: 0` để tắt), 2 B-frame: ghép bằng `ffmpeg -f concat -c copy` được.
- `prep_assets.py` nối tắt `core/remotion/public/fonts` vào `<publicDir>/fonts` trước khi render.

## Tốc độ đo (Mac này, bản test 38 giây)
- 1080p crf 18: khoảng 1,8 giây render cho 1 giây video.
- scale 0,5 (540p) crf 23: khoảng 0,9 giây cho 1 giây video.

## Lệnh
- `npm install`, `npx tsc --noEmit`, `npm run studio` (mở bằng bộ props mẫu trong `Root.tsx`).
