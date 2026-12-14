---
name: giao-kho
description: Bước 6d của Raumzeugen - đưa tập đã được Opus chốt lên kho Drive (Youtube/10 Raumfahrt (Raumzeugen)/Kho), đối chiếu dung lượng, ghi docs/kho.md và chỉ mục tư liệu đã dùng, hẹn xóa media trên máy sau 12 giờ. Dùng ngay sau status.py signoff; người chạy: E004-E005 Sonnet 5.5, từ E006 roles.py runner giao_kho (hoặc máy).
---

# Giao kho

## Phân vai v5 (từ E006; E004, E005 giữ cách cũ bên dưới)
Căn cứ: `research/model-roles-v5.md` 4.2-4.5, mục 11; `docs/pipeline.md` mục 12; máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Người chạy máy chỉ làm việc cơ học (danh sách 4.4), lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1` (người kế), ghi `log.md`. Mọi việc đổi chữ kịch bản, nguồn, nghĩa cảnh, ngoại lệ về Opus. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Người chạy máy `giao_kho`: Neon Medium → 9router `cx/gpt-6.2-sol` Medium → Sonnet 5.5 Medium (`runner.py cmd giao_kho --ep <mã>`). Commit/push sổ kho: người có quyền ghi `.git` (9router `cx/gpt-6.2-sol` khi lui, hoặc MrBeast).

0. **Bản dịch tiếng Việt** (Sếp chốt 2026-12-07, mọi tập; **v5.4 Sếp chốt 2026-12-13 từ E011+**: chuyển sang **Gemini 4 Neon Low / "Neon Light"**), làm sau `signoff`:
   - `ban_dich.py <mã>`: máy lập `goi-dang/ban-dich-vi.md` đủ chữ tiếng Đức của tập, dòng `VI:` để trống.
   - **Gemini 4 Neon Low ("Neon Light", `gemini-4-neon-low`)** điền mọi dòng `VI:` bằng `ban_dich.py <mã> --translate` (hoặc `gemini_run.py --role ban-dich <mã>`), dịch tự nhiên, đúng thuật ngữ vũ trụ; máy tự ghép vào khung mà không bao giờ sửa dòng `DE:` hay file gốc. (Tài liệu này chỉ lưu Drive cho Sếp đọc, không đi vào video.)
   - `ban_dich.py <mã> --check` phải ĐẠT. Thiếu file là **chưa đủ kho**: `deliver.py` từ chối giao.
   - Trên kho: `<Tiêu đề chính> - ban dich tieng Viet.md`, cùng thư mục tập. Sửa tiêu đề/mô tả/lời sau khi đã giao: chạy lại `ban_dich.py` (giữ câu không đổi), dịch phần mới, `deliver.py dich <mã>`.
0b. **Gói sau đăng** (luật v5.8, từ E008; sổ tay C.5): `goi-dang/sau-dang.md` (bình luận ghim Đức + Việt, gợi ý end screen, danh sách phát) do Opus viết ở `qc-tap` bước 1; thiếu hoặc trống mục là **chưa đủ kho**, `deliver.py` từ chối. Trên kho: `<mã>_sau-dang.md`.
1. `deliver.py <mã> --dry-run`: xem danh sách file và đích trên Drive.
2. `deliver.py <mã>`. Script tự làm các việc sau:
   - Từ chối nếu file đã đổi sau khi Opus chốt (so mã băm).
   - Tải lên Drive, đối chiếu dung lượng từng file.
   - Ghi dòng `docs/kho.md` ("trong kho", link Drive) và `docs/footage-used.tsv`.
   - **Thumbnail** (luật v5.4 mục 3.5, Sếp chốt 2026-12-06): **giao cả 2 phương án** đã `thumb-offer` (đúng mã băm, đủ cổng, có điểm vidIQ trong tên), tên `<mã>_thumb_PA<n>-<mô tả>-vidiq<điểm>-vi-<nghĩa không dấu>.jpg`; sổ kho ghi "Thumbnail: 2 phương án (PA1 khuyên), Sếp chọn khi đăng". Không chờ Sếp chọn. Sếp có ghi lựa chọn trước khi giao thì chỉ giao bản được chọn. Thiếu điểm vidIQ thì thumbnail giữ ở máy (`--purge-due` không xóa), chấm bù rồi `deliver.py thumb <mã>`.
   - **Tên trên kho mang điểm vidIQ và nghĩa tiếng Việt** (luật v5.3, Sếp chốt 2026-12-06; tự động bỏ qua khi hết credit v5.3 2026-12-11): `<mã>_thumb_PA<n>-<mô tả ngắn>-vidiq<điểm>-vi-<nghĩa không dấu>.jpg`, máy đặt từ `qa/vidiq_thumb.md` và `qa/thumb_choice.json`. **Thumbnail chưa có điểm vidIQ (`thumb_hold_vidiq=true`) không vào kho và không chặn giao video**: giao video và gói chữ, giữ thumbnail ở máy (`--purge-due` không xóa), sổ kho ghi "THUMBNAIL CHƯA VÀO KHO: chưa có điểm vidIQ"; chấm bù xong (`status.py vidiq`) thì `deliver.py thumb <mã>` trước khi đăng.
   - Xóa file dựng tạm, hẹn `purge_at` sau 12 giờ.
2b. Thumbnail còn treo (chưa có điểm vidIQ hoặc chưa `thumb-offer` lúc giao): xong việc thì `deliver.py thumb <mã>` (giao cả 2, sửa ghi chú sổ kho). Sếp có báo chọn bản nào sau khi giao: `status.py thumb-choice <mã> --pick 1|2|both --note "…"` (chỉ ghi lại, kho giữ nguyên cả 2).
3. Sau 12 giờ: `deliver.py --purge-due` (skill `san-xuat-tap` chạy đầu mỗi phiên). Script xóa mọi media trên máy của tập, chỉ giữ file chữ. **Xóa sớm hơn 12 giờ** (Sếp duyệt 2026-12-08, B7) khi video đã lên Drive, đối chiếu md5 xong (`deliver.py` đối chiếu lúc giao, ô `drive_md5_ok`) và ổ trống dưới 30 GB; `doctor.py` tự chạy khi ổ thấp. Ổ vẫn dưới 10 GB sau khi dọn thì hàng đợi nặng dừng (A9, Sếp chốt 2026-12-08 hạ từ 20 GB xuống 10 GB): dọn thêm (`prune.py`) hoặc báo MrBeast.
4. **Báo MrBeast**: mã tập, tiêu đề chính, thời lượng, điểm bản cuối, kênh đích (bộ áo), link Drive, bản lược tiếng Việt (`script.vi.md`), trạng thái thumbnail (đã giao cả 2, PA1 khuyên, Sếp chọn khi đăng / còn treo vì thiếu điểm vidIQ).
5. Commit file chữ của tập (`episodes/<mã>/` không gồm media, `docs/kho.md`, `docs/footage-used.tsv`) (MrBeast cho commit và push, 2026-12-05).
6. **Đưa sổ chung và từ điển phát âm lên main ngay** (tổng kết E001-E005 A7 + F7 v5.2; người có quyền commit/push làm, không phải người chạy máy): `status.py metrics <mã> --save` (F9: lưu `step`, `time_min`, `chet_phut` vào `status.yaml`), rồi `ledger_main.py <mã>` chạy thử và `ledger_main.py <mã> --push`. Script mở worktree tạm từ origin/main, chép đúng các dòng của tập trong `docs/kho.md`, `docs/footage-used.tsv`, `docs/music-used.tsv`, `research/so-dong-goi.md`, dòng mới của `docs/error-log.md`, và **gộp theo khóa** `core/lexicon.yaml` + `core/lexicon-heard.yaml` (F7: khóa trùng khác giá trị không ghi đè main, in cảnh báo để báo MrBeast), commit và push main; không gộp cả nhánh tập (luật cứng 16). Dòng sổ lỗi trùng số khác nội dung thì script tự đánh số lại. Thiếu bước này thì tập mở sau lấy sổ cũ và phải học lại từ điển phát âm.
