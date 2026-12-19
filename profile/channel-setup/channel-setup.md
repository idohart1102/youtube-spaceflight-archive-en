# Hồ sơ kênh YouTube — Spaceflight Archive (EN) · v3 (Sếp đã chốt logo, banner, handle)

- **Trạng thái:** v3, 19/12/2026. Sếp đã chốt **logo PA2**, **banner PA2** và handle **@TheSpaceflightArchive** (dự phòng @SpaceflightArchiveHQ). Chưa thao tác gì trên YouTube / YouTube Studio.
- **Sửa v3 (19/12/2026):** làm đậm đường quỹ đạo và chấm vệ tinh của logo PA2 để đọc được ở 48 px và trên cảnh sáng; dựng lại watermark từ PA2; thay logo trong video `profile/brand/logo-sa/sa-bug-256.png` bằng bug 256 PA2; chuyển PA1 vào `assets/archive-pa1/` (mục 14). @SpaceflightArchive **không phải kênh của Sếp**.
- **Sửa ngày 19/12/2026 theo lệnh Sếp:** bỏ hẳn ý "audio" khỏi bộ nhận diện. Kênh là **kênh phim tài liệu lịch sử bay vũ trụ**, không phải kênh âm thanh. Logo, banner, watermark, slogan, mô tả, từ khóa, playlist và trailer đã làm lại; bản v1 (sóng âm, "The Actual Mission Audio") đã gỡ khỏi thư mục, xem lại trong lịch sử Git (commit e7fc768).
- **Số liệu gốc:** `research.md` (vidIQ, 2026-12-19). **Ảnh:** `assets/` (bản gốc) và `assets/previews/` (bản thu nhỏ, bản thử trên khung hình). Script dựng ảnh: `tools/make_brand.py`.
- **Quy ước:** mọi chữ tiếng Anh có bản dịch tiếng Việt ngay dưới, đánh dấu *VI:*.
- **Luật kênh đã đối chiếu:** không nhắc tên kênh trong lời đọc (v1.6.1) và trong metadata video (`meta_rules.yaml` cấm `channel_names`); không logo, phông hay màu nhận diện của NASA; không link web trong mô tả; minh bạch AI ở mục `Transparency`; CC-BY ghi thuần chữ, không URL.

---

## 0. Tóm tắt đề xuất

| Hạng mục | Đã chốt / đề xuất | Dự phòng |
|---|---|---|
| Tên hiển thị | **Spaceflight Archive** | Spaceflight Dossier · Spaceflight Casebook · Spaceflight Chronicles |
| Handle | **@TheSpaceflightArchive** (Sếp chốt) | @SpaceflightArchiveHQ (Sếp chốt làm dự phòng) |
| Slogan | **SPACEFLIGHT HISTORY DOCUMENTARIES** | The True Stories Behind the Missions · Every Mission Leaves a Paper Trail |
| 3 từ khóa chính | **NASA history** · **space disaster** · **NASA documentary** | phụ: spaceflight history, Apollo documentary, space shuttle documentary |
| Logo | **PA2 "quỹ đạo phóng" (Sếp chốt)**: SA trắng, đường quỹ đạo hổ phách nét đậm, chấm vệ tinh trắng | PA1 "khung ngắm" đã lưu trữ (mục 14) |
| Banner | **PA2 tự dựng kiểu điện ảnh (Sếp chốt)**: rìa Trái Đất lúc bình minh, khung chữ ở giữa | PA1 ảnh NASA sts061-73-040 đã lưu trữ (mục 14) |
| Danh mục | **Science & Technology** | Education |
| Cảnh báo | Handle **@SpaceflightArchive đã có chủ và không phải của Sếp**; 1 kênh khác trùng tên hiển thị (5 sub) | Dùng @TheSpaceflightArchive |

---

## 1. Tên kênh và handle

### 1.1 Tên chính
**Spaceflight Archive**

*VI:* Kho Lưu Trữ Bay Vũ Trụ.

- Ưu: đúng hồ sơ `studio-profile.yaml`, gắn với bộ áo `spaceflight_archive`; E002 đã vào kho dưới tên này. Chữ "Archive" khớp kênh phim tài liệu dựng từ tư liệu lưu trữ thật (sàn ≥ 75%).
- Rủi ro: tên hiển thị YouTube **không độc quyền**. Đã có 2 kênh cùng tên (đều rất nhỏ, xem `research.md` mục 6). Kiểu tên "… Archive / … Files" đang đông kênh mới từ quý 4/2026; logo + banner + slogan là thứ tách mình ra.

### 1.2 Handle

| Thứ tự | Handle | Kết quả kiểm (2026-12-19) | Mức chắc chắn còn trống |
|---|---|---|---|
| **Chốt** | **@TheSpaceflightArchive** | youtube.com/@TheSpaceflightArchive → 404 | trung bình–cao |
| Dự phòng (chốt) | @SpaceflightArchiveHQ | 404 | trung bình–cao |
| (bỏ) | @SpaceflightArchiveTV | 404 | không dùng |
| ✗ | @SpaceflightArchive | **200 – đã có chủ** (UCdUs6SArwBbsfRlvpI4FIKg, 0 video), **không phải kênh của Sếp** | đã dùng |
| ✗ | @SpaceflightArchives | 200 – kênh "Space flight archives" | đã dùng |

Lý do chọn: đọc lên giống hệt tên kênh ("the spaceflight archive"), không thêm đuôi lạ. Tránh @SpaceflightArchiveFiles (dễ nhầm kênh "Spaceflight Files") và @SpaceflightArchiveEN (đuôi ngôn ngữ thừa với khán giả Mỹ).

**Mức chắc chắn:** 404 = hiện không có kênh công khai nào dùng handle. Không loại trừ handle bị YouTube giữ chỗ/khóa. Ô chọn handle trong YouTube Studio là phép thử cuối.

### 1.3 Quyết định của Sếp (19/12/2026)
Kênh UCdUs6SArwBbsfRlvpI4FIKg (tên "Spaceflight Archive", handle @SpaceflightArchive, mở 27/3/2025, 0 video) **không phải kênh của Sếp**. Kênh EN dùng handle **@TheSpaceflightArchive**; nếu ô handle trong YouTube Studio báo đã bị giữ thì dùng **@SpaceflightArchiveHQ**. Bỏ phương án @SpaceflightArchiveTV.

### 1.4 Tên dự phòng kiểu phim tài liệu (bỏ các tên mang nghĩa âm thanh của bản v1)

| Tên | Handle | Trùng tên (vidIQ `youtube_search`, 19/12) | Ý nghĩa / lý do |
|---|---|---|---|
| **Spaceflight Dossier** | @SpaceflightDossier (404) | không thấy kênh nào cùng tên | "Dossier" = hồ sơ điều tra; hợp kiểu kể chuyện điều tra sự cố, ít đụng hàng nhất |
| **Spaceflight Casebook** | @SpaceflightCasebook (404) | chưa tra vidIQ | "Casebook" = sổ ghi các vụ việc; hợp loạt thảm họa/giải cứu |
| **Spaceflight Chronicles** | @SpaceflightChronicles (404) | có "Space Chronicles" (4 sub), "Space Chronicles US" (67 sub), "Mars Chronicles" (6,8K sub) | Dễ hiểu nhất nhưng chữ "Chronicles" đã đông |

*VI (tên):* Hồ Sơ Bay Vũ Trụ · Sổ Vụ Việc Bay Vũ Trụ · Biên Niên Bay Vũ Trụ.

Đổi tên kênh thì phải sửa `studio-profile.yaml` (`channel_name`, `forbidden_channel_names`, `cta_brand`) và `meta_rules.yaml` (`channel_names`); việc này ngoài phạm vi bản nháp.

---

## 2. Slogan (thay "THE ACTUAL MISSION AUDIO")

| # | Slogan (EN) | *VI* | Nhận xét |
|---|---|---|---|
| 1 | **Spaceflight History Documentaries** — **khuyên dùng** | Phim tài liệu lịch sử bay vũ trụ | Người lạ hiểu kênh làm gì trong 1 giây; gần cụm tìm kiếm "space history documentary" và "spaceflight history"; trung tính, hợp mọi tập (thảm họa, giải cứu, kỹ thuật) |
| 2 | The True Stories Behind the Missions | Những câu chuyện có thật đằng sau các sứ mệnh | Gợi tò mò, giọng phim tài liệu; nhưng không nói rõ là vũ trụ nếu đứng một mình |
| 3 | Every Mission Leaves a Paper Trail | Mỗi sứ mệnh đều để lại dấu vết hồ sơ | Khớp chữ ký cuối video trong `studio-profile.yaml` (`cta_brand.signature`), giàu cảm xúc; hợp làm câu kết trailer hơn là slogan banner |

Banner dùng slogan 1, dòng phụ:

```text
Archive film · Mission records · The decisions behind every flight
```

*VI:* Phim lưu trữ · Hồ sơ sứ mệnh · Những quyết định đằng sau mỗi chuyến bay

---

## 3. Mô tả kênh (SEO, 986 ký tự, không link)

```text
Spaceflight history documentaries built from NASA archive film, mission records and the decisions behind each flight. This channel tells NASA history one mission at a time: who made the call, what the engineers knew, and what happened next.

Every NASA documentary here follows one mission from drawing board to moment of truth: Apollo, Skylab, the Space Shuttle, Hubble and the rest of NASA history. We cover space disasters, near misses and rescues in orbit, with the engineering explained in plain English.

Most space disaster stories are told with stock animation. Here, every NASA documentary starts with the archive. Quotes match the original transcripts, film and photos are public domain from NASA and the National Archives, and sources are listed under every video.

If you want NASA history without the hype, a NASA documentary built on real evidence, or a space disaster explained step by step, subscribe and open the archive.

Independent channel, not affiliated with NASA.
```

*VI:* Phim tài liệu lịch sử bay vũ trụ dựng từ phim lưu trữ của NASA, hồ sơ sứ mệnh và những quyết định đằng sau từng chuyến bay. Kênh này kể lịch sử NASA từng sứ mệnh một: ai ra quyết định, các kỹ sư đã biết gì, và chuyện gì xảy ra tiếp theo.

Mỗi phim tài liệu NASA ở đây theo một sứ mệnh từ bàn vẽ tới khoảnh khắc quyết định: Apollo, Skylab, Tàu con thoi, Hubble và phần còn lại của lịch sử NASA. Kênh kể về các thảm họa vũ trụ, những lần suýt chết và các cuộc giải cứu trên quỹ đạo, phần kỹ thuật được giải thích bằng tiếng Anh dễ hiểu.

Phần lớn chuyện thảm họa vũ trụ được kể bằng hoạt hình dựng sẵn. Ở đây, mỗi phim tài liệu NASA bắt đầu từ kho lưu trữ. Lời trích khớp bản ghi gốc, phim và ảnh là tư liệu công cộng của NASA và Cục Lưu trữ Quốc gia Mỹ, và nguồn được ghi dưới mỗi video.

Nếu bạn muốn lịch sử NASA không thổi phồng, một phim tài liệu NASA dựa trên bằng chứng thật, hay một thảm họa vũ trụ được giải thích từng bước, hãy đăng ký và mở kho lưu trữ.

Kênh độc lập, không liên kết với NASA.

### Bảng đếm từ khóa (đếm bằng script, không phân biệt hoa thường)

| Từ khóa chính (vidIQ) | Số lần | Vị trí |
|---|---:|---|
| NASA history | **3** | đoạn 1, đoạn 2, đoạn 4 |
| NASA documentary | **3** | đoạn 2, đoạn 3, đoạn 4 |
| space disaster (gồm "space disasters") | **3** | đoạn 2, đoạn 3, đoạn 4 |
| Phụ: spaceflight history / Apollo / Space Shuttle | 1 mỗi từ | đoạn 1, 2 |

- Độ dài: **986 / 1000** ký tự. Không URL, email hay "www". Không còn chữ "audio" hay "tape".
- 150 ký tự đầu (phần hiện trong kết quả tìm kiếm) mở bằng "Spaceflight history documentaries" = đúng slogan và thể loại.

---

## 4. Từ khóa kênh (Channel keywords, 420/500 ký tự theo cách YouTube đếm)

```text
NASA history, space disaster, NASA documentary, space disasters, spaceflight history, space history documentary, Apollo documentary, space shuttle documentary, spaceflight documentary, NASA archive footage, Apollo program, Apollo missions, Skylab, Hubble Space Telescope, space shuttle, space race, space documentary, moon landing, Challenger disaster, Columbia disaster, space rescue, NASA missions
```

*VI:* lịch sử NASA, thảm họa vũ trụ, phim tài liệu NASA, các thảm họa vũ trụ, lịch sử bay vũ trụ, phim tài liệu lịch sử vũ trụ, phim tài liệu Apollo, phim tài liệu tàu con thoi, phim tài liệu bay vũ trụ, phim lưu trữ NASA, chương trình Apollo, các sứ mệnh Apollo, Skylab, Kính viễn vọng Hubble, tàu con thoi, cuộc đua vào vũ trụ, phim tài liệu vũ trụ, đổ bộ Mặt Trăng, thảm họa Challenger, thảm họa Columbia, giải cứu vũ trụ, các sứ mệnh NASA.

- 22 cụm · 399 ký tự nối bằng dấu phẩy · **420 ký tự** khi YouTube bọc ngoặc kép cụm có khoảng trắng → dưới trần 500.
- Đã bỏ các cụm mission audio / mission control audio / Apollo mission audio / original NASA audio của bản v1. Không đưa tên kênh đối thủ vào từ khóa.

---

## 5. Logo "SA" — Sếp chốt PA2 "quỹ đạo phóng" (19/12/2026)

Bộ logo có 3 file: avatar 800×800 (nền xanh đêm, YouTube tự cắt tròn), logo bug nền trong suốt **256 px** và **512 px** để chèn góc trên bên phải video. Bản bug có viền tối + bóng mờ nên đọc được trên cả cảnh sáng lẫn tối. Chữ duy nhất là **SA** (viết tắt tên kênh). Font Barlow Condensed ExtraBold (SIL OFL). Màu theo `thumb_brand` của kênh: trắng, hổ phách #FF9F1C, nền xanh đêm #0B1220. Không dùng logo, phông hay màu nhận diện của NASA (không meatball đỏ–xanh, không chữ "worm"). Không có sóng âm hay biểu tượng âm thanh.

| Hạng mục | PA2 — **Sếp chốt** |
|---|---|
| Ý tưởng | **Quỹ đạo phóng**: SA trắng, đường quỹ đạo hổ phách từ dưới trái vòng lên bên phải chữ A, kết thúc bằng chấm vệ tinh trắng |
| Avatar 800 | `assets/logo-pa2-avatar-800.png` |
| Bug 256 / 512 | `assets/logo-pa2-bug-256.png`, `assets/logo-pa2-bug-512.png` |
| Sửa v3 | Nét quỹ đạo dày gấp ~2 lần (6% cạnh avatar, 8% cạnh bug; thon dần từ 55% lên 100%); chấm vệ tinh to hơn (bán kính 6,8% / 8,8%); khoét khe hở quanh nét và chấm để không dính vào chữ; dời chữ SA sang trái để đường quỹ đạo đi bên phải chữ A, không cắt qua chữ; chấm nằm trong vòng cắt tròn của avatar |
| Ở 98 / 48 / 24 px | SA rõ ở mọi cỡ; đường quỹ đạo và chấm còn thấy rõ ở 48 px, còn nhận ra ở 32 px |
| Trên video (88 px, đậm 80%) | Đường hổ phách + viền tối đọc được trên cả nền trắng phòng sạch lẫn nền đen vũ trụ |
| Logo trong video | Đã chép `logo-pa2-bug-256.png` đè lên `profile/brand/logo-sa/sa-bug-256.png` (bộ áo `spaceflight_archive` chỉ dùng cỡ 256) |

**Previews:**
- Avatar cắt tròn 176 / 98 / 48 / 32 / 24 px (PA2 ở hàng trên, PA1 lưu trữ ở hàng dưới để so): `assets/previews/logo-avatar-sizes-light.png`, `assets/previews/logo-avatar-sizes-dark.png`.
- Logo bug đặt đúng thông số bộ áo (`core/remotion/src/skins.extra.ts`: cỡ 88 px, cách phải 52, cách trên 44, đậm 80%) lên 2 khung hình 1920×1080, kèm ô phóng to 2× góc trên bên phải:
  - khung tối: `assets/previews/logo-pa2-bug-on-dark-1920.jpg` (ảnh NASA **sts061-73-040**, Hubble trước khi được Endeavour bắt về, STS-61, 12/1993, public domain);
  - khung sáng: `assets/previews/logo-pa2-bug-on-bright-1920.jpg` (ảnh NASA/MSFC **8552025**, lắp ráp Hubble trong phòng sạch Lockheed, 1985, public domain).
  - Hai ảnh lấy từ tư liệu đã khai giấy phép của E002 (`footage.yaml`, workspace crinoid), chỉ đọc.

**Kiểm logo trong video (19/12/2026, không render nặng):**
- `check_cutout.py` ĐẠT cho `sa-bug-256.png`, `logo-pa2-bug-512.png`, `watermark-150.png`.
- Bộ áo `spaceflight_archive` trỏ đúng `brand/logo-sa/sa-bug-256.png` (cỡ 88), `render._skin_logo_bytes` đọc đúng file mới. Đổi file này làm mất cache render của bộ áo, đúng thiết kế.
- `core/tests/test_contact_sheet_logo.py`: 6 ĐẠT, 1 TRƯỢT. Ca trượt ("E001 trước E002 không logo") trượt y hệt với logo placeholder cũ. Ca này viết theo luật kênh Đức; kênh EN bật logo từ E001, nên không liên quan logo mới.

## 6. Banner (2560×1440, vùng an toàn 1546×423 ở giữa) — Sếp chốt PA2 (19/12/2026)

| Hạng mục | PA2 — **Sếp chốt** |
|---|---|
| File | `assets/banner-pa2-2560x1440.jpg` |
| Nền | **Tự dựng 100% bằng code** kiểu điện ảnh: rìa Trái Đất ban đêm lúc bình minh, quầng sáng mặt trời, nền sao, hạt phim, hai dải đen letterbox, 4 góc khung xanh băng quanh chữ |
| Chữ | Ba dòng căn giữa |
| Rủi ro bản quyền | 0 (không dùng ảnh ngoài) |
| Vì sao | Sạch, chữ to dễ đọc nhất, hợp mọi chủ đề, không gắn với một tập cụ thể |

**Previews:** `assets/previews/banner-pa2-zones.png` (khung vàng = vùng máy tính 2560×423, khung xanh lá = vùng an toàn/điện thoại 1546×423), `assets/previews/banner-pa2-desktop-view.png`, `assets/previews/banner-pa2-mobile-view.png`.

### Chữ trên banner

```text
SPACEFLIGHT ARCHIVE
SPACEFLIGHT HISTORY DOCUMENTARIES
Archive film · Mission records · The decisions behind every flight
```

*VI:*
KHO LƯU TRỮ BAY VŨ TRỤ
PHIM TÀI LIỆU LỊCH SỬ BAY VŨ TRỤ
Phim lưu trữ · Hồ sơ sứ mệnh · Những quyết định đằng sau mỗi chuyến bay

---

## 7. Watermark (150×150 PNG nền trong)

- File: `assets/watermark-150.png`, dựng lại từ logo PA2 bản v3 (SA trắng, quỹ đạo hổ phách nét đậm, chấm vệ tinh trắng, viền tối + bóng mờ). Xem trên nền tối và sáng: `assets/previews/watermark-on-dark-and-light.png`.
- **Thời điểm hiển thị đề xuất: "End of video".** Video đã đóng sẵn logo góc phải trên (bộ áo `spaceflight_archive`), watermark YouTube nằm góc phải dưới nên bật suốt video sẽ thành hai logo cùng lúc.

---

## 8. Danh sách phát (playlist)

Đặt theo loạt đang có: E001 Apollo 12 bị sét đánh, E002 gương Hubble + STS-61, E003 cứu Skylab (đang dừng theo lệnh Sếp; playlist tạo sẵn, chỉ thêm video khi tập được đăng).

| # | Tên playlist | Mô tả SEO ngắn | Tập |
|---|---|---|---|
| 1 | **Apollo Documentaries: Inside the Missions** | `Apollo documentaries built from NASA archive film and mission records: the launches, the emergencies and the decisions made in seconds. NASA history from Apollo 1 to Apollo 17, one mission at a time.` | E001 |
| 2 | **Saved in Orbit: Space Rescue Missions** | `The missions NASA almost lost and the crews who saved them in orbit. From Skylab to the Hubble repair on STS-61, every NASA documentary in this playlist follows one rescue from the first warning to the last spacewalk.` | E002, E003 |
| 3 | **Space Disasters and Near Misses, Explained** | `Space disasters and near misses explained step by step, with NASA archive film, mission records and 3D models. What went wrong, who made the call, and what NASA changed afterwards.` | E001, E002, E003 |
| 4 | **Space Shuttle Documentaries** | `Space Shuttle documentaries from the archive: launches, repairs in orbit and the decisions behind 30 years of shuttle flights. NASA history from STS-1 to STS-135.` | E002 |
| 5 | **All NASA History Documentaries** | `Every NASA history documentary on this channel, newest first. Public-domain archive film, mission records and the engineering behind each flight.` | tất cả |

*VI (tên và mô tả):*
1. **Phim Tài Liệu Apollo: Bên Trong Các Sứ Mệnh** — Phim tài liệu Apollo dựng từ phim lưu trữ và hồ sơ sứ mệnh của NASA: các lần phóng, các tình huống khẩn cấp và những quyết định đưa ra trong vài giây. Lịch sử NASA từ Apollo 1 tới Apollo 17, từng sứ mệnh một.
2. **Được Cứu Trên Quỹ Đạo: Các Sứ Mệnh Giải Cứu** — Những sứ mệnh NASA suýt mất và các phi hành đoàn đã cứu chúng trên quỹ đạo. Từ Skylab tới chuyến sửa Hubble STS-61, mỗi phim tài liệu NASA trong danh sách này theo một cuộc giải cứu từ cảnh báo đầu tiên tới lần đi bộ ngoài không gian cuối cùng.
3. **Thảm Họa và Suýt Thảm Họa Vũ Trụ, Giải Thích Rõ** — Thảm họa vũ trụ và những lần suýt xảy ra được giải thích từng bước, với phim lưu trữ NASA, hồ sơ sứ mệnh và mô hình 3D. Điều gì đã hỏng, ai ra quyết định, và NASA đã thay đổi gì sau đó.
4. **Phim Tài Liệu Tàu Con Thoi** — Phim tài liệu tàu con thoi từ kho lưu trữ: các lần phóng, sửa chữa trên quỹ đạo và những quyết định đằng sau 30 năm bay tàu con thoi. Lịch sử NASA từ STS-1 tới STS-135.
5. **Toàn Bộ Phim Tài Liệu Lịch Sử NASA** — Mọi phim tài liệu lịch sử NASA trên kênh, mới nhất trước. Phim lưu trữ công cộng, hồ sơ sứ mệnh và phần kỹ thuật đằng sau mỗi chuyến bay.

Ghi chú: playlist 4 chỉ có 1 tập (E002) lúc ra mắt; có thể để riêng tư tới khi có ≥ 3 tập Shuttle. Playlist 2 nhắc Skylab chỉ đúng khi E003 được đăng. Tên playlist chứa từ khóa vidIQ: Apollo documentary, space disasters, space shuttle documentary, NASA history.

---

## 9. Kịch bản trailer kênh (≈ 52 giây, giọng Brian)

- **Giọng:** Brian (`nPczCjzI2devNBz1zQrb`, KingCong TTS `elevenlabs`/`eleven_multilingual_v2`, stability 0.45, similarity 0.80, style 0.15, speed 0.99), ~155 WPM.
- **Luật:** không nhắc tên kênh trong lời đọc; không nhãn AI trên hình/lời; không xin sub thô.
- **Mở bằng hình và sự kiện**, không lấy băng âm thanh làm trọng tâm. Tiếng gốc của phim lưu trữ (tiếng động cơ lúc phóng) chỉ làm nền nhỏ dưới lời dẫn.
- **Hình:** 100% phim/ảnh lưu trữ NASA public domain (phim phóng Apollo 12 ngày 14/11/1969 vào mây mưa, phòng điều khiển MOCR, Hubble trong khoang Endeavour STS-61, Skylab trên quỹ đạo 1973), có thể chèn 1 mô hình 3D kỹ thuật; 0% SVG. Mã từng cảnh chọn ở bước tư liệu (`footage.yaml`).

| Thời gian | Hình | Lời (Brian) |
|---|---|---|
| 0:00–0:06 | Phim lưu trữ: Saturn V của Apollo 12 rời bệ, lao vào tầng mây xám (tiếng động cơ gốc rất nhỏ) | "November 14, 1969. Apollo 12 lifts off into a storm." |
| 0:06–0:13 | Phim lưu trữ: tên lửa khuất trong mây; cắt ảnh bảng điều khiển khoang chỉ huy | "Thirty-six seconds later, lightning hits the rocket. Then it hits again. Warning lights fill the panel." |
| 0:13–0:21 | Phim lưu trữ phòng MOCR, các kiểm soát viên bên bàn điều khiển | "In Mission Control, one flight controller remembers a switch almost nobody knew. One call saves the mission." |
| 0:21–0:33 | Dựng nhanh: phim lưu trữ, trang hồ sơ sứ mệnh có chuyển động máy chậm, mô hình 3D kỹ thuật | "This is spaceflight history, told from the archive. The original film. The mission records. And the decisions made in seconds, on the ground and in orbit." |
| 0:33–0:45 | Hubble trong khoang tàu (STS-61); Skylab trên quỹ đạo với tấm che tạm | "A telescope launched with a flaw thinner than a human hair. A space station that tore off its own sunshield on the way up. And the people who refused to give up on them." |
| 0:45–0:52 | Ảnh lưu trữ chậm dần; màn cuối logo + thẻ đăng ký, nhạc lắng | "Every mission leaves a paper trail. Subscribe, and follow the next one." |

*VI:*
| Thời gian | Lời dịch |
|---|---|
| 0:00–0:06 | "Ngày 14 tháng 11 năm 1969. Apollo 12 cất cánh vào giữa cơn bão." |
| 0:06–0:13 | "Ba mươi sáu giây sau, sét đánh trúng tên lửa. Rồi đánh thêm lần nữa. Đèn cảnh báo sáng kín bảng điều khiển." |
| 0:13–0:21 | "Ở Trung tâm Điều khiển, một kiểm soát viên bay nhớ ra một công tắc gần như không ai biết. Một quyết định cứu cả sứ mệnh." |
| 0:21–0:33 | "Đây là lịch sử bay vũ trụ, kể từ kho lưu trữ. Phim gốc. Hồ sơ sứ mệnh. Và những quyết định đưa ra trong vài giây, dưới mặt đất và trên quỹ đạo." |
| 0:33–0:45 | "Một kính viễn vọng được phóng lên với lỗi mỏng hơn sợi tóc. Một trạm vũ trụ tự xé mất tấm che nắng trên đường lên quỹ đạo. Và những con người không chịu bỏ cuộc." |
| 0:45–0:52 | "Mỗi sứ mệnh đều để lại dấu vết hồ sơ. Hãy đăng ký, và theo dõi sứ mệnh tiếp theo." |

Kiểm sự thật: Apollo 12 phóng 14/11/1969 trong thời tiết mưa mây; bị sét đánh lúc T+36,5 s và T+52 s; John Aaron (EECOM) đề xuất "SCE to AUX", Alan Bean gạt công tắc. Lỗi gương Hubble ≈ 2,2 micromet, khoảng 1/50 sợi tóc (khớp E002). Skylab mất tấm chắn thiên thạch/che nhiệt khi phóng 14/5/1973 (trailer chỉ nhắc một câu, không đụng file E003). Lời đọc ≈ 112 từ ≈ 44 giây + khoảng nghỉ ≈ 52 giây.

---

## 10. Cài đặt mặc định khi đăng (Upload defaults và cài đặt kênh)

| Ô trong YouTube Studio (EN) | *VI* | Giá trị đề xuất | Lý do |
|---|---|---|---|
| Video language | Ngôn ngữ video | **English** | Kênh tiếng Anh, khán giả US/UK/CA/AU |
| Title and description language | Ngôn ngữ tiêu đề và mô tả | **English** | — |
| Caption certification | Chứng nhận phụ đề | This content has never aired on television in the U.S. | Video chưa phát trên TV Mỹ |
| Category | Danh mục | **Science & Technology** (dự phòng: Education) | Khán giả kênh vũ trụ lớn (Scott Manley, Everyday Astronaut) nằm ở nhóm khoa học–công nghệ; nội dung giải thích kỹ thuật nhân–quả. Education cũng hợp (phim tài liệu lịch sử) nhưng rộng hơn, lẫn nội dung bài giảng. Danh mục ảnh hưởng đề xuất rất ít, quan trọng là giữ cố định cho mọi video |
| Audience | Đối tượng người xem | **No, it's not made for kids** (cả cấp kênh: Settings → Channel → Advanced settings → "No, set this channel as not made for kids") | Phim tài liệu cho người lớn, có nội dung tai nạn; bật "made for kids" sẽ tắt bình luận, thẻ cuối, chuông thông báo |
| Age restriction | Giới hạn độ tuổi | No | Không có hình ảnh bạo lực/đẫm máu (kênh cấm "tragedy porn") |
| Altered or synthetic content | Nội dung đã chỉnh sửa hoặc tổng hợp | **Theo từng tập (quy tắc dưới)** | YouTube yêu cầu khai khi nội dung thực tế có thể bị nhầm là thật |
| Paid promotion | Quảng bá có trả phí | No (trừ khi có tài trợ) | — |
| License | Giấy phép | **Standard YouTube License** | Lời dẫn, kịch bản, mô hình 3D là của kênh; CC-BY sẽ cho người khác dùng lại nguyên video. Tư liệu NASA vẫn là public domain, không đổi |
| Distribution | Phân phối | Everywhere | — |
| Allow embedding | Cho phép nhúng | Yes | Tăng lượt xem ngoài YouTube (forum, blog lịch sử vũ trụ) |
| Publish to Subscriptions feed and notify subscribers | Đăng lên feed và báo người đăng ký | Yes | — |
| Shorts remixing | Phối lại Shorts | Allow video and audio remixing | Remix giúp phát hiện kênh; tư liệu NASA vốn public domain |
| Comments | Bình luận | **On — Hold potentially inappropriate comments for review** | Mặc định an toàn; kênh cần bình luận cho câu hỏi bình chọn ở CTA ("SCE to AUX, or abort?") |
| Sort by | Sắp xếp bình luận | Top | — |
| Show how many viewers like this video | Hiện số lượt thích | Yes | — |
| Automatic chapters | Chương tự động | Off (kênh tự viết chương trong mô tả) | Chương tay khớp `[BEAT_XX]` chính xác hơn |
| Featured places / Automatic concepts | Địa điểm nổi bật / Khái niệm tự động | On | Vô hại, có thể tăng hiển thị |
| Visibility at upload | Chế độ hiển thị khi tải lên | Private → Schedule | Kiểm lại trước khi công khai |
| Recording date / location | Ngày, nơi quay | Bỏ trống | Phim lưu trữ, không có ngày quay chung |
| Description (default) | Mô tả mặc định | Dán khung mục 11 | — |
| Tags (default) | Thẻ mặc định | `NASA history, space disaster, NASA documentary, spaceflight history, space history documentary` | Thẻ chung; mỗi tập thêm thẻ riêng |

### Quy tắc khai "Altered or synthetic content"

YouTube yêu cầu khai khi video có nội dung **thực tế** có thể bị nhầm là thật: làm người thật nói/làm điều họ không làm, chỉnh sửa cảnh quay sự kiện thật, hoặc tạo cảnh trông như thật. Giọng đọc tổng hợp không giả giọng người thật, chỉnh màu/phục chế phim, và mô hình 3D rõ là minh họa **không** bắt buộc khai.

| Tình huống trong tập | Khai? |
|---|---|
| Chỉ có phim/ảnh/tiếng gốc NASA thật + giọng Brian + mô hình 3D kỹ thuật rõ là mô hình | **No** |
| Có ảnh nền/background plate AI trông như ảnh chụp thật của nơi chốn, sự kiện thật (ví dụ E002 có "background plates created with AI tools") | **Yes** (khuyên bật) |
| Giả giọng hoặc dựng hình người thật (phi hành gia, kiểm soát viên) | **Yes** bắt buộc. Kênh không làm việc này |

Khi phân vân thì bật: nhãn chỉ hiện trong phần mô tả mở rộng với chủ đề thường, còn không khai khi bắt buộc có thể bị YouTube tự gắn nhãn hoặc phạt. Mục `Transparency` trong mô tả luôn ghi đủ, bất kể ô này bật hay tắt.

### Cài đặt cấp kênh khác
- **Country of residence:** Sếp chọn theo tài khoản AdSense (ảnh hưởng kiếm tiền; không đoán thay).
- **Content ID:** không claim chéo giữa kênh DE ↔ EN (luật cứng 2).
- **Channel keywords:** mục 4. **Channel description:** mục 3.

---

## 11. Mẫu mô tả video (khớp `profile/templates/episode/goi-dang/metadata.md` và `meta_rules.yaml`)

Luật mẫu: không link web; không tên kênh; 3 từ khóa chính **của tập** (lấy từ vidIQ ở bước đóng gói), mỗi từ ≥ 3 lần, từ khóa 1 nằm trong 150 ký tự đầu; đủ 4 mục bắt buộc `Chapters`, `Sources`, `Visual and Audio Material`, `Transparency`; tránh từ cấm trong `meta_rules.yaml` (ví dụ "real footage", "shocking").

### 11.1 Khung

```text
[Date and place]: [one concrete moment with KW1, in the first 150 characters]. [The central question, under 18 words?]

[Paragraph 2: how this documentary traces the story, with KW1 + KW2, NASA archive film, mission records, 3D technical models.]

[Paragraph 3: the turning point and stakes, with KW2 + KW3. Do not give away the answer.]

[KANAL]

Chapters
0:00 [Cold open title]
[m:ss] [Chapter title]
[m:ss] [Chapter title]

Sources
[Agency, document title, ID, date] (Public Domain)

Quotes
[Name, role, source, date] · [Name, role, source, date]

Visual and Audio Material
[Only if the episode uses it] Original mission audio: NASA, [mission] air-to-ground recordings, [date] (Public Domain).
Archival film and photographs: NASA / NARA, [IDs] (Public Domain).
[CC BY items: Author, Title, license name, modified if edited. Text only, no URL.]
Music: YouTube Audio Library (Attribution not required).

Transparency
Archival film, photographs and NASA mission audio are authentic historical records, not AI-generated. This video uses a synthetic AI-generated voice for narration. [Selected 3D technical models / background plates] were created with AI tools solely for visual clarity. Historical facts and mission timelines are checked against NASA records. Independent production, not affiliated with or endorsed by NASA.

#[Mission] #NASA #SpaceHistory
```

*VI (khung):*
[Ngày và nơi]: [một khoảnh khắc cụ thể có từ khóa 1, trong 150 ký tự đầu]. [Câu hỏi trung tâm, dưới 18 từ?]
[Đoạn 2: phim lần theo câu chuyện thế nào, có từ khóa 1 + 2, phim lưu trữ NASA, hồ sơ sứ mệnh, mô hình 3D kỹ thuật.]
[Đoạn 3: bước ngoặt và cái giá phải trả, có từ khóa 2 + 3. Không tiết lộ đáp án.]
[KÊNH]
Chương · Nguồn · Lời trích · Tư liệu hình và tiếng: "[Chỉ khi tập có dùng] Tiếng gốc sứ mệnh: NASA, bản ghi tàu–mặt đất của [sứ mệnh], [ngày] (Public Domain). Phim và ảnh lưu trữ: NASA / NARA, [mã] (Public Domain). [Mục CC BY: tác giả, tên, giấy phép, ghi 'modified' nếu có sửa; chỉ chữ, không URL.] Nhạc: YouTube Audio Library (không cần ghi công)."
Minh bạch: "Phim, ảnh lưu trữ và băng sứ mệnh NASA là tư liệu lịch sử xác thực, không do AI tạo. Video dùng giọng đọc tổng hợp do AI tạo để dẫn chuyện. [Một số mô hình kỹ thuật 3D / ảnh nền] được tạo bằng công cụ AI chỉ để minh họa cho rõ. Sự kiện và mốc thời gian được đối chiếu với hồ sơ NASA. Sản xuất độc lập, không liên kết hay được NASA bảo trợ."

### 11.2 Khối `[KANAL]` của kênh (gắn lúc đăng)

```text
Every NASA documentary on this channel is built from the archive: original film, mission records and the decisions behind each flight. New NASA history documentaries follow one mission at a time. If you like a NASA documentary that shows its sources, subscribe for the next mission.
```

*VI:* Mỗi phim tài liệu NASA trên kênh này đều dựng từ kho lưu trữ: phim gốc, hồ sơ sứ mệnh và những quyết định đằng sau từng chuyến bay. Các phim tài liệu lịch sử NASA mới đi theo từng sứ mệnh một. Nếu bạn thích một phim tài liệu NASA có ghi nguồn rõ ràng, hãy đăng ký để xem sứ mệnh tiếp theo.

Khối này tự cộng **"NASA documentary" ×2** và **"NASA history" ×1** vào mọi mô tả, không nhắc tên kênh.

### 11.3 Ví dụ điền sẵn (minh họa cách đạt luật từ khóa; không thay metadata thật của E001)

Từ khóa tập (giả định để minh họa): **Apollo 12** · **lightning strike** · **NASA documentary**.

```text
November 14, 1969: 36 seconds after liftoff, a lightning strike hit Apollo 12 and warning lights filled the panel. How did one obscure switch save the mission?

Using NASA archive film, mission transcripts and 3D technical models, this NASA documentary follows the Apollo 12 lightning strike from the launch pad at Kennedy Space Center to the back row of Mission Control, where the telemetry on one console stopped making sense.

Then came the second lightning strike, at 52 seconds. With the platform tumbling and the crew still climbing, one flight controller had seconds to decide whether Apollo 12 would go to the Moon or abort over the Atlantic.

Every NASA documentary on this channel is built from the archive: original film, mission records and the decisions behind each flight. New NASA history documentaries follow one mission at a time. If you like a NASA documentary that shows its sources, subscribe for the next mission.

Chapters
0:00 Struck Twice
[m:ss] [Chapter title]
[m:ss] [Chapter title]

Sources
NASA, Apollo 12 Mission Report (MSC-01855, March 1970) (Public Domain)
NASA, Apollo 12 air-to-ground voice transcription (Public Domain)
NASA, Analysis of Apollo 12 Lightning Incident (MSC-01540, February 1970) (Public Domain)

Quotes
Charles "Pete" Conrad, Commander, Apollo 12 air-to-ground, November 14, 1969 · Gerald Carr, CAPCOM, Apollo 12 air-to-ground, November 14, 1969

Visual and Audio Material
Original mission audio: NASA, Apollo 12 air-to-ground and flight loop recordings, November 14, 1969 (Public Domain).
Archival film and photographs: NASA / NARA (Public Domain).
Music: YouTube Audio Library (Attribution not required).

Transparency
Archival film, photographs and NASA mission audio are authentic historical records, not AI-generated. This video uses a synthetic AI-generated voice for narration. Selected 3D technical models were created with AI tools solely for visual clarity. Historical facts and mission timelines are checked against NASA records. Independent production, not affiliated with or endorsed by NASA.

#Apollo12 #NASA #SpaceHistory
```

*VI:* 14/11/1969: 36 giây sau khi rời bệ, một tia sét đánh trúng Apollo 12 và đèn cảnh báo sáng kín bảng điều khiển. Một công tắc ít ai biết đã cứu sứ mệnh bằng cách nào?
Dùng phim lưu trữ, bản ghi sứ mệnh của NASA và mô hình kỹ thuật 3D, phim tài liệu NASA này lần theo cú sét đánh Apollo 12 từ bệ phóng ở Trung tâm Vũ trụ Kennedy tới dãy bàn cuối của Trung tâm Điều khiển, nơi dữ liệu đo xa trên một màn hình bỗng vô nghĩa.
Rồi tới cú sét thứ hai, ở giây 52. Nền quán tính quay loạn và tàu vẫn đang lên, một kiểm soát viên bay chỉ có vài giây để quyết định Apollo 12 sẽ bay tới Mặt Trăng hay hủy chuyến trên Đại Tây Dương.
[Khối KÊNH như 11.2.]
Chương · Nguồn: NASA, Báo cáo sứ mệnh Apollo 12 (MSC-01855, 3/1970); NASA, bản ghi tàu–mặt đất Apollo 12; NASA, Phân tích sự cố sét đánh Apollo 12 (MSC-01540, 2/1970), đều Public Domain. Lời trích: Pete Conrad, chỉ huy; Gerald Carr, CAPCOM, băng tàu–mặt đất 14/11/1969. Tư liệu hình và tiếng; Minh bạch như khung 11.1.

**Đếm ví dụ (đếm bằng script):** Apollo 12 = 3 trong phần thân (9 cả mục Sources/Quotes) · lightning strike = 3 · NASA documentary = 3 (1 ở đoạn 2 + 2 trong khối KANAL). Mã tài liệu nguồn (MSC-01855, MSC-01540) cần kiểm lại trong NASA Technical Reports Server khi làm metadata thật.

---

## 12. Liên hệ và liên kết (để trống chờ Sếp)

| Ô trong YouTube Studio | *VI* | Giá trị |
|---|---|---|
| Contact info → Email (business inquiries) | Email liên hệ công việc | `[ĐỂ TRỐNG — Sếp điền]` |
| Links (tối đa 14) | Liên kết | `[ĐỂ TRỐNG]` (task: không link web) |
| Links on banner | Liên kết hiện trên banner | `[ĐỂ TRỐNG]` |

---

## 13. Điều chưa chắc / việc cho MrBeast và Sếp

1. **Handle:** đã chốt @TheSpaceflightArchive, dự phòng @SpaceflightArchiveHQ. Còn phải xác nhận bằng ô handle trong YouTube Studio lúc tạo kênh (404 chưa loại trừ handle bị YouTube giữ chỗ).
2. **Tên trùng:** có 1 kênh khác tên "Spaceflight Archive" (5 sub). Nếu muốn tên riêng, xem 3 tên dự phòng kiểu phim tài liệu ở mục 1.4 (Spaceflight Dossier ít đụng hàng nhất).
3. **Banner:** đã chốt PA2 (tự dựng, không dùng ảnh ngoài).
4. **Logo trong video:** đã thay `profile/brand/logo-sa/sa-bug-256.png` bằng bug 256 PA2. Tập nào đang chạy trên nhánh riêng (ví dụ E003) chỉ nhận logo mới khi nhánh đó lấy commit này về (gộp main hoặc theo quy trình của MrBeast).
5. **Trailer:** mốc giờ và chi tiết Apollo 12 cần đối chiếu Apollo 12 Mission Report / Flight Journal khi dựng; mã cảnh chọn ở bước tư liệu.
6. **Altered content:** quy tắc mục 10 là cách đọc chính sách YouTube hiện hành; MrBeast chốt có bật mặc định cho tập dùng ảnh nền AI hay không.
7. **Mẫu mô tả video:** mục `Visual and Audio Material` vẫn ghi nguồn tiếng gốc NASA khi tập có dùng (bắt buộc theo `meta_rules.yaml` và để ghi công); đây là ghi nguồn, không phải định vị kênh.
8. **Từ khóa:** "NASA history" đang giảm theo mùa (−49%); xem lại sau 3 tháng hoặc khi kênh có số liệu riêng.

---

## 14. Lưu trữ: phương án PA1 (Sếp không chọn, 19/12/2026)

Giữ để tham khảo; không dùng trên kênh. File nằm trong `assets/archive-pa1/`.

| Hạng mục | PA1 |
|---|---|
| Logo | **Khung ngắm máy quay**: SA trắng trong 4 góc khung xanh băng #38BDF8, gạch ngang hổ phách dưới chữ |
| Avatar 800 | `assets/archive-pa1/logo-pa1-avatar-800.png` |
| Bug 256 / 512 | `assets/archive-pa1/logo-pa1-bug-256.png`, `assets/archive-pa1/logo-pa1-bug-512.png` |
| Banner | `assets/archive-pa1/banner-pa1-2560x1440.jpg`: ảnh NASA **sts061-73-040** (Hubble nears Shuttle Endeavour, STS-61, 12/1993, public domain), Hubble bên trái trên nền đen, chữ căn trái bên phải, dòng ghi nguồn "Photo: NASA archive sts061-73-040 · STS-61, December 1993" (*VI:* Ảnh: kho lưu trữ NASA sts061-73-040 · STS-61, tháng 12/1993) |
| Previews | `assets/archive-pa1/previews/logo-pa1-bug-on-{dark,bright}-1920.jpg`, `assets/archive-pa1/previews/banner-pa1-{zones,desktop-view,mobile-view}.png` |
| Lý do đề xuất ban đầu | 4 góc khung trùng phụ kiện thumbnail; banner là ảnh lưu trữ thật |
| Lý do không dùng | Sếp chọn PA2 |
