---
name: dong-goi
description: Đóng gói tập video Raumzeugen gồm góc kể, tiêu đề tiếng Đức (quy trình tiêu đề ở skill dat-tieu-de), thumbnail (quy trình thumbnail ở skill tao-thumbnail), sửa sau đăng, theo docs/title-thumbnail-rules.md. Dùng khi chọn đề hoặc chốt tiêu đề trước khi viết kịch bản (giai đoạn 1), khi dựng thumbnail sau khi dựng video (giai đoạn 2), hoặc khi sửa tiêu đề hay thumbnail theo CTR sau khi đăng (giai đoạn 3). Không dùng để viết kịch bản.
---

# Đóng gói tập Raumzeugen

## Phân vai v5 (từ E006; E004, E005 giữ cách cũ bên dưới)
Căn cứ: `research/model-roles-v5.md` 4.2-4.5, mục 11; `docs/pipeline.md` mục 12; máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Người chạy máy chỉ làm việc cơ học (danh sách 4.4), lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1` (người kế), ghi `log.md`. Mọi việc đổi chữ kịch bản, nguồn, nghĩa cảnh, ngoại lệ về Opus. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Gđ1: Opus Medium (gói `pack.py <mã> --session dong-goi`: đề + tiêu đề đã duyệt, brief, `footage.yaml` tóm tắt, luật tiêu đề) viết góc, phiếu lời hứa, tiêu đề trình (`dat-tieu-de`). Chấm: Neon Medium `qc-promise`; vì Neon Medium chấm nên điều phối/người chạy máy bước này là Sonnet 5.5 Medium hoặc 9router `cx/gpt-6.2-sol` (`roles.py orchestrator dong_goi`).
- Gđ2 (thumbnail + metadata): Opus Medium (gói `--session thumbnail`) ra 2 hướng cụ thể và viết metadata; người chạy máy thumbnail Neon Low → Sonnet (`runner.py cmd thumbnail`) dựng `render_thumb.py`, tờ kiểm, vòng máy; chấm Carbon Medium, GPT, vidIQ (Sonnet). Metadata: `meta_check.py`, chấm Neon Medium `qc-package`.


Luật gốc nằm ở `docs/title-thumbnail-rules.md` (`core/rules/title-thumbnail-rules.md`, **Space Studio Thumbnail Standard v2.1** khóa trong `space-studio-core v1.3.0`, áp từ DE `E011+` / kênh mới `EN-JA-ES E001+`: DNA 6 điểm + 5 khuôn linh hoạt `T1–T5` + nền thật/`ai_bg` hợp bối cảnh + Hook giữ từ khóa neo chủ đề + `thumb_brand` riêng theo kênh + mặc định 0 mũi tên + xoay khuôn `PA1 != PA2`; giữ quy trình duyệt đầu tập 2 bước **Chọn chủ đề → Chọn đồng thời Tiêu đề, Hook text & Khuôn dự kiến `T1–T5`** trước khi viết kịch bản, PA1 bắt buộc giữ đúng Hook text Sếp đã chốt, giao kho cả 2 ảnh không chờ Sếp chọn). Đọc file đó trước khi làm. Skill này chỉ là quy trình. Nếu skill mâu thuẫn với file luật thì **file luật thắng**. Đổi file luật phải hỏi MrBeast (người điều phối, quyết thay Sếp từ 2026-12-05).

Khuôn tiêu đề K1-K10 là khuôn trong file luật, khác với kiểu cấu trúc kịch bản K1-K4 ở `docs/craft-playbook.md` A.6. Khi ghi sổ, viết rõ "khuôn tiêu đề K…".

Công cụ:
- `scripts/check_title.py`: kiểm phần đo được của tiêu đề. Chạy bằng `python3`, không cần cài thêm gì.
- `scripts/render_thumb.py`: dựng thumbnail theo 3 bố cục. Chạy bằng `uv run --with pillow python …`.
  - Font Barlow Condensed (giấy phép OFL) tự tải về `cache/fonts/`.
- `templates/phieu-loi-hua.md`: mẫu phiếu cho giai đoạn 1.
- `research/so-dong-goi.md`: sổ đóng gói, dùng để kiểm luật xoay vòng. **Ghi dòng ngay khi chốt giai đoạn 1** (trạng thái "đang làm"), để tập gối đầu sau thấy được. **Xoay vòng tính theo kênh, tức theo bộ áo** (`docs/bo-ao.md`): chỉ so với các tập cùng bộ áo, theo thứ tự chốt tiêu đề (Sếp chốt 2026-12-05: tiêu đề và thumbnail đi theo video, kênh đích chốt lúc chọn đề). Mốc "10 tập đầu", "30 tập đầu" cũng đếm theo từng kênh.
- **Cách làm và chọn thumbnail nằm ở skill `tao-thumbnail`** (2026-12-06): kiểm credit → nhánh A vidIQ (thumbnail mẫu ≥ 100.000 view, dùng chung danh sách video của `dat-tieu-de`, chấm `vidiq_score_thumbnail` kèm tiêu đề đã duyệt) hoặc nhánh B (yt-dlp + `research/thu-vien-mau-thumbnail.md`, chấm bù trước khi chốt) → **đúng 2 phương án** (1 = bản MrBeast khuyên, 2 = khác hướng rõ) → **đối chiếu nguyên tắc kênh** (trượt là loại dù điểm cao) → `thumb-offer`, **giao kho cả 2**, Sếp chọn khi đăng (luật v5.4 mục 3.5). Skill này không tự đặt quy trình thumbnail riêng.
- Hết credit vidIQ ở bất kỳ bước nào: báo MrBeast nạp thêm. Không tự bỏ qua (2026-12-05). Không đủ credit thì tiêu đề đi nhánh B của `dat-tieu-de`, thumbnail đi nhánh B của `tao-thumbnail` (yt-dlp + thư viện mẫu, chấm bù vidIQ trước khi chốt).
- **Cách đặt và chọn tiêu đề nằm ở skill `dat-tieu-de`** (Sếp duyệt phương pháp 2026-12-06): lấy mẫu vidIQ từ 100.000 view, rút khung thắng, 6-8 nháp, chấm `vidiq_score_title`, trình top 3. Skill này không tự đặt quy trình tiêu đề riêng.
- **Trình tự duyệt đầu tập 2 bước (Standard v2.1, áp từ DE `E011+` / kênh mới `EN-JA-ES E001+`)**: (1) Sếp duyệt **chủ đề** (`quet-song`) → (2) ngay sau đó trình Sếp duyệt **đồng thời Tiêu đề & Hook text trên thumbnail + Khuôn dự kiến `T1–T5`** (và cờ `portrait_approved` nếu dùng khuôn `T5 Nhân chứng`; Hook 2 dòng IN HOA theo `thumb_brand` của kênh, cho phép giữ từ khóa neo chủ đề để hiểu ngay trong 1 giây, kèm nghĩa VI, Zero Spoiler & Curiosity Gap) qua MrBeast (`dat-tieu-de` mục 5) **trước khi bước vào viết kịch bản / mở sản xuất tập**. Không chốt khi chưa có duyệt; lưu cố định cặp + khuôn đã chốt vào `promise.md`. **Thumbnail ảnh thật (gđ 2)**: dựng đúng 2 phương án khác khuôn thật (`PA1 != PA2` trừ `same_layout_reason`, PA1 không lặp khuôn tập liền trước cùng kênh, PA1 bắt buộc giữ đúng Hook text Sếp đã chốt), **không chờ Sếp chọn ảnh** — `thumb-offer` đủ 2 phương án đạt cổng + điểm vidIQ trong tên là giao kho cả 2, Sếp tự chọn khi đăng (luật v5.4 mục 3.5).

## Giai đoạn 1: trước khi viết kịch bản (chốt lời hứa — Tiêu đề & Hook text thumbnail)
Đầu ra: `episodes/<mã tập>/promise.md`, theo mẫu phiếu. Neon Med chấm (`gemini_run.py --role qc-promise <mã>`). **Từ E011+ (v6.1, Sếp chốt 2026-12-13)**: sau khi Sếp chốt chủ đề, **Tiêu đề và Hook text trên thumbnail phải được Sếp duyệt đồng thời** và ghi cố định vào `promise.md` **trước khi viết kịch bản**, để kịch bản bám trọn lời hứa của cả tiêu đề lẫn chữ trên thumbnail.

1. **Góc kể** (mục 0 của file luật):
   - Đề phải đạt 1 trong 3 điều kiện:
     - Tên neo lớn.
     - Móc DACH gắn với một biến cố cụ thể.
     - Thiên thể quen thuộc cộng tư liệu hiếm.
   - Kiểm danh sách đề Sternenakte đã làm trong `AGENTS.md`.
   - Không đạt điều kiện nào thì đề xuất góc khác, hoặc dời đề sang sau tập 30. Không đóng gói cố.
2. **Kiểm nhanh thị trường bằng vidIQ**: dùng lại số vidIQ đã kéo ở bước 1 (`research/sóng-<ngày>.md`) và bảng video mẫu của `dat-tieu-de` (nếu đề đã qua phiếu đề theo lô). Mục đích:
   - Xem đề đã có ai làm.
   - Tránh trùng câu chữ tiêu đề của họ.
   - Tìm chi tiết họ bỏ sót.
3. **Tiêu đề: làm theo skill `dat-tieu-de`** (kiểm credit → nhánh A vidIQ hoặc nhánh B miễn phí; mẫu ≥ 100.000 view → khung thắng → 6-8 nháp đúng sự thật → chấm → top 3, mục tiêu vidIQ ≥ 85). Nếu tiêu đề đã được Sếp duyệt ở phiếu đề theo lô thì chép sang mục 2 của phiếu (bảng mẫu, điểm, tiêu đề duyệt), không làm lại.
   - Đọc sổ để loại khuôn đã dùng ở 2 tập gần nhất; `check_title.py` chạy trong `dat-tieu-de` bước 3.
   - **Từ E006 máy chặn** (audit trước E006: E004 và E005 cùng K3 lọt vì bước kiểm là tùy chọn): ghi dòng tập vào `research/so-dong-goi.md` (mã khuôn K1-K10 hoặc "ngoài bảng (Sếp duyệt)", biến thể dự kiến, ngày chốt tiêu đề) **trước** `gemini_run.py --role qc-promise`; `sigs.pack_rotation` chặn cổng phiếu lời hứa, `thumb-offer` (`--bien1/--bien2`) và `signoff` khi thiếu dòng, trùng khuôn 2 tập gần nhất hoặc trùng biến thể tập ngay trước.
4. **Phác ý thumbnail** cho đúng 2 phương án theo skill `tao-thumbnail` (phương án 2 khác hướng rõ: chủ thể, bố cục hoặc cảm xúc) (gđ 1 chỉ cần ý: mục 0-3 và mục 5 của skill đó, dùng chung danh sách video mẫu với bước 3):
   - **Từ E011+ (DE) / E001+ (EN-JA-ES) — Standard v2.1 (`title-thumbnail-rules.md` mục 3.8, skill `tao-thumbnail` mục 3C):** trả lời 1 câu *"Điều lạ nhất của tập mà nhìn thấy được là gì?"* để chọn khuôn trong bộ 5 khuôn `T1–T5` (`PA1 != PA2` trừ `same_layout_reason`, không lặp khuôn `PA1` tập liền trước cùng kênh); Hook 2 dòng đủ ngữ cảnh 1 giây (cho phép giữ từ khóa neo chủ đề, không copy nguyên cụm tiêu đề, Zero Spoiler), dùng `thumb_brand` của kênh (DE `#FFD400`, EN `#FF9F1C`), mặc định 0 mũi tên. E009–E010 giữ chuẩn mục 3.8 cũ; E001–E008 giữ biến thể A/B/C cũ.
   - Ghi ảnh tư liệu dự kiến kèm nguồn và giấy phép (thứ tự mục 3.2 của file luật), nguyên lý mượn từ mẫu, mâu thuẫn mẫu ngoài ↔ nguyên tắc kênh (nếu có).
5. **Ghi lời hứa** kịch bản phải trả:
   - Con số xuất hiện trong 60 giây đầu.
   - Câu hỏi được trả lời trước mốc 75%.
   - Câu trích (nếu dùng K9) đủ điều kiện: nguyên văn, nguồn, biến cố không có người chết.
6. **Liệt kê dữ kiện cần kiểm.** Con số nào chưa có nguồn thì đánh dấu "chưa kiểm". Không chốt tiêu đề có con số chưa kiểm.
7. **Gửi duyệt đồng thời Tiêu đề & Hook text trên thumbnail** theo `dat-tieu-de` mục 5 (bảng video mẫu, top 3 tiêu đề kèm nghĩa tiếng Việt, điểm vidIQ, lý do, ghi chú độ chính xác, **kèm Hook text trên thumbnail 2 dòng IN HOA trắng/vàng chuẩn E008 + nghĩa tiếng Việt** cho PA1 khuyên / PA2 khác hướng rõ, và 1 bộ đôi khuyên); chờ Sếp duyệt cặp này trước khi viết kịch bản (từ E011+, v6.1). Khi Sếp chốt, ghi cố định `Tiêu đề đã chốt` + `Hook text thumbnail đã chốt` vào `promise.md` (gđ 2 dựng thật 2 phương án ảnh thumbnail — PA1 giữ đúng Hook text đã chốt — giao kho cả 2, Sếp chọn khi đăng).

## Giai đoạn 1b (luồng v4): thumbnail sớm, ngay khi cổng bảng phủ ĐẠT
Từ E006 (E004, E005 đã làm sớm): dựng thật 2 phương án theo skill `tao-thumbnail` (mục 3 "gđ 1b", thứ tự cổng V6, xoay vòng V5b), song song với bước giọng; ảnh nền từ mốc tư liệu đã gán trong `coverage.md`; `goi-dang/metadata.md` nháp trước khi gửi Carbon; `status.py thumb-offer` khóa cặp trong lúc tập dựng (không chờ Sếp chọn). Giai đoạn 2 khi đó chỉ kiểm lại: tiêu đề vẫn đúng video, nguồn ảnh nền còn trong `edl.json`, chữ/số trên ảnh có trong bản cuối.

## Giai đoạn 2: sau khi dựng video (thumbnail thật)
Đầu ra: thumbnail trong `episodes/<mã tập>/goi-dang/thumb/` (media không vào Git), metadata ở `goi-dang/metadata.md`. Cập nhật phiếu và sổ.

1. **Đối chiếu tiêu đề với video thật.** Nếu kịch bản đổi hướng hoặc lời hứa chưa được trả thì đặt lại tiêu đề theo `dat-tieu-de` (chấm cả tiêu đề cũ để so) và gửi Sếp duyệt lại, trước khi dựng thumbnail.
   - Từ khóa chính (tên neo) không có trong tiêu đề đã duyệt thì thumbnail, câu đầu mô tả và thẻ phải có nó (`dat-tieu-de` mục 6).
2. **Thumbnail: làm theo skill `tao-thumbnail`** (mẫu thắng → đúng 2 phương án chuẩn E008 dựng bằng `thumb_layers.py`/`render_thumb.py` từ đúng ảnh tư liệu đã dùng trong video; **từ E011+ PA1 bắt buộc dùng đúng Hook text Sếp đã chốt trong `promise.md`**, không tự ý đổi chữ nếu chưa báo Sếp; PA2 bám đúng nếu Sếp chốt cả PA2 hoặc tạo hướng bổ trợ khác rõ → chấm vidIQ kèm tiêu đề đã duyệt → **đối chiếu nguyên tắc kênh**, trượt là loại → GPT soi, Carbon chấm → `status.py thumb-offer` → giao kho cả 2, Sếp chọn khi đăng; `status.py thumb-choice` chỉ khi Sếp có chọn). Nháp ở `goi-dang/thumb-nhap/`, 2 phương án ở `goi-dang/thumb/`; nháp bị loại dọn **ngay khi đã thumb-offer đủ cổng**, ghi `log.md` trước; 2 bản đã trình giữ nguyên (skill đó mục 8).
3. **Chốt**: kho có cả 2 phương án (tên v5.3), Sếp chọn 1 lúc đăng (Test & Compare chỉ khi Sếp chọn "cả 2"; luật v5.4 mục 2.3, 3.5).
   - Viết phần ghi công ảnh CC cho mô tả video: tác giả, nguồn, tên đầy đủ giấy phép kèm phiên bản, ghi "bearbeitet"; **không link** (sổ tay C.1 mục 11). Ảnh thật cắt nền trong `images.yaml` (`origin: real_cutout`/`nasa3d`) ghi công như tư liệu, **không** ghi là ảnh KI; câu ảnh KI ở Transparenz chỉ khi có mục `origin: ai` (sổ lỗi 80).
   - Mô tả theo sổ tay C.1 (Sếp chốt 2026-12-06, mọi tập từ E002): **không link nào** (nguồn bằng chữ: cơ quan/kho + mã hồ sơ + giấy phép); chọn **≥ 3 từ khóa chính** (`vidiq_keyword_research`, country DE, nếu có credit; không thì từ phiếu đề/tiêu đề), khai ở khối `## Keywords (keywords_main)` của `metadata.md` (dòng đầu là từ khóa chính nhất); mỗi từ khóa **≥ 3 lần**, tự nhiên; từ khóa chính nhất trong 150 ký tự đầu. `meta_check.py` bắt.
   - Câu trích ghi nguyên văn và người nói (§63 UrhG).
4. **Ghi sổ** `research/so-dong-goi.md`: mã tập, bộ áo (kênh), khuôn tiêu đề, bố cục, có dấu "|" hay không, tiêu đề, **ngày chốt tiêu đề** (YYYY-MM-DD, ngày Sếp duyệt; máy xếp xoay vòng theo cột này, thiếu thì so theo mã tập và cảnh báo; MrBeast quyết 2026-12-08), ngày đăng (ghi lúc đăng).

## Giai đoạn 3: sau khi đăng (sửa)
1. Sau ít nhất 48 giờ đăng, đọc CTR (tỉ lệ bấm) và số lượt hiển thị **theo từng nguồn lưu lượng** (luật v5.8 mục 2.3, R12, Sếp duyệt 2026-12-08; thay ngưỡng CTR tổng):
   - Đổi khi **Trang chủ ≥ 1.000 lượt hiển thị và CTR < 4%**, hoặc **Gợi ý ≥ 3.000 lượt hiển thị và CTR < 1%** (ngưỡng tạm, `core/config.yaml pack_v58.ctr_switch`, hiệu chỉnh sau 10 tập).
   - Từ tập 11 (tiêu đề): thấp hơn trung vị CTR của 10 tập gần nhất từ 30% trở lên.
   - Tập cũ theo mục 2.4 điểm 8 (R14): E001 không đụng; **E003 không làm lại thumbnail tới khi số CTR theo nguồn chạm ngưỡng** (Sếp chốt 2026-12-08); E002 chỉ xét khi có số theo nguồn; E004 chờ 48 giờ.
2. Nếu chạm ngưỡng thì sửa theo mục 2.4:
   - Nếu Test & Compare đang chạy thì dừng thử trước.
   - Mỗi lần chỉ đổi một thứ, ưu tiên tiêu đề dự phòng trong phiếu (top 3 của `dat-tieu-de`) hoặc thumbnail dự phòng (dựng lại phương án 2 theo ý ghi trong phiếu `thumb-phieu.md`, vì file đã bị dọn); cần mới thì chạy lại skill tương ứng (thumbnail mới vẫn qua bước đối chiếu nguyên tắc kênh). **Thumbnail thay sau đăng cũng do Sếp chọn**: đưa 2 phương án như `tao-thumbnail` mục 6, Sếp chọn trước khi đổi trên YouTube.
   - **Thumbnail: tối đa 2 vòng làm lại mỗi lần sửa** (file luật mục 2.4 điểm 7, v5.5 MrBeast chốt 2026-12-07): hết 2 vòng chưa có cặp đạt ngưỡng vidIQ (luật 3.6 điểm 8: PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ; E001-E005 chưa optin mỗi bản ≥ 80) thì dừng, báo MrBeast; vòng 3 chỉ khi MrBeast duyệt, ghi `log.md`.
3. Chờ 72 giờ, so view mỗi giờ trước và sau khi đổi. Ghi kết quả vào sổ (cột "Sửa sau đăng").
4. Sau 10 tập, tổng hợp sổ thành báo cáo ngắn: các luật v4.5 đứng vững hay cần sửa. Luật nào cần sửa thì đề xuất MrBeast.

## Không làm
- Không chốt tiêu đề có con số chưa có trong `facts.md`.
- Không chép công thức câu chữ của kênh khác, kể cả khi vidIQ cho thấy công thức đó đang thắng. Mượn **khung cấu trúc** hoặc cụm mở đầu phổ thông của tiêu đề thắng thì được (file luật mục 1 điểm 6, v4.8), câu chữ và chi tiết lật phải là của mình (`dat-tieu-de` mục 2).
- Không dùng câu trích của biến cố có người chết làm móc.
- Không đăng lại cùng một đề dưới tiêu đề gần giống.
