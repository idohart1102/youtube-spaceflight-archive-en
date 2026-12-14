---
name: tu-lieu
description: Bước 2a của Raumzeugen - kiểm kê, tải và khai giấy phép tư liệu video, ảnh, tiếng gốc cho một tập (footage.yaml, oton.yaml). Dùng ngay sau khi mở tập, hoặc khi kế hoạch cảnh thiếu tư liệu. Không dùng nguồn chưa rõ bản quyền.
---

# Tư liệu của tập

## Phân vai v5 (từ E006; E004, E005 giữ cách cũ bên dưới)
Căn cứ: `research/model-roles-v5.md` 4.2-4.5, mục 11; `docs/pipeline.md` mục 12; máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Người chạy máy chỉ làm việc cơ học (danh sách 4.4), lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1` (người kế), ghi `log.md`. Mọi việc đổi chữ kịch bản, nguồn, nghĩa cảnh, ngoại lệ về Opus. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Tìm: Neon Low (`footage-scout`). Tải, khai `footage.py`, dò cảnh `shots.py`, nén nguồn: người chạy máy bước `tu_lieu` (Neon Medium → 9router `cx/gpt-6.2-sol` Medium → Sonnet 5.5 Medium; `runner.py cmd tu_lieu --ep <mã>`). `runner.py codex tu_lieu` khi lui trỏ provider sang 9router, có mạng và được ghi `.git`.
- Chấm: Opus xem bảng tổng cùng phiên đóng gói gđ1 (gói `dong-goi` có `footage.yaml` tóm tắt). Người chạy máy không quyết nguồn nào dùng.
- Sau bảng phủ (3d): `coverage.py` báo nguồn tập trung (một nguồn > 40% thời lượng dự kiến của chương) hoặc (F3 v5.2, từ E008) `stand_in` > 15% thời lượng một chương thì người chạy máy + Neon Low tìm thêm nguồn trước kế hoạch cảnh.
- **Săn ảnh đúng sự kiện trước khi lập kế hoạch (F3 v5.2, từ E008; sổ tay B.1)**: với mỗi đoạn `coverage.md` loại "đúng" mà chỉ có ảnh (đề ít video), bắt buộc tra kho ảnh NASA PD theo ngày/sứ mệnh (`S-`, `ISS0xx-E-`, `AS-`) và trang báo cáo gốc (MIB, PAO, Mission Report), ghi kèm `time_of_day` (ngày/đêm, trong/ngoài trạm) và `event_date` trong `footage.yaml` (trần tìm 45 phút). Còn thiếu thì khai `stand_in` có lý do (không đặt trên câu có tên riêng hoặc mốc giờ, F4) hoặc chuyển sang minh họa.

Luật: hiến pháp Điều 3 mục 2, 3, 5; `docs/footage-sources.md`; sổ tay B.1.

1. **Tìm (Gemini 4 Neon Low)**: `gemini_run.py --role footage-scout <mã>`.
   - Ra bảng nguồn: link tải, giấy phép kèm bằng chứng, năm quay, số phút dùng được, cờ băng tử nạn.
0. Nhóm độ dài lấy từ phiếu đề xuất, ghi lúc mở tập (`new_episode.py --length-group 22-26`); dùng để xét đủ khoảng 75% tư liệu thật.
2. **Tải (máy hoặc 9router `cx/gpt-6.2-sol`)**: mỗi nguồn một lệnh `footage.py add <mã> --id F01 --url … --license … --credit … --archive … --year … --title … [--kind] [--death-audio]` (`--credit`, `--archive` bắt buộc: dùng cho dòng nguồn trong mô tả video và hồ sơ nội bộ; không có màn hình nguồn hay chữ credit trên hình, luật cứng 14).
   - Không có giấy phép rõ thì script từ chối.
   - NARA thì đọc ô "Use Restriction" của từng hồ sơ.
   - Ghi `crop_at` (giây có cảnh sáng) cho phim 4:3 vào `footage.yaml`.
   - **Nguồn lớn hơn 1,5 GB** (luồng v4): nén lại cùng độ phân giải, H.264 CRF 18, qua hàng đợi việc nặng: `heavy.py run --what nen-nguon --ep <mã> -- ffmpeg -i <gốc> -c:v libx264 -crf 18 -preset slow -c:a copy <mới>`; ghi `log.md` (link gốc vẫn ở `footage.yaml`), rồi xóa file gốc theo luật cứng 13.
3. **Xem nhanh**: `footage.py preview <mã> F01` ra ảnh ghép mỗi 20 giây để chọn đoạn dùng được. `footage.py probe <mã>` cho tổng số phút video thô.
3b. **Chân dung nhận diện người** (A2 tổng kết E001-E005, áp từ E006): mỗi người có tên được nhắc trong lời và có mặt trong tư liệu (tổ bay, người điều khiển bay, kỹ sư chính) cần một ảnh chân dung thật đã kiểm đúng người, khai trong `images.yaml` (hoặc `footage.yaml`) với ô `person: <Họ tên>` (kèm `file`, `src`, `license` như mọi ảnh). `gpt_review.py` ghép các ô này thành `qa/people_refs.jpg` (tối đa 12 người) gửi kèm ảnh ghép để người soi so mặt; thiếu chân dung là người soi không nhận ra sai người (E005 ch01 GUIDO/Kranz, E004 ch04 Truly 1981). Ảnh chân dung không bắt buộc dùng trong video.
4. **Tiếng gốc**: khai từng đoạn trong `oton.yaml` (src, in, dur, phụ đề tiếng Đức „…“, who).
   - **Kiểm người nói** bằng bản ghi lời gốc (Apollo Flight Journal…), ghi vào `speaker_checked`. Không tin Whisper.
   - Băng ghi lúc tổ bay tử nạn: đánh dấu `death_audio`, không bao giờ phát.
5. **Opus xem bảng tổng**:
   - Đủ khoảng 75% tư liệu thật (cả 6 phút đầu) cho nhóm độ dài của tập (khoảng 200-400 cảnh không lặp cho tập 22-27 phút, sổ tay B.1). Thiếu thì tìm thêm. Vẫn thiếu thì Opus tự hạ nhóm độ dài; nhóm 15-20 phút vẫn không đủ thì trả đề về MrBeast (`docs/pipeline.md` mục 0).
   - Ghi kết luận vào `log.md`.
   - **Nhân vật chính có hình chưa** (bài học E001, sổ lỗi 41): kiểm có hình chuyển động của nhân vật chính với giấy phép rõ. Độ dài đoạn kể về họ phải vừa với lượng hình hợp lệ; thiếu thì báo bước kịch bản rút đoạn đó, không lấp bằng ảnh lặp.
   - **Tiếng gốc cho 6 phút đầu** (sổ lỗi 43): đánh dấu trong `oton.yaml` ít nhất 1-2 đoạn tiếng gốc hoặc lời nhân chứng dùng được sớm.
   - Nguồn bị loại (sai ngày, sai vật, hỏng, trùng): **giữ dòng** trong `footage.yaml`, thêm `rejected: <lý do>`; khi đã có nguồn thay đạt thì `prune.py <mã>` (chạy thử) rồi `--apply` để xóa file, máy ghi `deleted:` và dòng nhật ký (AGENTS.md luật cứng 13). Từ 2026-12-05 máy tự chạy `prune.auto` ở cuối `footage.py add/probe`, `voice.py`, `prep_assets.py`, `render.py` (ghi log.md trước khi xóa); vẫn chạy tay khi cần.
6. **Ảnh AI & Asset PNG sa bàn (từ E011+ khóa CẤM SVG)**: mọi đối tượng trong cảnh minh họa/sa bàn bắt buộc là **PNG nền trong** theo ưu tiên **#1 PNG 3D Technical Studio Model qua 9router** (`kind: sabaan` có màu vật liệu thật + `materials`, lưu tái sử dụng kho `asset_library`) → **#2 Ảnh thật NASA/ESA đã xóa nền** (khai `origin: real_cutout` / `nasa3d` kèm `src` + `license`, sổ lỗi 80). Khai mục AI trong `images.yaml` (kind: `sabaan` / `sabaan_abstract` chỉ cho khối trừu tượng / `illustration` / `photoreal`, prompt, refs, facts, year, `origin: ai`, `tool: 9router/<model>`) rồi `gen_images.py <mã>` (chỉ tạo mục AI có prompt). Cấm dùng SVG vẽ vật thể trong video.
   - Photoreal bắt buộc có ảnh tham chiếu thật. Ảnh tham chiếu là vật hoặc nơi liên quan; nếu đã có ảnh thật của đúng cảnh thì dùng ảnh thật.
   - Tiếp theo: `gpt_review.py asset <mã>`.
- **Bộ máy bản 5**: kiểm ngay có video/ảnh hợp lệ của **nhân vật và sự kiện chính** (sổ lỗi 39). Bảng phủ tư liệu theo đoạn lời (`coverage.md`, GPT soi) làm sau nháp kịch bản, trước cổng kịch bản (skill `viet-kich-ban` bước 5b).
