---
name: dang-tai
description: Bước 7 của Raumzeugen - khi Sếp lấy video từ kho để đăng - gắn phần riêng của kênh vào metadata, cài đặt đăng theo sổ tay C.2, ghi sổ đăng, rồi đọc số liệu ngày 7 và 28 để rút bài học. Dùng khi Sếp nói đã chọn hoặc đã đăng một tập, hoặc khi tới mốc đọc số liệu.
---

# Đăng và đo

## Phân vai v5 (từ E006; E004, E005 giữ cách cũ bên dưới)
Căn cứ: `research/model-roles-v5.md` 4.2-4.5, mục 11; `docs/pipeline.md` mục 12; máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Người chạy máy chỉ làm việc cơ học (danh sách 4.4), lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1` (người kế), ghi `log.md`. Mọi việc đổi chữ kịch bản, nguồn, nghĩa cảnh, ngoại lệ về Opus. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Phân tích số liệu sau đăng: Neon Medium (`gemini_run.py --role analyst`); vidIQ: Sonnet 5.5 Medium. Sếp đăng.

1. **Trước khi đăng** (người đăng làm, Claude soạn sẵn nếu Sếp cần):
   - Kênh phải khớp bộ áo của video (`docs/bo-ao.md`).
   - **Sếp chọn thumbnail lúc đăng** (luật v5.4 mục 3.5, Sếp chốt 2026-12-06): kho có cả 2 phương án `<mã>_thumb_PA1-…` (bản khuyên) và `PA2-…`, tên mang điểm vidIQ và nghĩa tiếng Việt; Sếp chọn 1 bản để tải lên, không ai chờ trước đó. Sếp chọn "cả 2" thì bật Test & Compare với 2 ảnh đó, **nhưng chỉ khi lượt hiển thị 48 giờ đầu ≥ khoảng 3.000** (R13, luật v5.8 mục 2.3): đăng PA1 trước, sau 48 giờ đọc số, đủ thì bật; chưa đủ thì giữ PA1, PA2 để dành cho lần sửa theo nguồn (R12). Muốn lưu lựa chọn (không bắt buộc): `status.py thumb-choice <mã> --pick 1|2|both --note "Sếp chọn khi đăng, <ngày>"`; ghi biến thể bản đã đăng vào `research/so-dong-goi.md`. Sổ kho ghi "THUMBNAIL CHƯA GIAO" thì chưa đăng: `thumb-offer` rồi `deliver.py thumb <mã>` (`deliver.py published` chặn khi thumbnail chưa giao).
   - **Thumbnail "chưa chấm vidIQ"** (cột Ghi chú `docs/kho.md`, luật tiêu đề/thumbnail v4.9 mục 5.6; từ v5.3 thumbnail chưa điểm không có trong kho, sổ ghi "THUMBNAIL CHƯA VÀO KHO", `deliver.py published` chặn): bắt buộc chấm bù trước khi đăng; chấm xong `deliver.py thumb <mã>` giao bản tên `…-vidiq<điểm>-vi-<nghĩa>.jpg`. Sonnet chấm thumbnail trong kho bằng `vidiq_score_thumbnail` (kèm tiêu đề đã duyệt); đạt ngưỡng (luật 3.6 điểm 8: PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ; E001-E005 mỗi bản ≥ 80) thì ghi điểm (`status.py vidiq <mã> --score … --thumb …` nếu media còn, không thì ghi sổ kho + `log.md`) và gỡ cờ; dưới ngưỡng (PA1 < 80 hoặc PA2 < 70 khi khác hướng rõ) thì làm lại thumbnail theo skill `tao-thumbnail` (2 phương án mới, `thumb-offer` lại) rồi giao lại (`deliver.py thumb`) mới đăng.
   - Thay `[KANAL]` bằng câu mời đăng ký của kênh (`docs/channel-page.md`). Thêm tag tên kênh; gắn màn hình kết và thẻ.
   - **Gói sau đăng** (luật v5.8, từ E008; sổ tay C.5): lấy `<mã>_sau-dang.md` trong kho: **ghim bình luận** tiếng Đức (câu hỏi gợi tranh luận ở gần cuối video), gắn **end screen** vào video gợi ý cùng mạch chủ đề (8-10 s cuối của video là cầu nối sang video đó), thêm video vào **danh sách phát** ghi trong file (Mondmissionen / Beinahe-Katastrophen im All / Kalter Krieg im All). Video gợi ý chưa đăng thì gắn video cùng danh sách phát gần nhất. **Không thêm link nào vào mô tả** (kể cả link kênh, danh sách phát; Sếp chốt 2026-12-06, sổ tay C.1 mục 11).
   - Cài đặt theo sổ tay C.2. Đăng **riêng tư** chờ kiểm Content ID xong mới công khai.
   - Bật nhãn "Veränderte oder synthetische Inhalte" nếu chính sách yêu cầu.
2. **Sau khi đăng**: `deliver.py published <mã> --channel <kênh> --date <YYYY-MM-DD> --video-id <mã YouTube 11 ký tự>` (bắt buộc có videoId của chính video vừa đăng, không dùng videoId của video khác dùng để chấm vidIQ). Script chuyển thư mục Drive sang "Đã đăng/<kênh>" và ghi `docs/kho.md`, `status.yaml` (`published`, `video_id`).
3. **Sau 48 giờ**: Sếp đưa CTR và số lượt hiển thị **theo từng nguồn lưu lượng** (Analytics → Nguồn lưu lượng: Trang chủ, Gợi ý, Tìm kiếm). Ghi vào `research/so-dong-goi.md`. Ngưỡng đổi (R12, luật v5.8 mục 2.3, thay ngưỡng CTR tổng): **Trang chủ ≥ 1.000 lượt hiển thị và CTR < 4%**, hoặc **Gợi ý ≥ 3.000 và CTR < 1%** (tạm, hiệu chỉnh sau 10 tập). Chạm ngưỡng thì làm `dong-goi` giai đoạn 3 (sửa tiêu đề hoặc thumbnail). Lượt hiển thị 48 giờ ≥ 3.000 và Sếp đã chọn "cả 2" thì bật Test & Compare (R13). Tập cũ (R14): E001 không đụng; **E003 chờ số CTR theo nguồn, không làm lại thumbnail trước đó** (Sếp chốt 2026-12-08); E002 chỉ xét khi có số theo nguồn; E004 chờ 48 giờ. Thumbnail giai đoạn 3 chỉ làm **sau ít nhất 48 giờ đăng** và **tối đa 2 vòng làm lại mỗi lần** (luật tiêu đề/thumbnail mục 2.4 điểm 7); vòng thứ 3 phải có MrBeast duyệt ghi `log.md`.
   - **Content ID**:
     - Claim nhầm với tư liệu phạm vi công cộng: phản đối, kèm link nguồn trong `footage.yaml` (gửi trong form phản đối, không đặt vào mô tả).
     - Claim đúng (nhạc hoặc tư liệu của người khác): dùng trình chỉnh sửa của YouTube Studio để cắt, tắt tiếng hoặc thay nhạc ở đoạn đó.
     - Phải dựng lại: theo mục **Sửa sau giao kho** dưới đây.
   - **Sửa sau giao kho** (sửa câu sai, đổi cảnh; audit trước E006, sổ lỗi 89): không bao giờ dựng lại cả tập.
     1. Máy đã dọn (`purged`): `deliver.py restore <mã>` (giọng, ảnh AI, ảnh tham chiếu từ Drive; tư liệu tải lại theo `footage.yaml`). Chưa dọn (trong 12 giờ) thì bỏ bước này.
     2. Sửa một câu lời đọc: sửa câu trong `script.de.md` (dữ kiện có nguồn trong `facts.md`), `voice.py <mã> --redo-sentence <đoạn>` (TTS riêng đúng câu đó, ghép vào chỗ cũ, giữ độ dài đoạn; đổi nhiều câu hoặc câu dài hơn chỗ trống quá 6 % thì `--redo <đoạn>`), rồi `voice.py <mã> --check-only` → `gemini_run.py --role qc-voice`.
     3. Sửa cảnh: sửa `edl.json`, rồi timeline → plan_lint → mix_audio → prep_assets → ảnh ghép + GPT như thường.
     4. `render.py <mã> --restore-chunks`: tách `render/final.mp4` (tải lại từ kho nếu máy đã dọn) thành cache cảnh cho mọi cảnh không đổi, không mã hóa lại, không tốn thêm ổ ngoài lúc tách (cần ≥ kích thước bản cuối + 2 GB trống). Bản kê khung từng cảnh ở `qa/final_chunks.json` (git giữ cùng nhánh tập). Tập giao trước audit (chưa có bản kê): thêm `--assume-unchanged ch01,…` liệt kê đúng các chương không đổi, ghi `log.md`; máy từ chối cách này nếu đã `upgrade-core` sau bản cuối ĐẠT.
     5. `render.py <mã> --chapter <chương sửa>` → `frame_check.py` → `qc-chapter` → `render.py <mã> --final` → `qc-final` → bản dịch, metadata, srt nếu lời đổi → `signoff` → `deliver.py <mã>` (ghi đè cùng tên trong kho), báo MrBeast để Sếp tải bản mới.
     - Ghi vào `docs/error-log.md`.
4. **Ngày 7 và 28**:
   - Sếp đưa số Analytics (CTR, thời lượng xem trung bình, giữ chân 30 giây và 50%, nguồn lượt xem). Sonnet kéo thêm số vidIQ khi còn credit; hết thì báo MrBeast.
   - **CTR theo nguồn** (R12): ghi CTR + lượt hiển thị Trang chủ và Gợi ý ngày 7 và 28; sau 10 tập của kênh tính trung vị từng nguồn và đề xuất MrBeast hiệu chỉnh `pack_v58.ctr_switch`.
   - **CTR cả 2 phương án thumbnail**: ghi CTR ngày 7 và ngày 28 của từng phương án đã chạy (Test & Compare, hoặc từng khoảng thời gian mỗi bản được gắn) vào `research/so-dong-goi.md` dòng của tập, kèm tên file `PA1-…`/`PA2-…` và điểm vidIQ, để đối chiếu điểm vidIQ với CTR thật (tổng kết E001-E005, A8).
   - Phân tích: `gemini_run.py --role analyst <mã> --note "<số liệu>"`.
   - Ghi số vào `log.md`, bài học vào sổ tay mục G (hiến pháp Điều 6).
5. **Bản nâng cấp bộ máy** sau tập 1, 3, rồi mỗi 5 tập: dựa trên `status.yaml`, `docs/error-log.md` và số liệu (`docs/pipeline.md` mục 8).
