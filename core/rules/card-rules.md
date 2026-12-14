# Quy tắc thẻ trên hình
Sếp duyệt ngày 2026-12-03. Sửa ngày 2026-12-04 (Sếp duyệt): ngân sách theo nhóm độ dài 15-30 phút, mật độ theo chương, nhãn ảnh AI theo hiến pháp 4.5, font nhãn IBM Plex. Sửa ngày 2026-12-05 (Sếp duyệt): mã màu theo bộ áo của kênh, nghĩa của màu giữ chung. Sửa ngày 2026-12-05 (Sếp chốt): từ E002 bỏ nhãn "KI-Illustration", không nhãn nào báo AI trên hình; bỏ cả nhãn "Symbolbild". Sửa ngày 2026-12-06 (MrBeast ghi theo quyết định Sếp, từ E003): chữ trong minh họa không tính ngân sách thẻ (tối đa 4 nhãn, 8 chữ mỗi khối); không chữ nguồn, credit, giấy phép trên hình; bỏ màn hình ghi nguồn. Sửa ngày 2026-12-06 (Sếp chốt, hiệu lực ngay): tên chương trên hình chỉ ghi tên chương, không chữ "KAPITEL" và không số chương. Sửa ngày 2026-12-06 (Sếp chốt, hiệu lực ngay): thêm mục 6 nhãn kiểu phim tài liệu (không nhãn loại hình, không nhãn trên hình đứng thay, dấu FALSCH / X đỏ tối đa 1 mỗi tập, nhãn Mono chỉ lần đầu). Sửa ngày 2026-12-09 (Sếp duyệt v5.9, áp từ E008): thêm mục 8 đồ họa & thẻ v5.9 (thẻ 2 cấp, thẻ hook bắt buộc ≤ 7,0 s, thẻ 3-6 s, thanh chương đáy 40 px, chú thích kỹ thuật thay chữ đặt tay và vòng nét đứt, máy chặn chữ đè vật).

Mặc định là **không đặt thẻ**. Một chi tiết phải tự giành được chỗ trên màn hình. Ghi nguồn không tính là thẻ (xem mục 5).

## 1. Chi tiết đắt giá: đạt ít nhất 2 trong 5
1. **Bất ngờ hoặc tương phản**: trước và sau, nói và thật. Ví dụ "1 Woche" so với "5-7 Stunden".
2. **Người xem muốn nhớ và kể lại**: kiểu "Bạn có biết…?".
3. **Nghe khó hình dung, nhìn mới thấy**: thay đổi hoặc so sánh, như nhịp tim 103 → 240, nhiệt độ lên quá 40 °C.
4. **Điểm lật hoặc mốc chính** của câu chuyện.
5. **Định vị người, nơi, thời điểm quan trọng**, chỉ ở lần đầu nhắc tới (nhãn Mono cũng vậy, mục 6).

## 2. Hạng thẻ
- **Hạng A**: thẻ lớn, có chuyển động hoặc đồ họa, cho chi tiết đắt nhất.
- **Hạng B**: chú thích nhỏ góc dưới trái cho người, nơi, thời điểm.

## 3. Luật lọc (áp theo thứ tự)
1. **Ngân sách cố định**, tính cả hạng A và B:
   - Video 15-20 phút: tối đa khoảng 13 thẻ.
   - Video trên 20 đến 30 phút: tối đa khoảng 18 thẻ.
   - Video ngắn hơn (bản thử, clip): tối đa khoảng 1 thẻ mỗi phút.
   - **Tên chương trên hình** (Sếp chốt 2026-12-06, hiệu lực ngay): chỉ ghi tên chương (nội dung chương), kiểu phim tài liệu; không chữ "KAPITEL"/"Kapitel", không số chương ("1.", "Teil 2", "II."). Danh sách chương trong mô tả YouTube giữ nguyên. `plan_lint` bắt tên chương mở bằng Kapitel/số.
   - **Không tính vào ngân sách**: tên chương, nhãn "Symbolbild" và "KI-Illustration" (chỉ E001), nhãn thời điểm trên ảnh tư liệu, phụ đề tiếng gốc, chữ trong cảnh minh họa (từ E003; tối đa 4 nhãn và 8 chữ mỗi khối, vẫn không chép lời đọc), logo kênh.
2. **Mật độ theo phần của câu chuyện.** Câu chuyện có 5 hồi: mở đầu, chuẩn bị, cao trào, cú lật, kết.
   - Video 15-30 phút: mỗi chương tối đa 2 thẻ.
   - Video ngắn hơn: mỗi hồi tối đa 1-2 thẻ. Cách ánh xạ 5 hồi sang các mốc của tập dài ở `craft-playbook.md` B.1.
3. **Phép thử "bỏ đi có mất gì không"**: nếu lời đọc cộng hình đã đủ để hiểu và nhớ, thì bỏ thẻ.
4. **Thứ tự ưu tiên**: tương phản > con số gây sốc > hình giải thích > tên người.
   - Tên người chỉ được chú thích khi người đó xuất hiện ít nhất 2 lần hoặc nói một lời trích nguyên văn.
   - Ngày và nơi đã có trong lời đọc thì không chú thích.
5. **Hai thẻ cách nhau ít nhất khoảng 20 giây** (video 15-30 phút: ít nhất 30 giây). Gần hơn thì giữ thẻ có điểm cao hơn. Không đặt thẻ khi đang chạy phụ đề tiếng gốc.
6. **Gộp** hai thẻ cùng chủ đề thành một. Ví dụ "162 Tage" làm dòng phụ trong thẻ "2.570 Erdumrundungen".

## 4. Luật trình bày
- Thẻ không chép lại lời đang đọc, phải thêm thông tin hoặc đổi lời thành hình.
- Mỗi thẻ chỉ có một con số hoặc một ý.
- Thẻ hiện đúng lúc giọng đọc nói từ khóa (theo mốc thời gian từng từ) và ở lại ít nhất 2,5 giây.
- Khoảnh khắc cảm xúc thì để trống cho hình và giọng.
- Không đưa lên thẻ lời trích không phải nguyên văn.
- Màu mang nghĩa cố định; mã màu theo bộ áo của kênh (`docs/bo-ao.md`). Bộ áo raumzeugen:
  - Xanh băng `#8fd3ff`: thông tin.
  - Đỏ `#ff5a4f`: nguy hiểm, sai, cái chết.
  - Trắng: nội dung.
- Thẻ đặt ở góc dưới trái, có dải tối phía sau. Dòng chính cỡ 58 px trở lên, nhãn nhỏ 24 px trở lên (để đọc được trên điện thoại).
- Thông tin có thể chuyển thành âm thanh (tiếng tim đập, máy đo tim kêu đều) thì dùng âm thanh thay thẻ.

## 5. Ghi nguồn
- Ghi nguồn đầy đủ ở mô tả video, **bằng chữ, không link** (cơ quan/kho + mã hồ sơ hoặc tên phim + giấy phép; Sếp chốt 2026-12-06, mọi tập từ E002; sổ tay C.1 mục 11). Từ E003 **không** có màn hình ghi nguồn và **không** có chữ nguồn, credit, giấy phép nào trên hình (kể cả tiền tố "Foto:" ở nhãn thời điểm); nguồn đòi ghi công trên hình thì không dùng (Sếp chốt 2026-12-06). E001-E002 giữ màn hình ghi nguồn cũ cho tới lượt sửa riêng.
- Từ E002 không có nhãn hay chữ nào báo AI trên hình (bỏ "KI-Illustration"; hiến pháp 4.8 Điều 3 mục 3, 9) (Sếp chốt 2026-12-05, từ E002; E001 giữ nguyên). Việc dùng AI luôn ghi trong mô tả video.
- Từ E002 không có chữ "Symbolbild" trên hình (Sếp chốt 2026-12-05 sau khi xem E001; E001 giữ bản cũ). Cảnh dễ gây hiểu nhầm thì đổi hình đúng hơn, hoặc khai stand_in và giữ lời không khẳng định.

## 6. Nhãn kiểu phim tài liệu (Sếp chốt 2026-12-06, hiệu lực ngay; áp từ E002 bản dựng lại, `plan_lint` bắt)
Phim tài liệu truyền hình Đức (Terra X, ZDF History, ARTE) chỉ ghi người, nơi, thời điểm một lần rồi để hình tự nói. Nhãn lặp, nhãn giải thích loại hình, dấu đóng dày đặc là dấu hiệu kênh khuôn mẫu.
1. **Không nhãn giải thích loại hình**: nhãn chỉ ghi người, nơi, thời điểm; không "Fernsehbild", "Testbild", "Aufnahme", "Luftaufnahme", "Foto", "Animation", "Visualisierung", "Simulation", "Rekonstruktion", "Zeichnung", "Trickkarte", "Modell".
2. **Hình đứng thay không mang nhãn nào** (kể cả nhãn thời điểm/nơi chốn, tên sứ mệnh, vật hay năm khác). Từ E003: được mang chú thích mục 7, với điều kiện chú thích chỉ mô tả đúng cái trong hình (vật, nơi, năm thật của hình), không ngụ ý đó là chính sự kiện đang kể. Lời ở cảnh đứng thay không chỉ thẳng vào hình ("hier sehen wir", "dieses Foto", "zu sehen ist") và không khẳng định hình là chính sự kiện (luật cứng 3). Cần nói rõ hình là gì thì đổi hình đúng hoặc dùng minh họa.
3. **Dấu đóng kiểu FALSCH / X đỏ** (dấu X trên sa bàn, chữ FALSCH/✗ trong minh họa hay thẻ): giữ nhưng dùng rất ít, **tối đa 1 mỗi tập** (`config.yaml labels.stamp_max`), để cho cú lật lớn nhất.
4. **Nhãn Mono người/nơi/thời điểm chỉ ở lần đầu** (E002-E005; từ E006 thay bằng thẻ thông tin mục 7: mốc then chốt mỗi mốc 1 lần, cảnh quan trọng được có thẻ khi mang thông tin mới) người hay nơi đó xuất hiện; không lặp cùng nhãn, không gắn lại tên người/nơi đã có nhãn (thẻ `place` tính chung). Ngày khác của cùng người/nơi mà thật cần thì chỉ ghi ngày, không lặp tên.
5. **Tên dưới phụ đề tiếng gốc** (không tính ngân sách thẻ): tên người nói + ngày ("Tên · ngày", ≤ 36 ký tự, không tên phim) chỉ ở **khối phụ đề đầu tiên** của lời trích, và chỉ ở lời trích **quan trọng**: (1) lần đầu người đó nói; (2) lời trích then chốt của tập (đỉnh, cú lật) do Opus đánh dấu `edl.json` → `otons: {"<id>": {"speaker": true}}`, tối đa 3 mỗi tập; (3) người đó nói lại sau khi đã có người khác nói (tiếng gốc khác xen giữa) hoặc cách lần trước trên ~60 giây. Người đọc lời phim vô danh không ghi tên (E001-E002; từ E003 xem mục 6). Máy tự quyết (`timeline.who_plan`), `plan_lint` kiểm trần và id (Sếp chốt 2026-12-06, hiệu lực ngay).
6. **Người nói không rõ tên** (Sếp chốt 2026-12-06, áp từ E003; E001-E002 giữ nguyên): người thuyết minh phim, phóng viên, người dẫn… ghi **vai trò + nguồn + năm** ở khối phụ đề đầu của lần đầu nói, dạng `Vai trò, nguồn · năm`, ví dụ „Sprecher, US-Militärfilm · 1962“, „Reporter, CBS · 20. Juli 1969“ (≤ 44 ký tự, không tên phim trong ngoặc, không chữ credit). Lần sau của cùng người (cùng vai trò + nguồn) không lặp, trừ khi người khác nói xen giữa hoặc cách trên ~60 giây (cùng luật mục 5). `oton.yaml` `who` không còn để trống; `plan_lint` bắt (M1b).
   - **Dòng tên/vai trò dễ đọc trên điện thoại**: từ E003 bộ dựng vẽ dòng này IBM Plex Mono 34 px (ở 1080p; ~15 px ở 480p), chữ trắng trên hộp phụ đề đậm hơn (0,70), thay chữ xanh băng 24 px của E002 (khó đọc trên điện thoại). Kiểm bằng ảnh 480p.
7. **Chú thích hình khó hiểu** (Sếp chốt 2026-12-06, áp từ E003; kiểu phim tài liệu, **không kiểu slide**):
   - **Khi nào**: chỉ khi người xem khó tự hiểu hình là gì: vật lạ, sơ đồ kỹ thuật, nơi chốn không rõ, người không quen mặt, ảnh kỹ thuật (quang kế, radome…). Hình tự rõ thì không chú thích.
   - **Hình thức**: một dòng ngắn, tối đa 10 chữ (không tính năm/số; Sếp sửa 2026-12-06, thay 6), ≤ 70 ký tự (vừa một dòng ở khung 1920), có thể thêm năm/nơi; IBM Plex Mono nhỏ góc dưới trái (cùng kiểu chữ nhãn thời gian/địa điểm; đang có phụ đề tiếng gốc thì lên góc trên trái); không hộp to (chỉ dải tối mờ dần và bóng chữ), không gạch đầu dòng, không tiêu đề, không dấu hai chấm kiểu „Radome: …“, không icon; mờ vào/ra, hiện khoảng 3,5 giây ở đầu cảnh (`config.yaml captions.show`), không suốt cảnh.
   - **Nội dung**: sự thật mô tả hình (cái gì, ở đâu, khi nào), ví dụ „Radarstation Andover, Maine“, „Photometer, Neuseeland 1962“. Không nhãn loại hình (mục 1: Fernsehbild, Symbolbild, Archiv, KI…), không chữ nguồn/credit (luật cứng 14). Có nguồn trong `facts.md` hoặc `footage.yaml`.
   - **Hình đứng thay**: chú thích chỉ mô tả đúng cái trong hình (năm ghi trên chú thích là năm thật của tư liệu), không ngụ ý đó là chính sự kiện.
   - **Mật độ**: tối đa **3 chú thích trong mỗi phút** (mọi khung 60 giây liên tiếp), không 2 chú thích trong 10 giây, không chú thích trong 8 giây đầu (hook, lần chuyển cảnh đầu giây 5-8), cảnh mang chú thích dài từ 2,5 giây. Không tính vào ngân sách thẻ. Nhãn người/nơi/thời điểm (mục 4) dùng cùng trường và tính chung mật độ này. Từ E006: luật "không trong 8 giây đầu" chỉ còn áp cho chú thích hình khó hiểu; thông tin người/mốc/vật đi bằng thẻ thông tin mục 7, và chú thích + thẻ thông tin chung trần 4 lớp chữ mỗi phút.
   - **Khai và kiểm**: trường `caption` trên cảnh trong `edl.json`; `plan_lint.caption_checks` kiểm độ dài, kiểu slide, mật độ, vị trí, hình đứng thay; người chấm (qc-chapter, qc-final) nhận danh sách chú thích và soi: có đúng sự thật, có cần không, có giống slide không.

## 7. Thẻ thông tin trên hình (Sếp chốt 2026-12-07, phương án A+B; áp từ E006, E001-E005 không dựng lại; `plan_lint.infocard_checks`)
Các chỗ trước đây máy tự hiểu (a-f ở `research/audit-truoc-e006.md` mục 6.3) đã được **Sếp duyệt toàn bộ ngày 2026-12-08**. Điểm a chốt: thẻ trong 8 giây đầu chỉ từ giây 5-8, cảnh mở sạch. Cả mục này là lời Sếp chốt.
1. **Ba loại thẻ** (trường `infocard` trên cảnh `edl.json`: `{"type", "text", "at"?, "dur"?}`):
   - **Thẻ nhân vật** (`person`): tên · vai trò, tuổi lúc đó, ví dụ „Steve Bales · Flugdirektor-Assistent, 26“. Khi nhân vật quan trọng xuất hiện lần đầu trên hình.
   - **Thẻ mốc thời gian/địa điểm** (`time`): ngày · giờ · nơi, ví dụ „20. Juli 1969 · 20:05 UTC · Mondorbit“. Mỗi mốc then chốt 1 lần. Thay luật cũ mục 6.4 "nhãn thời gian/địa điểm chỉ ở lần đầu".
   - **Thẻ tàu/thiết bị** (`craft`): tên · 1 con số đáng nhớ, ví dụ „Eagle · 15 Tonnen · 2 Astronauten“. Khi chủ thể quan trọng xuất hiện lần đầu.
2. **Thêm (B)**: cảnh quan trọng nào cũng được có thẻ, không chỉ lần xuất hiện đầu, miễn thẻ mang thông tin mới (thẻ trùng chữ là lỗi). Mỗi chương từ chương 1 có **thanh dòng thời gian chạy** kiểu phim tài liệu, gọn, không kiểu slide (`edl.json` `chapter_bars: {"ch01": {"left": "20:05 UTC", "right": "20:17 UTC"}}`; đường mảnh sát mép dưới, hai mốc Mono nhỏ, chấm chạy theo tiến độ chương, từ sau tên chương tới hết chương). Chương 0 (mở đầu) không có thanh.
3. **Luật chung**:
   - Mỗi thẻ tối đa 10 chữ (không tính năm/số/giờ, như chú thích), ≤ 70 ký tự, một dòng, các phần ngăn bằng „ · “; góc dưới trái, hiện 3-4 giây (mặc định 3,5, mờ vào/ra), cùng kiểu chữ với chú thích hình (IBM Plex Mono, dải tối mờ dần). Thẻ nằm gọn trong cảnh của chủ thể; một cảnh không mang cả chú thích và thẻ. Phần ngăn „ · “ theo đúng mẫu Sếp đưa.
   - **Trần 4 lớp chữ mỗi phút** (mọi khung 60 giây), tính chung thẻ thông tin và chú thích hình khó hiểu (chú thích riêng vẫn tối đa 3 mỗi phút, mục 6.7; thẻ thông tin không tính vào ngân sách thẻ lớn). Thanh dòng thời gian chương không tính. Hai lớp chữ góc dưới trái không chồng nhau.
   - **Được có thẻ trong 8 giây đầu** (Sếp muốn). Thẻ trong hook không che hình ấn tượng nhất: **cảnh mở sạch** (hạng 1 `hook.yaml`, không thẻ); thẻ trong 8 giây đầu **chỉ từ giây 5-8**, ở cảnh sau lần chuyển cảnh đầu (Sếp chốt 2026-12-08; máy chặn, `config.yaml infocards.hook_from`). Luật "không trong 8 giây đầu" chỉ còn cho chú thích hình khó hiểu.
   - Không ghi nguồn hay loại hình trên thẻ (không Symbolbild, Fernsehbild, nhãn AI, credit; mục 1 và luật cứng 14).
   - Không đè phụ đề tiếng gốc: thẻ hiện cùng phụ đề thì bộ dựng đưa thẻ lên góc trên trái (như chú thích). Phụ đề đang hiện tên người nói thì không thêm thẻ nhân vật cùng lúc.
   - Thẻ không chồng tên chương; logo R vẫn ở góc phải trên, thẻ và thanh ở nửa trái / mép dưới nên không va logo.
   - **Mọi tên, ngày, con số trên thẻ và thanh phải có trong `facts.md`** (đã qua cổng kiểm sự thật, bản nguồn mới nhất); máy chặn số/tên không có trong `facts.md`, người chấm qc-chapter và qc-final nhận danh sách thẻ để soi đúng sự thật.
   - Bản dịch tiếng Việt của tập có mục dịch thẻ thông tin và thanh dòng thời gian (`ban_dich.py`).

## 8. Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09: "Nhìn xịn hơn hẳn. Đưa vào luật để từ giờ trở đi theo phong cách này"; áp từ E008, E001-E007 giữ nguyên; `config.yaml v59`, `plan_lint.v59_checks`)
Căn cứ và ảnh mẫu: `research/visual-v59-proto/proposal-qc.md` (3 vòng QC Opus 5.5) và `research/visual-v59-proto/frames/*.jpg`. Bộ dựng: `components/V59.tsx`, `components/Callout.tsx` (file chọn bật, băm cảnh tập cũ không đổi), cờ `episode.json cards59`.
1. **Hai cấp thẻ**:
   - **Cấp 2** (thẻ thông tin mục 7 + chú thích hình khó hiểu mục 6.6): IBM Plex Mono **38 px** (thay 32), đáy chữ ở **104 px** (thay 58), vạch nhấn xanh băng 3 px bên trái cho thẻ thông tin (chú thích hình không vạch), dải tối 0,74 → 0,55 → 0. Một dòng ≤ 70 ký tự. Hiện **3-6 giây** (thay 3-4): bỏ trống `dur` thì máy tính `2,0 + số ký tự / 15`, kẹp 3-6 s, tự co vào cuối cảnh; còn dưới 3 s là lỗi (dời thẻ sớm hơn hoặc đặt ở cảnh dài hơn).
   - **Cấp 1** (`HeroCard`, trường `hero` trên cảnh `edl.json`: `{"kicker", "head", "sub"?, "at"?, "dur"?, "pos": "bl"|"tl", "tone"?}`): dòng trên Mono 30 px xanh băng in hoa (ngày · giờ · nơi), dòng chính **Barlow Condensed 104 px** trắng in hoa (≤ 28 ký tự, một dòng), dòng phụ Plex Sans 36 px; vạch đứng 4 px, nền màn tối mờ dần (không hộp). Dưới trái mặc định, **trên trái** khi dưới trái chạm vật; không bao giờ góc phải trên (logo R). Hiện 3,5-6 s. Mọi tên, ngày, số qua cổng `facts.md` như thẻ thông tin.
2. **Thẻ hook bắt buộc mỗi tập**: cảnh mở vẫn sạch (Sếp chốt 2026-12-08); **lần chuyển cảnh đầu 5,0-6,5 s** (thu hẹp từ 5-8 s); thẻ Cấp 1 ở cảnh thứ hai bật từ **lần chuyển cảnh đầu + 0,3 s, chậm nhất 7,0 s**. Ngoài thẻ hook, tối đa 1 thẻ Cấp 1 mỗi 120 s (mốc năm / con số trọng đại), tối đa 4 mỗi tập; Cấp 1 tính 1 lớp trong trần 4 lớp chữ mỗi phút, không chồng phụ đề tiếng gốc, không chồng tên chương.
3. **Thanh dòng thời gian chương**: đáy ở **40 px** (thay 18), Mono **26 px** (thay 18), có màn tối đáy 170 px để đọc được trên nền sáng.
4. **Vùng an toàn**: 0-40 px đáy không có chữ nào (thanh điều khiển YouTube, ảnh chụp bị xén). Chủ thể sa bàn / minh họa (lớp PNG, vùng cấm) **cách đáy ≥ 180 px** để thanh chương + thẻ Cấp 2 không đè vật. Chữ không vào hộp logo R góc phải trên.
5. **Chú thích kỹ thuật thay chữ đặt tay và vòng tròn nét đứt** (từ E008 máy chặn cứng `illus.items` tag `"text"` và `circle` `dashed`):
   - `callouts` (trên `illus` hoặc trên cảnh sa bàn/ảnh/clip): điểm neo (chấm + vòng mảnh) trên chi tiết → **một đoạn chéo đúng 45°** (60-180 px mỗi trục) → **một đoạn ngang** 40-180 px → hộp nhãn nền tối mờ, vạch nhấn xanh băng ở cạnh đường dẫn chạm, Mono 32 in hoa (≤ 22 ký tự), dòng phụ Mono 24 (≤ 28 ký tự). Không mũi tên, không bo góc, không phát sáng. Tọa độ px khung 1920x1080: `{"ax", "ay", "ex", "ey", "lx", "text", "sub"?, "at"?, "until"?}`.
   - `brackets`: khung 4 góc chữ L ôm chi tiết (nét 3 px, cạnh L = 0,22 × cạnh ngắn, 16-44 px), tâm ngắm "+" tùy chọn: `{"x", "y", "w", "h", "at"?, "cross"?}`.
   - Mật độ: **≤ 2 chú thích cùng lúc, ≤ 3 mỗi cảnh** (`until` để tắt chú thích trước khi bật cái tiếp). Chú thích / khung góc là một phần minh họa, không tính trần thẻ.
6. **Không chữ đè vật (máy chặn)**: hộp chữ (chú thích, Cấp 1, Cấp 2, chú thích hình) có **0 điểm ảnh vật** (dung sai 0,5% diện tích hộp cho quầng alpha mờ). Vật = mặt nạ alpha > 32 từng điểm của lớp PNG chủ thể đặt đúng vị trí (không dùng hộp bao); ảnh nền phức tạp (ảnh thật, phông 9router) thì khai **`keepout`** trên cảnh `edl.json` (hộp `[x0, y0, x1, y1]` px hoặc `{"poly": [[x, y], ...]}`), GPT soi xác nhận. Đoạn ngang đường dẫn không chạm vật; đoạn chéo đi trong vật ≤ 120 px; hai hộp chữ hiện cùng lúc cách nhau **≥ 12 px**.
7. **Người soi (GPT 6.2 sol ảnh ghép; Neon High chương / bản cuối)**: chữ / thẻ / nhãn đè chủ thể, vòng tròn nét đứt hay khoanh thô, chữ sát đáy 40 px, chủ thể sát đáy làm thanh/thẻ đè vật, hai hộp chữ chạm nhau = **LỖI NẶNG v5.9, bắt buộc SỬA** (không được ĐẠT kèm ghi chú).

## Ví dụ: video Laika 2:13 có 5 thẻ
Bản thử trước luật mục 6: nay chỉ giữ một trong hai dấu (X đỏ hoặc FALSCH), chọn dấu cho cú lật.
| Hồi | Thẻ |
|---|---|
| Mở đầu | LAIKA: "45 Jahre später" |
| Chuẩn bị | "Rückkehr: nicht vorgesehen" + dấu X đỏ |
| Cao trào | Nhiệt kế vượt 40 °C (điện tim chuyển thành âm thanh) |
| Cú lật | "1 Woche" bị đóng dấu FALSCH → "5-7 Stunden" |
| Kết | 2.570 Erdumrundungen (dòng phụ: 162 Tage) |
