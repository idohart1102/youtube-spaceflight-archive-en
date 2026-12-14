---
name: dat-tieu-de
description: Đặt và chọn tiêu đề video cho kênh Raumzeugen (và kênh/ngôn ngữ khác theo tham số thị trường) bằng mẫu thắng thật - kiểm credit vidIQ rồi đi nhánh A (vidIQ outliers/search video dài cùng ngách từ 100.000 view, chấm vidiq_score_title) hoặc nhánh B (yt-dlp + thư viện mẫu, tự chấm theo luật, chấm bù vidIQ sau), rút khung thắng, viết 6-8 nháp đúng sự thật, trình Sếp top 3 qua MrBeast. Dùng mỗi khi cần tiêu đề - phiếu đề theo lô (quet-song), phiếu lời hứa (dong-goi gđ 1), đổi tiêu đề sau dựng (dong-goi gđ 2) hoặc sửa sau đăng (dong-goi gđ 3). Không dùng cho thumbnail (skill tao-thumbnail, dùng chung danh sách video mẫu).
---

# Đặt tiêu đề từ mẫu thắng thật (Sếp duyệt phương pháp 2026-12-06)

## Phân vai & tốc độ cố định v5.3 (từ E010+; E006–E009 theo v5/v5.1; E004–E005 cách cũ)
Căn cứ: `docs/pipeline.md` mục 12, 18 & 19; `core/config.yaml` (`roles_v5`, `v53`, `v54`); máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Điều phối tập mở trên Antigravity (`gemini-4-neon-medium`), cấm mở phiên dài Claude điều phối cả tập. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token, ≤ 35 lượt/phiên).
- vidIQ (nhánh A, chấm `vidiq_score_title`): Sonnet 5.5 Medium **chỉ gọi đơn bước ngắn** (vidIQ chỉ nối vào Claude); hết credit/quota thì tự chuyển nhánh B không dừng chờ `can_sep` (báo MrBeast nạp). Rút khung, viết nháp, chọn top 3: Opus 5.5 Medium trong phiên `loc-de` (phiếu đề) hoặc `dong-goi` (gđ1). Sếp duyệt qua MrBeast.

Đây là **chỗ duy nhất** quy định cách đặt và chọn tiêu đề. `quet-song`, `dong-goi`, `san-xuat-tap`, `docs/pipeline.md` trỏ về đây. Cách cũ (tự nghĩ vài tiêu đề rồi chấm điểm) bỏ.

Luật gốc vẫn là `docs/title-thumbnail-rules.md` v4.9 (độ dài, từ cấm, khuôn K1-K10, xoay vòng, mục 1 điểm 6 về chép công thức và cụm mở đầu phổ thông). Skill mâu thuẫn với file luật thì **file luật thắng**; đổi file luật phải hỏi MrBeast.

Vai: **Sonnet** chạy lệnh vidIQ (vidIQ chỉ nối vào Claude), **Opus** lọc mẫu, viết và chọn tiêu đề.

**Hai nhánh** (Sếp chỉnh 2026-12-06): **nhánh A** (mặc định) dùng vidIQ; **nhánh B** khi không đủ credit vidIQ, dùng nguồn miễn phí và không dừng chờ. Bước 2, 3, 5, 6, 7 dùng chung cho cả hai nhánh. Thiếu credit vẫn báo MrBeast nạp thêm, nhưng tiêu đề đi tiếp bằng nhánh B.

## 0. Tham số thị trường và chọn nhánh
Đặt các tham số này ở đầu bảng ghi (phiếu đề / phiếu lời hứa). Kênh mới hay ngôn ngữ mới chỉ thêm một dòng ở bảng dưới, phần quy trình giữ nguyên.

| Kênh | `LANG` | Vùng (`REGION`) | `MIN_VIEWS` | Keyword rộng của ngách (`NICHE_KW`) | Thương hiệu lớn coi nhẹ (`BIG_BRANDS`) |
|---|---|---|---|---|---|
| Raumzeugen | `de` | DE (cả AT, CH) | 100000 | Raumfahrt, Weltraum, NASA, Teleskop, Mond, Mars… (chọn cái gần đề nhất) | WELT, Terra X, ARTE, ZDF, tagesschau, Galileo, Harald Lesch… |

- `TOPIC_KW`: từ khóa chủ đề tập bằng ngôn ngữ `LANG` (vd "Hubble Weltraumteleskop"). Thêm 1-2 biến thể (vd "Hubble Spiegel", "Hubble Fehler").
- Chỉ lấy **video dài** (bỏ Shorts: thời lượng < 60 s, `#shorts`, khung dọc).

**Kiểm credit, chọn nhánh** (bước đầu tiên của mọi lượt):
1. `vidiq_balance`: đọc số credit còn.
   **Cảnh báo sớm (A13, tổng kết E001-E005):** số dư **dưới 150 credit** thì báo MrBeast nạp thêm ngay trong báo cáo lượt này (một lượt tiêu đề + thumbnail của một tập tốn khoảng 60-100 credit), dù lượt này vẫn đủ để đi nhánh A.
2. Ước credit cần: mỗi lệnh `vidiq_outliers` / `vidiq_youtube_search` / `vidiq_score_title` khoảng **5 credit**; một lượt đầy đủ khoảng **12 lệnh ≈ 60 credit** (4 outliers + 1-2 search + 6-8 score_title; thêm vòng chấm lại thì cộng). Phiếu đề theo lô nhiều đề thì nhân theo số đề.
3. Đủ credit → **nhánh A**. Thiếu → **nhánh B**, và báo MrBeast nạp thêm.
4. Ghi vào phiếu đề: số credit lúc kiểm, số ước, **nhánh đã đi** (A/B).

## 1A. Nhánh A: nghiên cứu bằng vidIQ (mặc định; Sonnet chạy, ghi số thô vào phiếu)
1. `vidiq_outliers`: `language=LANG`, `minViews=MIN_VIEWS`, `publishedWithin=allTime`, `sort=viewCount`, chạy với `keyword=TOPIC_KW` và với `keyword=NICHE_KW`. Chạy lại cả hai với `sort=breakoutScore`.
2. `vidiq_youtube_search`: `order=viewCount`, `type=video`, `q=TOPIC_KW` (vùng `REGION`). Kết quả lớn thì lọc bằng `jq`: `viewCount >= MIN_VIEWS`, tiêu đề đúng ngôn ngữ `LANG`, bỏ Shorts. Ví dụ:
   ```sh
   jq '[.items[] | select((.viewCount|tonumber) >= 100000 and (.durationSeconds // 999) >= 60)
        | {title, channel: .channelTitle, views: .viewCount, id: .videoId}]' ket-qua.json
   ```
   (Tên trường theo kết quả thật của lệnh; xem một bản ghi trước khi lọc.)
3. **Lọc tay (Opus)**:
   - Bỏ kết quả lạc ngách: phim/khoa học viễn tưởng (Star Wars…), chính trị, tin tức ngắn, video nhạc, bản dịch máy.
   - **Ưu tiên kênh vừa và nhỏ có breakout cao**: video đó thắng nhờ tiêu đề và đề, không nhờ tên thương hiệu. Video của `BIG_BRANDS` giữ để tham khảo nhưng không dùng làm khung chính.
   - Giữ 5-10 video mẫu. Ít hơn 3 video đạt ngưỡng thì nới keyword rộng hơn (vd từ "Hubble" sang "Teleskop", rồi "Weltraum"), ghi rõ đã nới.
4. **Bảng tổng hợp** (ghi vào phiếu):
   - Bảng video mẫu: tiêu đề (kèm nghĩa tiếng Việt), kênh, số người theo dõi, lượt xem, breakout (x lần), khung, link.
   - **Chủ đề nào đang kéo view** trong ngách (từ kết quả `NICHE_KW`), **khung tiêu đề nào thắng**, **kênh nhỏ nào bứt phá**.
   - Từ bảng tổng hợp này mới chọn khung và viết tiêu đề cho tập (bước 2-3), rồi chấm ở bước 4A.
5. **Thumbnail dùng chung lượt này**: danh sách video mẫu ở đây cũng là nguồn thumbnail mẫu của skill `tao-thumbnail` (xem ảnh bằng `vidiq_get_images`, 0 credit), để không chạy outliers/search lần hai.
6. **Lưu vào thư viện mẫu chung** `research/thu-vien-mau-tieu-de.md`: thêm mọi video mẫu đã giữ (một dòng mỗi video, đúng cột của file; video đã có thì cập nhật view, không thêm trùng). Đây là nguồn cho nhánh B và các lượt sau.

## 1B. Nhánh B: không đủ credit vidIQ (nguồn miễn phí, không tốn credit)
1. **Thư viện mẫu**: đọc `research/thu-vien-mau-tieu-de.md`, lấy các dòng cùng chủ đề hoặc cùng ngách, cùng `LANG`.
2. **Tìm YouTube bằng yt-dlp** (miễn phí; dùng keyword tiếng `LANG`, thêm chữ như "Doku" nếu kết quả lẫn tiếng Anh):
   ```sh
   mkdir -p episodes/<mã>/research/ytdlp
   yt-dlp "ytsearch50:<TOPIC_KW>" --flat-playlist --dump-json 2>/dev/null \
     | jq -c 'select((.view_count // 0) >= 100000 and (.duration // 0) >= 60)
              | {title, channel, view_count, duration, id}' > episodes/<mã>/research/ytdlp/topic.jsonl
   ```
   Chạy thêm với `NICHE_KW`. Lọc tiếng `LANG`: Opus đọc tiêu đề, bỏ tiêu đề không phải tiếng `LANG`. Áp lọc tay như 1A bước 3.
3. **Số người theo dõi và breakout ước**: chạy `yt-dlp -j --skip-download "https://www.youtube.com/watch?v=<id>"` cho 5-10 video giữ lại, lấy `channel_follower_count`. Breakout ước = view / số người theo dõi; ghi rõ "ước (yt-dlp)", không phải điểm breakout của vidIQ.
4. Ghi bảng tổng hợp như 1A bước 4, cột nguồn ghi "yt-dlp". Thêm video mới vào thư viện mẫu (cột nguồn "yt-dlp").
5. Rút khung (bước 2), viết 6-8 nháp (bước 3), rồi chấm theo **4B**.

## 2. Rút khung đang thắng (Opus)
Từ bảng mẫu, rút 3-5 **khung** (cấu trúc câu), không lấy nguyên câu. Các loại hay gặp:
- Khung so sánh nhất + chi tiết lật: "Das wichtigste / mächtigste / teuerste [vật] der Welt …".
- Con số cụ thể gây bất ngờ: thời gian, kích thước, tiền ("lief genau zwei Wochen", "wegen 2 Mikrometern").
- Cú ngoặt sau gạch ngang: "[mệnh đề lớn] – [nguyên nhân nhỏ bất ngờ]".
- Hé lộ nguyên nhân: "… verrät den wahren Grund", "Warum … wirklich …" (phải trả lời được bằng một câu trong `facts.md`).

Ghi mỗi khung kèm video mẫu nó lấy từ đó. **Ranh giới chép** (file luật mục 1 điểm 6, v4.8 "Cụm mở đầu phổ thông"): được dùng lại cụm mở đầu phổ thông của tiếng Đức (vd "Das wichtigste Teleskop der Welt", "Das mächtigste …"); phần ngoặt, con số, chi tiết phải là của mình, lấy từ nghiên cứu của tập; không trùng nguyên tiêu đề mẫu, không trùng phần lật/chi tiết của họ; không dùng khuôn câu đặc trưng của Sternenakte (`docs/craft-playbook.md` A.1 mục 7-8) hay các công thức file luật đã cấm.

## 3. Viết 6-8 nháp (Opus)
- Mỗi nháp gắn một khung ở bước 2 và một khuôn K của file luật (ghi "khuôn tiêu đề K…").
- **Đúng sự thật** với kịch bản/nghiên cứu: không câu view sai sự thật (luật cứng 7). Con số phải kiểm được và có (hoặc sẽ có) trong `facts.md` (vd lỗi gương Hubble khoảng 2,2 µm); mốc thời gian phải đúng. Số chưa kiểm thì đánh dấu "chưa kiểm" và không được chọn.
- Chạy máy kiểm cho từng nháp: `python3 .claude/skills/dong-goi/scripts/check_title.py "<tiêu đề>" --anchor "<tên neo>" --khuon K<n> --register research/so-dong-goi.md --skin <bộ áo>`. Trượt máy kiểm thì sửa hoặc bỏ.
- **Luật v5.8** (Sếp duyệt 2026-12-08, áp từ E008; file luật mục 2.1 điểm 14-15): giữ 45-70 ký tự (R6, không ép ≤ 55) và tên riêng trong 40 ký tự đầu (R7); nói xung đột bằng **chi tiết cụ thể** („in 1,5 Litern Wasser“), không dựa nhãn thảm họa Katastrophe/Desaster/Tragödie/Unglück/tödlich (R8, `check_title.py` cảnh báo); đề chết chóc đã bão hòa (cột R9 của `quet-song`) thì tiêu đề đi góc mới (nhân chứng, chi tiết lạ), không kể lại theo góc quen.
- Mỗi nháp luôn kèm **bản dịch tiếng Việt**.

## 4A. Chấm điểm nhánh A (Sonnet)
- `vidiq_score_title` cho **tất cả** nháp, `type=long`. Có tiêu đề cũ (tiêu đề dự kiến trước đó, tiêu đề đã duyệt cần đổi, tiêu đề đang đăng) thì chấm luôn để so.
- Giữ **top 3**, mục tiêu **≥ 85**. Không nháp nào đạt 85: viết thêm 2-3 nháp theo nhận xét của vidIQ rồi chấm lại (tối đa 2 vòng); vẫn chưa đạt thì trình top 3 hiện có và ghi rõ.
- Điểm vidIQ chỉ là một tín hiệu: không chọn tiêu đề điểm cao mà sai sự thật, phạm file luật hoặc lặp khuôn của kênh mình.

## 4B. Tự chấm nhánh B (Opus, không có điểm vidIQ)
- Chấm từng nháp theo `docs/title-thumbnail-rules.md` mục 5 (danh sách kiểm) và mục 2.1: độ dài 45-70 ký tự, tên neo trong 40 ký tự đầu, không từ cấm, khuôn không lặp 2 tập gần nhất (máy kiểm `check_title.py`), có con số hoặc chi tiết cụ thể kiểm được, lời hứa trả được trong video, gần khung thắng trong bảng tổng hợp.
- Ghi điểm tự chấm dạng đạt/không từng tiêu chí và xếp top 3. Mọi tiêu đề ghi rõ **"chưa chấm vidIQ"**.
- **Chấm bù**: khi có credit lại, nếu tập **chưa đăng** thì chạy 4A cho top 3 (và tiêu đề đã duyệt) **trước khi chốt**; điểm < 85 hoặc thua rõ phương án khác thì trình Sếp lại. Ghi kết quả chấm bù vào phiếu.

## 5. Trình Sếp (qua MrBeast) — Đồng thời Tiêu đề & Hook text trên thumbnail (từ E011+, Sếp chốt 2026-12-13)
Ngay sau khi Sếp chốt chủ đề ở Bước 1, gửi MrBeast, tiếng Việt, ngắn:
0. **Nhánh đã đi** (A/B) và số credit lúc kiểm.
1. **Bảng tổng hợp**: video mẫu (tiêu đề + nghĩa tiếng Việt, kênh, số người theo dõi, lượt xem, breakout), chủ đề đang kéo view, khung thắng, kênh nhỏ bứt phá.
2. **Các phương án Tiêu đề** (top 3 + tiêu đề cũ nếu có): tiêu đề tiếng Đức (45–70 ký tự, không tên riêng ít người biết hay mã kỹ thuật đứng trơ), **bản dịch tiếng Việt (bắt buộc với mọi tiêu đề)**, điểm vidIQ (nhánh B: kết quả tự chấm, ghi "chưa chấm vidIQ"), khung/khuôn, lý do, ghi chú độ chính xác (con số, mốc, nguồn trong `facts.md`).
3. **Hook text trên thumbnail đi kèm (bắt buộc từ E011+ DE / E001+ EN-JA-ES, Standard v2.0)**: 2 dòng chữ đúng chuẩn `docs/title-thumbnail-rules.md` (dòng 1 trắng, dòng 2 vàng rực `#FFD400` — chỉ dùng xanh băng `accent=ice` cho chủ đề băng/nước đá/cryo; EN/DE/ES: 2–6 từ, ≤ 14 ký tự/dòng IN HOA; JA: ≤ 12 ký tự/dòng × 2 dòng, không ép IN HOA; kèm **bản dịch tiếng Việt**). **Bắt buộc qua kiểm định Curiosity Gap & Zero Spoiler trước khi trình Sếp**: phải là câu hỏi hoặc nghịch lý chưa giải đáp, cấm tiết lộ đáp án (`THE ANSWER`, `SOLVED`, `LÖSUNG`, `RESPUESTA`, `答え`...), cấm mã/lệnh kỹ thuật khô đứng trơ, **không trùng danh từ/động từ chính của tiêu đề**; có thể kèm 2 hướng (**PA1 khuyến nghị** / **PA2 khác hướng rõ**).
4. **Khuyên 1 bộ đôi (Tiêu đề + Hook text thumbnail)**, nói vì sao.

Không chốt vào kịch bản / sản xuất tập khi Sếp chưa duyệt **cả Tiêu đề lẫn Hook text thumbnail**; lưu cặp đã chốt vào `promise.md`. Ảnh thumbnail thật dựng theo skill `tao-thumbnail` (PA1 bắt buộc giữ đúng Hook text Sếp đã chốt ở bước này; cấm tự đổi Hook chỉ để chạy điểm vidIQ): đúng 2 phương án (`thumb-offer` đủ cổng Tầng 1 + Tầng 2 vidIQ hoặc `vidiq: SKIPPED (<lý do>)`), **giao kho cả 2 phương án không chờ Sếp chọn ảnh** — **Sếp tự chọn khi đăng** (luật v5.4 mục 3.5; Sếp có chọn trước thì ghi `status.py thumb-choice`, không bắt buộc).

## 6. Từ khóa chính vắng khỏi tiêu đề
Nếu từ khóa chính (tên neo, vd "Hubble") không có trong tiêu đề được chọn thì **bắt buộc** đưa nó vào: chữ hoặc chủ thể nhận ra được trên thumbnail, câu đầu mô tả video, và thẻ (tags). `dong-goi` gđ 2 và `qc-tap` kiểm điểm này.

## 7. Ghi lại
Ghi vào phiếu đề của tập (phiếu đề theo lô `research/phieu-de-<ngày>.md` của `quet-song`, và mục 2 của `episodes/<mã>/promise.md`):
- Nhánh đã đi (A/B), credit lúc kiểm và số ước; nhánh B thì ghi khi nào chấm bù.
- Tham số thị trường đã dùng, keyword đã chạy (kể cả lần nới).
- Bảng video mẫu.
- Khung đã rút.
- Mọi nháp với điểm vidIQ (hoặc tự chấm + "chưa chấm vidIQ"), kết quả máy kiểm.
- Video mẫu mới đã thêm vào `research/thu-vien-mau-tieu-de.md`.
- Tiêu đề được duyệt, ai duyệt, ngày (`new_episode.py --title-approved "…" --title-by "Sếp, <ngày>, <phiếu>"`).

Sổ đóng gói `research/so-dong-goi.md` ghi như cũ (dòng "đang làm" khi chốt).

## Ví dụ chuẩn (E003 Hubble, Sếp duyệt 2026-12-06)
- Mẫu: „Das wichtigste Teleskop der Welt lief genau zwei Wochen“ (Kính thiên văn quan trọng nhất thế giới chạy được đúng hai tuần), kênh Mars Chroniken, 64K người theo dõi, 150K view, breakout 2,8x. Kênh nhỏ, breakout cao: thắng nhờ tiêu đề.
- Khung rút ra: so sánh nhất "Das wichtigste Teleskop der Welt" + chi tiết lật nhỏ, cụ thể.
- Tiêu đề được duyệt: **„Das wichtigste Teleskop der Welt war blind – wegen 2 Mikrometern“** (Kính thiên văn quan trọng nhất thế giới bị mù, chỉ vì 2 micromet). vidIQ **88**, hơn tiêu đề cũ (**83**).
- Độ chính xác: lỗi gương chính khoảng 2,2 µm (làm tròn "2 Mikrometer" đúng bậc); "blind" là cách nói cho ảnh mờ, kịch bản phải giải thích trong 60 giây đầu.
- Phần lật ("war blind – wegen 2 Mikrometern") là của mình, không lấy chi tiết "zwei Wochen" của mẫu. Đây là ví dụ hợp lệ ghi trong file luật mục 1 điểm 6 (v4.8).
- "Hubble" không có trong tiêu đề → đưa vào thumbnail, câu đầu mô tả, thẻ.

## Luật studio đi kèm
- **Dọn media bị loại ngay** khi đã có bản thay ĐẠT (luật cứng 13, `core/scripts/prune.py <mã>`, chạy thử rồi `--apply`). Trước khi xóa ghi một dòng vào `episodes/<mã>/log.md`: tên file, nguồn hoặc link gốc, lý do loại. Bước tiêu đề thường không sinh media; nếu có (ảnh chụp kết quả, file tải về) thì theo đúng luật này.
- Kết quả vidIQ / yt-dlp thô (JSON) để trong thư mục tập, chỉ đưa bảng tổng hợp và thư viện mẫu (chữ) vào Git; không tải video về ở bước này (luật cứng 9).
