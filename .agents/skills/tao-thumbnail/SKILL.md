---
name: tao-thumbnail
description: Làm và chọn thumbnail cho kênh Raumzeugen (và kênh/ngôn ngữ khác theo tham số thị trường) bằng mẫu thắng thật, cùng phương pháp với dat-tieu-de - kiểm credit vidIQ rồi đi nhánh A (thumbnail video dài cùng ngách từ 100.000 view qua vidIQ, chấm vidiq_score_thumbnail kèm tiêu đề đã duyệt) hoặc nhánh B (yt-dlp + thư viện mẫu, tự chấm theo luật, chấm bù vidIQ trước khi chốt), rút nguyên lý (không chép phong cách kênh khác), làm ĐÚNG 2 phương án (1 = bản MrBeast khuyên, 2 = khác hướng rõ), BẮT BUỘC qua bước đối chiếu nguyên tắc kênh (trượt là loại dù điểm cao), thumb-offer rồi giao kho cả 2 (không chờ Sếp chọn, Sếp chọn khi đăng, luật v5.4); từ E006 ảnh ghép layer AI (nền / chủ thể / không khí / hình mờ qua thumb_layers.py, luật v5.7 mục 3.6), phương án 1 vidIQ ≥ 80, phương án 2 ≥ 70 khi khác hướng rõ; từ E009 chuẩn bố cục E008 (mục 3C, luật 3.8: chủ thể thật lớn bên phải, đồ họa + mũi tên trắng bên trái-trên, hook 2 dòng trắng/vàng góc dưới-trái). Dùng khi phác ý thumbnail (dong-goi gđ 1), dựng thumbnail thật (dong-goi gđ 2 / qc-tap bước 1), hoặc đổi thumbnail sau đăng (dong-goi gđ 3). Không dùng cho tiêu đề.
---

# Làm thumbnail từ mẫu thắng thật, dưới nguyên tắc kênh, Sếp chọn khi đăng (2026-12-06; luật v5.0, v5.4: giao kho cả 2 không chờ, v5.2: phép thử 1 giây, ≤ 6 từ, từ khóa chủ đề được trùng tiêu đề, không ô nhãn thời điểm; v5.7, Sếp duyệt 2026-12-08: ghép layer AI từ E006, mục 3A; v5.8, Sếp duyệt 2026-12-08: luật dữ liệu thắng/thua R1-R5, R11 từ E007, mục 3B)

> **Space Studio Thumbnail Standard v2.1 (Sếp duyệt 2026-12-16, khóa trong `space-studio-core v1.3.0`):**
> **Nâng cấp & thay thế hoàn toàn** v2.0 và mọi quy định rời rạc cũ của E008 / E009 / E010 kể từ mốc `thumb_v2.from` (`DE: E011+`, kênh mới `EN / JA / ES: E001+`). Xem toàn văn tại `docs/title-thumbnail-rules.md` (`core/rules/title-thumbnail-rules.md`):
> - **DNA 6 điểm + Bộ 5 khuôn linh hoạt (`T1–T5`):** `T1 Toàn cảnh` (`plate` ảnh thật toàn khung không bắt alpha, cạnh ngắn ≥ 640 px, cấm upscale tạo sinh; HOẶC 1 chủ thể lớn trên nền thật/`ai_bg`) · `T2 Bằng chứng` (cắt sát chi tiết lạ / tài liệu gốc + khung 4 góc `focus-bracket` hoặc cô lập màu `isolate`) · `T3 Đối chiếu` (2 trạng thái hoặc so kích thước, bắt buộc 2 ảnh thật, dải chuyển 15–25%) · `T4 Con số` (số khổng lồ bên trái là khối to nhất + chủ thể phải, hook ≤ 4 từ) · `T5 Nhân chứng` (ảnh lưu trữ PD người thật có cảm xúc thật + 1 vật thể, `portrait_approved` duyệt ở Bước 2, cấm mặt người AI).
> - **Phần nền giàu chiều sâu:** cho phép dùng 1 ảnh nền phù hợp bối cảnh tập (ảnh thật NASA/ESA HOẶC ảnh nền AI tạo qua 9router `origin: "ai_bg"`), đồng bộ ánh sáng chủ thể; vẫn chặn nền phẳng PowerPoint / gradient trơn (`bg_left_std < 0.015`, `bg_local_hp_std < 0.006`), mặt người AI và cảnh lịch sử bịa.
> - **Phụ kiện tùy chọn — mặc định KHÔNG mũi tên:** hạ mũi tên cong `thumb-kit` (SHA256) xuống phụ kiện tùy chọn, **chỉ bật khi có `arrow_reason`** (quan hệ quỹ đạo / biến đổi A→B thật trong `facts.md`); tổng phụ kiện ≤ 1 (`arrow` / `focus-bracket` / `spot` / `isolate`); cấm vòng đỏ, clipart, mũi tên PowerPoint.
> - **Biến thể nhận diện từng kênh (`thumb_brand` trong `studio-profile.yaml`):** lõi `thumb_layers.py` tự đọc `rz.thumb_brand()` — **Raumzeugen (DE)**: vàng rực `#FFD400` (`ice`: `#8FD3FF`), khung `#FFD400`, vùng chữ mặc định `bl`; **Spaceflight Archive (EN)**: hổ phách ấm `#FF9F1C` (`ice`: `#7DD3FC`), khung xanh băng `#38BDF8` (hoặc `#FF9F1C`), vùng chữ ưu tiên `bl`/`tl`. Hỗ trợ `text_zone: bl | tl | bc` (cấm tuyệt đối `br`).
> - **Hook đủ ngữ cảnh 1 giây + Xoay khuôn:** cho phép giữ từ khóa neo chủ đề (`topic_anchor_allowed`: tên tàu/hành tinh/sứ mệnh) trong Hook thay vì chặn mọi từ trùng tiêu đề, vẫn chặn copy nguyên cụm tiêu đề & giữ Zero Spoiler (cả chữ lẫn hình) & Curiosity Gap. Chọn khuôn bằng câu hỏi *"Điều lạ nhất của tập mà nhìn thấy được là gì?"*; bắt buộc `PA1 != PA2` (trừ `same_layout_reason`), `PA1` không lặp tập liền trước cùng kênh (≤ 2 lần / 5 tập).
> - **Cổng 2 tầng:** Tầng 1 `qc-thumbnail` đính kèm **1 mẫu DNA + mẫu đúng khuôn** từ `core/assets/thumb-golden-refs/` (`refs.yaml` `by_layout`), chấm **`Khớp DNA kênh ≥ 80/100`**, **`Khuôn hợp chuyện: PASS`**, **`Curiosity Gap: PASS`**, **`Phép thử 1 giây: PASS`**, 0 lỗi nặng (chặn **Spoiler bằng hình**). Tầng 2 vidIQ giữ nguyên ngưỡng v2.0 (`≥ 80` Tốt · `70–79` Đạt · `65–69` chỉ ĐẠT khi đúng Hook Sếp chốt + ≥ 1 vòng tối ưu hình · `< 65` Trượt, giữ nguyên Hook Sếp chốt; khi bỏ qua ghi rõ `vidiq: SKIPPED (<lý do>)`).
> - Tập cũ DE E009–E010 giữ kiểm định mục 3.8 tương thích; E001–E008 giữ luật cũ của thời điểm phát hành.

## Phân vai & tốc độ cố định v5.3 (từ E010+; E006–E009 theo v5/v5.1; E004–E005 giữ cách cũ)
Căn cứ: `docs/pipeline.md` mục 12 & 18; `core/config.yaml` (`roles_v5`, `v53`); máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Điều phối tập mở trên Antigravity (`gemini-4-neon-medium`); **11 vai sáng tạo cốt lõi cố định Opus 5.5 Medium** (≤ 35 lượt/phiên). Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Opus Medium (phiên `pack.py <mã> --session thumbnail`): 2 hướng cụ thể (khung nguồn, cắt, chữ ≤ 6 từ, bố cục), đối chiếu nguyên tắc kênh, duyệt 2 phương án. Người chạy máy Neon Low → Sonnet 5.5 Medium (`runner.py cmd thumbnail`): dựng `render_thumb.py` / `thumb_layers.py`, tờ kiểm, `thumb-offer`. Chấm: Carbon Medium `qc-thumbnail`, GPT `gpt_review.py thumb`, vidIQ (Sonnet đơn bước, `status.py vidiq`). **Hết credit/quota vidIQ (v5.3)**: `status.py vidiq <mã> --error "<lỗi>"` / `--balance <N>` / `--pending --reason "…"` tự gắn `thumb_hold_vidiq=true` + lý do vào `status.yaml`, **không dựng `can_sep`**, cho phép tiếp tục giao kho và chấm bù trước khi đăng. Neon Medium không làm bước này (chấm gói).

Đây là **chỗ duy nhất** quy định cách làm và chọn thumbnail. `dong-goi` (gđ 1, 2, 3), `qc-tap` bước 1, `san-xuat-tap`, `docs/pipeline.md` trỏ về đây. Phương pháp giống skill `dat-tieu-de` (commit 2bc87fa): kiểm credit → nhánh A vidIQ / nhánh B miễn phí → mẫu ≥ 100.000 view → tổng hợp → đúng 2 phương án → chấm → đối chiếu nguyên tắc kênh → **thumb-offer, giao kho cả 2** (Sếp chọn khi đăng, luật v5.4).

**Thứ bậc (Sếp đặt, bắt buộc)**: nguyên tắc chung của kênh **đứng trên** mẫu bên ngoài.
1. Hiến pháp `docs/channel-dna.md` và luật cứng `AGENTS.md`.
2. `docs/title-thumbnail-rules.md` v5.7 mục 2.3, 3 (có 3.1 điểm 0: phép thử 1 giây; 3.5: hai phương án, giao kho cả 2, Sếp chọn khi đăng; 3.6: ghép layer AI, ngưỡng vidIQ theo phương án), 5 (luật gốc của thumbnail), `docs/bo-ao.md`.
3. Skill này.
4. Mẫu bên ngoài (vidIQ, yt-dlp, thư viện mẫu): chỉ cho **nguyên lý**.

Skill mâu thuẫn với file luật thì **file luật thắng**. Không tự sửa file luật (luật cứng 10); thấy luật thiếu chỗ nào cho thumbnail thì ghi vào phiếu và báo MrBeast. Sáu chỗ luật thumbnail MrBeast chốt 2026-12-06 nằm ở luật v4.9; luật hai phương án (Sếp chốt trực tiếp 2026-12-06) ở luật v5.0 mục 3.5, sửa ở v5.4 (không chờ Sếp chọn, giao kho cả 2); cả hai ghi ở `docs/decisions.md`.

Vai: **Sonnet** chạy lệnh vidIQ (vidIQ chỉ nối vào Claude); **Opus** lọc mẫu, làm phương án, đối chiếu nguyên tắc, chọn; **GPT 6.2 sol** soi hình (`gpt_review.py thumb`); **Carbon Med** chấm (`gemini_run.py --role qc-thumbnail`, tối đa 3 vòng); **MrBeast** khuyên phương án 1 và báo Sếp 2 phương án trong báo cáo tập (không hỏi, không chờ); **Sếp chọn khi đăng** (luật v5.4 mục 3.5, Sếp chốt 2026-12-06). MrBeast không tự chốt thumbnail. Không ai chờ Sếp chọn: kho nhận cả 2.

**Hai nhánh**: **nhánh A** (mặc định) dùng vidIQ; **nhánh B** khi không đủ credit, dùng nguồn miễn phí và không dừng chờ. Bước 2-5 và 7-8 dùng chung. Thiếu credit vẫn báo MrBeast nạp thêm. Cổng `thumbnail-vidiq` (ngưỡng luật 3.6 điểm 8: từ E006 phương án 1 ≥ 80, phương án 2 ≥ 70 khi khác hướng rõ; E001-E005 mỗi bản ≥ 80): thiếu credit thì tập được xong và vào kho với cờ **"chưa chấm vidIQ"**, bắt buộc chấm bù trước khi đăng (luật v4.9 mục 5.6, mục 4B dưới).

## 0. Tham số thị trường, dùng chung lượt nghiên cứu, chọn nhánh
Tham số giống bảng `dat-tieu-de` mục 0 (`LANG`, `REGION`, `MIN_VIEWS`, `NICHE_KW`, `BIG_BRANDS`). Kênh mới chỉ thêm dòng ở bảng đó và một bộ áo ở `docs/bo-ao.md`.

**Dùng chung với `dat-tieu-de`** (không tốn credit hai lần):
- Nếu tập đã có bảng video mẫu của `dat-tieu-de` (phiếu đề `research/phieu-de-<ngày>.md` hoặc `promise.md` mục 2a) thì **dùng lại đúng danh sách video ≥ 100.000 view đó** làm nguồn thumbnail mẫu. Không chạy lại `vidiq_outliers` / `vidiq_youtube_search`.
- Tốt nhất: khi chạy `dat-tieu-de` bước 1A/1B, gọi luôn bước 1 của skill này trên cùng danh sách (xem ảnh bằng `vidiq_get_images`, 0 credit) và ghi cả hai bảng một lần.
- Chỉ chạy tìm thêm khi danh sách chung có dưới 5 thumbnail dùng được (vd mẫu chủ đề toàn kênh lớn, hoặc toàn mặt người dẫn).

**Kiểm credit, chọn nhánh** (bước đầu của mọi lượt):
1. `vidiq_balance`: đọc số credit còn.
   **Cảnh báo sớm (A13, tổng kết E001-E005):** số dư **dưới 150 credit** thì báo MrBeast nạp thêm ngay trong báo cáo lượt này (một lượt tiêu đề + thumbnail của một tập tốn khoảng 60-100 credit), dù lượt này vẫn đủ để đi nhánh A.
2. Ước credit (giá theo mô tả công cụ ngày 2026-12-06; kiểm lại nếu vidIQ đổi giá):

   | Lệnh | Credit/lệnh | Số lệnh một lượt |
   |---|---|---|
   | `vidiq_get_images` | 0 | 1-2 (tối đa 10 ảnh/lệnh) |
   | `vidiq_upload_image` | 0 | 1 mỗi phương án |
   | `vidiq_outliers` / `vidiq_youtube_search` | ~5 | 0 nếu dùng chung danh sách `dat-tieu-de`; 2-4 nếu phải tìm thêm |
   | `vidiq_similar_thumbnails` | 5 | 0-2 (khi cần) |
   | `vidiq_score_thumbnail` | 5 | 2 phương án × 1-2 vòng |
   | `vidiq_refine_thumbnail` | 22 | 0-1 (chỉ lấy gợi ý, mục 3) |

   Một lượt thường: **dùng chung danh sách ≈ 15-35 credit**; tìm riêng + refine ≈ 60-80 credit.
3. Đủ → **nhánh A**. Thiếu → **nhánh B**, báo MrBeast nạp thêm.
4. Ghi vào phiếu: credit lúc kiểm, số ước, **nhánh đã đi**, có dùng chung danh sách `dat-tieu-de` không.

## 1A. Nhánh A: lấy thumbnail mẫu bằng vidIQ (Sonnet chạy, Opus đọc)
1. **Danh sách video**: danh sách chung của `dat-tieu-de` (mục 0). Thiếu thì chạy `vidiq_outliers` như `dat-tieu-de` 1A bước 1-2 (`language=LANG`, `minViews=MIN_VIEWS`, video dài, `TOPIC_KW` rồi `NICHE_KW`, `sort=viewCount` và `sort=breakoutScore`).
2. **Xem ảnh**: `vidiq_get_images` (`kind=youtube_video`, tối đa 10 video/lệnh, `resolution=preview`; cần đọc chữ nhỏ thì `full`, tối đa 3). Opus tự nhìn từng ảnh, không đoán từ tiêu đề.
3. **Khi cần thêm** (ít mẫu, hoặc muốn kiểm một ý bố cục đã phổ biến chưa): `vidiq_similar_thumbnails` với `videoId` của mẫu tốt nhất, hoặc `description` mô tả ý của mình (vd "archival NASA photo of a space telescope, dark background, one huge number"), lọc `minViews=MIN_VIEWS`. Ý mình trùng gần hết một thumbnail có sẵn thì đổi ý (Điều 3 mục 8).
4. **Lọc tay (Opus)**: giữ 5-10 thumbnail; bỏ Shorts, lạc ngách, phim truyện. **Ưu tiên kênh vừa/nhỏ có breakout cao** (thắng nhờ đóng gói, không nhờ thương hiệu); `BIG_BRANDS` chỉ để tham khảo.
5. Sang bước 2 (tổng hợp).

## 1B. Nhánh B: không đủ credit (miễn phí)
1. **Thư viện mẫu**: đọc `research/thu-vien-mau-thumbnail.md`, lấy dòng cùng chủ đề / cùng ngách / cùng `LANG`.
2. **Danh sách video**: danh sách chung của `dat-tieu-de` (nhánh nào cũng được). Thiếu thì chạy yt-dlp như `dat-tieu-de` 1B bước 2 (lọc `view_count ≥ MIN_VIEWS`, `duration ≥ 60`, tiếng `LANG`).
3. **Lấy ảnh thumbnail** (miễn phí; ảnh của người khác, chỉ để xem, không vào Git, không dùng lại):
   ```sh
   d=episodes/<mã>/research/thumb-mau; mkdir -p "$d"
   for id in <id1> <id2> …; do
     url=$(yt-dlp -j --skip-download "https://www.youtube.com/watch?v=$id" | jq -r '.thumbnail')
     curl -sSL "$url" -o "$d/$id.jpg"   # dự phòng: https://i.ytimg.com/vi/$id/maxresdefault.jpg (hoặc hqdefault.jpg)
   done
   ```
   Opus mở từng ảnh bằng công cụ đọc ảnh. `vidiq_get_images` tốn 0 credit nên vẫn dùng được nếu vidIQ còn nối.
4. Số người theo dõi và breakout ước như `dat-tieu-de` 1B bước 3 (ghi "ước (yt-dlp)").
5. Sang bước 2.

## 2. Tổng hợp mẫu: rút **nguyên lý**, không chép phong cách (Opus)
Bảng tổng hợp ghi vào phiếu, mỗi thumbnail một dòng:

| Cột | Ghi gì |
|---|---|
| Video | tiêu đề (+ nghĩa tiếng Việt), kênh, người theo dõi, view, breakout, link |
| Bố cục | vị trí chủ thể, chữ; tương ứng biến thể A vật thể / B con người / C dữ liệu (luật 3.4) |
| Chữ trên ảnh | số chữ, nội dung (+ nghĩa tiếng Việt), cỡ, vị trí |
| Màu | nền, chữ, màu nhấn |
| Chủ thể | một hay nhiều; vật, người, sơ đồ; ảnh thật / ảnh AI / dựng 3D / mặt người dẫn |
| Cảm xúc | căng thẳng, kinh ngạc, cô độc, nguy hiểm… |
| Phép thử 1 giây | che tiêu đề: chữ + ảnh có cho biết chủ đề không, chủ thể nhận ra ngay không (luật v5.2 mục 3.1 điểm 0) |
| Bổ sung cho tiêu đề | ngoài từ khóa chủ đề, thumbnail nói thêm điều gì (con số, cảm xúc, hệ quả, câu nói thật) |

Sau bảng, rút ra hai danh sách:
- **Nguyên lý mượn được** (chung cho mọi kênh): một chủ thể rõ, độ tương phản, ít chữ (≤ 6 từ, có từ khóa chủ đề), con số lớn, chữ thumbnail bổ sung cho tiêu đề, khoảng trống, ánh sáng chủ thể… Mỗi nguyên lý ghi video mẫu nó lấy từ đó.
- **Phong cách riêng không mượn** (thuộc nhận diện kênh khác hoặc trái luật mình): màu nhận diện của họ (vd cam/vàng của Sternenakte, Tiefe & Ferne; từ E009 chữ vàng ở dòng nhấn theo luật 3.8 là của kênh mình, được dùng), font đặc trưng, mặt người dẫn + mũi tên, huy hiệu kiểu "ECHTES FOTO"/"echte Aufnahmen" (chữ ký Tiefe & Ferne), ảnh AI dựng vật thể kiểu Sternenakte, vòng tròn đỏ, khung tin giả… Ghi rõ để phương án không trôi về phía đó.

**Lưu thư viện mẫu** `research/thu-vien-mau-thumbnail.md`: thêm mọi thumbnail đã giữ (một dòng mỗi video, khóa là link; đã có thì cập nhật view và ngày). Ảnh tải về không vào Git; thư viện chỉ ghi link ảnh (`https://i.ytimg.com/vi/<id>/hqdefault.jpg`) và mô tả.

## 3. Làm đúng 2 phương án (Opus; luật v5.0 mục 3.5)
Đầu vào: tiêu đề **đã duyệt** (hoặc tiêu đề dự kiến ở gđ 1), `facts.md`, `footage.yaml`/`images.yaml`, sổ `research/so-dong-goi.md` (biến thể tập trước cùng kênh).
- **Đúng 2 phương án đem trình Sếp** (nháp thử thì bao nhiêu cũng được, để ở `thumb-nhap/`):
  - **Phương án 1** = bản MrBeast khuyên: tốt nhất theo điểm vidIQ và bước 5.
  - **Phương án 2** = bản thay thế **khác hướng rõ**: khác chủ thể (vật ↔ người ↔ dữ liệu), bố cục (biến thể A/B/C) hoặc cảm xúc (vd căng thẳng ↔ cô độc). Chỉ đổi màu, chữ, cỡ, vị trí chữ thì **không** tính; làm lại.
  - Cả 2 chọn trong biến thể A/B/C hợp đề và **khác biến thể tập ngay trước** cùng kênh (luật 3.4: Sếp đăng bản nào cũng phải đúng xoay vòng). Mỗi phương án ghi nguyên lý nào mượn từ mẫu nào.
  - **Chạy song song (luồng v4, V5b, không đổi luật 3.4)**: "tập ngay trước" = tập chốt tiêu đề ngay trước (trong một lô: thứ tự phiếu lô). Tập trước chưa có lựa chọn của Sếp thì cả 2 phương án tránh **mọi** biến thể tập trước đã trình (tập trước trình 2 biến thể thì tập này dùng biến thể còn lại, 2 phương án khác nhau ở chủ thể hoặc cảm xúc). Ghi giữ chỗ biến thể vào `research/so-dong-goi.md` ngay khi bắt đầu; đổi biến thể thì ghi lại trước khi dựng.
- **Ảnh**: ưu tiên đúng khung hình / ảnh tư liệu thật đã dùng trong video, có giấy phép trong bảng nguồn, theo thứ tự luật 3.2 (phạm vi công cộng NASA → CC0 → CC BY → CC BY-SA khi hết cách). Ảnh AI chỉ khi đã tìm mà không có ảnh thật (mục 5, điểm 4).
- **Phép thử 1 giây trước tiên** (luật v5.2 mục 3.1 điểm 0, Sếp chốt 2026-12-06): chọn khung ảnh có **chủ thể nhận ra ngay** (tên lửa, tàu, người, Trái Đất, vụ nổ có hình dạng; không nền mây/quầng sáng mờ), rồi mới viết chữ. Che tiêu đề, nhìn bản 168×94: phải biết video nói về gì. Trượt là làm lại dù vidIQ cao (E002: P1c 87, PA2n 80 đều trượt).
- **Chữ**: **≤ 6 từ** (luật v5.2) hoặc một cặp tương phản; có ít nhất 1 **từ khóa chủ đề** phổ thông (tên mã chuyên môn ít người biết không được là từ khóa duy nhất); từ khóa chủ đề **được trùng tiêu đề** (hoặc dùng từ đồng nghĩa phổ thông hơn), ngoài nó không lặp chữ tiêu đề (`.venv/bin/python .agents/skills/dong-goi/scripts/check_title.py "<tiêu đề>" --anchor "<tên neo>" --thumb "<chữ>" --topic "<từ khóa,…>"` (`--anchor` bắt buộc; chạy thử E990: lệnh không đường dẫn không chạy được từ gốc dự án)); con số khớp `facts.md` và tiêu đề. Tên neo vắng khỏi tiêu đề thì chữ hoặc chủ thể thumbnail phải nhận ra được nó (`dat-tieu-de` mục 6). Mỗi chữ trên thumbnail luôn kèm **nghĩa tiếng Việt** trong phiếu.
- **Ảnh nền lấy thẳng từ tư liệu**: spec nhận file video (`"image": "media/raw/F05….mp4", "t": 19.5`), `"trim_bars": true` bỏ dải đen phim 4:3, `"crop": [x0, y0, x1, y1]` (phân số) cắt sát chủ thể. Không tạo file cắt trung gian trong `thumb-nhap/` (không có dòng `nhap.yaml` thì `prune.py` không dọn; chạy thử E990).
- **Dựng** (từ E006 bằng `thumb_layers.py render`, mục 3A; E001-E005 chưa optin như sau) bằng `python3`/`uv run --with pillow python .claude/skills/dong-goi/scripts/render_thumb.py <spec>.json` (không mép cứng, luật v5.1 mục 3.1: ảnh nền trải toàn khung, lớp tối sau chữ chuyển mượt 25-35% chiều ngang; mẫu mặc định đã làm, đừng dán ảnh cắt khung lên nền đen) (bố cục A/B/C, font và màu theo bộ áo; **không ô nhãn thời điểm** từ v5.2: spec có `label` thì máy chặn, chữ quá 6 từ cũng chặn). File nháp để ở **`episodes/<mã>/goi-dang/thumb-nhap/`**, không để ở `goi-dang/thumb/` (thư mục đó chỉ chứa bản chốt, `status.py vidiq`/`signoff` đọc nó).
- Gđ 1 (trước khi viết kịch bản) chỉ cần **ý** phương án (bố cục, chữ, ảnh dự kiến kèm nguồn) ghi vào `promise.md` mục 3; dựng thật ở gđ 2.
- **Luồng v4 (gđ 1b, từ E006; E004, E005 đã làm sớm)**: dựng thật 2 phương án **ngay khi cổng bảng phủ ĐẠT**, song song với bước giọng. Ảnh nền lấy từ mốc tư liệu đã gán trong `coverage.md` (tư liệu sẽ dùng trong video). Trước khi gửi Carbon, tạo `goi-dang/metadata.md` nháp (Titel đã duyệt + câu đầu Beschreibung; Carbon đọc file này). Ghi ô `nguon` của mỗi phương án bắt đầu bằng mã nguồn (vd `I21 NASA sl4-143-4706`): từ E006 `status.py signoff` chặn khi mã đó không còn trong `edl.json`; khi đó làm lại phương án, qua đủ cổng, `thumb-offer` lại.
- `vidiq_refine_thumbnail` (22 credit; luật v4.9 mục 3.2): ảnh refine vẽ lại **tính là ảnh AI**, áp thứ tự nền (luật 3.1 điểm 2) và điều cấm mặt người thật (luật 3.3). **Không chạy refine trên ảnh có mặt người thật.** Cách dùng mặc định: lấy **gợi ý bố cục** của refine rồi tự dựng lại từ ảnh thật bằng `render_thumb.py`. Ảnh refine chỉ thành bản chốt khi nền đó vốn được phép là ảnh AI (bậc 3, mục 5 dòng 4) — gần như không bao giờ với ảnh tư liệu thật (luật 3.1 điểm 6).

## 3A. Ghép layer AI (luật v5.7 mục 3.6, Sếp duyệt 2026-12-08; bắt buộc từ E006, E001-E005 chỉ tập CTR thấp làm lại đã `optin`)
Máy: `core/scripts/thumb_layers.py` (docstring có mẫu spec). Ví dụ đủ bộ: làm thử E002 ở `episodes/E002_starfish-prime-1962/goi-dang/thumb-nhap/ai-layer/` (máy làm việc, không vào Git: `PA1-hawaii-layer.json`, `PA2b-orbit-layer.json`, `thumb-plan.yaml`).
1. **Plan trước khi tạo layer** (Opus, nhánh A vidIQ): `goi-dang/thumb-plan.yaml` gồm `nguon: vidiq`, `mau:` (≥ 3 video cùng ngách, `lang: de`, video dài, `views` ≥ 100.000; mỗi mẫu `id`, `bo_cuc`, `mau_sac`), `nguyen_ly`, `khong_muon`, `tu_mau` (PA1/PA2 mượn gì từ mẫu nào). Dùng chung danh sách `dat-tieu-de`; `vidiq_get_videos_by_ids` (5 credit) xác nhận view, tiếng, độ dài. Kiểm: `.venv/bin/python core/scripts/thumb_layers.py plan <mã>`.
2. **Spec mỗi phương án** (`goi-dang/thumb-nhap/PA<n>-<mô tả>.json`): đúng 1 `bg`, ≥ 1 `subject`, đúng 1 `ghost`, `atmo` tùy ý; mỗi layer khai `origin` và nguồn (ảnh thật: `source` + `license`; AI: `prompt`, `depicts` generic/event + `facts`, `people`); dòng `scene_note` (vì sao không vẽ cảnh chưa từng xảy ra). Thứ tự lớp do máy cố định.
3. **Chủ thể**: ảnh thật NASA tách nền trước (`thumb_layers.py cutout <ảnh> --out <png> --mode dark-bg|luma|ellipse [--ellipse …]`; mép trượt thì `check_cutout.py soften`). Chủ thể AI chỉ khi không có ảnh thật đủ tốt: `refs` (ảnh/bản vẽ), `real_search` (đã tìm ở đâu), `review_ok` (GPT 6.2 sol soi đúng chi tiết: đúng tàu, đúng phiên bản ĐẠT). Người thật chỉ ảnh thật; layer AI `people` chỉ none / silhouette / back / visor / crowd_far.
4. **Layer AI** (nền, không khí, chủ thể khi được phép): người chạy máy gọi `thumb_layers.py gen <spec> --layer <id> --runner <model id>`; máy ghi model, người gọi vào spec, prompt vào `layers-manifest.jsonl`, một dòng `log.md`.
5. **Dựng + kiểm**: `thumb_layers.py render <spec>`: ra ảnh, tờ `-check.jpg` (168×94 màu, trắng đen) và báo cáo `-layers.json` (nguồn gốc từng layer, số đo). Chặn khi: thiếu vai/nguồn gốc, layer AI có mặt người, chủ thể không phải PNG nền trong hoặc mép trượt, hình mờ nhoè < 14 px hay độ đậm ngoài 0,06-0,30, gradient chuyển < 25% chiều ngang, **tương phản chữ < 4,5**, nền dưới chữ rối hoặc sáng, bước nhảy độ sáng (chia 2 nửa), chữ lấn góc dưới phải, > 6 từ, file ≥ 2 MB, (từ E006) thiếu plan.
6. **QC tối đa 2 lượt mỗi phương án** (sửa + chấm vidIQ). Hết 2 lượt chưa đạt ngưỡng: đổi hướng phương án (phương án mới tính lại từ lượt 1) hoặc báo MrBeast; `status.py vidiq` chặn lượt 3 cùng PA<n> trừ khi `--vong3 "<MrBeast duyệt …>"`.
7. Chép bản ĐẠT vào `goi-dang/thumb/` như cũ (tên `PA<n>-…`): `thumb-offer` tìm báo cáo `-layers.json` theo mã băm ảnh, chặn khi thiếu hoặc còn lỗi, chặn khi thiếu plan.

## 3B. Luật dữ liệu thắng/thua (luật v5.8 mục 3.7, Sếp duyệt 2026-12-08; từ E007, `core/config.yaml pack_v58.thumb_from`)
Căn cứ `research/thumb-title-rules-2026-12-08/report.md`. Giữ mọi luật trên (đúng 2 phương án, PA1 vidIQ ≥ 80, PA2 ≥ 70 khi khác hướng rõ, ghép layer, không logo).
1. **Chữ 2-4 từ** (R1; trần 6 giữ). 5-6 từ chỉ khi phần thêm là bằng chứng hoặc chữ giải thích bắt buộc (3b); máy cảnh báo.
2. **Không tông sốc/chết chóc** (R2a): không xác, lửa thiêu, đầu lâu, nổ cận cảnh, mặt hoảng sợ, chữ TOT (chết) / TOD (cái chết) / TÖDLICH (chết người) / LEICHEN (thi thể) / VERBRANNT (cháy rụi). "GRUSELIG" (rùng rợn) không cấm. Máy cảnh báo chữ; GPT LOẠI ảnh phô chết chóc.
3. **Ưu tiên điều lạ có thật** (R2b): `thumb-plan.yaml` thêm `cam_xuc: {PA1: ky_thu|to_mo|cang_thang, PA2: …}` (ky_thu = kỳ thú, điều lạ có thật, ưu tiên; to_mo = tò mò; cang_thang = căng thẳng không phô chết chóc). `soc`, `chet_choc` bị chặn. PA2 khác cảm xúc với PA1 được tính là "khác hướng rõ" (`--khac2 "cảm xúc: …"`).
4. **Một chủ thể** (R3): spec có hơn 1 layer `subject` thì máy chặn, trừ khi khai `subject_group: "<vì sao các layer là một cụm>"`. So trước/sau thì dùng ô nhỏ trong ảnh.
5. **Mặt người** (R4): chỉ khi người đó là chính câu chuyện, ảnh thật, nét mặt khớp lời hứa tiêu đề (lỗi E003). Layer `people: face` phải có `face_note`; GPT soi.
6. **Tối đa 1 con số** (R5), chỉ khi con số là điều lạ; khai `number_note` trong spec. > 1 số thì máy chặn.
7. **Kiểm đa thiết bị** (R11): `thumb-plan.yaml` thêm `doi_thu: [{id, file}]` = **5 thumbnail đối thủ tiếng Đức** cùng đề (tải bằng `vidiq_get_images` hoặc yt-dlp về `research/thumb-mau/`; đường dẫn tính từ `goi-dang/` hoặc gốc repo). `render` ghi thêm `<ảnh>-devices.jpg` (168×94 giữa 5 đối thủ trên nền tối YouTube, 360 px nền tối và nền sáng, 1280 px TV); thiếu 5 đối thủ thì chặn. Opus trả lời 2 câu trong phiếu: nhận ra chủ thể không, đọc được chữ không (ở cả 3 cỡ).
8. **vidIQ** (R10) giữ làm sàn kỹ thuật như cũ.

## 3C. Bộ 5 Khuôn Linh Hoạt `T1–T5` & `thumb_brand` — Standard v2.1 (DE áp từ E011+, kênh mới EN/JA/ES từ E001+)
Kho mẫu chuẩn: `core/assets/thumb-golden-refs/` (`refs.yaml` `by_layout`: `sample1_T1`, `sample2_T4`, `sample3_T2` + `E009` mẫu phụ kiện mũi tên + `E010` mẫu `ice`). Kho tài sản khóa: `core/assets/thumb-kit/` (5 mũi tên cong tùy chọn + phụ kiện `focus-bracket`/`spot`/`isolate`). Máy kiểm tự động: `core/scripts/thumb_layers.py` (`thumb_v2`).
1. **Chọn khuôn `T1–T5` bằng 1 câu hỏi:** *"Điều lạ nhất của tập mà nhìn thấy được là gì?"* — `T1 Toàn cảnh` (`plate` ảnh thật toàn khung ≥ 640 px không upscale tạo sinh, HOẶC 1 chủ thể lớn trên nền thật/`ai_bg`) · `T2 Bằng chứng` (cắt cận chi tiết/tài liệu gốc + `focus-bracket` hoặc `isolate`) · `T3 Đối chiếu` (2 ảnh thật, dải chuyển 15–25%, cấm AI bịa trạng thái sau) · `T4 Con số` (số khổng lồ bên trái to nhất + chủ thể phải, hook ≤ 4 từ) · `T5 Nhân chứng` (ảnh PD người thật + 1 vật thể, `portrait_approved` từ Bước 2, cấm mặt người AI).
2. **Phần nền giàu chiều sâu (`bg` / `plate`):** ảnh thật NASA/ESA HOẶC ảnh nền AI hợp bối cảnh tạo qua 9router (`origin: "ai_bg"`), đồng bộ ánh sáng chủ thể; máy **chặn cứng** nền phẳng/gradient trơn PowerPoint (`bg_left_std < 0.015`, `bg_local_hp_std < 0.006`).
3. **Phụ kiện tùy chọn (tổng ≤ 1, mặc định 0 mũi tên):** mũi tên cong `thumb-kit` (`origin: "kit"`) chỉ bật khi khai `arrow_reason` thật (quỹ đạo/biến đổi A→B trong `facts.md`) trên khuôn cho phép (`T1/T3/T4`); hoặc dùng `focus-bracket` / `spot` / `isolate`. Cấm vòng đỏ, clipart, mũi tên ngoài kit / PowerPoint.
4. **Vùng chữ `text_zone` & Nhận diện kênh `thumb_brand` (`studio-profile.yaml`):**
   - Hỗ trợ `text_zone: bl | tl | bc` (**cấm `br`**), scrim tối và đo contrast tự đi theo hộp chữ.
   - Dòng 1 trắng (`#FFFFFF`), dòng 2 dùng `color: "accent"` để tự lấy màu nhấn theo kênh (**DE Raumzeugen**: `#FFD400`, khung `#FFD400`; **EN Spaceflight Archive**: `#FF9F1C`, khung `#38BDF8`), ngoại lệ đóng `accent: "ice"` (`#8FD3FF` DE / `#7DD3FC` EN) chỉ cho chủ đề băng/nước đá/cryo kèm `accent_reason`.
   - **Hook đủ ngữ cảnh 1 giây (`topic_anchor_allowed`):** cho phép giữ từ khóa neo chủ đề (tên tàu/hành tinh/sứ mệnh) trong Hook; vẫn chặn copy nguyên cụm tiêu đề & giữ Zero Spoiler (cả chữ lẫn hình) & Curiosity Gap; tuân chuẩn locale DE/EN/ES/JA (`rz.thumb_locale`).
   - **PA1 bắt buộc giữ đúng Hook text Sếp đã chốt ở Bước 2 (`promise.md`)**; cấm tự đổi Hook để chạy điểm vidIQ.
5. **2 phương án khác khuôn thật & xoay vòng:** `PA1 != PA2` về khuôn (trừ khi khai `same_layout_reason`); `PA1` không lặp khuôn `PA1` tập liền trước cùng kênh (≤ 2 lần / 5 tập). Giao kho đủ 2 bản mới nhất, Sếp tự chọn khi đăng.
6. **Cổng 2 tầng:** Tầng 1 chặn cứng (`thumb_layers.py` → `gpt_review.py thumb` → `qc-thumbnail` kèm mẫu DNA + mẫu đúng khuôn: điểm ≥ 85, 0 lỗi nặng, `Khớp DNA kênh ≥ 80/100`, `Khuôn hợp chuyện: PASS`, `Curiosity Gap: PASS`, `Phép thử 1 giây: PASS`, chặn Spoiler bằng hình); Tầng 2 vidIQ giữ nguyên ngưỡng v2.0 (`≥ 80` Tốt, `70–79` Đạt, `65–69` chỉ ĐẠT khi Hook Sếp chốt + ≥ 1 vòng tối ưu hình, `< 65` Trượt; thiếu credit ghi rõ `vidiq: SKIPPED (<lý do>)`).

## 4A. Chấm nhánh A (Sonnet)
1. `vidiq_upload_image` từng phương án (0 credit) → `imageId`. File cục bộ thì làm theo hướng dẫn của công cụ (gọi không `image` lấy `uploadUrl`, `curl -X PUT --data-binary @file`, gọi lại với `transferId`).
2. `vidiq_score_thumbnail`: `imageId`, `title` = **tiêu đề đã duyệt** (đúng chữ), `videoId` = một video mẫu cùng chủ đề trong danh sách (chỗ gắn ảnh; ghi lại id đã dùng để các lần chấm so được với nhau). Thumbnail cũ (khi đổi sau đăng) chấm luôn để so.
3. Ngưỡng theo luật 3.1 điểm 6 và 3.6 điểm 8: **dưới ngưỡng bắt buộc sửa** lỗi kỹ thuật vidIQ chỉ (PA1 < 80; PA2 khác hướng rõ < 70), tối đa 2 lượt mỗi phương án; **80-84** xem nhanh cảnh báo; **≥ 85 dừng**, không tối ưu thêm. Không làm tối/bão hòa/làm nét ảnh thật cho giống ảnh AI để lấy điểm.
4. Ghi điểm **từng phương án trong 2 phương án** bằng `.venv/bin/python core/scripts/status.py vidiq <mã> --score <điểm> --thumb <file>` (sau khi chép vào `goi-dang/thumb/`).
5. Điểm vidIQ chỉ đo kỹ thuật, không dự báo view (luật 3.1 điểm 6): **phương án 1 (khuyên) là bản cao nhất trong số phương án ĐẠT bước 5**; không bao giờ đem trình phương án trượt bước 5 vì điểm cao. Ngưỡng (luật 3.6 điểm 8): **phương án 1 ≥ 80**; **phương án 2 ≥ 70** khi khác hướng rõ (khác chủ thể, bố cục hoặc cảm xúc), khai ở `thumb-offer --khac2 "<chủ thể|bố cục|cảm xúc>: <khác gì PA1>"`, không khai mà dưới 80 thì máy chặn; E001-E005 (chưa optin) mỗi bản ≥ 80. `status.py vidiq` chấm từng file trong `goi-dang/thumb/` theo tên `PA<n>-`. **Tên file mang điểm và nghĩa tiếng Việt** (luật v5.3 mục 3.5 điểm 6, Sếp chốt 2026-12-06): đặt tên nháp `PA<n>-<mô tả ngắn>.jpg`; ghi điểm xong máy chèn `-vidiq<điểm>` (chấm lại thì thay số); `thumb-offer` chèn `-vi-<nghĩa không dấu>` từ phần ngoặc của `--text1/--text2` (hoặc `--vi1/--vi2`). Kết quả `PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km.jpg`; trên kho thêm `<mã>_thumb_` phía trước. Không tự gõ các đuôi này bằng tay. Từ E006 `thumb-offer` cần `--bien1/--bien2` (A/B/C) và tự chặn chữ trên ảnh > 6 từ, biến thể trùng tập ngay trước cùng kênh (mục 3.4).

## 4B. Tự chấm nhánh B (Opus, chưa có điểm vidIQ)
- Chấm từng phương án theo luật 3.1 (thông số, chữ, màu, chủ thể 45-55%, sáng, thử 168×94 trắng đen ở tờ `*-check.jpg`), 3.4 (xoay vòng), 2.3 (bổ sung tiêu đề), và mức gần nguyên lý thắng ở bước 2. Ghi đạt/không từng tiêu chí, xếp hạng.
- Mọi phương án ghi **"chưa chấm vidIQ"**.
- **Chấm bù & tự động bỏ qua khi hết credit (v4.9 mục 5.6 + v5.3)**: có credit lại thì chạy 4A cho cả 2 phương án trước khi trình Sếp (hoặc trước khi chốt tập). Khi phát hiện hết credit/quota vidIQ: chạy `.venv/bin/python core/scripts/status.py vidiq <mã> --error "<lỗi vidIQ>"` (hoặc `--balance <N>` hoặc `--pending --reason "hết credit vidIQ, đã báo MrBeast"`) — máy **tự động gắn `thumb_hold_vidiq=true` + `thumb_hold_vidiq_reason`** vào `status.yaml`, ghi `log.md` và `qa/vidiq_thumb.md`, **không dựng `can_sep`**; tập tiếp tục `signoff` và giao **video + gói chữ** vào kho; **thumbnail chưa có điểm không vào kho** (luật v5.3), chấm bù xong thì `deliver.py thumb <mã>`. **Bắt buộc chấm bù trước khi đăng** (skill `dang-tai`): đạt ngưỡng thì gỡ cờ (`status.py vidiq … --score`, hoặc ghi sổ kho nếu media đã xóa); dưới ngưỡng thì làm lại thumbnail theo skill này (bản mới cũng qua bước 5) trước khi đăng. Lượt chấm thật dưới ngưỡng làm cờ mất hiệu lực. Tập chạy trên `core_ver` cũ chưa có `--pending`: ghi cờ tay vào phiếu, `log.md` và báo MrBeast.

## 5. Đối chiếu nguyên tắc kênh (BẮT BUỘC, Opus; trước khi chốt, sau mọi lần sửa)
Chạy cho **từng phương án**. **Trượt một dòng là loại**, dù điểm vidIQ cao. Ghi bảng đạt/không vào phiếu.

| # | Kiểm | Căn cứ |
|---|---|---|
| 1 | **Nhận diện Raumzeugen**: font bộ áo (Barlow Condensed ExtraBold; câu nói thật: ExtraBold Italic; **không có ô nhãn thời điểm** từ v5.2); màu trắng `#e9eef5` + xanh băng `#8fd3ff`, đỏ `#ff5a4f` **chỉ** cho nguy hiểm / con số mất mát; **không cam, không vàng** (E001-E008; **từ E009 dòng 2 vàng `#FFD400`/`#FFC800`, dòng 1 trắng**, luật 3.8); nền tối `#05080f`. Kênh khác: theo bộ áo của kênh đích | luật 3.1 điểm 3-5, `bo-ao.md`, sổ tay B.1 |
| 2 | **Không logo** R (hay logo kênh nào) trên thumbnail; không logo NASA/ESA làm đồ họa (logo sẵn trên bộ đồ, thân tàu thì được) | luật 3.3, hiến pháp Điều 7 (logo), luật cứng 15 |
| 3 | **Thứ tự nền** (luật v4.9 3.1 điểm 2; từ E006 đọc theo luật 3.6: nền là layer 9router, chủ thể ảnh thật NASA tách nền trước, không vẽ cảnh chưa từng xảy ra): (1) ảnh thật / tư liệu thật có giấy phép, ưu tiên khung hình đã dùng trong video → (2) khi không có ảnh thật phù hợp: asset 9router hoặc ảnh minh họa tách nền → (3) ảnh AI khác. Nền (2), (3) **không trông như ảnh chụp thật của một sự kiện cụ thể đến mức đánh lừa**. Đúng vật, đúng năm; không thiết bị sai thời đại | luật 3.1 điểm 2, 3.2, 3.3; hiến pháp Điều 3 mục 3-4; luật cứng 1, 3 |
| 4 | **Ảnh AI / asset 9router / ảnh refine vidIQ** (đều theo thứ tự dòng 3): dựng một cảnh có thật, bám ảnh tham chiếu thật và `facts.md`, prompt + model ghi `images.yaml`/`log.md`; không ghi "ảnh thật" lên ảnh AI; ghi trong mô tả; bật nhãn nội dung tổng hợp khi trông như thật | luật 3.2 (v4.9), hiến pháp Điều 3 mục 3, AGENTS "Ảnh AI" |
| 5 | **Không nhãn AI, không "Symbolbild"**, không nhãn minh họa nào; ảnh khác vật/khác năm thì chữ không khẳng định đó là chính sự kiện | luật 3.2 (v4.4, v4.6), luật cứng 3, 12 |
| 6 | **Không chữ nguồn, credit, giấy phép** trên thumbnail (ghi công ảnh CC nằm trong mô tả, ghi "bearbeitet") | luật cứng 14, hiến pháp Điều 3 mục 4, luật 3.2 |
| 7 | **Không giả mạo người thật** (luật v4.9 3.3): người thật (phi hành gia, nhà khoa học…) **chỉ bằng ảnh thật có giấy phép**, trong bối cảnh sứ mệnh (người còn sống không ảnh đời tư); **cấm mặt người thật do AI vẽ hoặc AI sửa** (kể cả refine vidIQ; chỉnh màu, cắt, làm mềm nhẹ thì được); nhân vật minh họa không giống một người thật cụ thể; không ghép mặt người đã chết với lửa/nổ; không câu trích bịa, câu nói thật có nguồn trong `facts.md` và qua điều kiện K9 | luật 3.1 điểm 8, 3.2, 3.3; hiến pháp Điều 3 mục 1, 5 |
| 8 | **Giấy phép**: ảnh nền có dòng trong `footage.yaml`/`images.yaml`; không ESA ngoài CC BY-SA 3.0 IGO, không NC/ND, không ảnh trang NASA mà credit là hãng riêng, không ảnh phim truyện, không Roscosmos chưa rõ | luật 3.3, luật cứng 2, hiến pháp Điều 3 mục 2, 11 |
| 9 | **Không hứa điều video không có**: con số, sự việc, cảm xúc trên thumbnail có trong video và `facts.md`; không vòng tròn đỏ/mũi tên vào khoảng trống (mũi tên chuyển đổi của chuẩn 3.8 đi tới bầu trời / vùng đích không tính); không khung tin giả (EILMELDUNG, LIVE) | luật 2.3, 3.3, 5 điểm 3; hiến pháp Điều 3 mục 7; luật cứng 7 |
| 10 | **Không chép kênh khác**: không màu nhận diện, font, bố cục đặc trưng, huy hiệu, chữ của họ; ý không trùng gần hết một thumbnail có sẵn (`vidiq_similar_thumbnails` khi nghi) | hiến pháp Điều 3 mục 8, AGENTS (kênh tham chiếu), sổ tay A.1 |
| 11 | **Đề nhạy cảm**: đề có người chết dùng cảnh trước biến cố; không ký hiệu Quốc xã, không chân dung Hitler | luật 3.3, luật cứng 5, 6 |
| 12 | **Kỹ thuật**: 1280×720, < 2 MB; góc dưới phải trống ~220×90; chữ ≥ 110 px (câu nói ≥ 90 px), ≤ 30% diện tích, lớp tối ≥ 60% sau chữ; chủ thể sáng, chiếm 45-55% khung; **không ô nhãn thời điểm**, chữ ≤ 6 từ (v5.2); **đạt phép thử 1 giây** (luật 3.1 điểm 0) và qua thử 168×94, trắng đen; khác biến thể tập trước cùng kênh | luật 3.1, 3.4, 5 điểm 4, 6 |
| 13 | **Con số trên ảnh có trong 60 giây đầu** của kịch bản khi đó là con số móc (Carbon chê ở E005: `27 Sekunden`) | luật 2.1 điểm 3, 5 điểm 3 |
| 14 | **Ảnh nền đúng thời điểm và sự vật** chữ trên ảnh nói tới (không ảnh ngày khác cho một khoảnh khắc cụ thể; E005: ảnh `I03`, `I13` bị Carbon chê) | luật cứng 3, luật 3.2 |
| 15 | **Luật v5.8** (từ E007, mục 3B): chữ 2-4 từ (≤ 6); không tông sốc/chết chóc; `cam_xuc` ky_thu/to_mo/cang_thang; một chủ thể; mặt người chỉ khi là chuyện, ảnh thật, nét mặt khớp lời hứa; ≤ 1 con số; đã xem `-devices.jpg` (168 px giữa 5 đối thủ, 360 px tối/sáng, 1280 px) | luật 3.7 |

**Mẫu ngoài mâu thuẫn với nguyên tắc kênh** (vd mẫu thắng dùng khung tin giả, mặt người dẫn, ảnh AI dựng vật thể, huy hiệu "ECHTES FOTO"): **nguyên tắc kênh thắng**. Ghi vào phiếu mục "Mâu thuẫn mẫu ngoài ↔ nguyên tắc kênh": mẫu nào, yếu tố nào, luật nào chặn, mình thay bằng gì. MrBeast đọc mục này; muốn đổi luật thì MrBeast quyết (luật cứng 10), agent không tự đổi.

Sau bước 5 mới chạy hai cổng soi hình: `gpt_review.py thumb <mã>` (đúng thời đại, đúng vật) và `gemini_run.py --role qc-thumbnail <mã>` (Carbon Med, tối đa 3 vòng).

**Thứ tự cổng (luồng v4, V6)**: rẻ trước, đắt sau, nháp trượt bước trước không gửi bước sau: (1) máy: `render_thumb.py` + tờ `-check.jpg` + `.venv/bin/python .agents/skills/dong-goi/scripts/check_title.py "<tiêu đề>" --anchor "<tên neo>" --thumb "<chữ>" --topic "<từ khóa,…>"` (`--anchor` bắt buộc; chạy thử E990: lệnh không đường dẫn không chạy được từ gốc dự án); (2) Opus đối chiếu bảng bước 5 (đủ 14 dòng; từ E007 đủ 15 dòng); (3) vidIQ theo ngưỡng luật 3.6 điểm 8 (Sonnet, bước 4A; từ E006 sau `thumb_layers.py render` ĐẠT); (4) GPT `gpt_review.py thumb`; (5) **Carbon chỉ chấm 2 phương án cuối**.

## 6. Trình 2 phương án, giao kho cả 2 (luật v5.4 mục 3.5, Sếp chốt 2026-12-06)
**Không chờ Sếp chọn ảnh.** MrBeast không tự chốt; Sếp tự chọn 1 trong 2 lúc đăng (từ E011+, PA1 bắt buộc giữ đúng Hook text Sếp đã chốt ở Bước 2 trong `promise.md`; PA2 bám đúng nếu Sếp chốt hoặc hướng bổ trợ khác rõ). Điều kiện trước khi trình: `goi-dang/thumb/` chứa **đúng 2 file** (P1, P2), cả 2 ĐẠT bước 5 và đủ cổng (Carbon, GPT, vidIQ theo ngưỡng luật 3.6 điểm 8 hoặc cờ "chưa chấm vidIQ"; từ E006 thêm plan + báo cáo ghép layer ĐẠT).
1. Máy khóa cặp và soạn phiếu:
   ```sh
   .venv/bin/python core/scripts/status.py thumb-offer <mã> --p1 <P1.jpg> --p2 <P2.jpg> \
     --why1 "<vì sao khuyên>" --why2 "<khác hướng gì so với P1>" \
     --text1 "<chữ trên ảnh> (<nghĩa tiếng Việt>)" --text2 "<…> (<…>)" --nguon1 "<id ảnh nền + giấy phép>" --nguon2 "<…>" \
     [--khac2 "<chủ thể|bố cục|cảm xúc>: <khác gì PA1>"]   # bắt buộc khi PA2 vidIQ 70-79 (luật 3.6 điểm 8)
   ```
   `--p1/--p2` nhận tên gốc hay tên có điểm; `--text1/--text2` bắt buộc có nghĩa tiếng Việt trong ngoặc (hoặc `--vi1/--vi2`), thiếu thì máy chặn; máy đổi tên theo điểm vidIQ và nghĩa (tên v5.3 `PA<n>-<mô tả>-vidiq<điểm>-vi-<nghĩa không dấu>.jpg`). Máy ghi `qa/thumb_choice.json` (mã băm cặp), `goi-dang/thumb-chon.md`, `goi-dang/thumb-chon.jpg` (ảnh ghép 2 phương án), `log.md`.
2. Báo MrBeast trong báo cáo tập (không đăng câu hỏi chờ trả lời): cả 2 ảnh hoặc `thumb-chon.jpg`; **tiêu đề đã duyệt** kèm bản dịch; từng phương án: chữ trên ảnh kèm nghĩa tiếng Việt, điểm vidIQ, lý do (P2: khác hướng gì), nguồn ảnh + giấy phép; **phương án 1 là bản khuyên**. Ngắn: nhánh A/B, credit, 3-5 dòng mẫu + nguyên lý mượn, mâu thuẫn và chỗ luật thiếu (nếu có).
3. Tập chạy tiếp. Đã offer + đủ cổng + có điểm vidIQ trong tên (`sigs.thumb_offer_ready`) là đủ: `prune.py <mã>` dọn nháp bị loại (mục 8), `deliver.py <mã>` giao **cả 2** lên kho với tên `<mã>_thumb_PA<n>-…-vidiq<điểm>-vi-<nghĩa>.jpg`, sổ kho ghi "Sếp chọn khi đăng". Thiếu điểm vidIQ (cờ "chưa chấm vidIQ") thì thumbnail giữ ở máy, chấm bù rồi `deliver.py thumb <mã>`.
4. **Không bắt buộc**: Sếp có nói chọn bản nào thì ghi lại (`--note` ghi Sếp chọn ở đâu, lúc nào):
   ```sh
   .venv/bin/python core/scripts/status.py thumb-choice <mã> --pick 1|2|both --note "Sếp chọn …, <ngày giờ>"
   ```
   Máy ghi `qa/thumb_choice.json`, ô `thumb_choice` của `qa/signoff.json`, phiếu, `log.md`, `status.yaml`. Chọn trước khi giao: `deliver.py` chỉ giao bản được chọn, `prune.py` dọn bản kia ở máy. Chọn sau khi giao: kho giữ nguyên cả 2. `both` = Test & Compare.
5. Sếp không dùng cả hai, muốn làm lại: làm lại theo skill này (2 phương án mới), xóa `qa/thumb_choice.json` kèm một dòng `log.md` lý do, rồi `thumb-offer` lại, giao lại bằng `deliver.py thumb`.

## 7. Ghi lại
- Phiếu: gđ 1 → `promise.md` mục 3; gđ 2/3 → `episodes/<mã>/goi-dang/thumb-phieu.md` (nhánh, credit, danh sách mẫu, bảng tổng hợp, 2 phương án, điểm, bảng bước 5, mâu thuẫn; mục "Sếp chọn" chỉ có khi Sếp có chọn, do `status.py thumb-choice` ghi). Ghi đủ ý của phương án 2 (bố cục, chữ, nguồn ảnh) để dựng lại được sau khi file bị dọn.
- 2 phương án chép vào `goi-dang/thumb/` (chỉ 2 file đó), chấm và ghi bằng `status.py vidiq`.
- Sổ đóng gói `research/so-dong-goi.md`: biến thể thumbnail (A/B/C) của cả 2 phương án; khi Sếp đăng, `dang-tai` ghi bản Sếp dùng (hoặc thắng Test & Compare).
- Mẫu mới vào `research/thu-vien-mau-thumbnail.md`.
- Ảnh AI / asset 9router (nếu có): `images.yaml` + `log.md` (prompt, model, ảnh tham chiếu). Ghi công ảnh CC: mô tả video (`metadata.md`).

## 8. Dọn media (luật cứng 13, `prune.py` mục 7, MrBeast chốt 2026-12-06)
- Mỗi nháp trong `goi-dang/thumb-nhap/` có một dòng trong **`goi-dang/thumb-nhap/nhap.yaml`** (khóa = tên file):
  ```yaml
  B.jpg:
    nguon: F07 NASA S90-xxxx (ảnh nền) | hoặc link mẫu | hoặc prompt + model 9router/refine
    rejected: trượt bước 5 dòng 1 (chữ cam)   # ghi khi loại: trượt dòng #… / điểm thấp / không vào 2 phương án trình Sếp
  ```
  Ảnh refine vidIQ không dùng cũng khai vào đây. Tờ kiểm `<tên>-check.jpg` đi theo dòng của ảnh chính.
- **Dọn khi đã thumb-offer** (luật v5.4 mục 3.5 điểm 4, không chờ Sếp chọn): đủ 2 phương án đã trình, đúng mã băm, qua cổng Carbon `thumbnail`, GPT `thumbnail-gpt` và có điểm vidIQ trong tên. Chưa offer (hoặc còn cờ "chưa chấm vidIQ") thì `prune.py` không xóa gì của thumbnail, chỉ ghi chú lý do.
- Chạy `.venv/bin/python core/scripts/prune.py <mã>` (chạy thử), rồi `--apply`. Máy **ghi `log.md` trước** từng file (tên file, nguồn, lý do), xóa nháp có ô `rejected:` (ghi `deleted:` vào `nhap.yaml`, dòng giữ lại) và ảnh mẫu tải về `research/thumb-mau/` (đã ghi thư viện mẫu). Nháp chưa khai `rejected` chỉ được liệt kê, không xóa. **2 bản đã trình không bao giờ bị xóa**, trừ khi Sếp có ghi lựa chọn (`thumb-choice`): khi đó bản không được chọn trong `goi-dang/thumb/` bị xóa (kèm tờ kiểm, `deleted:` trong `qa/thumb_choice.json`); "cả 2" thì giữ cả 2.
- Tập chạy trên `core_ver` cũ (prune còn luật v5.0 "chỉ dọn sau khi Sếp chọn"): nhận core mới bằng `status.py upgrade-core`, hoặc dọn tay theo luật v5.4: ghi một dòng `- <ngày> dọn thumbnail: <file> | nguồn: … | lý do: …` vào `log.md` rồi mới `rm`.
- Không xóa 2 phương án đã trình trong `goi-dang/thumb/` (trừ bản Sếp không chọn khi Sếp có chọn), ảnh tư liệu nguồn còn dùng trong video, file tập khác. Không tải video mẫu (luật cứng 9); ảnh mẫu, JSON thô không vào Git.

## Ví dụ ghi thư viện (E003 Hubble, mẫu Mars Chroniken)
- Thumbnail mẫu `X6kweklFQ6A`: mặt người dẫn chống cằm ở giữa, ống kính lớn bên trái, chữ cực to „3.200“ trắng + „MEGAPIXEL“ cam ở góc trên phải.
- **Mượn**: con số lớn + đơn vị ngắn (2 chữ), một vật kỹ thuật lớn chiếm nửa khung, chữ bổ sung cho tiêu đề (tiêu đề nói "quan trọng nhất", thumbnail nói cỡ con số).
- **Không mượn** (thời E003): mặt người dẫn (kênh mình không có, luật 1 điểm 5), chữ cam (khi đó cấm; từ E009 xem luật 3.8), ảnh dựng 3D thay ảnh thật.
- Áp cho E003 (chỉ là hướng, chưa phải phương án): ảnh NASA thật nhận ra ngay là Hubble (tên neo vắng khỏi tiêu đề, `dat-tieu-de` mục 6), một con số **khác** của tập có trong `facts.md` (không lặp "2 Mikrometern", "Teleskop", "blind" của tiêu đề), chữ trắng + xanh băng.
