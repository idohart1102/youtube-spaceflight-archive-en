# Hồ sơ kênh YouTube — Spaceflight Archive (EN) · bản nháp

- **Trạng thái:** bản nháp để MrBeast chấm và trình Sếp. Chưa thao tác gì trên YouTube / YouTube Studio.
- **Định vị đã chốt:** *"The Actual Mission Audio"*.
- **Số liệu gốc:** `research.md` (vidIQ, 2026-12-19). **Ảnh:** `assets/` (bản gốc) và `assets/previews/` (bản thu nhỏ đúng cỡ hiển thị). Script dựng ảnh: `tools/make_brand.py`.
- **Quy ước:** mọi chữ tiếng Anh có bản dịch tiếng Việt ngay dưới, đánh dấu *VI:*.
- **Luật kênh đã đối chiếu:** không nhắc tên kênh trong lời đọc (v1.6.1) và trong metadata video (`meta_rules.yaml` cấm `channel_names`); không logo NASA (meatball/worm); không link web trong mô tả; minh bạch AI ở mục `Transparency`; CC-BY ghi thuần chữ, không URL.

---

## 0. Tóm tắt đề xuất

| Hạng mục | Đề xuất (PA1) | Dự phòng |
|---|---|---|
| Tên hiển thị | **Spaceflight Archive** | Flight Loop Archive · Air-to-Ground Archive · Capcom Tapes |
| Handle | **@TheSpaceflightArchive** | @SpaceflightArchiveHQ · @SpaceflightArchiveTV |
| 3 từ khóa chính | **NASA history** · **space disaster** · **NASA documentary** | phụ: Apollo documentary, space shuttle documentary |
| Logo | **PA1** nền xanh đêm, chữ SA trắng, sóng âm hổ phách, viền xanh băng | PA2 đĩa hổ phách, SA xanh đêm, quỹ đạo |
| Banner | **PA1** tự dựng: nền sao, cột sóng âm hổ phách, tên kênh + slogan | PA2 ảnh Earthrise (Apollo 8, NASA, public domain) |
| Danh mục | **Science & Technology** | Education |
| Cảnh báo lớn | Handle **@SpaceflightArchive đã có chủ** (kênh rỗng, 0 video, mở 27/3/2025); có 1 kênh khác trùng tên hiển thị "Spaceflight Archive" (5 sub, 8 video) | Sếp kiểm xem kênh rỗng kia có phải của Sếp không (mục 1.3) |

---

## 1. Tên kênh và handle

### 1.1 Tên chính
**Spaceflight Archive**

*VI:* Kho Lưu Trữ Bay Vũ Trụ.

- Ưu: đúng hồ sơ `studio-profile.yaml`, đã gắn với bộ áo `spaceflight_archive`, E002 đã vào kho dưới tên này; chữ "Archive" khớp định vị băng gốc.
- Rủi ro: tên hiển thị YouTube **không độc quyền**. Đã có 2 kênh cùng tên (cả hai rất nhỏ, xem `research.md` mục 6). Kiểu tên "… Archive / … Files" đang đông kênh mới giọng AI từ quý 4/2026 (Orbit Files, Spaceflight Files, Orbit Archive, Liftoff Archive…). Banner + logo + slogan "The Actual Mission Audio" là thứ tách mình khỏi đám đó.

### 1.2 Handle

| Thứ tự | Handle | Kết quả kiểm (2026-12-19) | Mức chắc chắn còn trống |
|---|---|---|---|
| PA1 | **@TheSpaceflightArchive** | youtube.com/@TheSpaceflightArchive → 404 | trung bình–cao |
| PA2 | @SpaceflightArchiveHQ | 404 | trung bình–cao |
| PA3 | @SpaceflightArchiveTV | 404 | trung bình–cao |
| ✗ | @SpaceflightArchive | **200 – đã có chủ** (UCdUs6SArwBbsfRlvpI4FIKg, 0 video) | đã dùng |
| ✗ | @SpaceflightArchives | 200 – kênh "Space flight archives" | đã dùng |

Lý do chọn PA1: đọc lên giống hệt tên kênh ("the spaceflight archive"), không thêm đuôi lạ như HQ/TV. Tránh @SpaceflightArchiveFiles (dễ nhầm với kênh "Spaceflight Files") và @SpaceflightArchiveEN (đuôi ngôn ngữ thừa với khán giả Mỹ).

**Mức chắc chắn:** 404 = hiện không có kênh công khai nào dùng handle. Không loại trừ handle bị YouTube giữ chỗ/khóa. Ô chọn handle trong YouTube Studio là phép thử cuối, nó báo còn trống hay không ngay khi gõ.

### 1.3 Việc cần Sếp kiểm
Kênh UCdUs6SArwBbsfRlvpI4FIKg (tên "Spaceflight Archive", handle @SpaceflightArchive, mở 27/3/2025, 0 video) có thể là kênh Sếp tạo sẵn trước đây. Nếu đúng là của Sếp: dùng luôn kênh đó và handle @SpaceflightArchive (tốt nhất). Nếu không: dùng @TheSpaceflightArchive.

### 1.4 Tên dự phòng (nếu Sếp muốn tên ít trùng hơn)

| Tên | Handle (404 = chưa thấy ai dùng) | Ý nghĩa / lý do |
|---|---|---|
| **Flight Loop Archive** | @FlightLoopArchive (404) | "Flight loop" là kênh liên lạc nội bộ trong Mission Control, nơi có băng gốc; đúng định vị, chưa ai dùng |
| **Air-to-Ground Archive** | @AirToGroundArchive (404) | "Air-to-ground" là tên chính thức của băng liên lạc tàu–mặt đất NASA |
| **Capcom Tapes** | @CapcomTapes (404) | CAPCOM là người duy nhất nói chuyện với phi hành gia; ngắn, dễ nhớ. Nhược: "Tapes" gần "Mission Tapes" (kênh Canada 251 sub) |

*VI (tên):* Kho Băng Kênh Điều Hành Bay · Kho Băng Không Đối Đất · Băng Của CAPCOM.

Đổi tên kênh thì phải sửa `studio-profile.yaml` (`channel_name`, `forbidden_channel_names`, `cta_brand`) và `meta_rules.yaml` (`channel_names`); việc này ngoài phạm vi bản nháp.

---

## 2. Mô tả kênh (SEO, 990 ký tự, không link)

```text
Original NASA mission audio, real archive film, and the calls that decided each flight. This channel tells NASA history the way it sounded: the flight loops, the air-to-ground calls, the voices in Mission Control when things went wrong.

Every NASA documentary here follows one mission from drawing board to moment of truth: Apollo, Skylab, the Space Shuttle, Hubble and the rest of NASA history. We cover space disasters, near misses and rescues in orbit, with the engineering explained in plain English and 3D models.

Most space disaster stories are told with stock animation. Here, every NASA documentary starts with the tape. Quotes match the original transcripts, archive film is public domain from NASA and the National Archives, and sources are listed under every video.

If you want NASA history without the hype, a NASA documentary built on real evidence, or a space disaster explained step by step, subscribe and open the archive.

Independent channel, not affiliated with NASA.
```

*VI:* Băng ghi âm gốc các sứ mệnh NASA, phim lưu trữ thật, và những quyết định đã định đoạt từng chuyến bay. Kênh này kể lịch sử NASA đúng như nó đã vang lên: các kênh liên lạc điều hành bay, các cuộc gọi tàu–mặt đất, những giọng nói trong Trung tâm Điều khiển Sứ mệnh khi mọi thứ trục trặc.

Mỗi phim tài liệu NASA ở đây theo một sứ mệnh từ bàn vẽ tới khoảnh khắc quyết định: Apollo, Skylab, Tàu con thoi, Hubble và phần còn lại của lịch sử NASA. Kênh kể về các thảm họa vũ trụ, những lần suýt chết và các cuộc giải cứu trên quỹ đạo, phần kỹ thuật được giải thích bằng tiếng Anh dễ hiểu và mô hình 3D.

Phần lớn chuyện thảm họa vũ trụ được kể bằng hoạt hình dựng sẵn. Ở đây, mỗi phim tài liệu NASA bắt đầu bằng cuộn băng. Lời trích khớp bản ghi gốc, phim lưu trữ là tư liệu công cộng của NASA và Cục Lưu trữ Quốc gia Mỹ, và nguồn được ghi dưới mỗi video.

Nếu bạn muốn lịch sử NASA không thổi phồng, một phim tài liệu NASA dựa trên bằng chứng thật, hay một thảm họa vũ trụ được giải thích từng bước, hãy đăng ký và mở kho lưu trữ.

Kênh độc lập, không liên kết với NASA.

### Bảng đếm từ khóa (đếm bằng script, không phân biệt hoa thường)

| Từ khóa chính (vidIQ) | Số lần | Vị trí |
|---|---:|---|
| NASA history | **3** | đoạn 1, đoạn 2, đoạn 4 |
| NASA documentary | **3** | đoạn 2, đoạn 3, đoạn 4 |
| space disaster (gồm "space disasters") | **3** | đoạn 2, đoạn 3, đoạn 4 |
| Phụ: Apollo / Space Shuttle / Mission Control / mission audio | 1 mỗi từ | — |

- Độ dài: **990 / 1000** ký tự. Không có URL, email hay "www".
- Không nhắc tên kênh trong mô tả (tên đã hiện ở đầu trang kênh; tránh nhồi).
- 150 ký tự đầu (phần hiện trong kết quả tìm kiếm) chứa "NASA mission audio" + "archive film" = lời hứa định vị.

---

## 3. Từ khóa kênh (Channel keywords, 450/500 ký tự khi YouTube tự thêm ngoặc kép)

Dán vào YouTube Studio → Settings → Channel → Basic info → Keywords (gõ từng cụm, Enter):

```text
NASA history, space disaster, NASA documentary, space disasters, Apollo documentary, space shuttle documentary, space history documentary, NASA mission audio, mission control audio, Apollo mission audio, original NASA audio, Apollo program, Skylab, Hubble Space Telescope, space shuttle, space race, spaceflight history, space documentary, moon landing, Challenger disaster, Columbia disaster, space rescue, NASA archive footage
```

*VI:* lịch sử NASA, thảm họa vũ trụ, phim tài liệu NASA, các thảm họa vũ trụ, phim tài liệu Apollo, phim tài liệu tàu con thoi, phim tài liệu lịch sử vũ trụ, băng sứ mệnh NASA, băng Trung tâm Điều khiển, băng sứ mệnh Apollo, băng gốc NASA, chương trình Apollo, Skylab, Kính viễn vọng Hubble, tàu con thoi, cuộc đua vào vũ trụ, lịch sử bay vũ trụ, phim tài liệu vũ trụ, đổ bộ Mặt Trăng, thảm họa Challenger, thảm họa Columbia, giải cứu vũ trụ, phim lưu trữ NASA.

- 23 cụm · 406 ký tự khi nối bằng dấu phẩy · **450 ký tự** theo cách YouTube đếm (cụm có khoảng trắng bị bọc ngoặc kép) → dưới trần 500.
- Không đưa tên kênh đối thủ vào từ khóa (vi phạm chính sách metadata gây hiểu nhầm).

---

## 4. Logo "SA" (800×800 PNG, đọc rõ ở 98 px)

| | PA1 — **khuyên dùng** | PA2 |
|---|---|---|
| File | `assets/logo-pa1-800.png` | `assets/logo-pa2-800.png` |
| Mô tả | Nền xanh đêm (#0B1220→#14203A), chữ **SA** trắng Barlow Condensed ExtraBold, dải sóng âm hổ phách #FF9F1C dưới chữ, viền tròn xanh băng #7DD3FC | Nền hổ phách #FF9F1C, chữ **SA** xanh đêm, elip quỹ đạo nghiêng + chấm vệ tinh trắng |
| Ở 98 px / 48 px | SA rõ, tương phản cao nhất; sóng âm còn thấy ở 98 px, ở 48 px thành vạch nhỏ | SA rõ ở 98 px; ở 24–32 px quỹ đạo cắt chữ làm rối |
| Vì sao | Sóng âm = "mission audio" ngay trên avatar; cùng bảng màu `thumb_brand` (hổ phách + xanh băng) nên thumbnail và avatar nhận ra nhau; nền tối nổi bật trên cả nền trắng lẫn chế độ tối của YouTube | Nổi bật trong feed nhờ màu cam, nhưng kiểu "huy hiệu quỹ đạo" rất phổ biến ở kênh vũ trụ, không nói gì về băng gốc |

Bản xem cỡ thật (cắt tròn như YouTube, 176/98/48/32/24 px): `assets/previews/logo-sizes-light.png`, `assets/previews/logo-sizes-dark.png`.

Chữ duy nhất trên logo là **SA** (viết tắt tên kênh, không phải câu cần dịch). Font Barlow Condensed (giấy phép SIL OFL). Không dùng biểu tượng, phông hay màu của NASA.

---

## 5. Banner (2560×1440, vùng an toàn 1546×423 ở giữa)

| | PA1 — **khuyên dùng** | PA2 |
|---|---|---|
| File | `assets/banner-pa1-2560x1440.png` | `assets/banner-pa2-2560x1440.jpg` |
| Nền | **Tự dựng 100% bằng code**: nền xanh đêm chuyển sắc, sao ngẫu nhiên, lưới mờ kiểu màn hình console, cột sóng âm hổ phách (minh họa, không phải băng thật), khung 4 góc xanh băng #38BDF8 quanh vùng an toàn | Ảnh **Earthrise**, Apollo 8, 24/12/1968, chụp bởi William Anders, NASA, mã AS08-14-2383 (**public domain**; tải từ kho ảnh NASA, cắt 2400×1350 rồi phóng 2560×1440, làm tối bên trái để đặt chữ) |
| Rủi ro bản quyền | 0 | Thấp: ảnh NASA là public domain; không có logo NASA trong ảnh |
| Vì sao | Chữ + slogan + sóng âm nằm gọn trong vùng an toàn → điện thoại, máy tính, TV đều đọc đủ; nói rõ định vị "băng gốc". Màu khớp logo PA1 và thumbnail | Cảm xúc mạnh, nhưng Earthrise là ảnh vũ trụ bị dùng nhiều nhất; trên máy tính đỉnh Trái Đất bị cắt; không có tín hiệu "âm thanh" |
| Lưu ý | Kênh Radio-Active cũng dùng nền tối + đường sóng âm + slogan "REAL AUDIO · REAL MOMENTS". PA1 đã tách khác: cột sóng âm dày màu hổ phách (họ: đường sine mảnh xanh lá), chữ condensed đậm, khung góc xanh băng, nền sao. MrBeast cân nhắc nếu muốn khác hẳn thì chọn PA2 | — |

Bản xem theo thiết bị: `assets/previews/banner-pa1-zones.png` (khung vàng = vùng máy tính 2560×423, khung xanh lá = vùng an toàn/điện thoại 1546×423), `…-desktop-view.png`, `…-mobile-view.png`; tương tự cho PA2.

### Chữ trên banner

PA1 và PA2 dùng cùng 3 dòng:

```text
SPACEFLIGHT ARCHIVE
THE ACTUAL MISSION AUDIO
Original NASA tapes · Archive film · The calls that decided each mission
```

*VI:*
KHO LƯU TRỮ BAY VŨ TRỤ
ÂM THANH THẬT CỦA SỨ MỆNH
Băng gốc NASA · Phim lưu trữ · Những quyết định đã định đoạt từng sứ mệnh

Không ghi lịch đăng ("new video every…") trên banner vì chưa chốt nhịp đăng; khi Sếp chốt có thể thêm một dòng.

---

## 6. Watermark (150×150 PNG nền trong)

- File: `assets/watermark-150.png`. Chữ **SA** trắng, viền tối mờ để đọc được cả trên cảnh sáng, dải sóng âm hổ phách. Xem trên nền tối và sáng: `assets/previews/watermark-on-dark-and-light.png`.
- **Thời điểm hiển thị đề xuất: "End of video"** (cuối video). Lý do: video của kênh đã đóng sẵn logo góc phải trên (bộ áo `spaceflight_archive`, `logo.src: brand/logo-sa/sa-bug-256.png`, đậm 80%); watermark YouTube nằm góc phải dưới nên hiện suốt video sẽ thành hai logo cùng lúc. Watermark cuối video vẫn cho người xem trên máy tính bấm đăng ký.
- Việc kèm theo (ngoài phạm vi bản nháp): khi Sếp chọn logo, thay `profile/brand/logo-sa/sa-bug-256.png` (hiện là placeholder) bằng bản 256 px của logo đã chọn để logo trong video khớp avatar.

---

## 7. Danh sách phát (playlist)

Đặt theo loạt đang có: E001 Apollo 12 bị sét đánh (SCE to AUX), E002 gương Hubble + STS-61, E003 cứu Skylab (đang dừng theo lệnh Sếp; playlist tạo sẵn, chỉ thêm video khi tập được đăng).

| # | Tên playlist | Mô tả SEO ngắn | Tập |
|---|---|---|---|
| 1 | **Apollo on the Original Mission Tapes** | `Apollo documentaries built on the original NASA mission audio: the air-to-ground calls, the flight loops and the decisions made in seconds. NASA history from Apollo 1 to Apollo 17, told the way it sounded.` | E001 |
| 2 | **Saved in Orbit: Space Rescue Missions** | `The missions NASA almost lost and the crews who saved them in orbit. From Skylab to the Hubble repair on STS-61, every NASA documentary in this playlist follows one rescue from the first warning to the last spacewalk.` | E002, E003 |
| 3 | **Space Disasters and Near Misses, Explained** | `Space disasters and near misses explained step by step, with original NASA audio, archive film and 3D models. What went wrong, who made the call, and what NASA changed afterwards.` | E001, E002, E003 |
| 4 | **Space Shuttle Missions: The Untold Calls** | `Space Shuttle documentaries on the original mission tapes: launches, repairs and the decisions behind 30 years of shuttle flights. NASA history from STS-1 to STS-135.` | E002 |
| 5 | **All NASA History Documentaries** | `Every NASA history documentary on this channel, newest first. Original mission audio, public-domain archive film and the engineering behind each flight.` | tất cả |

*VI (tên và mô tả):*
1. **Apollo qua Băng Gốc của Sứ Mệnh** — Phim tài liệu Apollo dựng trên băng gốc của NASA: các cuộc gọi tàu–mặt đất, kênh điều hành bay và những quyết định đưa ra trong vài giây. Lịch sử NASA từ Apollo 1 tới Apollo 17, kể đúng như nó đã vang lên.
2. **Được Cứu Trên Quỹ Đạo: Các Sứ Mệnh Giải Cứu** — Những sứ mệnh NASA suýt mất và các phi hành đoàn đã cứu chúng trên quỹ đạo. Từ Skylab tới chuyến sửa Hubble STS-61, mỗi phim tài liệu NASA trong danh sách này theo một cuộc giải cứu từ cảnh báo đầu tiên tới lần đi bộ ngoài không gian cuối cùng.
3. **Thảm Họa và Suýt Thảm Họa Vũ Trụ, Giải Thích Rõ** — Thảm họa vũ trụ và những lần suýt xảy ra được giải thích từng bước, với băng gốc NASA, phim lưu trữ và mô hình 3D. Điều gì đã hỏng, ai ra quyết định, và NASA đã thay đổi gì sau đó.
4. **Các Sứ Mệnh Tàu Con Thoi: Những Quyết Định Chưa Kể** — Phim tài liệu tàu con thoi trên băng gốc: phóng, sửa chữa và những quyết định đằng sau 30 năm bay tàu con thoi. Lịch sử NASA từ STS-1 tới STS-135.
5. **Toàn Bộ Phim Tài Liệu Lịch Sử NASA** — Mọi phim tài liệu lịch sử NASA trên kênh, mới nhất trước. Băng gốc sứ mệnh, phim lưu trữ công cộng và phần kỹ thuật đằng sau mỗi chuyến bay.

Ghi chú: playlist 4 chỉ có 1 tập (E002) lúc ra mắt; có thể để riêng tư tới khi có ≥ 3 tập Shuttle. Playlist 2 "Skylab" chỉ đúng khi E003 được đăng. Tên playlist có từ khóa vidIQ: Apollo documentary, space disasters, NASA history, space shuttle documentary.

---

## 8. Kịch bản trailer kênh (≈ 55 giây, giọng Brian)

- **Giọng:** Brian (`nPczCjzI2devNBz1zQrb`, KingCong TTS `elevenlabs`/`eleven_multilingual_v2`, stability 0.45, similarity 0.80, style 0.15, speed 0.99), ~155 WPM.
- **Luật:** không nhắc tên kênh trong lời đọc; không nhãn AI trên hình/lời; không xin sub thô.
- **Băng gốc (public domain):** NASA, Apollo 12 air-to-ground, 14/11/1969, ngay sau hai lần sét đánh lúc T+36,5 s và T+52 s. Lấy từ bản ghi NASA (Apollo 12 air-to-ground / Apollo Flight Journal). **Phải đối chiếu nguyên văn và mốc giờ với Apollo 12 Flight Journal trước khi dựng** (câu dưới đây là bản trích phổ biến, chưa nghe lại từ băng).
- Hình: ≥ 75% phim lưu trữ thật (phóng Apollo 12, phòng MOCR, Hubble trong khoang tàu, Skylab trên quỹ đạo), phần còn lại mô hình 3D kỹ thuật; 0% SVG.

| Thời gian | Âm thanh | Lời |
|---|---|---|
| 0:00–0:07 | **[O-TON]** Pete Conrad, Apollo 12, phát nguyên bản 1.00x, phụ đề sạch | "Okay, we just lost the platform, gang. I don't know what happened here. We had everything in the world drop out." |
| 0:07–0:14 | Brian | "Thirty-six seconds after liftoff, lightning hit Apollo 12. Then it hit again. Warning lights filled the panel." |
| 0:14–0:18 | **[O-TON]** CAPCOM Gerald Carr | "Apollo 12, Houston. Try SCE to Auxiliary. Over." |
| 0:18–0:27 | Brian | "One flight controller remembered a switch almost nobody knew. That single call saved the mission." |
| 0:27–0:40 | Brian | "This is spaceflight history the way it actually sounded. The original NASA mission tapes. The archive film. And the decisions made in seconds, in Mission Control and in orbit." |
| 0:40–0:50 | Brian | "A telescope launched with a flaw thinner than a human hair. A space station that tore off its own sunshield on the way up. And the people who refused to give up on them." |
| 0:50–0:55 | Brian, nhạc lắng | "Every story starts with the tape. Subscribe, and we'll play you the next one." |

*VI:*
| Thời gian | Lời dịch |
|---|---|
| 0:00–0:07 | [Băng gốc, Pete Conrad] "Rồi, mình vừa mất nền quán tính, anh em. Tôi không biết chuyện gì vừa xảy ra. Mọi thứ trên đời vừa tắt ngúm." |
| 0:07–0:14 | "Ba mươi sáu giây sau khi rời bệ, sét đánh trúng Apollo 12. Rồi đánh thêm lần nữa. Đèn cảnh báo sáng kín bảng điều khiển." |
| 0:14–0:18 | [Băng gốc, CAPCOM Gerald Carr] "Apollo 12, Houston đây. Thử gạt SCE sang Auxiliary. Hết." |
| 0:18–0:27 | "Một kiểm soát viên bay nhớ ra một công tắc gần như không ai biết. Chỉ một câu đó đã cứu cả sứ mệnh." |
| 0:27–0:40 | "Đây là lịch sử bay vũ trụ đúng như nó đã vang lên. Băng gốc các sứ mệnh NASA. Phim lưu trữ. Và những quyết định đưa ra trong vài giây, ở Trung tâm Điều khiển và trên quỹ đạo." |
| 0:40–0:50 | "Một kính viễn vọng được phóng lên với lỗi mỏng hơn sợi tóc. Một trạm vũ trụ tự xé mất tấm che nắng trên đường lên quỹ đạo. Và những con người không chịu bỏ cuộc." |
| 0:50–0:55 | "Mỗi câu chuyện bắt đầu bằng cuộn băng. Hãy đăng ký, và chúng tôi sẽ mở cho bạn nghe cuộn tiếp theo." |

Kiểm sự thật: sét đánh Apollo 12 lúc T+36,5 s và T+52 s (14/11/1969); John Aaron (EECOM) đề xuất "SCE to AUX", Gerald Carr (CAPCOM) chuyển lời, Alan Bean gạt công tắc. Lỗi gương Hubble ≈ 2,2 micromet, khoảng 1/50 sợi tóc (khớp E002). Skylab mất tấm chắn thiên thạch/che nhiệt khi phóng 14/5/1973 (khớp đề E003; trailer chỉ nhắc một câu, không đụng file E003). Lời đọc ≈ 105 từ ≈ 41 giây + 11 giây băng gốc + 3 giây đệm.

---

## 9. Cài đặt mặc định khi đăng (Upload defaults và cài đặt kênh)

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
| Shorts remixing | Phối lại Shorts | Allow video and audio remixing | Remix giúp phát hiện kênh; băng NASA vốn public domain |
| Comments | Bình luận | **On — Hold potentially inappropriate comments for review** | Mặc định an toàn; kênh cần bình luận cho câu hỏi bình chọn ở CTA ("SCE to AUX, or abort?") |
| Sort by | Sắp xếp bình luận | Top | — |
| Show how many viewers like this video | Hiện số lượt thích | Yes | — |
| Automatic chapters | Chương tự động | Off (kênh tự viết chương trong mô tả) | Chương tay khớp `[BEAT_XX]` chính xác hơn |
| Featured places / Automatic concepts | Địa điểm nổi bật / Khái niệm tự động | On | Vô hại, có thể tăng hiển thị |
| Visibility at upload | Chế độ hiển thị khi tải lên | Private → Schedule | Kiểm lại trước khi công khai |
| Recording date / location | Ngày, nơi quay | Bỏ trống | Phim lưu trữ, không có ngày quay chung |
| Description (default) | Mô tả mặc định | Dán khung mục 10 | — |
| Tags (default) | Thẻ mặc định | `NASA history, space disaster, NASA documentary, NASA mission audio, space history documentary` | Thẻ chung; mỗi tập thêm thẻ riêng |

### Quy tắc khai "Altered or synthetic content"

YouTube yêu cầu khai khi video có nội dung **thực tế** có thể bị nhầm là thật: làm người thật nói/làm điều họ không làm, chỉnh sửa cảnh quay sự kiện thật, hoặc tạo cảnh trông như thật. Giọng đọc tổng hợp không giả giọng người thật, chỉnh màu/phục chế phim, và mô hình 3D rõ là minh họa **không** bắt buộc khai.

| Tình huống trong tập | Khai? |
|---|---|
| Chỉ có phim/ảnh/băng NASA thật + giọng Brian + mô hình 3D kỹ thuật rõ là mô hình | **No** |
| Có ảnh nền/background plate AI trông như ảnh chụp thật của nơi chốn, sự kiện thật (ví dụ E002 có "background plates created with AI tools") | **Yes** (khuyên bật) |
| Giả giọng hoặc dựng hình người thật (phi hành gia, kiểm soát viên) | **Yes** bắt buộc. Kênh không làm việc này |

Khi phân vân thì bật: nhãn chỉ hiện trong phần mô tả mở rộng với chủ đề thường, còn không khai khi bắt buộc có thể bị YouTube tự gắn nhãn hoặc phạt. Mục `Transparency` trong mô tả luôn ghi đủ, bất kể ô này bật hay tắt.

### Cài đặt cấp kênh khác
- **Country of residence:** Sếp chọn theo tài khoản AdSense (ảnh hưởng kiếm tiền; không đoán thay).
- **Content ID:** không claim chéo giữa kênh DE ↔ EN (luật cứng 2).
- **Channel keywords:** mục 3. **Channel description:** mục 2.

---

## 10. Mẫu mô tả video (khớp `profile/templates/episode/goi-dang/metadata.md` và `meta_rules.yaml`)

Luật mẫu: không link web; không tên kênh; 3 từ khóa chính **của tập** (lấy từ vidIQ ở bước đóng gói), mỗi từ ≥ 3 lần, từ khóa 1 nằm trong 150 ký tự đầu; đủ 4 mục bắt buộc `Chapters`, `Sources`, `Visual and Audio Material`, `Transparency`; tránh từ cấm trong `meta_rules.yaml` (ví dụ "real footage", "shocking").

### 10.1 Khung

```text
[Date and place]: [one concrete moment with KW1, in the first 150 characters]. [The central question, under 18 words?]

[Paragraph 2: how this documentary traces the story, with KW1 + KW2, original NASA mission audio, archive film, 3D technical models.]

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
Original mission audio: NASA, [mission] air-to-ground and flight loop recordings, [date] (Public Domain).
Archival film and photographs: NASA / NARA, [IDs] (Public Domain).
[CC BY items: Author, Title, license name, modified if edited. Text only, no URL.]
Music: YouTube Audio Library (Attribution not required).

Transparency
Archival film, photographs and NASA mission audio are authentic historical records, not AI-generated. This video uses a synthetic AI-generated voice for narration. [Selected 3D technical models / background plates] were created with AI tools solely for visual clarity. Historical facts and mission timelines are checked against NASA records. Independent production, not affiliated with or endorsed by NASA.

#[Mission] #NASA #SpaceHistory
```

*VI (khung):*
[Ngày và nơi]: [một khoảnh khắc cụ thể có từ khóa 1, trong 150 ký tự đầu]. [Câu hỏi trung tâm, dưới 18 từ?]
[Đoạn 2: phim lần theo câu chuyện thế nào, có từ khóa 1 + 2, băng gốc NASA, phim lưu trữ, mô hình 3D kỹ thuật.]
[Đoạn 3: bước ngoặt và cái giá phải trả, có từ khóa 2 + 3. Không tiết lộ đáp án.]
[KÊNH]
Chương · Nguồn · Lời trích · Tư liệu hình và tiếng: "Băng gốc sứ mệnh: NASA, băng tàu–mặt đất và kênh điều hành bay của [sứ mệnh], [ngày] (Public Domain). Phim và ảnh lưu trữ: NASA / NARA, [mã] (Public Domain). [Mục CC BY: tác giả, tên, giấy phép, ghi 'modified' nếu có sửa; chỉ chữ, không URL.] Nhạc: YouTube Audio Library (không cần ghi công)."
Minh bạch: "Phim, ảnh lưu trữ và băng sứ mệnh NASA là tư liệu lịch sử xác thực, không do AI tạo. Video dùng giọng đọc tổng hợp do AI tạo để dẫn chuyện. [Một số mô hình kỹ thuật 3D / ảnh nền] được tạo bằng công cụ AI chỉ để minh họa cho rõ. Sự kiện và mốc thời gian được đối chiếu với hồ sơ NASA. Sản xuất độc lập, không liên kết hay được NASA bảo trợ."

### 10.2 Khối `[KANAL]` của kênh (gắn lúc đăng)

```text
Every NASA documentary on this channel starts with the original mission tape. New NASA history documentaries are built on mission audio, archive film and the calls that decided each flight. If you like a NASA documentary that shows its sources, subscribe for the next mission.
```

*VI:* Mỗi phim tài liệu NASA trên kênh này đều bắt đầu bằng cuộn băng gốc của sứ mệnh. Các phim tài liệu lịch sử NASA mới được dựng trên băng sứ mệnh, phim lưu trữ và những quyết định đã định đoạt từng chuyến bay. Nếu bạn thích một phim tài liệu NASA có ghi nguồn rõ ràng, hãy đăng ký để xem sứ mệnh tiếp theo.

Khối này tự cộng **"NASA documentary" ×2** và **"NASA history" ×1** vào mọi mô tả, không nhắc tên kênh.

### 10.3 Ví dụ điền sẵn (minh họa cách đạt luật từ khóa; không thay metadata thật của E001)

Từ khóa tập (giả định để minh họa): **Apollo 12** · **lightning strike** · **NASA documentary**.

```text
November 14, 1969: 36 seconds after liftoff, a lightning strike hit Apollo 12 and warning lights filled the panel. How did one obscure switch save the mission?

Using original NASA mission audio, archival film and 3D technical models, this NASA documentary follows the Apollo 12 lightning strike from the launch pad at Kennedy Space Center to the back row of Mission Control, where the telemetry on one console stopped making sense.

Then came the second lightning strike, at 52 seconds. With the platform tumbling and the crew still climbing, one flight controller had seconds to decide whether Apollo 12 would go to the Moon or abort over the Atlantic.

Every NASA documentary on this channel starts with the original mission tape. New NASA history documentaries are built on mission audio, archive film and the calls that decided each flight. If you like a NASA documentary that shows its sources, subscribe for the next mission.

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
Dùng băng gốc NASA, phim lưu trữ và mô hình kỹ thuật 3D, phim tài liệu NASA này lần theo cú sét đánh Apollo 12 từ bệ phóng ở Trung tâm Vũ trụ Kennedy tới dãy bàn cuối của Trung tâm Điều khiển, nơi dữ liệu đo xa trên một màn hình bỗng vô nghĩa.
Rồi tới cú sét thứ hai, ở giây 52. Nền quán tính quay loạn và tàu vẫn đang lên, một kiểm soát viên bay chỉ có vài giây để quyết định Apollo 12 sẽ bay tới Mặt Trăng hay hủy chuyến trên Đại Tây Dương.
[Khối KÊNH như 10.2.]
Chương · Nguồn: NASA, Báo cáo sứ mệnh Apollo 12 (MSC-01855, 3/1970); NASA, bản ghi tàu–mặt đất Apollo 12; NASA, Phân tích sự cố sét đánh Apollo 12 (MSC-01540, 2/1970), đều Public Domain. Lời trích: Pete Conrad, chỉ huy; Gerald Carr, CAPCOM, băng tàu–mặt đất 14/11/1969. Tư liệu hình và tiếng; Minh bạch như khung 10.1.

**Đếm ví dụ (đếm bằng script):** Apollo 12 = 3 trong phần thân (9 cả mục Sources/Quotes) · lightning strike = 3 · NASA documentary = 3 (1 ở đoạn 2 + 2 trong khối KANAL). Mã tài liệu nguồn (MSC-01855, MSC-01540) cần kiểm lại trong NASA Technical Reports Server khi làm metadata thật.

---

## 11. Liên hệ và liên kết (để trống chờ Sếp)

| Ô trong YouTube Studio | *VI* | Giá trị |
|---|---|---|
| Contact info → Email (business inquiries) | Email liên hệ công việc | `[ĐỂ TRỐNG — Sếp điền]` |
| Links (tối đa 14) | Liên kết | `[ĐỂ TRỐNG]` (task: không link web) |
| Links on banner | Liên kết hiện trên banner | `[ĐỂ TRỐNG]` |

---

## 12. Điều chưa chắc / việc cho MrBeast và Sếp

1. **Handle:** @SpaceflightArchive đã có chủ. Sếp kiểm kênh UCdUs6SArwBbsfRlvpI4FIKg có phải của mình không; nếu không, dùng @TheSpaceflightArchive (404, khả năng trống trung bình–cao, xác nhận bằng ô handle trong Studio).
2. **Tên trùng:** có 1 kênh khác tên "Spaceflight Archive" (5 sub). Không chặn được, nhưng nếu muốn tên riêng thì xem 3 tên dự phòng mục 1.4.
3. **Banner PA1 vs Radio-Active:** cùng ý "sóng âm + slogan". Đã tách khác về hình; nếu MrBeast muốn khác hẳn thì chọn PA2.
4. **Trailer:** nguyên văn hai câu băng Apollo 12 phải nghe lại và đối chiếu Apollo 12 Flight Journal trước khi dựng.
5. **Altered content:** quy tắc mục 9 là cách đọc chính sách YouTube hiện hành; MrBeast chốt có bật mặc định cho tập dùng ảnh nền AI hay không.
6. **Từ khóa:** "NASA history" đang giảm theo mùa (−49%); xem lại sau 3 tháng hoặc khi kênh có số liệu riêng.
7. **Playlist đối thủ:** vidIQ không trả kết quả, nên phần playlist dựa trên loạt E001–E003 và từ khóa, không có đối chứng từ đối thủ.
