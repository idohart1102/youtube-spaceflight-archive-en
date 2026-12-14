# Bộ máy sản xuất Raumzeugen (bộ máy bản 4 + tầng thực thi; đợt 1 của bản 5 ở mục 9; luồng v3 mục 10; luồng v4 mục 11; phân vai model v5 mục 12)
Sếp duyệt bản 4 ngày 2026-12-04. Tầng thực thi (script, bộ mẫu dựng, skill) dựng ngày 2026-12-05 theo Sếp giao ("bộ thực thi cần đầy đủ để vận hành theo mục tiêu"), đã chạy thử trọn đường ống trên một tập giả.
- **Luật nội dung** theo `AGENTS.md`, hiến pháp, luật chuyên đề, sổ tay. File này chỉ quy định vận hành; nếu lệch nhau thì luật nội dung thắng.
- Học **cách phối hợp** từ niche AI Story (chỉ đọc, không sửa repo đó).
- Lịch sử: v1 (7,0/10), v2 (8,5), v3 (9,2) qua 3 vòng QC của Gemini 4 Neon High. v4 gộp các điều chỉnh Sếp duyệt. Bản nháp v1-v3 đã gỡ khỏi repo, xem trong lịch sử Git.

## 0. Ai quyết ở đâu trong luồng (Sếp giao 2026-12-05)
**MrBeast** (bot quản lý studio trong Orca) điều phối Raumfahrt thay Sếp. Mọi việc đi qua MrBeast; Sếp không mở phiên trực tiếp. Agent dừng ở cổng nào thì báo MrBeast. Từ E011+ (Sếp chốt 2026-12-13), đầu tập qua **2 bước Sếp duyệt bắt buộc trước khi viết kịch bản**: (1) **Chọn chủ đề** → (2) **Chọn đồng thời Tiêu đề & Hook text trên thumbnail**, qua MrBeast. **Ảnh thumbnail thật**: dựng đúng 2 phương án (PA1 giữ đúng Hook text Sếp đã chốt), giao kho cả 2, **Sếp chọn khi đăng** (luật tiêu đề/thumbnail v5.4 mục 3.5, không chờ duyệt lại ảnh). Chi tiêu (TTS, ảnh AI, vidIQ) không giới hạn.

| Điểm | Ai quyết | Có chặn tiến độ? |
|---|---|---|
| Bước 1 — Chọn chủ đề | Agent gửi 3-5 đề đã xếp hạng (góc kể, dữ kiện thật, sàn đề nghị nếu ước < 75%) cho MrBeast; **Sếp duyệt chủ đề** qua MrBeast. MrBeast chốt kênh đích (bộ áo, `docs/bo-ao.md`) | Có |
| Bước 2 — Chốt Tiêu đề & Hook text thumbnail (từ E011+) | Ngay sau khi Sếp chốt chủ đề, agent làm theo skill `dat-tieu-de` + `dong-goi` (mẫu vidIQ ≥ 100.000 view, 6-8 nháp, `vidiq_score_title`) rồi gửi MrBeast bảng video mẫu và bộ đôi: top 3 **Tiêu đề** (DE + nghĩa VI, điểm vidIQ, lý do, độ chính xác) + **Hook text trên thumbnail** (2 dòng IN HOA chuẩn E008: dòng 1 trắng, dòng 2 vàng rực, kèm nghĩa VI, không lặp chữ tiêu đề; có thể kèm PA1 khuyên / PA2 khác hướng); **Sếp duyệt đồng thời Tiêu đề & Hook text thumbnail** qua MrBeast trước khi viết kịch bản | Có (trước khi viết kịch bản / mở sản xuất) |
| Đề thiếu tư liệu | Opus tự hạ nhóm độ dài. Nhóm 15-20 phút vẫn không đủ khoảng 75% tư liệu thật thì trả đề về MrBeast | Có (chỉ đề đó) |
| Thumbnail (ảnh thật) | Agent làm đúng 2 phương án theo skill `tao-thumbnail` (cả 2 qua đối chiếu nguyên tắc kênh và đủ cổng; từ E011+ PA1 bắt buộc dùng đúng Hook text Sếp đã chốt ở Bước 2, PA2 bám đúng nếu Sếp chốt hoặc hướng bổ trợ khác rõ), `status.py thumb-offer`; MrBeast báo 2 phương án trong báo cáo tập (khuyên phương án 1, kèm 2 ảnh, chữ dịch tiếng Việt, điểm vidIQ, lý do); **Sếp chọn khi đăng** (`status.py thumb-choice` chỉ khi Sếp có chọn, không bắt buộc) | Không chặn gì: offer đủ 2 phương án đạt cổng + điểm vidIQ trong tên là giao kho cả 2 (luật v5.4) |
| Phiếu lời hứa, bản lược tiếng Việt | Gửi kèm báo cáo cho MrBeast, không chặn | Không |
| Tập vào kho | MrBeast nhận báo cáo: link Drive, thời lượng, điểm bản cuối, bản lược tiếng Việt | Không |
| Cờ dừng `can_sep` | MrBeast quyết khi một cổng quá trần vòng hoặc cổng Neon High lỗi | Có (chỉ tập đó) |
| Hết credit (vidIQ, TTS, ảnh AI) | Báo MrBeast nạp thêm | Có (chỉ bước cần credit) |
| Sửa luật, hiến pháp, `decisions.md`; commit, push | MrBeast | — |
| Thứ chỉ Sếp làm được (Audio Library, rclone, tài khoản) | Báo MrBeast, MrBeast nhờ Sếp | Có (chỉ bước đó) |
| Đăng | Sếp (chưa giao): lấy video từ kho, đăng trên kênh khớp bộ áo. Đưa số liệu Analytics: CTR và lượt hiển thị sau 48 giờ (để sửa tiêu đề hoặc thumbnail), rồi ngày 7 và 28 | — |

## 1. Học được gì từ AI Story
| # | Cách làm | Áp vào Raumfahrt |
|---|---|---|
| 1 | Một **kiến trúc sư trưởng** (Opus 5.5 Med) giữ các khâu cốt lõi; việc lặp giao model rẻ hơn theo vai | Opus giữ 7 khâu (mục 2) |
| 2 | **Người làm không tự chấm**; người chấm là phiên mới, chỉ đọc tờ luật 1 trang cộng đúng mục mình chấm | `docs/review-brief.md` |
| 3 | **Máy chạy trước, người chỉ soi cái máy không bắt** | Script kiểm ở mọi cổng |
| 4 | **Sổ lỗi**: lỗi chỉ đóng khi có luật máy, cổng hoặc mục checklist chặn | `docs/error-log.md`, nạp sẵn lỗi đã gặp (mục 5) |
| 5 | **Người dựng chia 2 pha, giữa là đường ống máy không tốn token Claude** | Pha 1 Opus, máy cắt và tạo ảnh, Pha 2 Neon |
| 6 | **Bảng ảnh trước render; render theo cảnh có cache; sửa lỗi chỉ sửa đúng cảnh hỏng** | Bốn lớp chặn (mục 3) |
| 7 | **`status.yaml` mỗi tập**: số vòng, phút thật, chi phí, token, trần vòng, cờ dừng `can_sep` | Giữ nguyên |
| 8 | **Khuôn hướng dẫn cho từng vai**, script gọi model ghi kết quả ra file; Điều phối chỉ đọc tóm tắt | Giữ nguyên |
| 9 | **Chống tự cho qua**: kết quả chấm có mã kiểm sha; người dựng không tự ghi ĐẠT; chỉ Opus ghi ngoại lệ | Giữ nguyên |
| 10 | **Khóa code trong tập**; luật máy mới chỉ là cảnh báo với tập đang dựng | Giữ nguyên |
| 11 | **Giao hàng do model rẻ làm**, chỉ chạy khi Opus đã chốt; giữ bản cuối 12 giờ rồi mới xóa media trên máy | Đưa vào kho, ghi `docs/kho.md` |
| 12 | **So kênh mẫu định kỳ** và **bản nâng cấp sau mỗi vài tập** | 3 tập đầu, rồi mỗi 5 tập |

**Không học**, vì khác bản chất niche: ba làn ngôn ngữ, kiểm độc lập ảnh giữa làn, nhân vật sprite, phong cách hoạt hình.

## 2. Phân vai model
> Bảng dưới là phân vai E001-E005. **Từ E010+ theo mục 12, 18 & 19** (v5.3 2026-12-11, **v5.4 Bản Thuần Opus 2026-12-13 áp từ E011+**; E006–E009 cũ chạy v5.1): toàn bộ **11 vai sáng tạo cốt lõi** (gồm cả `ke-hoach-chuong` và `sua-noi-dung` mọi vòng) giữ cố định **Opus 5.5 Medium** (≤ 35 lượt/phiên, ≤ 2 chương/phiên); cấm gọi Opus sửa lỗi cơ học `plan_lint` (chạy `--auto-fix` rồi `gemini-4-neon-medium`); dịch `ban-dich-vi.md` chuyển sang **Gemini 4 Neon Low** từ E011+; người chạy máy theo `roles.py runner <bước>`. Chỗ lệch thì mục 12, 18 & 19 thắng.

| Việc | Model | Lý do |
|---|---|---|
| Kéo số vidIQ (bước 1, số liệu sau đăng) | **Sonnet 5.5** | vidIQ chỉ nối vào Claude, Gemini qua `agy` không gọi được; việc máy móc, không cần Opus |
| Quét sóng, viết phiếu đề xuất | Gemini 4 Neon Med | Tra web nhanh, rẻ |
| **Lọc và xếp hạng đề** | **Opus 5.5 Med** | Quyết định chiến lược |
| Kiểm kê tư liệu và giấy phép | Gemini 4 Neon Low; máy / 9router (`cx/gpt-6.2-sol`) tải, cắt | Tìm kiếm lặp lại, khối lượng lớn |
| Nghiên cứu số liệu thô | Gemini 4 Carbon Med | Vai AI Story đã kiểm chứng |
| Kiểm chứng `facts.md` | Gemini 4 Neon Med; **Opus xử lý mọi dòng nghi** | Hai lớp kiểm cho dữ kiện |
| **Đóng gói giai đoạn 1, brief, kịch bản tiếng Đức** | **Opus 5.5 Med** | Cốt lõi chất lượng |
| QC kịch bản | **Gemini 4 Neon High** | Cổng tiếng Đức quan trọng nhất; sửa chữ lúc này rẻ hơn sửa sau khi có giọng |
| Nghe giọng (kèm danh sách nghi của máy) | **Gemini 4 Neon High** | Người duyệt tiếng Đức duy nhất; sửa giọng trước khi dựng là rẻ nhất |
| **Kế hoạch cảnh (Pha 1)** | **Opus 5.5 Med** | Quyết định hình nào đi với câu nào |
| Sửa gộp sau bảng ảnh (Pha 2) | **Opus 5.5**, đọc phiếu chấm gốc (luồng v4; vai `builder-p2` của Neon Med 0 lượt ở E001-E002, không dùng) | Sửa cảnh cần phán đoán |
| **Soi toàn bộ hình** (sai thời đại so với câu lời, nhãn, ảnh AI có trông như thật không, bảng đo phim, chữ đài TV, watermark, logo của bên khác, chữ nguồn/credit, minh họa) | **GPT 6.2 sol (9router `cx/gpt-6.2-sol`)** | Sếp chốt; gọi qua 9router (`core/scripts/gpt_review.py`) |
| Kiểm từng chương bản nháp | **Gemini 4 Neon High** | Bắt lỗi chuyển động, khớp lời, âm thanh trước bản cuối |
| **Thumbnail, metadata** | **Opus 5.5 Med** | Đóng gói quyết định lượt bấm |
| Chấm thumbnail | Gemini 4 Carbon Med (tối đa 3 vòng) | Vai AI Story đã kiểm chứng |
| Chấm gói đăng | Gemini 4 Neon Med | Kiểm theo danh mục |
| Duyệt bản cuối (theo `AGENTS.md`) | **Gemini 4 Neon High** | Luật bắt buộc |
| **Chốt mắt, bảng kiểm Điều 9, bật cờ giao** | **Opus 5.5 Med** | Chốt cuối |
| Chạy vòng máy tầng C (render, gửi chấm chương, ghi `qa/fixlist_chNN.md` trỏ dòng phiếu gốc), đưa vào kho, dọn máy | **Sonnet 5.5** (luồng v4; không sửa cảnh, không ghi ngoại lệ, không chốt) | Việc máy móc, ngữ cảnh nhỏ |
| Phân tích số liệu và bài học | Gemini 4 Neon Med (số vidIQ do Sonnet kéo) | |

**Opus giữ 7 khâu cốt lõi**: lọc đề, đóng gói giai đoạn 1, brief, kịch bản, kế hoạch cảnh, thumbnail và metadata, chốt cuối.

**Neon High giữ 4 cổng tiếng Đức**: kịch bản, giọng, từng chương, bản cuối. Nếu sau vài tập thấy nghẽn thì có thể hạ cổng kịch bản về Med; việc này ghi ở bản nâng cấp.

## 3. Luồng một tập
Thứ tự theo lịch sản xuất ở sổ tay D. Mọi người chấm là phiên mới.

| # | Bước | Ai làm | Ai chấm | Đầu ra | Máy kiểm trước |
|---|---|---|---|---|---|
| 1 | Quét sóng (1 ngày → 3 ngày → 1 tuần → 2 tuần → 1 tháng), **mỗi đề có số vidIQ**: video vượt trội cùng đề (tiếng Đức), lượng tìm từ khóa, độ bão hòa góc kể. Opus lọc và xếp hạng 3-5 đề → MrBeast trình, **Sếp duyệt chủ đề**; MrBeast chốt kênh đích | Neon Med quét; Sonnet kéo vidIQ; Opus lọc | Sếp (qua MrBeast) | `research/sóng-<ngày>.md`, phiếu đề xuất | Lọc trùng đề và góc kể với `docs/kho.md`. **Hết credit vidIQ thì báo MrBeast** (2026-12-05) |
| 2a | Kiểm kê tư liệu: video NASA/NARA/archive.org, băng tiếng gốc, giấy phép từng file, số phút dùng được; tải sẵn bản xem nhanh; đánh dấu băng ghi âm lúc tổ bay tử nạn | Neon Low, máy / 9router (`cx/gpt-6.2-sol`) | Opus xem cùng bước 2b | `footage.yaml`, `oton.yaml`, bằng chứng giấy phép | Đủ khoảng 75% tư liệu thật cho nhóm độ dài; không nguồn chưa rõ bản quyền |
| 2b | Đóng gói giai đoạn 1 (`dong-goi`): góc kể, **chốt đồng thời Tiêu đề (`dat-tieu-de`) & Hook text trên thumbnail** (từ E011+, Sếp duyệt sau bước 1 và **trước khi viết kịch bản**), phác ý 2 phương án thumbnail (`tao-thumbnail`), lưu cặp đã chốt vào phiếu lời hứa `promise.md` | Opus; Sonnet chạy vidIQ | Sếp (chốt Tiêu đề & Hook text) + Neon Med (chấm phiếu lời hứa) | phiếu lời hứa (`promise.md` ghi rõ Tiêu đề & Hook text đã chốt) | `check_title.py`, `vidiq_score_title` |
| 3a | Nghiên cứu số liệu thô, nguồn chính thức | Carbon Med | — | `raw.md` | — |
| 3b | Brief (thang câu hỏi, kiểu cấu trúc, nhóm độ dài, điều mới, góc DACH) và `facts.md` | Opus | Neon Med chấm cả hai; Opus xử lý dòng nghi | `brief.md`, `facts.md` | Mọi dòng có mã nguồn |
| 3c | Kịch bản tiếng Đức + bản lược tiếng Việt | Opus | **Neon High** (tối đa 3 vòng): chấm thêm phần máy không thẩm được (tôn trọng người chết, phê phán khi dính Quốc xã, điều mới so với video cùng đề). Từ E010: bảng 6 mục, 3 điều kiện Đạt/Trượt, bản đồ rủi ro retention (`qc-checklist.md` "Kịch bản") | `script.de.md`, `script.vi.md` | Script A.9: khuôn câu đối thủ, câu sáo, xưng hô, đơn vị (từ E002 không có câu nói rõ giọng tổng hợp) |
| 4a | **Giọng**: TTS Konrad theo đoạn văn (mỗi đoạn văn một lượt) → mlx-whisper tại máy (tắt nối ngữ cảnh) lấy mốc từng từ → **máy so bản chép với kịch bản**, lập danh sách nghi (tên riêng, số, năm, câu mất) kèm mốc giờ → **Neon High nghe toàn bộ một lượt, soi kỹ danh sách nghi** → đoạn lỗi thì chỉ tạo lại đoạn đó | máy, Neon High | — | `voice/`, `qa/voice_check.md` | Khớp chữ toàn tập ≥ 95%; đoạn dưới 85% thì máy tự tạo lại 1 lần; kiểm người nói ở tiếng gốc |
| 4b | **Kế hoạch cảnh (Pha 1)** trên bộ mẫu Remotion dùng chung: đoạn tư liệu cho từng câu, tiếng gốc, thẻ, sa bàn, chỗ cần ảnh AI, nhạc theo cú rẽ; `edl.json`, `HANDOFF.md`; xong thì đóng phiên | Opus | — | `edl.json`, `HANDOFF.md` | **Lớp chặn 1** (mục 4) |
| 4c | Đường ống máy (0 token Claude): cắt clip, tạo ảnh AI khi thiếu tư liệu (9router), ảnh ghép 1-3 giây quanh mốc cắt **kèm câu lời và năm của sự kiện** | máy | **GPT 6.2 sol** soi toàn bộ (lớp chặn 2) | `clips/`, `qa/sheet/`, `qa/sheet_ok.json`, `qa/gpt_review.jsonl` (có sha) | Ảnh trùng, khung đen, đứng hình, nhãn theo khai báo |
| 4d | Pha 2: sửa gộp 1-2 lượt. Ảnh nghi bị chấm nhầm thì Opus xem và ghi `qa/asset_override.md` ngay tại bước này | Opus (luồng v4); Opus cho ngoại lệ | lại 4c | `edl.json` sửa | Mọi cảnh có trong `sheet_ok.json` hoặc `asset_override.md` mới được render |
| 4e | **Render nháp theo chương**: hình render theo cảnh có cache; âm thanh trộn liền cả tập; chương nào xong thì kiểm chương đó (lớp chặn 3) | máy | **Neon High** từng chương | `qa/chapters/chNN.mp4`, `qa/qc_chNN.md` | Âm lượng, khoảng nhạc so với giọng |
| 5 | Thumbnail thật từ đúng tư liệu đã dùng, theo skill `tao-thumbnail` (mẫu thắng, đúng 2 phương án chuẩn E008 — từ E011+ **PA1 bắt buộc dùng đúng Hook text Sếp đã chốt ở 2b**, PA2 bám đúng nếu Sếp chốt hoặc hướng bổ trợ khác rõ — đối chiếu nguyên tắc kênh, `thumb-offer`, giao kho cả 2, Sếp chọn khi đăng); nháp `metadata.md` (tiêu đề, mô tả có `[KANAL]`, tag) | Opus | Carbon Med chấm thumbnail (tối đa 3 vòng); vidIQ chấm thumbnail bắt buộc (ngưỡng luật 3.6 điểm 8: PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ; E001-E005 mỗi bản ≥ 80; Sonnet chạy, ghi bằng `status.py vidiq`), hết credit thì báo MrBeast và vào kho với cờ "chưa chấm vidIQ" (`status.py vidiq --pending`), chấm bù trước khi đăng (luật v4.9 mục 5.6) | `goi-dang/thumb/` (2 phương án), `qa/thumb_choice.json`, `metadata.md` nháp | `status.py thumb-offer`: đúng 2 file, cả 2 đủ cổng |
| 6a | **Ghép bản cuối** từ các chương đã ĐẠT (không render lại), master -14 LUFS; **Neon High duyệt bản cuối** theo `AGENTS.md`: 480p cắt 3 đoạn 9-10 phút, nghe bản âm thanh đã trộn, kèm toàn bộ kịch bản, phiếu lời hứa và metadata (thumbnail đã chấm riêng ở bước 5); chạy không tương tác thì đưa nội dung file thẳng vào lời nhắc (lớp chặn 4) | máy, Neon High | — | `render/final.mp4`, `qa/qc_final.md` | `render_check`: âm lượng, đỉnh, chuẩn file. Đạt khi ≥ 85 điểm và 0 lỗi nặng; mục tiêu ≥ 90 |
| 6b | So kênh mẫu (3 tập đầu, rồi mỗi 5 tập) bằng prompt cố định | Neon High | — | `qa/vs_reference.md` | — |
| 6c | **Opus chốt**: đọc báo cáo QC của Neon; **chốt mắt** 6-8 ảnh ghép ở điểm then chốt (cảnh mở, cú lật lớn, đoạn mất mát, cảnh kết) và `goi-dang/preview.png`; khóa `metadata.md` (mốc chương theo bản cuối), bảng nguồn, `.srt`; điền bảng kiểm hiến pháp Điều 9; bật cờ giao | Opus | Neon Med chấm gói đăng | `goi-dang/` đủ, `log.md` | Script C.3 ĐẠT; mọi cổng ĐẠT |
| 6d | **Bản dịch tiếng Việt** (Sếp chốt 2026-12-07, mọi tập; **v5.4 2026-12-13 từ E011+**): `ban_dich.py <mã> --translate` (hoặc `gemini_run.py --role ban-dich <mã>`) dựng và dịch `goi-dang/ban-dich-vi.md` bằng **Gemini 4 Neon Low** (`gemini-4-neon-low`; chỉ lưu Drive cho Sếp đọc, không vào video; E001-E010 cũ Opus điền), `ban_dich.py <mã> --check`; thiếu hoặc lệch bản gốc là chưa đủ kho, `deliver.py` không giao. Rồi đưa vào kho: Drive, ghi dòng `docs/kho.md`, dọn máy; giữ bản cuối 12 giờ rồi mới xóa media. Thumbnail giao cả 2 phương án tên v5.3 (luật v5.4; Sếp có chọn trước thì chỉ bản được chọn); thiếu điểm vidIQ thì giữ ở máy, giao sau bằng `deliver.py thumb` | `roles.py runner giao_kho` (v5.4: Neon Low dịch) | — | link Drive, trạng thái "trong kho" | Chỉ chạy khi 6c bật cờ; phần thumbnail khi đã `thumb-offer` + có điểm vidIQ |
| 7 | Số liệu ngày 7 và 28 (sau khi Sếp đăng; Sếp đưa số Analytics) và bài học | Neon Med; Sonnet kéo vidIQ | Sếp | số đo vào `log.md`; bài học vào mục "Bài học từ thí nghiệm" của sổ tay (hiến pháp Điều 6) | — |

**Nhãn trên hình** (hiến pháp Điều 3 mục 3, 4, 9):
- Ảnh AI (mọi loại) và thumbnail: không nhãn báo AI từ E002 (Sếp chốt 2026-12-05, từ E002; E001 giữ nguyên); E001 giữ "KI-Illustration".
- Tư liệu thật nhưng không đúng vật hoặc đúng năm được nhắc: từ E002 **không nhãn** trên hình; khai `stand_in` trong `edl.json` (plan_lint đòi), lời không khẳng định hình là chính sự kiện (E001 còn "Symbolbild").

## 4. Bốn lớp chặn trước bản cuối
Mục tiêu: lỗi bị bắt càng sớm càng rẻ, **không bao giờ render xong cả tập mới phát hiện sai rồi render lại toàn bộ**.

| Lớp | Lúc nào | Bắt cái gì | Ai |
|---|---|---|---|
| 1. Kiểm kế hoạch cảnh | Trước khi có hình | Tỉ lệ tư liệu thật (video + ảnh/tài liệu gốc đúng sự kiện có chuyển động camera, Sếp chốt 2026-12-06) từ khoảng 75% (cả tập, 6 phút đầu), 70% mỗi đoạn 6 phút sau, sa bàn trước 2:00, không chữ nguồn trên hình (từ E003), ngân sách thẻ, nhãn, đoạn tư liệu dùng hai lần, cảnh trùng tập khác trong kho, băng tử nạn, thẻ hiện lệch so với từ được nhắc | Máy |
| 2. Ảnh ghép từng cảnh | Sau khi cắt clip, trước khi render | Sai thời đại, nhãn, ảnh AI lỗi, bảng đo phim, chữ đài TV, watermark, logo của bên khác, chữ nguồn/credit, khung đen; minh họa đúng vật, địa lý, số liệu, không giống ảnh thật | Máy lọc, **GPT 6.2 sol** phán |
| 3a. Soi khung render (từ E004, sổ lỗi 83) | Sau `render.py --chapter`, **trước** chấm chương | Khung đầu/giữa/cuối ĐÃ RENDER của mọi cảnh có chuyển động (sa bàn, minh họa, doc focus, ảnh motion, push, unify): vùng đen/trống sau chuyển động đẩy trang, chủ thể (hộp alpha PNG) bị cắt mép/lệch tâm/trôi, chữ tràn khung. Ảnh ghép chỉ thấy asset tĩnh nên không bắt được | Máy (`frame_check.py`) |
| 3. Nháp theo chương | Mỗi chương xong thì kiểm ngay | Chuyển động, điểm cắt, khớp hình với lời, nhạc lấn giọng, tiếng gốc, SFX | **Neon High**, mỗi lần một chương khoảng 2-3 phút |
| 4. Bản cuối | Sau khi mọi chương ĐẠT | Ghép từ cache, không render lại; máy kiểm âm lượng và chuẩn file; Neon High duyệt lần cuối theo `AGENTS.md` | Máy, **Neon High** |

**Cổng frame-check** (sổ lỗi 83; áp từ `frame_check.from` = E004): `.venv/bin/python core/scripts/frame_check.py <mã> --chapter chNN` (hoặc `--chapters`; `--force` kiểm lại cả cảnh cũ). Đọc file cảnh đã render (`build/chunks/*__final_*.mp4`, không đổi băm render), ghi `qa/frame_check/chNN.jpg` (ảnh ghép khung render, lỗi tô đỏ), `qa/frame_check/chNN.md`, `qa/frame_check.json` (kết quả theo vân tay cảnh: cảnh không đổi giữ kết quả) và cổng `frame-check:chNN` (người ghi `frame_check.py`). Lỗi thì KHÔNG ĐẠT, chỉ ra cảnh, mã thoát 1, và `gemini_run.py --role qc-chapter` từ chối chấm tới khi cổng ĐẠT ở bản hiện tại; `status.py signoff` đòi đủ cổng. Ngưỡng ở `config.yaml frame_check`. Ngoại lệ chỉ Opus (`status.py override --gate frame-check:chNN --reason`). Worker vẫn nên tự mở ảnh ghép xem khung giữa/cuối trước khi gửi chấm.

**Kỹ thuật bắt buộc**: hình render theo cảnh, **âm thanh trộn thành một bản liền cho cả tập** rồi ghép vào. Render rời từng cảnh cả hình lẫn tiếng sẽ làm nhạc và tiếng nền bị giật ở mối nối. Sửa một cảnh chỉ render lại hình của cảnh đó.

**Khi nào phải kiểm lại cả tập**: đổi lời, đổi giọng, sửa code dùng chung, hoặc sửa từ 1/3 số cảnh trở lên.

## 5. Chống lỗi vặt để video ra chuẩn
1. **Sổ lỗi có sẵn từ ngày đầu** (`docs/error-log.md`), nạp các lỗi đã gặp ở bản thử Laika và Apollo 13. Mỗi lỗi phải có một luật máy hoặc một mục checklist chặn:
   - Whisper gán nhầm người nói ở tiếng gốc.
   - Khung nhiễu băng VHS, bảng đo phim, chữ đài truyền hình.
   - SFX to như trailer; nhạc lấn giọng.
   - Ảnh ghép thưa (40 giây) không bắt được lỗi ở điểm cắt.
   - Thẻ chữ trên hình đè lời đọc.
2. **Máy bắt lỗi vặt trước khi người xem**:
   - Tên và số đọc sai (so Whisper với kịch bản); định dạng số và ngày kiểu Đức.
   - Thẻ hiện lệch so với từ được nhắc.
   - Khung đen, đứng hình quá lâu; đoạn tư liệu dùng hai lần.
   - Âm lượng, đỉnh; vùng màn hình kết phải trống.
3. **Tờ "20 lỗi vặt hay gặp"** trong `docs/review-brief.md` cho người chấm, cập nhật từ sổ lỗi sau mỗi tập.
4. **Khóa code theo tập** (luật cứng 16, thay luật khóa code cũ từ E003): mỗi tập chạy trên bản `core/` ghi ở `core_ver` lúc mở tập, nhánh riêng `ep/E00x-slug`; `core/` chỉ đổi trên main. Tập đang chạy chỉ nhận bản mới qua `status.py upgrade-core` có lý do (MrBeast quyết); luật Sếp mới chỉ vào tập đang làm khi Sếp ghi rõ tập đó (`--kind sep`, luật cứng 17). Lỗi phát hiện giữa tập thì ghi `docs/error-log.md`; nhịp đưa thay đổi lên main theo mục 11 (V14). Mọi cache băm theo code, nên tập nâng bản tự render lại đúng phần bị ảnh hưởng.
5. **3 tập đầu kiểm chặt hơn**: Opus chốt mắt đủ bảng ảnh của mọi chương; so kênh mẫu ở cả 3 tập. Ổn định rồi mới nới.

## 6. Luật vận hành
1. **Người chấm là phiên mới**, chỉ đọc `docs/review-brief.md` cộng đúng mục bảng QC của bước.
2. **Trần**: máy đếm theo số **lượt chấm** (`core/config.yaml` caps): kịch bản 3, giọng 3 (từ E008, F7; E001-E007: 2), ảnh ghép 2, chương 3, bản cuối 3, thumbnail 3. Quá trần thì máy tự đặt `can_sep: true`. Mọi script dừng tới khi MrBeast quyết (`status.py resume`).
3. **Gộp lỗi** theo id cảnh trong một lượt; người dựng sửa một lần.
4. **Dự phòng model**:
   - Bước **làm** của 11 vai sáng tạo Opus 5.5 Medium (viết, dựng nội dung, đóng gói, chốt — v5.4 mục 19): **TUYỆT ĐỐI không tự đổi model dự phòng khi chạm `weekly limit` / lỗi hạn mức Claude** — dừng sạch tại checkpoint (`runner.py claude` mã thoát `75`, ghi `HANDOFF.md` + giờ reset) và báo Sếp quyết định chờ reset hay chỉ định model thay thế. Với bước **người chạy máy** cơ học: hỏng 2 lần cùng việc thì lui người kế trong chuỗi `roles.py runner <bước> --skip 1`, ghi lý do vào `log.md`.
   - Bước **chấm** tác phẩm do Claude làm: không dùng Claude dự phòng. Thử lại; vẫn lỗi thì dùng model khác họ Claude cùng loại việc: phần hình dùng GPT 6.2 sol; vai Neon Med (facts, promise, package) chạy lại với `gemini_run.py --fallback` (Gemini 4 Carbon). Ghi lý do vào `log.md`.
   - **Bốn cổng Neon High** (kịch bản, giọng, chương, bản cuối): lỗi thì thử lại; vẫn lỗi thì không đổi model, đặt `can_sep: true`, báo MrBeast.
   - Hết credit vidIQ ở bất kỳ bước nào: báo MrBeast nạp thêm.
5. **Gối đầu** (luồng v4, mục 11): mục tiêu tối thiểu 2 tập/ngày (Sếp đặt 2026-12-06), cần 3 làn tập chạy song song cộng MrBeast; đạt chắc khi có phần cứng (`research/pipeline-v4-proposal.md` mục 3.2, 4; kiến nghị K1). Trên Mac mini M2 16 GB: tối đa 3 làn, máy chỉ chạy Raumfahrt. Việc nặng (render, Whisper, nén nguồn) chạy lần lượt qua hàng đợi `heavy.py`; tải tư liệu chạy nền từ bước 2a.
6. **Chi phí Opus**: 7 khâu mỗi tập. Riêng chốt mắt ở 6c tốn khoảng 10-15 nghìn token. Đo `tokens_claude` từng tập; nếu chạm giới hạn thì xem lại phân vai ở bản nâng cấp.
7. **Chỉ tiêu mỗi tập** (ghi vào `status.yaml`):
   - Kịch bản ≤ 3 vòng.
   - Cảnh trượt bảng ảnh vòng 1 ≤ 5%.
   - Mỗi chương ≤ 2 vòng sửa.
   - Bản cuối vòng 1 ≥ 90.
   - Không render lại cả tập lần nào.
   - Ghi `time_min`, `rounds`, `tokens_claude`, chi phí (TTS, 9router, vidIQ, GPT).
8. **Bản nâng cấp** sau tập 1, 3, rồi mỗi 5 tập, dựa trên `status.yaml`, sổ lỗi và số liệu.
9. **Dọn ngay đồ bị loại** (AGENTS.md luật cứng 13, Sếp duyệt 2026-12-05): chạy `prune.py <mã>` (chạy thử) rồi `prune.py <mã> --apply` ngay sau các cổng có loại file, khi bản thay đã ĐẠT hoặc Opus đã chốt bản thay:
   - Bước 2a (chọn tư liệu): Opus đánh `rejected: <lý do>` cho nguồn bị loại trong `footage.yaml` (giữ dòng, link gốc), rồi dọn.
   - Bước 4a (cổng giọng ĐẠT): đoạn giọng thừa không còn trong kịch bản.
   - Bước 4c (ảnh ghép, ảnh AI): ảnh AI có `rejected:` trong `images.yaml`; clip của cảnh đã bỏ.
   - Bước 4e (chấm chương): đoạn render cũ của cảnh đã có bản render mới; bản sao gửi người chấm trong `qa/runs/`.
   - Lệnh chỉ xóa trong thư mục tập, ghi từng file vào `log.md` trước khi xóa. Máy tự chạy `prune.auto` ở cuối `footage.py add/probe`, `voice.py`, `prep_assets.py`, `render.py` (từ 2026-12-05); vẫn chạy tay khi cần.
10. **Bài học E001 cho bước tư liệu và kế hoạch cảnh** (sổ lỗi 41, 43; sổ tay A.8, B.1, D):
   - Bước 2a: kiểm ngay có hình chuyển động của **nhân vật chính** với giấy phép rõ. Độ dài đoạn kể về một người hoặc vật phải vừa với lượng hình hợp lệ của họ; thiếu hình thì rút đoạn kể ở bước 3, không lấp bằng ảnh lặp.
   - Bước 3 và 4b: **6 phút đầu** có tiếng gốc hoặc lời nhân chứng sớm (ít nhất 1-2 đoạn); ảnh tĩnh và sa bàn mỗi thứ dùng 1 lần cả tập, không dồn ở đoạn mở. Kiểm tỉ lệ video theo từng đoạn 6 phút, không chỉ cả tập.

## 7. Tầng thực thi
Mọi lệnh chạy từ gốc repo: `.venv/bin/python core/scripts/<script>.py`. Cài lần đầu: `uv venv .venv && uv pip install -p .venv/bin/python -r core/requirements.txt`, rồi `npm install` trong `core/remotion`. Skill điều phối là `san-xuat-tap`; mỗi bước có một skill con.

| Bước | Script | Việc | Model |
|---|---|---|---|
| 1 | `gemini_run.py --role topic-scout` | Quét sóng | Neon Med; Sonnet kéo vidIQ; Opus lọc |
| 1→2 | `new_episode.py` | Mở tập, cấp mã E###, chọn bộ áo, ghi `docs/kho.md` | máy |
| 2a | `footage.py add/probe/preview`, `gemini_run.py --role footage-scout` | Tư liệu, giấy phép | Neon Low, máy |
| 2b | skill `dong-goi`, `gemini_run.py --role qc-promise` | Phiếu lời hứa | Opus, Neon Med |
| 3 | `gemini_run.py --role research / fact-check / qc-script`, `script_check.py` | Số liệu, dữ kiện, kịch bản | Carbon Med, Neon Med, Opus, Neon High |
| 4a | `voice.py`, `gemini_run.py --role qc-voice` | Giọng, so Whisper, nghe | máy, Neon High |
| 4b | `timeline.py`, `plan_lint.py` | Dòng thời gian, phụ đề `.srt`, mốc chương; **lớp chặn 1** | Opus viết `edl.json`; máy |
| 4c | `gen_images.py`, `prep_assets.py`, `contact_sheet.py`, `gpt_review.py asset/sheet` | Ảnh AI, cắt clip, ảnh ghép; **lớp chặn 2** | máy, GPT 6.2 sol |
| 4d | Opus sửa `edl.json` theo `qa/sheet_review.md` (vai `builder-p2` còn trong máy, luồng v4 không dùng) | Sửa gộp Pha 2 | Opus |
| 4e | `mix_audio.py`, `render.py --chapter`, **`frame_check.py --chapter chNN` (cổng `frame-check:chNN`, từ E004)**, `gemini_run.py --role qc-chapter` | Trộn âm liền, render theo cảnh có cache, nháp chương; **lớp chặn 3** | máy, Neon High |
| 5 | skill `dong-goi` + `tao-thumbnail`, `thumb_layers.py` (từ E006), `gpt_review.py thumb`, `gemini_run.py --role qc-thumbnail / qc-package`, `meta_check.py`, `status.py thumb-offer / thumb-choice` | Thumbnail (2 phương án, giao kho cả 2, Sếp chọn khi đăng), metadata | Opus, GPT 6.2 sol, Carbon Med, Neon Med, Sếp |
| 6a-6b | `render.py --final`, `gemini_run.py --role qc-final / vs-reference` | Ghép từ cache, 3 đoạn 480p; **lớp chặn 4** | máy, Neon High |
| 6c | `preview.py`, `status.py dieu9 / signoff` | Chốt mắt, bảng kiểm Điều 9, khóa mã băm | Opus |
| 6d | `ban_dich.py`, `deliver.py`, `deliver.py thumb`, `deliver.py dich`, `deliver.py --purge-due` | Lên Drive, sổ kho, giao cả 2 phương án thumbnail, xóa media sau 12 giờ (giữ thumbnail ở máy khi chưa giao) | Sonnet 5.5 |
| 7 | `deliver.py published`, `gemini_run.py --role analyst` | Ghi đăng, bài học | Sếp, Neon Med |
| mọi lúc | `status.py list / show / override / resume` | Trạng thái, trần vòng, ngoại lệ của Opus | Opus |

**Khung file một tập** (`episodes/<E001_slug>/`, mô tả ở đầu `core/scripts/rz.py`):
- File chữ vào Git.
- Media (`media/`, `build/`, `render/`, `voice/*.mp3`, ảnh) để ở máy và Drive.

**Cách gọi model đã kiểm** (2026-12-04/05):
- **Gemini**: `agy --model <model> --settings '{"permissions":{"allow":["command(ffprobe *)"]}}' -p "<lời nhắc>"`, chạy trong thư mục cách ly có sẵn file media. File chữ đưa thẳng vào lời nhắc. Cờ bỏ qua quyền bị chặn, không dùng.
- **GPT 6.2 sol (soi hình, bảng phủ, danh mục cảnh, logo, hình mở, kiểm chéo facts)**: gọi qua **9router** (`/v1/chat/completions`, `core/scripts/gpt_review.py`), model ID đọc từ `core/config.yaml` (`models.gpt_review`: `cx/gpt-6.2-sol`), đọc key từ `NINEROUTER_API_KEY` hoặc `~/.9router/db/data.sqlite`, gửi ảnh base64 (`image_url`) trước lời nhắc, kèm `reasoning_effort`, system prompt JSON schema và `response_format` (`json_schema` strict). Không gọi Codex CLI trực tiếp.
- **Ảnh AI**: 9router `cx/gpt-image-2.6-sunburst`, ảnh tham chiếu gửi trong trường `images`.
- **Giọng**: lệnh `tts` của `platform/tts`. Whisper: venv căn chữ của `platform/tts`.

**Logo góc** (Sếp chốt 2026-12-06; sửa cùng ngày: hiện liên tục cả video, không ẩn): bật mặc định mọi tập từ E002 (`core/scripts/logo.py`, timeline.py ghi ô `logo` vào `episode.json`; tắt: `status.yaml logo: false`). Lớp logo không tính vào chữ ký cổng chương; tập đã chấm bản cuối mà thêm logo thì `logo.py carry` so bản cũ/mới để giữ kết quả cổng final, vs-reference (sổ lỗi 54).

**Hợp đồng dữ liệu cho bộ mẫu dựng**: `core/remotion/src/types.ts`. Cú pháp mốc `at` trong `edl.json`: đầu file `core/scripts/timeline.py`.

**Chạy thử trọn đường ống** (2026-12-05, tập giả 54 giây):
- Render khoảng 2,5 giây máy cho mỗi giây video ở 1080p. Ghép bản cuối từ cache mất khoảng 7 giây.
- Trộn âm đạt -14,3 LUFS, đỉnh -1,5 dBTP.
- GPT 6.2 sol bắt đúng nhiễu băng và tư liệu sai ngày. Neon High nghe và xem được chương, chấm theo thang 100.
- **Phép thử ghép 280 đoạn** theo thông số xuất YouTube, tổng 56 giây:
  - 1.680 khung liền mạch, không bước khung nào lệch.
  - Đạt đủ chuẩn: H.264 High, 2 B-frame, GOP 15, BT.709, AAC-LC 48 kHz, moov ở đầu, không edit list.
  - Hình và tiếng lệch 21 ms, dưới ngưỡng người xem nhận ra.
  - Đoạn cảnh rất ngắn (0,2 giây) tốn khoảng 1,8 giây chuẩn bị mỗi đoạn. Tập 25 phút khoảng 300 cảnh thì thêm khoảng 9 phút vào khoảng 62 phút render.
- Lỗi phát hiện khi chạy thử và qua các vòng QC đã ghi và đóng trong `docs/error-log.md`.

## 8. Bản nâng cấp
Sau tập 1, 3, rồi mỗi 5 tập: đọc `status.yaml` các tập (thời gian, vòng, chi phí, tỉ lệ trượt ảnh ghép, điểm bản cuối), `docs/error-log.md` và số liệu sau đăng. Đề xuất chỉnh phân vai, ngưỡng và luật máy; trình MrBeast nếu đụng tới luật.

## 9. Bộ máy bản 5, đợt 1 (Sếp duyệt phương án v2 ngày 2026-12-05)
Căn cứ: `research/pipeline-v2-proposal.md` (rà soát E001: 17 giờ 25 phút, 46 lượt chấm chương, 28 lần gỡ cờ dừng, TTS gấp 2,5 lần kịch bản). Phần 1 và 2 áp ngày 2026-12-05 (commit 9a52901); phần 3 áp cùng ngày, đợt merge sau (bảng dưới, các dòng đánh dấu phần 3).
| Việc | Lệnh | Khi nào |
|---|---|---|
| **Thử tên** trước khi tạo giọng cả tập | Opus ghi `qa/lexicon-test/terms.txt`; `voice.py <mã> --audition` (tự gọi `gemini_run.py --role qc-lexicon`, cổng `lexicon`) | Bước 4a, bắt buộc từ E003 (`voice.audition_from`). Tên ĐÚNG vào `core/lexicon-heard.yaml` |
| **Tên đã duyệt** cho người chấm | máy tự lập `qa/lexicon_ok.md` trước mỗi lượt qc-voice, qc-chapter, qc-final | Người chấm không chê lại cách đọc đã duyệt (sổ lỗi 37) |
| **Máy bắt lỗi vặt** ở lớp chặn 1 | `plan_lint.py`: cảnh dưới 1,5 giây là lỗi (trừ `short_ok`; E001; từ E002 bản dựng lại theo luật nhịp cảnh mục 10), mặt người bị khung ảnh tĩnh cắt (gợi ý `anchor`), hai cảnh từ hai bản sao cùng cuộn phim (dHash), thẻ đè tên chương; clip trên 12 giây, ảnh tĩnh trên 10 giây là cảnh báo | Bước 4b |
| **Hai đầu clip** | `prep_assets.py`: khung trắng, mối nối, khung đen, out nét ở 0,6 giây đầu/cuối; `--fix-edges` dời điểm vào trong `edl.json` | Bước 4c, trước ảnh ghép GPT |
| **Chấm chương lại có phạm vi** | tự động khi chương đã có lượt KHÔNG ĐẠT; `--full` ép chấm toàn chương | Bước 4e. ĐẠT: 0 lỗi nặng, điểm ≥ `pass.chapter_scoped_min` (80; siết về 85 khi tập luồng mới gần nhất có bản cuối lượt 1 dưới 85), "nhẹ-hoãn" ≤ 3. Lượt đầu giữ ≥ 85 |
| **Bảng quyết định soạn sẵn** | `status.py policy <mã>`; `status.py resume <mã> --policy <mục> --reason "..."` | Mọi lần `can_sep`. Bảng `core/policy.yaml`: chỉ thêm lượt hoặc lối thoát, máy kiểm điều kiện và số lần áp; ngoài bảng thì hỏi MrBeast |
- Ảnh tĩnh có thêm trường `anchor` (bộ mẫu dựng `Scenes.tsx`: `objectPosition`). Đổi bộ mẫu làm đổi mã băm code, các tập dựng sau tự render lại phần bị ảnh hưởng (E001 không dựng lại).
- Nghiệm thu trên bản chép E001 (không dựng lại video, không đụng bản trong kho): `plan_lint` bắt đúng thẻ "10 Mondumläufe" đè tên chương 6 (sổ lỗi 42), mặt bị cắt ở ảnh George Low và ảnh tổ bay gốc I02 (lỗi cắt đầu Anders), không báo nhầm trùng bản sao trên 155 cảnh, bắt đúng bản chuyển giả của F01; `prep_assets` soi 147 clip trong 43 giây; luật ĐẠT có phạm vi và sàn siết 85 đúng 5/5 tình huống; bảng soạn sẵn từ chối đúng 4/4 tình huống phải hỏi MrBeast; thử tên chạy trọn (TTS 133 ký tự, Neon High nghe, ghi sổ).

**Phần 3 của đợt 1**
| Việc | Lệnh | Khi nào |
|---|---|---|
| **Phiếu đề theo lô** | skill `quet-song`: 2 lần/tuần, 5-6 đề, 3 tiêu đề mỗi đề (skill `dat-tieu-de`); `new_episode.py --title-approved "..." --title-by "..."` | Sếp duyệt đề và tiêu đề cùng lúc, ≥ 7 đề/tuần; làn nhanh cho sóng nóng |
| **Bảng phủ tư liệu** | `coverage.py <mã> --init`, Opus điền; `coverage.py <mã> --review` (máy kiểm + GPT 6.2 sol, cổng `coverage`) | Sau nháp kịch bản, trước cổng kịch bản; từ E003 `qc-script` đòi cổng này ĐẠT |
| **Tiếng gốc 6 phút đầu, độ giống kịch bản** | `script_check.py` | Từ E003 (`script.v5_from`) là lỗi chặn; E001-E002 chỉ cảnh báo |
| **Đo thời gian và chi phí** | `status.py metrics <mã> [--save]` | Sau mỗi tập (và khi cần). Giá đơn vị ở `core/config.yaml` `cost_unit` (MrBeast điền); bộ đếm vidIQ đã sửa |
- Nghiệm thu phần 3 trên bản chép E001: `script_check` báo tiếng gốc đầu tiên ở phút 6,5 (đúng bài học vs-reference E001) và bản chép trùng 100% E001; `status.py metrics E001` ra 1.045 phút, 46 lượt chương (10/10 trượt lượt đầu), 28 lần gỡ cờ, khoảng 5,7 giờ chờ người, TTS 33.772 ký tự = 2,47 lần kịch bản; `coverage.py --review` trên 6 đoạn bắt đúng dòng cài sai (cảnh vớt tàu cho đoạn kể kế hoạch tháng 8), nhận mô phỏng SVS là đứng thay, và chỉ ra 2 mốc của E001 thực chất là đứng thay.

## 10. Luồng v3 (Sếp và MrBeast duyệt 2026-12-06; áp từ E003)
Căn cứ: `research/pipeline-v3-proposal.md` (rà soát E001-E002, QC Fable 5.2 bốn vòng: vòng 4 DUYỆT 80/100, vòng 4b nhịp mở đầu DUYỆT 70/100), quyết định ở `docs/decisions.md` ngày 2026-12-06. Đợt 0A (bảng dưới) làm trên nhánh `idohart1102/e001-e002-pipeline-review`; MrBeast gộp vào main. Ca nghiệm thu: `core/tests/test_v3_0a.py` (18/18 ĐẠT trên bản chép E002, có 1 lượt GPT thật).
| Việc | Lệnh / file | Khi nào |
|---|---|---|
| **Một tập một bản `core/`** | `new_episode.py` ghi `core_ver` (băm code + bộ mẫu, trừ từ điển và dấu `[logo]`), từ chối `core/` bẩn; `rz.guard()` dừng khi `core/` khác; `status.py upgrade-core <mã> --kind sep|chan|cai-tien --reason "MrBeast quyết ..."` | Mở tập và mọi script (luật cứng 16) |
| **Hình mở (cảnh mở, chuyển cảnh đầu giây 5-8)** | `hook.yaml` (8-12 ứng viên) → `gpt_review.py hook <mã>` → `qa/hook_rank.json` (chỉ GPT ghi) | B3, trước bảng phủ |
| **Bảng phủ theo câu** | `coverage.py <mã>` (loại mới `minh họa`, khối `## Thực thể` trong `facts.md`, sàn dự kiến, sa bàn trước 2:00, đoạn đầu gán hình mở top 3); `--review` GPT phán câu khẳng định cụ thể | B4, trước cổng kịch bản |
| **Minh họa** | cảnh `kind: illus` trong `edl.json` (`illus.method` a/b/c/d, `illus_reason`, phần tử SVG có mốc lời, lớp PNG parallax, `camera.tilt`); sa bàn khai `depth: true`; bộ mẫu `components/Illus.tsx`, không hạt phim | C1 |
| **Máy kiểm kế hoạch cảnh** | `plan_lint.py`: tư liệu thật ≥ 75% cả tập, ≥ 75% 0-6 phút, ≥ 70% đoạn sau (tư liệu thật = video + ảnh/tài liệu gốc có chuyển động camera qua `rz.real_archive_seconds`; in riêng video thuần, `status.yaml` `real_ratio` / `video_ratio` / `still_ratio`); sa bàn/minh họa có chiều sâu 6-15 s trước 2:00; khối minh họa liền ≤ 30 s; nhãn minh họa ≤ 4, ≤ 8 chữ; nhịp cảnh (Sếp chốt 2026-12-06, từ E002 bản dựng lại, `config.yaml pace`): cấm cảnh dưới 1 s, tối đa 3 cảnh dưới 2 s liền nhau trừ `montage_ok: "<lý do>"`, chuyển cảnh đầu trong giây 5-8; cảnh mở là hạng 1 hình mở, cảnh 1-2 khác cú máy; `hook_reuse` 1 lần; không chữ nguồn/credit trên hình; không màn hình QUELLEN; đứng thay > 20% cảnh báo; lặp đoạn cùng nguồn khác mốc (dHash); `reuse_ok` ≤ 3 có GPT xác nhận; SFX < 1/phút cảnh báo | C1 |
| **Sàn tư liệu thật riêng theo tập** (chỉ Sếp quyết) | `status.py floor <mã> --total 0.65 --first6 0.65 --window 0.60 --reason "Sếp quyết <ngày>: ..."` ghi ô `floor_override` của `status.yaml` (lý do phải có "Sếp quyết", không sàn nào dưới 0,5; `--clear` về sàn chung); `rz.floors()` là chỗ duy nhất đọc sàn: `coverage.py` (máy kiểm, `--review`), `plan_lint.py`, `gemini_run.py` (báo người chấm); dùng sàn riêng thì in một dòng và ghi `log.md`. Tập không có ô giữ sàn chung 75/75/70%. Thử: `core/tests/test_floor.py` | Khi Sếp hạ sàn cho một tập (vd E005 Apollo 11 >65%, 2026-12-06) |
| **Tư liệu thật gồm ảnh/tài liệu gốc** (Sếp chốt 2026-12-06, mọi tập đang làm và về sau) | `rz.archive_still_problem()` / `rz.real_archive_seconds()` là chỗ duy nhất xét: cảnh `still`/`doc` cộng vào sàn khi nguồn ở `footage.yaml` `kind: image|doc`, không cờ `cutout`/`nasa3d`/`simulation`/`artwork`/`illustration`/`render`/`ai`, không `stand_in`, không `motion: "none"` (doc luôn có máy đẩy); `images.yaml` (9router/AI/cắt nền), `sabaan`, `illus`, thẻ chữ không bao giờ cộng. Trường `edl.json` `archival`: không khai = máy tự xét; `false` = không cộng (vd ảnh vẽ khái niệm NASA); `true` = khẳng định nhưng không đè điều kiện cứng (`plan_lint` cảnh báo nếu vẫn không cộng). Không chắc thì không cộng. `coverage.py`: đoạn "đứng thay" chỉ có ảnh không cộng. Thử: `core/tests/test_archive_floor.py` | `plan_lint`, `coverage`, `status.py show` |
| **Cảnh clip phát nhanh/chậm** (`edl.json` `speed`, 0,25-4) | Khoảng nguồn của cảnh clip là `in .. in + dur × speed` (`rz.src_span`), khớp cách `prep_assets.py` cắt; `plan_lint.py` (chồng đoạn, vắt qua cảnh danh mục, nối cú máy cảnh 1-2, trùng tập khác), `checks.py` (dHash), `gpt_review.py reuse`, `deliver.py` (`footage-used.tsv`), `prep_assets.py` (dò viền, `--fix-edges` đổi giây clip sang giây nguồn) đều dùng hàm này; `timeline.py` và `plan_lint.py` chặn speed ngoài 0,25-4. Thử: `core/tests/test_clip_speed.py` | Khi nguồn quét sai tốc độ (vd E005 phim 16 mm Apollo 11 F01, F03 phát 0,5×) |
| **Lặp hình với camera cố định** (mặt nạ vùng tĩnh) | `checks.static_pairs`: cặp cùng nguồn bị so cả khung báo trùng thì tính lại trên vùng động: bản đồ điểm động của mỗi cảnh từ cửa sổ ±10 s quanh khoảng nguồn (vắt qua điểm cắt thì thử một phía, rồi chính khoảng cảnh), gộp vùng động hai cảnh, vùng tĩnh ≥ 30% thì cắt khung bao vùng động, phóng lên 17x16 và chỉ so bit thuộc vùng động; ngưỡng 18/28 bit giữ nguyên, chồng khoảng nguồn vẫn là lặp, không có cờ tự khai bỏ kiểm. Nguồn bình thường không đổi (khóa cache `v2|` giữ). Dùng chung cho `plan_lint.py` và `gpt_review.py reuse`. Thử: `core/tests/test_dhash_mask.py` | Mọi lần `plan_lint` (vd E005 F01/F03/F04 phim 16 mm qua cửa sổ LM: 67 cặp báo giả còn 22 cặp trông gần như giống thật) |
| **GPT xác nhận cờ dùng lại** | `gpt_review.py reuse <mã>` → `qa/reuse_ok.json` | Trước khi `plan_lint` ĐẠT |
| **Ảnh ghép** | `contact_sheet.py` vẽ chú thích lên khung như bản render, chụp cảnh minh họa bằng Remotion (`render_chunks.mjs` chế độ stills), bỏ màn đen cuối (sổ lỗi 49), manifest bỏ cảnh đã xóa (sổ lỗi 48); `contact_sheet.py`/`gpt_review.py sheet` từ chối khi build không phải của edl hiện tại, `plan-lint`/`prep-assets` chưa ĐẠT đúng bản, thiếu media hoặc có ô khung trống; cảnh trống lúc chấm không tính lượt; `gpt_review.py void-round` huỷ lượt oan (sổ lỗi 79); `render.py` chặn khi `asset_override.md` quá 5 dòng ngoại lệ | C3 |
| **Chương** | lượt xác nhận toàn chương (`gemini_run.py --full`) cho chương qua bằng lượt có phạm vi: 0 lỗi nặng, ≥ 85, không tính trần | C6 |
| **Trần cả tập và người quyết** | `status.py resume` chặn lần gỡ cờ thứ 7 trở đi trừ "MrBeast quyết"; `status.py override --by mrbeast`; bảng soạn sẵn mới `chuong-xac-nhan-diem`, `ban-cuoi-sua-1-lan`, `doi-luat-giua-tap` | Mọi lần dừng |
| **Chú thích hình khó hiểu, vai trò người nói vô danh** (Sếp chốt 2026-12-06, từ E003) | `edl.json` cảnh `caption` (một dòng ≤ 10 chữ, ≤ 70 ký tự, không tính năm/số; Sếp sửa 2026-12-06, thay 6); `oton.yaml` `who` = `Vai trò, nguồn · năm` cho người không rõ tên; `config.yaml captions`; `plan_lint.caption_checks` (độ dài, kiểu slide, ≤ 3 mỗi 60 s, cách 10 s, không trong 8 s đầu, hình đứng thay) và M1b; bộ dựng `episode.json labels3` (chú thích mờ vào/ra ~3,5 s đầu cảnh, dòng tên Mono 34 px trắng); `gemini_run.py` gửi danh sách chú thích cho qc-chapter, qc-final | B4 |
| **Thẻ thông tin + thanh dòng thời gian chương** (Sếp chốt 2026-12-07, từ E006; card-rules mục 7) | `edl.json` cảnh `infocard: {type: person\|time\|craft, text, at?, dur?}` và `chapter_bars: {chNN: {left, right}}`; `config.yaml infocards`; `plan_lint.infocard_checks` (dạng thẻ, ≤ 10 chữ, 3-4 s gọn trong cảnh, không loại hình/AI/credit, không trên cảnh mở, không chồng chú thích/tên chương, ≤ 4 lớp chữ mỗi 60 s chung với chú thích, không thẻ nhân vật khi phụ đề hiện tên, số/tên có trong `facts.md`, chương từ 1 có thanh); bộ dựng `episode.json cards6` (thẻ dùng `DocCaption`, thanh `ChapterBar` mép dưới); `gemini_run.infocard_block` gửi qc-chapter, qc-final; `ban_dich.py` thêm mục thẻ; ảnh ghép `contact_sheet` vẽ thẻ và thanh. Chi phí: thanh chạy theo tiến độ chương nên chương đổi độ dài thì mọi cảnh của chương render lại | — |
| **Luật dựng sa bàn / minh họa** (Sếp chốt 2026-12-06; E003 cảnh sửa mới, E004 cảnh còn soi/sửa, E005 trở đi từ đầu; máy chặn từ `sabaan_assets.from: 5`) | Sổ tay B.5. Asset PNG nền trong (ảnh thật cắt nền → mô hình 3D NASA → 9router: nền luôn 9router; chủ thể không có ảnh thật/3D NASA thì 9router, kể cả vật có tên khi có ref + soi "đúng chi tiết" ĐẠT; Sếp chốt 2026-12-07, từ E006 từ đầu, E005 chỉ cảnh đang làm/sửa), Remotion lo chuyển động; `edl.json` `illus.layers[].role` `bg` (dưới SVG, `episode.json illus.under`) / `subject` (trên, mặc định); lớp phủ đồng bộ `unify` (tập: config `sabaan_assets.unify`, `edl.json`/`status.yaml` ghi đè; cảnh: `unify`, `false` tắt; `components/Unify.tsx`); kiểm mép cắt `check_cutout.py` (`file`, `ep <mã> [--soften]`, `soften`, `lib-add` vào kho asset chung `paths.asset_library`), `prep_assets.py` tự chạy → `qa/cutout.json`; `plan_lint.sabaan_asset_checks`; brief soi hình mục 11 "đúng chi tiết", 12 "đồng bộ". Phần chọn bật của bộ mẫu mang dấu `[optin]` / `[optin:file]`, không vào băm bộ mẫu chung (`render.code_sha`), nên cảnh không dùng giữ băm cũ (`render.optin_sha`, `uses_optin`). Thử: `core/tests/test_cutout.py`, `core/tests/test_unify.py` | B4 (asset), C1-C3 |
| **Bỏ màn hình nguồn** | `timeline.py` không tạo QUELLEN từ E003 (`sources: null`, `render.py` chịu được) | C1 |
- **Cũng đã làm trong 0A**: danh mục cảnh `shots.py <mã> --src F05 --range 0:00-12:00` rồi `--describe` (GPT 6.2 sol mô tả vật, nơi, người, chữ trên hình, điểm đẹp, chuyển động; `plan_lint` đòi đoạn cắt nằm trọn trong một cảnh danh mục); `docs/visual-policy.md` chèn vào lời nhắc GPT và tài liệu Neon High; thử tên lấy cả khối thực thể `facts.md`; `voice.py` đánh dấu nghi tiếng thở; ảnh xem trước không cần `drawtext` (sổ lỗi 31), tải có User-Agent (32), dò viền bỏ qua nguồn 16:9 (33, 35), cắt đuôi tiếng dư (51), cột nhóm độ dài ở sổ kho (30); `cost_unit` theo bảng giá công khai (ước tính, có nguồn); sổ ký tự TTS `qa/tts_ledger.jsonl`.
- **Còn lại** (xem `research/pipeline-v3-proposal.md` mục 4): chép lời phim gốc bằng mlx-whisper vào danh mục cảnh (0.16); chuyển từ điển và các sổ dùng chung sang thư mục hub, sao lưu hub lên Drive khi giao kho (phần dữ liệu của 0.3); `status.py metrics` đo thời gian làm thật chưa đạt nghiệm thu (đo theo khoảng trống 15 phút ra 5,9 giờ làm cho E002, đếm tay 7,8 giờ: cần agent ghi mốc bắt đầu/kết thúc bước); dò tiếng thở chưa có mẫu xấu để nghiệm thu; toàn bộ đợt 0B (3D `@remotion/three`, ảnh tách nền, sổ minh họa dùng chung và kiểm trùng minh họa giữa các tập).
- **Luật dọn media bị loại giữ nguyên** (luật cứng 13): xóa ngay video, ảnh, âm thanh bị cổng loại khi đã có bản thay ĐẠT và không còn trong `edl.json`, `footage.yaml`, `oton.yaml`, `images.yaml`; ghi nhật ký tập (tên file, nguồn/link, lý do) trước khi xóa; không xóa cache cảnh đã ĐẠT, file tập khác, thư viện nhạc chung, thứ ngoài thư mục tập. Đồ minh họa bị loại theo cùng luật.

## 11. Luồng v4 (áp đầy đủ từ E006; Fable 5.2 vòng 2 DUYỆT 82/100)
Căn cứ: `research/pipeline-v4-proposal.md` (rà soát E001-E005; mục tiêu Sếp: tối thiểu 2 tập/ngày, chất lượng > thời gian > token) và 2 phiếu QC `research/pipeline-v4-qc-r1.md`, `-r2.md`. Không đổi luật nào Sếp đã chốt; v4 đổi thứ tự, song song, người chạy, ngữ cảnh, sửa lỗi máy và thêm kiểm tra. Máy: `core/config.yaml` khối `v4` (`from: 6`). Tập E003-E005 áp theo bảng mục 5 của đề xuất: đổi phiên/người chạy chỉ ở ranh giới bước; phần chạm `core/` chỉ khi MrBeast cho `status.py upgrade-core`.

| Mã | Việc | Lệnh / file |
|---|---|---|
| V1 | Neon High chương và bản cuối nhận `review-brief.md` + `visual-policy.md` (sửa thiếu dấu phẩy, sổ lỗi 65; lên main 2026-12-06) | `gemini_run.py`; `doctor.py` kiểm mọi file trong `ROLES` |
| V2 | **Một phiên một bước**: 8 phiên (tư liệu; kịch bản; thumbnail sớm; giọng; Pha 1 + minh họa; máy + ảnh ghép + Pha 2; vòng chương; bản cuối + chốt + kho). Phiên đọc `AGENTS.md`, skill của bước, `HANDOFF.md` + `log.md` của tập và đúng mục luật skill trỏ tới; cuối phiên ghi `HANDOFF.md` (xong gì, file nào, việc dở, quyết định). Chỉ chuyển phiên khi bước xong | skill `san-xuat-tap` |
| V3 | **Sonnet 5.5 chạy vòng máy** (E004-E005; từ E006 thay bằng người chạy máy ở mục 12) tầng C (render, gửi chấm chương, `qa/fixlist_chNN.md` là mục lục trỏ dòng của phiếu chấm gốc, giao kho). Không sửa cảnh, không ghi ngoại lệ, không chốt. Pha 2 do Opus, đọc phiếu gốc | skill `dung-tap`, `giao-kho` |
| V4 | **Dùng đúng phiếu đề theo lô hiện hành** (2 lô/tuần, 5-6 đề, mỗi đề top 3 tiêu đề; Sếp duyệt đề + tiêu đề cùng lúc). Làn nhanh và lúc lô hết đề: mở tập khi mới duyệt chủ đề (`status.yaml` chưa có `title_approved`), chỉ làm tư liệu + facts tới khi Sếp duyệt tiêu đề. Tăng số đề mỗi lô là kiến nghị K4 | skill `quet-song`; `new_episode.py --title-approved` |
| V5 | **Thumbnail sớm (gđ 1b)**: ngay khi cổng bảng phủ ĐẠT; ảnh nền từ mốc tư liệu đã gán trong `coverage.md`; `goi-dang/metadata.md` nháp (Titel + câu đầu Beschreibung) trước khi gửi Carbon; `thumb-offer` sớm trong lúc dựng (luật v5.4: không chờ Sếp chọn). Từ E006 **signoff chặn** khi nguồn ảnh nền của phương án đã trình không còn trong `edl.json`; chữ/số trên thumbnail Opus đối chiếu với bản cuối ở bước chốt mắt (Điều 9 dòng 7) | skill `dong-goi`, `tao-thumbnail`; `status.py signoff` |
| V5b | **Xoay vòng khi chạy song song (đúng luật 3.4, không đổi luật)**: "tập liền nhau" theo thứ tự chốt tiêu đề (trong lô: thứ tự phiếu lô). Tập trước chưa có lựa chọn của Sếp thì cả 2 phương án của tập sau tránh mọi biến thể tập trước đã trình. Giữ chỗ biến thể trong `research/so-dong-goi.md` ngay khi bắt đầu phiên thumbnail; đổi biến thể thì ghi lại trước khi dựng | skill `tao-thumbnail`, `dong-goi` |
| V6 | Thứ tự cổng thumbnail: máy (`render_thumb.py`, tờ `-check.jpg`, `check_title.py --thumb` bắt chữ lặp tiêu đề) → Opus tự kiểm bảng bước 5 của `tao-thumbnail` (thêm 2 dòng Carbon hay chê: số trên ảnh có trong 60 giây đầu, ảnh nền đúng thời điểm) + đối chiếu nguyên tắc kênh → vidIQ (ngưỡng luật 3.6 điểm 8: PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ; E001-E005 mỗi bản ≥ 80) → GPT → **Carbon chỉ cho 2 phương án cuối** | skill `tao-thumbnail` |
| V7 | **Chấm chương song song** tối đa 3 lượt Neon High; chương render xong là gửi chấm. An toàn nhờ khóa ghi theo tập (`rz.ep_lock`); tập trên `core_ver` cũ chấm tuần tự | `gemini_run.py --role qc-chapter` (nhiều tiến trình) |
| V8 | Lượt chấm độc lập chạy song song: fact-check ∥ qc-promise; GPT hook/bảng phủ chạy nền; qc-package ∥ qc-final ∥ vs-reference | skill `viet-kich-ban`, `qc-tap` |
| V9 | **Bảng phủ chấm lại có phạm vi**: dòng không đổi giữ kết luận cũ (kể cả SAI); chỉ gửi GPT dòng mới/đổi; `--full` soi lại cả bảng | `coverage.py --review [--full]`, `qa/coverage_cache.json` |
| V10 | Lối thoát cho câu khẳng định cụ thể không có tư liệu hợp pháp: đổi sang minh họa hoặc viết lại câu trước khi tính tới ngoại lệ (mục soạn sẵn `phu-khong-tu-lieu-hop-phap` trong `policy.yaml` chờ MrBeast duyệt) | skill `viet-kich-ban` |
| V11 | Cổng kịch bản chấm thêm **6 tiêu chí kênh mẫu** (`review-brief.md` mục "Kịch bản"); **SFX dưới 1 điểm/phút là lỗi** `plan_lint` từ E006 | `review-brief.md`, `plan_lint.py` |
| V12 | **Hàng đợi việc nặng toàn máy** (render, Whisper, nén nguồn, chụp minh họa): một việc một lúc, chờ khi RAM trống/swap/ổ dưới ngưỡng (`config v4.heavy`); Remotion 3 luồng ban ngày, 4 ban đêm (không vào mã băm cảnh). Tập trên `core_ver` cũ chỉ dùng `heavy.py` của main làm vỏ bọc lệnh khi MrBeast cho | `heavy.py run --what … -- <lệnh>`, `heavy.py status`; `rz.heavy_slot` trong `render.py`, `voice.py`, `contact_sheet.py` |
| V13 | **Khám máy và bảng làn**: RAM, swap, ổ, tiến trình, hàng đợi nặng; mọi tập trên mọi worktree (bước suy từ sổ cổng, cờ dừng, `core_ver`, hạn xóa media); chữ luật cũ còn sót (`config v4.retired`); worktree thiếu nối tắt `.venv`/`node_modules`; vai Gemini trỏ file có thật | `doctor.py [--strict] [--no-board]` |
| V14 | **Đưa thay đổi lên main**: (a) luật Sếp chốt trực tiếp lên main ngay nhưng **mặc định áp từ tập mở sau** (Sếp duyệt 2026-12-08, luật cứng 17); chỉ khi Sếp ghi rõ áp cho tập đang làm thì MrBeast ghi `decisions.md` và cho `upgrade-core --kind sep` tập đó (máy chặn khi lý do không chép lời Sếp ghi rõ mã tập); (b) mọi thay đổi khác (luật MrBeast, skill, `core/`) gộp vào main 2 đợt/ngày (12:30, 21:00); tập đang chạy chỉ `upgrade-core` khi chưa vào 4b, trừ ngoại lệ có lý do MrBeast ghi (luật cứng 16), vd nhận bản sửa V1 trước 4e; lỗi máy chặn tập thì đợt khẩn | MrBeast |
| V15 | **Worktree không cần tiền tố lệnh**: `rz.HUB` tự suy ra thư mục IDOHART UNIVERSE từ thư mục `.git` chung của repo chính (biến `RZ_HUB` chỉ còn để ghi đè), nên lệnh `.venv/bin/python core/scripts/...` khớp mẫu quyền. Quyền dùng chung cho mọi worktree là kiến nghị K5 | `rz.py`, `doctor.py` |

**Lịch máy**: 2 tập/ngày cần 3 làn tập + MrBeast (`research/pipeline-v4-proposal.md` mục 3.2). Trên Mac mini M2 16 GB dùng chung với dự án khác: khoảng 1 tập/ngày; M2 dành riêng Raumfahrt, 3 làn: chạm 2 tập/ngày theo tính toán nhưng không dư RAM; máy 32-48 GB dành riêng + SSD 2 TB: 2-2,5 tập/ngày (kiến nghị K1).
**Đo**: `status.py metrics <mã>` có thêm `token_claude` (lượt, đọc/ghi ngữ cảnh, đầu ra; từ nhật ký phiên Claude của worktree tập, khoảng mở tập → giao kho). Ước v4 (đã thay bằng ước v5 ở mục 12 và `research/model-roles-v5.md`: 27-65 triệu token đọc ngữ cảnh mỗi tập; chờ đo E006-E008): làm thật 9-12 giờ.

## 12. Phân vai model v5 / v5.1 / v5.3 / v5.4 (v5 2026-12-07; v5.1 2026-12-08 cho E006–E009; **v5.3 2026-12-11 áp từ E010+** mục 18; **v5.4 2026-12-13 áp từ E011+** mục 19)
Căn cứ: `research/model-roles-v5.md` (Fable 5.2 vòng 3 ĐẠT 84/100; mục 11 là phần Sếp chốt), cập nhật v5.1 (2026-12-08, E006–E009), **luật phân vai & tốc độ cố định v5.3** (Sếp duyệt 2026-12-11, **áp từ E010+**, mục 18) và **gói tối ưu v5.4 — Bản Thuần Opus** (Sếp chốt 2026-12-13, **áp từ E011+**, mục 19). Máy/dữ liệu: `core/config.yaml roles_v5`, `v53`, `v54`. **E004, E005 giữ cách cũ tới khi xong**; E006–E009 giữ nguyên nhánh/core đã mở; **E010+ áp v5.3 (mục 18), E011+ áp v5.4 (mục 19)**. Không đổi luật nội dung nào đã chốt: sàn tư liệu thật 75%, luật sa bàn/9router, người làm không tự chấm, Neon High chỉ chấm, Opus viết toàn bộ kịch bản.
1. **11 vai sáng tạo cốt lõi cố định Opus 5.5 Medium (v5.3, không còn Opus `high`)**: `loc-de`, `dong-goi` (gđ1), `brief`, `viet-kich-ban`, `sua-kich-ban`, `bang-phu` (bảng phủ + ý đồ hình), `ke-hoach-chuong` (chọn cảnh theo chương), `minh-hoa` (code minh họa + ý đồ/prompt ảnh), `sua-noi-dung` (**chỉ sửa lỗi nội dung thật** theo phiếu ảnh ghép/chương), `thumbnail` (thumbnail + metadata), `chot` (chốt cuối, ngoại lệ). Một phiên một việc, gói đầu vào gọn (`pack.py`, **≤ 35 lượt/phiên, tối đa 2 chương/phiên**). **Cấm gọi Opus sửa lỗi cơ học** (`plan_lint`, căn đáy ≥ 180 px, định dạng YAML/JSON) — chạy `plan_lint.py --auto-fix` trước, còn sót mới gọi `gemini-4-neon-medium`.
2. **Điều phối tập (v5.3)**: **bắt buộc mở worker trên Antigravity (`gemini-4-neon-medium`)**; **cấm mở 1 phiên dài Claude Sonnet/Opus điều phối xuyên suốt tập**. Sonnet 5.5 Medium chỉ dùng đơn bước ngắn khi bước cần vidIQ hoặc Gemini hết hạn mức/chấm chính bước đó. Điều phối không quyết nội dung, không ghi ngoại lệ, không chốt.
3. **Người chạy máy** (việc cơ học, danh sách đóng ở `research/model-roles-v5.md` 4.4, cộng xử lý lỗi cơ học `plan_lint` còn sót sau `--auto-fix`): Neon Medium → 9router `cx/gpt-6.2-sol` (Medium) → Sonnet 5.5 Medium; bước GPT soi bỏ `cx/gpt-6.2-sol`; thumbnail: Neon Low → Sonnet. Luôn khác model với người chấm của bước; hỏng 2 lần cùng việc thì lui người kế (ghi `log.md`).
4. **Chấm (giữ sạch Điều 8)**: Neon High chỉ chấm 4 cổng tiếng Đức + so kênh mẫu; Neon Medium chấm dữ kiện/lời hứa/gói; Carbon Medium nghiên cứu & chấm thumbnail; 9router `cx/gpt-6.2-sol` (Medium) soi hình/bảng phủ/kiểm chéo; vidIQ do Sonnet 5.5 Medium kéo (tự bỏ qua khi hết credit, mục 18).
5. **Gemini theo tên model**: Neon High chỉ chấm; Neon Medium điều phối trên Antigravity, chạy máy, sửa lỗi cơ học `plan_lint` còn sót sau `--auto-fix`, chấm dữ kiện/lời hứa/gói, tóm `script.vi.md`, quét sóng, số liệu sau đăng; Neon Low tìm tư liệu + chạy máy thumbnail; Carbon Medium nghiên cứu + chấm thumbnail.
6. **Vai tạo ảnh AI**: 9router `cx/gpt-image-2.6-sunburst`. Chỉ ở chỗ luật đã cho ảnh 9router (minh họa/sa bàn; thứ tự ảnh thật cắt nền → 3D NASA → 9router; nền luôn 9router; chủ thể là tàu/thiết bị thật có tên chỉ khi không có ảnh thật/3D NASA, kèm ảnh/bản vẽ ref trong prompt + soi "đúng chi tiết" ĐẠT (2026-12-07); **không tính** vào sàn tư liệu thật 75%). Chuỗi: Opus viết ý đồ + prompt → người chạy máy gọi `gen_images.py` → GPT soi `gpt_review.py asset`.
Bảng đầy đủ hạng mục → model → mức: `research/model-roles-v5.md` mục 11.3.

7. **Máy của v5** (2026-12-07, lên main trước khi mở E006; E004, E005 không nhận):
   - `core/scripts/roles.py`: đọc `roles_v5` (điều phối, chuỗi người chạy máy theo bước trừ người chấm của bước, model + mức cho phiên `opus_sessions` và `neon_sessions`). `roles.py show|runner <bước> [--skip n]|orchestrator <bước> [--vidiq]|check`. `gemini_run.py`, `gpt_review.py`, `gen_images.py`, `pack.py` lấy model/mức từ đây (tập cũ giữ bảng cũ, cùng model). `doctor.py` báo cấu hình vai sai.
   - `gen_images.py --runner <model>`: từ E006 bắt buộc, chặn người gọi là người soi (Codex) hoặc ngoài chuỗi bước `tao_anh`.
   - `candidates.py <mã> --chapter chNN`: tờ ứng viên (1 mốc lời × ≤ 3 ứng viên × 3 khung ~470 px; câu ngắn gộp tới ≥ 4 s); `--more <mốc> [--src --range]`, `--zoom <mốc>/<A>/<n>`, `--replace <id,…>|--replace-review` (tờ thay thế sau ảnh ghép), `--remote` (đọc khung từ url khi máy không còn file nguồn).
   - `pack.py <mã> --session <phiên> [--chapter chNN]`: gói đầu vào ≤ 60 nghìn token mỗi phiên theo bảng 4.3 (`--list` xem phiên, ghi đúng model + mức từ `opus_sessions` / `neon_sessions`); không đưa nguyên `edl.json`, `gates.jsonl`, `log.md`, phiếu chấm.
   - `facts_xcheck.py <mã>`: GPT 6.2 sol kiểm chéo số/ngày/trích một lượt mỗi bản `facts.md`, gộp với phiếu Neon Medium thành `qa/facts_nghi.md` (đầu vào phiên brief).
   - `gemini_run.py --role script-vi <mã>`: Neon Medium tóm `script.vi.md` theo khung cố định (máy kiểm khung rồi mới ghi). `--role playbook-check`: đối chiếu sổ tay đạo diễn với luật.
   - `coverage.py`: từ E006 cảnh báo nguồn tập trung (một nguồn > 40% thời lượng dự kiến của chương); `--concentration` chỉ in.
   - Sổ tay đạo diễn: `docs/craft-playbook.md` phụ lục H (tầng sổ tay, không thêm luật).
8. **Quyền người chạy máy** (mục 10 điểm 5 của `research/model-roles-v5.md`; 2026-12-07): `core/runner_perms.yaml` liệt kê theo bước các lệnh `core/scripts` cần, cộng đọc chung (git status/diff/log/show, ls, cat, grep, ffprobe; ffmpeg và `python -c` ở bước có media). Không có lệnh ghi ngoại lệ, gỡ cờ, chốt (`status.py override/resume/signoff/upgrade-core`), không `git commit/push`. `runner.py`:
   - `runner.py settings <bước> --for agy|claude`: JSON cho `agy --settings` (Gemini worker; chạy thử 2026-12-07: lệnh trong danh sách chạy, `git commit` bị chặn) hoặc `permissions` cho Sonnet.
   - `runner.py codex <bước>`: cờ `codex exec` khi phải lui (trỏ provider sang 9router `cx/gpt-6.2-sol`): `-s workspace-write`, mạng bật (`sandbox_workspace_write.network_access=true`), `--add-dir <thư mục .git chung>` để commit trên nhánh tập (chạy thử: commit + tải mạng được).
   - `runner.py cmd <bước> --ep <mã> [--skip n] -- "<việc>"`: lệnh đầy đủ cho người chạy máy thứ n của bước (`roles.runner`).
   - Lệnh bị chặn làm agy dừng không ra kết quả: tính là một lần hỏng (4.4), không thử vòng; hỏng 2 lần cùng việc thì `--skip 1`. `doctor.py` kiểm danh sách (`runner.check`).
9. **Mở E006 khi Sếp duyệt đề và tiêu đề** (MrBeast/Codex, vì cần ghi .git): `git fetch origin && git worktree add -b ep/E006-<slug> <thư mục làn> origin/main`; trong làn đó: `.venv/bin/python core/scripts/new_episode.py --code E006 --slug <slug> --topic "<đề>" --length-group <15-20|22-26|27-30> --skin <bộ áo kênh đích> --title-approved "<tiêu đề Đức đã duyệt>" --title-by "Sếp, <ngày>, <phiếu>"`. Máy ghi `phan_vai: v5`, `dieu_phoi`, `core_ver`; cấp mã nhìn cả worktree và nhánh `ep/` (trước 2026-12-07 chỉ nhìn main + kho, cấp trùng E004). Rồi skill `san-xuat-tap` bảng v5 từ bước 2a.
10. **Áp từ tổng kết E001-E005** (nhóm A, MrBeast duyệt 2026-12-07; `research/retro-e001-e005.md` mục 3-4; chạy từ E006, tập cũ không nhận):
    - **A0 carry tự động sau nâng core**: `status.py upgrade-core` dò chương đã ĐẠT mà chỉ mã bộ mẫu đổi (tính lại chữ ký với mã `core/remotion` ở các commit gần đây ra đúng `in_sha` đã ĐẠT), giữ bản render đã chấm (`qa/chapters/chNN.truoc-nang-core.mp4`) và ghi chờ ở `qa/chapter_carry.json`; `render.py --chapter` xong thì máy đo khung ngoài ô logo (ngưỡng `carry.auto_max_diff` 3,0) và ghi carry qua `sigs.chapter_carry_check`; quá ngưỡng thì chấm lại. Chương đổi nội dung thì in danh sách phải chấm lại. `gemini_run.py` từ chối chấm lại toàn chương bản đã ĐẠT cùng `in_sha` (trừ lượt `--full` xác nhận sau lượt có phạm vi).
    - **A4**: `upgrade-core --kind sep|chan|cai-tien`; `cai-tien` bị từ chối khi đã có `edl.json` (qua 4b); `status.py metrics` đếm theo loại, tách trước/sau lần render đầu (`qa/upgrade_core.jsonl`).
    - **A6**: `deliver.py` chặn khi thiếu `status.yaml metrics` (`status.py metrics <mã> --save`); `deliver.py published … --video-id <11 ký tự>` bắt buộc.
    - **A7**: sau giao kho, `ledger_main.py <mã> --push` đưa dòng sổ chung của tập lên main (skill `giao-kho` bước 6).
    - **A9**: ổ trống < `v4.heavy.disk_low_gb` (30) thì `doctor.py` và hàng đợi nặng tự chạy `deliver.py --purge-due` ở mọi worktree có tập đến hạn (chỉ luật 12 giờ; B7 và chặn cứng được duyệt 2026-12-08, ngưỡng chặn cứng hạ xuống 10 GB).
    - **A11**: `coverage.py --review` ghi cột "Loại lỗi" và dòng đếm theo loại.
    - **A15**: từ lần gỡ cờ/ngoại lệ thứ 7 của tập phải có `status.py ra-nguyen-nhan <mã> --text "…"` (rà nguyên nhân cả tập) ghi sau lần chạm trần, `resume` mới nhận.
    - **A2** (soi hình): luật soi hình mục 13 "Khớp lời" trong `docs/review-brief.md`; bảng nhận diện người `qa/people_refs.jpg` từ ô `person:` (skill `tu-lieu` bước 3b); `frame_check` bắt khung chỉ còn nền > 2 s ở cảnh sa bàn/minh họa; `plan_lint` kiểm tiếng gốc bằng Whisper (lời nghe được khớp câu trích) và cắt A-B-A cùng cảnh danh mục trong 120 s (lỗi từ E006).
    - **A1, A8, A13**: bảng cảnh then chốt đo bằng khung cho mọi đề trong lô (`quet-song` bước 3); sửa thumbnail sau đăng ≥ 48 giờ, tối đa 2 vòng, ghi CTR ngày 7/28 cả 2 phương án (luật tiêu đề/thumbnail v5.5 mục 2.4 điểm 7; `dang-tai`); số dư vidIQ < 150 thì báo MrBeast nạp (`dat-tieu-de`, `tao-thumbnail`).
    - **A14 đo dao động người chấm ở E006** (một lần, không đổi ngưỡng): sau khi 3-4 chương đầu ĐẠT (chọn cả chương điểm sát ngưỡng) và sau cổng kịch bản ĐẠT, chạy `gemini_run.py --role qc-chapter <mã> --chapter chNN --measure` cho từng chương đó và `--role qc-script <mã> --measure` một lần. Lượt đo chấm đủ cả bản, không ghi cổng, ghi `qa/judge_variance.jsonl` (điểm lượt đo so lượt ĐẠT, lỗi nặng trùng/khác) và `qa/measure/`. Tốn ~5 lượt Neon High. MrBeast đọc số ở báo cáo tập; bàn luật quanh ngưỡng chỉ sau khi có số (đổi ngưỡng là việc B).
11. **Thumbnail ghép layer AI** (Sếp duyệt 2026-12-08, áp từ E006; `title-thumbnail-rules.md` v5.7 mục 3.6, skill `tao-thumbnail` mục 3A): Opus (Medium, phiên thumbnail) lập `goi-dang/thumb-plan.yaml` từ ≥ 3 video viral vidIQ (cùng ngách, tiếng Đức, video dài, ≥ 100.000 view; bố cục, màu) và viết spec layer (nền, chủ thể, không khí, hình mờ; nguồn gốc từng layer, `scene_note`); người chạy máy bước thumbnail gọi `thumb_layers.py gen` (9router `cx/gpt-image-2.6-sunburst`, vai tạo ảnh AI điểm 6), `cutout`, `render` (máy kiểm tương phản vùng chữ, gradient, hình mờ, mặt người AI, tham chiếu chủ thể AI); GPT 6.2 sol soi "đúng chi tiết" khi chủ thể là AI; vidIQ (Sonnet) tối đa 2 lượt mỗi phương án, **phương án 1 ≥ 80, phương án 2 ≥ 70 khi khác hướng rõ** (`status.py vidiq`, `thumb-offer --khac2`); `thumb-offer` chặn khi thiếu plan hoặc báo cáo `-layers.json` ĐẠT. E001-E005 giữ nguyên trừ tập CTR thấp làm lại (`thumb_layers.py optin`).

### 13. Sếp duyệt bản rà soát lần 2 trước E006 (2026-12-08; `research/audit-truoc-e006.md`, `docs/decisions.md`)
- **Luật mới áp từ tập mở sau** (luật cứng 17): `status.py upgrade-core --kind sep` chỉ nhận khi lý do chép lời Sếp ghi rõ áp cho đúng mã tập.
- **Đề ước tư liệu thật < 75%**: phiếu đề ghi `- **Sàn đề nghị**: cả tập …%, 6 phút đầu …%, mỗi đoạn 6 phút sau …%`, Sếp duyệt cùng đề. `phieu_de.py check` chặn phiếu thiếu; `new_episode.py --phieu <file> --de <số>` không mở tập khi thiếu, có thì ghi `floor_override`.
- **Xóa media sớm hơn 12 giờ** (B7): video đã lên Drive + md5 khớp (`deliver.py` đối chiếu lúc giao, ô `drive_md5_ok`) + ổ < 30 GB thì `--purge-due` xóa sớm; `doctor` tự dọn mọi worktree có tập đã giao. **A9 chặn cứng**: sau khi tự dọn mà ổ < 10 GB (Sếp chốt 2026-12-08 hạ từ 20 GB xuống 10 GB, áp ngay cả E006 và E007) thì `rz.heavy_slot` dừng việc nặng (`rz.disk_block`).
- **Thẻ thông tin**: a-f chốt; thẻ trong 8 giây đầu chỉ từ giây 5-8, cảnh mở sạch (`infocards.hook_from`).


### 14. Luật dữ liệu tiêu đề / thumbnail / kịch bản / kho v5.8 (Sếp duyệt hết R1-R14 ngày 2026-12-08; `research/thumb-title-rules-2026-12-08/report.md`, `docs/decisions.md`)
Mốc áp ở `core/config.yaml pack_v58` (luật cứng 17: tập đang dựng không đổi, nhận máy kiểm qua `status.py upgrade-core` khi MrBeast cho).
- **Thumbnail R1-R5, R11, từ E007** (tập đầu chưa làm thumbnail; `title-thumbnail-rules.md` mục 3.7, skill `tao-thumbnail` mục 3B): chữ khuyên 2-4 từ (trần 6), không tông sốc/chết chóc, `thumb-plan.yaml` có `cam_xuc` (ky_thu ưu tiên) và `doi_thu` (5 thumbnail đối thủ Đức), một chủ thể, mặt người chỉ khi là chuyện (`face_note`), ≤ 1 con số; `thumb_layers.py render` ghi thêm tờ `<ảnh>-devices.jpg` (168 px giữa 5 đối thủ, 360 px nền tối/sáng, 1280 px); `gpt_review.py thumb` hỏi thêm tông / một chủ thể / mặt người; `check_title.py --thumb` cảnh báo R1, R2a, R5. Đúng 2 phương án và ngưỡng vidIQ giữ (PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ).
- **Tiêu đề R6-R9, từ E008** (mục 2.1 điểm 14-15, skill `dat-tieu-de`): giữ 45-70 ký tự và tên riêng trong 40 ký tự đầu; xung đột bằng chi tiết, `check_title.py` cảnh báo nhãn thảm họa; `quet-song` thêm cột "số video < 10.000 view cùng đề trong 6 tháng" (R9). Ngưỡng tiêu đề vidIQ ≥ 85 giữ.
- **Kịch bản, từ E008** (sổ tay A.12, skill `viet-kich-ban`, `giong`): 30 giây đầu so E001 khi có số; nghe mù "độ thật" giọng AI (ưu tiên băng radio gốc có phụ đề); đúng 1 câu mời đăng ký 3-5 s sau điểm giải tỏa; câu hỏi gợi tranh luận gần cuối; 8-10 s cuối là cầu nối, không lời chào (`script_check.py` chặn/cảnh báo; tờ luật `review-brief.md`).
- **Kho, từ E008** (sổ tay C.5, skill `qc-tap`, `giao-kho`, `dang-tai`): `goi-dang/sau-dang.md` (bình luận ghim Đức + Việt, gợi ý end screen cùng mạch, danh sách phát Mondmissionen / Beinahe-Katastrophen im All / Kalter Krieg im All); `deliver.py` chặn khi thiếu, giao `<mã>_sau-dang.md`.
- **Sau đăng R12-R14, áp ngay mọi tập đã đăng / trong kho** (mục 2.3, 2.4 điểm 8; skill `dang-tai`, `dong-goi` gđ 3): đổi thumbnail theo CTR từng nguồn (Trang chủ ≥ 1.000 lượt & < 4%, hoặc Gợi ý ≥ 3.000 & < 1%; tạm, hiệu chỉnh sau 10 tập), thay ngưỡng CTR tổng; Test & Compare chỉ khi 48 giờ đầu ≥ 3.000 lượt hiển thị; tập cũ: E001 không đụng, **E003 không làm lại thumbnail, chờ số CTR theo nguồn** (Sếp chốt), E002 chỉ khi có số theo nguồn, E004 chờ 48 giờ.
- Trạng thái tập lúc ghi luật (đọc `status.yaml`, không sửa): E001-E005 trong kho (chỉ R12-R14); E006 (`ep/E006-gemini6-7`, bước 6 bản cuối) kịch bản + thumbnail đã ĐẠT, tiêu đề đã duyệt → giữ nguyên, chỉ R12-R14 sau đăng; E007 (`ep/E007-parmitano-eva23`, bước 4c-4e dựng chương) kịch bản + giọng ĐẠT, tiêu đề đã duyệt, **chưa làm thumbnail** → phần thumbnail R1-R5, R11 áp khi MrBeast cho `upgrade-core`; E008 trở đi áp toàn bộ.

## 15. Tối ưu tốc độ + QC v5.2 Final (Sếp duyệt F1–F10, 2026-12-09; áp từ E008)
Căn cứ: `research/pipeline-v52-speed-qc.md` (đo thời gian thật trên E006 và E007, 2 vòng QC Opus 5.5). Áp từ **E008** (`config.yaml v52.from: 8`), không đụng E006/E007. Mục tiêu: cắt thời gian chết 20–39% (F1, F2), giảm lặp chấm chương 1–2 vòng (F3, F4), nâng sản lượng tin cậy trên Mac mini 16 GB bằng chạy lệch pha (F5).

1. **F1 — "Tập đang chạy không chờ luật" (thu hẹp luật cứng 17)**: từ lúc mở tập tới khi giao kho, mọi luật/core mới chỉ áp cho tập mở sau. Ngoại lệ duy nhất là lỗi chặn (`--kind chan`: API chết, ổ < 10 GB, swap treo). Không gỡ cờ để chờ luật mới. `status.py upgrade-core --kind sep` khi tập đã vào/qua bước `4b` bị máy từ chối, trừ khi lý do chép lời Sếp có cụm `"chấp nhận dừng tập"`.
2. **F2 — Đường lui hạ tầng tự động cho soi hình / kiểm chéo (ngoại lệ đứng sẵn Điều 8)**: `config.yaml v52.fallback_review: [cx/gpt-6.2-sol, gemini-4-neon-high]`. Khi `cx/gpt-6.2-sol` (9router) lỗi 2 lần liên tiếp ở `gpt_review.py` (sheet, asset, thumb, reuse, hook), `facts_xcheck.py` hoặc `coverage.py --review`, máy tự chuyển sang `gemini-4-neon-high` (`roles.fallback_review_model`), ghi `fallback: true` vào `qa/gates.jsonl` và ghi một dòng `log.md`; không dừng chờ Sếp. Ở bản cuối (`qc-final`), Neon High nhận nhắc soi kỹ lại các cảnh đã duyệt bằng người dự phòng. 4 cổng Neon High gốc giữ nguyên.
3. **F3 — Săn tư liệu đúng sự kiện trước khi lập kế hoạch**: ở bước `tu-lieu`, với đoạn `coverage.md` loại "đúng" mà chỉ có ảnh, bắt buộc tra kho ảnh NASA PD theo ngày/sứ mệnh (`S-`, `ISS0xx-E-`) và trang báo cáo gốc (MIB, PAO), đánh dấu `time_of_day` / `event_date` trong `footage.yaml` (trần tìm 45 phút). `coverage.py` và `plan_lint.py` cảnh báo khi `stand_in` > 15% thời lượng một chương (`v52.stand_in_max_ratio_ch: 0.15`).
4. **F4 — Đồng bộ tiêu chí ảnh ghép với chấm chương + máy bắt `stand_in` và tiếng gốc**:
   - `docs/review-brief.md` mục 13 "Khớp lời": GPT soi ảnh ghép dùng đúng 3 câu hỏi bắt buộc cho ảnh tĩnh / `stand_in` (đúng vật? đúng thời điểm ngày-đêm/trong-ngoài? đúng sắc thái?).
   - `plan_lint.py` (từ E008): cảnh `stand_in` nằm ở câu có tên riêng (thực thể `facts.md`) hoặc mốc giờ là **LỖI**; phụ đề tiếng gốc (`oton.yaml sub`) gắn tên người nói phải khớp `speakers`/`who`; điểm cắt tiếng gốc không được cắt giữa từ theo mốc từng từ Whisper (`checks.oton_cut_midword`).
5. **F5 — Chạy 2 tập lệch pha 5–6 giờ**: tập B chỉ vào render khi tập A đã qua chấm chương; điều phối xếp theo `heavy.py status`. `doctor.py` cảnh báo khi phát hiện ≥ 2 tập đang cùng ở bước nặng `4c–4e`.
6. **F6 — Trần 2 lượt mỗi asset AI + tự `--soften`**: `config.yaml v52.asset_retry_max: 2` (không đặt trần tổng số asset). `gen_images.py` tự chạy `check_cutout --soften` ngay sau khi tạo cho asset nền trong/sa bàn (và `prep_assets.py` tự `--soften` nếu còn viền/răng cưa); vượt trần 2 lượt/asset thì máy chặn để đổi phương án theo sổ tay B.5 (vẽ code/Remotion, ảnh thật cắt nền, hoặc bỏ minh họa dùng tư liệu).
7. **F7 — Từ điển phát âm về `main` sau mỗi tập + `caps.voice: 3` có điều kiện**: `ledger_main.py <mã> --push` gộp theo khóa và đẩy thêm `core/lexicon.yaml` và `core/lexicon-heard.yaml` về `main` (khóa trùng khác giá trị không ghi đè, báo cảnh báo xung đột cho MrBeast). `caps.voice` nâng từ 2 lên **3** (từ E008), nhưng lượt 3 chỉ tự chạy khi số lỗi nặng lượt 2 giảm rõ so với lượt 1 (`rz.voice_round3_ok`); không giảm thì dừng `can_sep`.
8. **F8 — Thumbnail + nháp metadata song song ngay sau cổng giọng**: chạy song song thumbnail và nháp metadata ngay sau khi cổng giọng ĐẠT; bản dịch tiếng Việt (`ban_dich.py`) và metadata chốt chạy sau khi mọi chương ĐẠT (song song ghép bản cuối), `meta_check` chạy lại sau `render-check`.
9. **F9 — Đo đúng để chứng minh**: `status.py metrics` lấy `step` và `time_min` đúng từ cổng thật (ghi lại vào `status.yaml` khi `--save`), bổ sung `chet_phut` tách theo lý do (`cho_luat`, `cho_nguoi`, `cho_hang_doi_nang`, `khac`, `tong`). `rz.heavy_slot` ghi phút chờ hàng đợi nặng vào `log.md`.
10. **F10 — Lưới an toàn cho `ke-hoach-chuong` bằng Neon Medium ở E008**: ghi riêng `first_pass_sheet_fail` và tỉ lệ chương trượt lượt đầu của E008. Nếu `first_pass_sheet_fail` > 35% hoặc > 50% chương trượt lượt đầu thì báo MrBeast cân nhắc trình Sếp trả `ke-hoach-chuong` về Opus Medium từ E009.
- **Nghiệm thu v5.2 (E008–E009)**: `chet_phut` ≤ 30; tổng từ lúc duyệt ≤ 11,5 giờ (đủ tư liệu) hoặc ≤ 14 giờ (ít tư liệu); `first_pass_sheet_fail` ≤ 25%, chương trượt lượt đầu ≤ 50%, `final_score` ≥ 85; không tụt `real_ratio` dưới sàn.

## 16. Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09; áp từ E008)
Căn cứ: `research/visual-v59-proto/proposal-qc.md` (3 vòng QC Opus 5.5, ảnh mẫu `frames/*.jpg`). Luật: `docs/card-rules.md` mục 8, `docs/visual-policy.md`, sổ tay B.6. Máy: `config.yaml v59.from: 8`, `rz.cards59(ep)`; E001-E007 giữ nguyên hành vi và băm cảnh (bộ dựng mới ở file chọn bật `[optin:file]`, dòng thêm vào file cũ mang dấu `[optin]`; tập `cards59` băm thêm `render.optin_sha()`).
1. **Bước 4b kế hoạch cảnh** (`ke-hoach-chuong`, Opus 5.5 Medium từ E010+ theo v5.3; E008–E009 theo v5.1): khai `hero` (thẻ hook Cấp 1 ≤ 7,0 s + mốc trọng đại), `callouts` / `brackets` thay chữ đặt tay và vòng nét đứt, `keepout` cho ảnh nền phức tạp; chủ thể sa bàn/minh họa cách đáy ≥ 180 px; lần chuyển cảnh đầu 5,0-6,5 s.
2. **`timeline.py`**: ghi `episode.json cards59: true`; thẻ Cấp 2 bỏ trống `dur` thì tự tính `2,0 + ký tự / 15` kẹp 3-6 s và co vào cuối cảnh; `hero` đổi ra giây tuyệt đối (3,5-6 s); `callouts` / `brackets` neo mốc `at`, `until` theo lời.
3. **`plan_lint.py v59_checks`** (chặn cứng): chữ đặt tay / vòng nét đứt trên `illus`; thiếu thẻ hook Cấp 1 hoặc bật ngoài [cut + 0,3 s; 7,0 s]; `hook_cut` ngoài 5,0-6,5 s; chú thích sai hình học hoặc quá mật độ; va chạm theo mặt nạ alpha từng điểm / `keepout` (0 điểm vật trong hộp chữ), khe chữ < 12 px, chữ trong 40 px đáy, chủ thể < 180 px đáy, chữ vào hộp logo; thẻ Cấp 2 ngoài 3-6 s. Khai khóa v5.9 ở tập trước E008 cũng chặn (`v59_decl_checks`). Lỗi `plan_lint` là lỗi cơ học: chạy `plan_lint.py --auto-fix` trước, còn sót mới gọi `gemini-4-neon-medium` (cấm gọi Opus, luật cứng 18).
4. **Soi ảnh ghép** (`gpt_review.py`, `cx/gpt-6.2-sol`): từ E008 lời dặn thêm tiêu chí **LỖI NẶNG v5.9** (chữ đè chủ thể, vòng nét đứt/khoanh thô, chữ trong 40 px đáy hoặc chủ thể sát đáy, hộp chữ chạm nhau) → bắt buộc SỬA. Neon High chương / bản cuối soi cùng tiêu chí (`review-brief.md` Soi hình mục 16, mục Chương và bản cuối).
5. Ghi: `core/config.yaml v59`, `core/scripts/{rz,timeline,render,plan_lint,gpt_review}.py`, `core/remotion/src/{types.ts,Episode.tsx,components/Illus.tsx,components/V59.tsx,components/Callout.tsx}`, `core/tests/test_v59.py`.

## 17. Thumbnail chuẩn bố cục E008 (Sếp chốt 2026-12-11; áp từ E009)
- Luật: `title-thumbnail-rules.md` v6.0 mục 3.8 (thắng mọi điểm cũ xung đột). Quy trình: skill `tao-thumbnail` mục 3C. Máy: `thumb_layers.py` (layer `graphic`, hook 2 dòng trắng/vàng viền đen góc dưới-trái, hình mờ không bắt buộc), `core/config.yaml thumb_e008.from: 9`.
- Cổng: GPT `thumbnail-gpt` nhận câu dặn `THUMB_E008`; Carbon theo `core/templates/briefs/qc-thumbnail.md`; `sigs.pack_rotation` không xoay biến thể A/B/C từ E009; `check_title.py --e008`.
- E001-E008 giữ nguyên. Làm lại thumbnail E009: nhánh tập nhận core mới bằng `status.py upgrade-core` (chạy trên `core_ver` cũ thì máy và người chấm vẫn theo luật cũ).

## 18. Luật phân vai & tốc độ cố định v5.3 (Sếp duyệt 2026-12-11; áp từ E010+)
Mục tiêu: **6–8 giờ/tập**, chi phí Claude **~$55–$70/tập**, không nổ ngữ cảnh, không treo vòng lặp. Áp từ **E010+** (`core/config.yaml v53.from: 10`, `rz.v53(ep)`), **không đụng E009** và các worktree đang chạy dở.
1. **Điều phối tập cố định trên Antigravity**: bắt buộc mở worker trên **Antigravity (`gemini-4-neon-medium`)**; **cấm mở 1 phiên dài Claude Sonnet/Opus điều phối xuyên suốt tập** (`roles_v5.orchestrator.default.agent: antigravity`, `forbid_long_claude: true`). Sonnet 5.5 Medium chỉ dùng đơn bước ngắn cho lệnh vidIQ hoặc dự phòng cơ học.
2. **11 vai sáng tạo cốt lõi cố định Opus 5.5 Medium**: `loc-de`, `brief`, `viet-kich-ban`, `sua-kich-ban`, `bang-phu`, `ke-hoach-chuong`, `minh-hoa`, `sua-noi-dung` (chỉ lỗi nội dung thật), `thumbnail`, `dong-goi`, `chot` (`roles_v5.opus_sessions`).
3. **Luật cứng chống nổ ngữ cảnh**: bắt buộc chia phiên ngắn **≤ 35 lượt/phiên** (theo từng chương hoặc nhóm tối đa 2 chương); `pack.py` chặn cứng khi truyền > 2 chương (`v53.max_chapters_per_session: 2`). Cấm gom 8–10 chương hay toàn bộ ảnh ghép vào 1 phiên dài 150–230 lượt.
4. **Sửa lỗi cơ học không gọi Opus + `plan_lint.py --auto-fix`**: mọi lỗi cơ học EDL (`plan_lint`, nhịp cảnh `< 1 s`, `> 3` cảnh `< 2 s` liền nhau, đẩy vật chính khỏi vùng đáy `< 180 px`, chồng lấn thẻ/callout v5.9, vòng nét đứt, khóa thừa/thiếu trường chuẩn) **luôn chạy `.venv/bin/python core/scripts/plan_lint.py <mã> --auto-fix` trước** (an toàn, idempotent, báo rõ mục đã tự sửa vs còn cần AI sửa). Còn sót lỗi cơ học mới gọi `gemini-4-neon-medium`; **cấm gọi Opus**.
5. **Siết trần `asset` và `sheet-run`**:
   - **`asset` (ảnh AI)**: **cứng trần tối đa 2 lượt/ảnh AI** (`v53.asset_retry_max: 2`, không cho `--force` lặp vô tận). Quá 2 lượt không đạt (ở `gpt_review.py asset` hoặc `gen_images.py`), máy **tự động đánh dấu fallback sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền** (`qa/asset_fallback.json`, `images.yaml fallback: nasa_real_or_minimal`, ghi `log.md`; từ E011+ cấm rơi về nền đen + hình vẽ SVG/vòng tròn trống).
   - **`sheet-run` (soi ảnh ghép)**: tách rõ **LỖI NẶNG (chặn)** — sai sự kiện/sai tàu/sai thời đại/sai người, chữ đè vật thể chính, mặt người lỗi, vòng nét đứt, chữ đáy 40 px — vs **cảnh báo nhẹ (không chặn)** — hình thức nhỏ, tự cho qua và chuyển ghi chú sang vòng chấm chương Neon High. **Cứng trần tối đa 2 lượt sửa ảnh ghép** (`v53.sheet_retry_max: 2`): cảnh chạm trần 2 lượt tự chuyển sang vòng chấm chương Neon High (`qa/sheet_handoff.json`, `gemini_run.py --role qc-chapter` tự chèn danh sách cảnh chuyển giao vào prompt), không treo `can_sep`.
6. **Song song tối đa 3–4 chương cùng lúc** (`v53.parallel_chapters_default: 3`, `parallel_chapters_max: 4`):
   - **EDL**: `candidates.py <mã> --chapter ch01,ch02,ch03` (tối đa 4 chương song song) → mở song song 3–4 phiên `pack.py` ngắn độc lập (mỗi phiên ≤ 2 chương, ≤ 35 lượt).
   - **Render nháp / chương & `frame_check`**: `render.py <mã> [--draft] --chapter ch01,ch02,ch03` (toàn bộ chunk render trong **1 `heavy_slot`**, ghép 3–4 chương song song có kiểm `heavy_ready`/RAM) và `frame_check.py <mã> --chapter ch01,ch02,ch03`.
   - **Chấm chương**: `gemini_run.py --role qc-chapter <mã> --chapter ch01,ch02,ch03 [--parallel 3]` (tối đa 4 chương song song, an toàn `ep_lock`/`review_lock`).
7. **Tự động bỏ qua vidIQ khi hết credit/quota**: khi phát hiện hết credit/quota (`status.py vidiq <mã> --error "<lỗi>"` / `--balance <N>` / `--pending --reason "..."`), máy **tự động gắn `thumb_hold_vidiq: true` + `thumb_hold_vidiq_reason`** vào `status.yaml`, giữ nguyên **không dựng `can_sep`**, cho phép `thumb-offer`, `signoff` và `deliver.py` tiếp tục giao kho (bắt buộc chấm bù trước khi đăng qua `status.py vidiq --score` rồi `deliver.py thumb`).
8. **Giữ sạch Điều 8 & SOUL**: Neon High chỉ chấm; 9router `cx/gpt-6.2-sol` soi hình/bảng phủ/kiểm chéo; Carbon nghiên cứu & chấm thumbnail; `cx/gpt-image-2.6-sunburst` tạo ảnh AI. Giữ nguyên luật dọn media bị loại ngay khi có bản thay đạt và ghi `log.md` trước khi xóa (luật cứng 13, `prune.py`).

## 19. Gói tối ưu v5.4 — Bản Thuần Opus + `ban-dich` Neon Low (Sếp chốt 2026-12-13; áp từ E011+)
Căn cứ: quyết định Sếp 2026-12-13 (`core/config.yaml v54`, `rz.v54(ep)`). Giữ toàn bộ luật v5.3 + bảng chấm kịch bản 6 mục E010 và bổ sung:
1. **100% tay Opus 5.5 Medium & cấm tự đổi model khi chạm `weekly limit`**:
   - Toàn bộ 11 vai sáng tạo cốt lõi giữ nguyên Opus 5.5 Medium (`loc-de`, `brief`, `viet-kich-ban`, `sua-kich-ban`, `bang-phu`, `ke-hoach-chuong`, `minh-hoa`, `sua-noi-dung` *mọi vòng*, `thumbnail`, `dong-goi`, `chot`).
   - **TUYỆT ĐỐI không tự chuyển model dự phòng** khi `claude -p` chạm `weekly limit` / quota tuần: `runner.py claude` tự nhận diện, ghi checkpoint vào `HANDOFF.md` + `log.md` (chương đã xong/đang dở + giờ reset) và thoát mã `75` để báo Sếp tự quyết.
   - **Duy nhất 1 đổi vai**: khâu dịch `goi-dang/ban-dich-vi.md` (chỉ lưu trên Drive cho Sếp đọc, không đi vào video) chuyển sang **Gemini 4 Neon Low ("Neon Light", `gemini-4-neon-low`)** qua `ban_dich.py <mã> --translate` hoặc `gemini_run.py --role ban-dich <mã>`.
2. **V1 — Cắt thuế khởi động `cache_creation` & cổng `runner.py claude`**:
   - `pack.py`: gom 2 chương/phiên cho `ke-hoach-chuong` và `sua-noi-dung` khi đồng thời thỏa: tổng gói ≤ 60.000 token VÀ tổng số cảnh ≤ 35 (với `sua-noi-dung` là ≤ 12 cảnh lỗi); vượt bất kỳ ngưỡng nào tự động tách về 1 chương/phiên. Cấm mở phiên Opus lẻ cho ≤ 3 cảnh lỗi (trừ `--allow-small` khi là chương lỗi cuối).
   - `runner.py claude`: ép mặc định `--max-turns 35`, tắt MCP không cần thiết (`--strict-mcp-config --mcp-config '{"mcpServers":{}}'`), chặn > 2 chương/phiên, nhận diện `weekly limit` thoát mã `75`.
3. **V2 — Cảnh báo sớm hạn mức Claude tuần (`doctor.py --quota`)**: đọc `~/.claude/projects/*/*.jsonl` & `*/subagents/*.jsonl` 7 ngày gần nhất, loại trùng `message.id`, quy đổi API-eq USD theo `gia-claude.md`; ngưỡng **VÀNG ≥ $1.000**, **ĐỎ ≥ $1.400**.
4. **V4 — Chặn cứng lỗi nổ SFX (`#119`)**: `plan_lint.py` và `mix_audio.py` chặn cứng `sfx[].vol` ngoài `(0, 1.0]` (khuyên `0.03–0.45`), cấm khai đồng thời `vol` và `db`, và kiểm đỉnh ngắn 0,2 s sau trộn so với RMS lời đọc trước khi đóng cổng `audio-master`.
5. **V5 — Ràng buộc tách tầng & khớp năm (`#120`)**: `footage.yaml` hỗ trợ `tags: [...]`, `edl.json` hỗ trợ `chapter_forbid_tags: {ch07: [has_mtm], ...}` (`plan_lint` chặn cứng); năm nguồn (`footage.yaml year`) lệch > 2 năm so với năm trên `infocard(type: time)` / `caption` bị chặn cứng (trừ `stand_in` hoặc `era_ok: true`).
6. **V6 — Va chạm pixel thật v5.9 + vá `#116`, `#118`**: `frame_check.py` quét giao cắt hộp chữ v5.9 (`callout`/`hero`/`infocard`, đồng bộ `V59.tsx`/`Callout.tsx`) với mặt nạ alpha > 32 của PNG chủ thể qua các khung chuyển động và `ChapterBar59` 40 px đáy; `lexicon.yaml regex_entries` chỉ đổi `Mio.` → `Millionen` sau chữ số; `coverage.refs_of` nhận mã nguồn có đuôi chữ (`F12a`, `I14b`).
7. **V7 — Pre-flight trước khi mở tập (`doctor.py --preflight`)**: kiểm nhanh `< 10 s` KingCong TTS (`< 250` credits ĐỎ), `agy`, `9router`, Claude `--quota`, vidIQ (`< 10` gợi ý `thumb_hold_vidiq`); tích hợp trong `new_episode.py` (`--skip-preflight` khi test offline).
8. **V8 — Chặn mở tập tụt sau `origin/main` + Smoke-test**: `new_episode.py` kiểm `HEAD` chứa `origin/main` (`--allow-behind`); `core/tests/run_all.py` chạy smoke-test `plan_lint.py --auto-fix --dry-run` & đầy đủ trên fixture thật chống lỗi kiểu `#117`.
9. **V9 — Tiền kiểm chân dung `P0x` & tự cắt viền đen 4:3 cho `still`**: `coverage.py` cảnh báo (`--init`) / chặn (từ E011+) khi nhân vật thật có tên trong kịch bản thiếu mã `P0x` xác minh trong `footage.yaml`; `prep_assets.py` tự cắt viền đen đều 4:3 (`≤ 30%`, giữ nguyên nền vũ trụ đen) cho ảnh tĩnh `still`.
10. **V10 — Sửa `time_min` trong `status.py metrics`**: tính `time_min` mỗi bước theo tổng cụm sự kiện liền kề (ngắt khoảng nghỉ > 30 phút), giữ nguyên `wall_clock_phut` tổng.
