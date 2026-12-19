# Nghiên cứu kênh — Spaceflight Archive (EN) · số liệu vidIQ

> **Cập nhật 19/12/2026 (v2):** Sếp bỏ hẳn ý "audio" khỏi bộ nhận diện; kênh định vị là **kênh phim tài liệu lịch sử bay vũ trụ**. Các nhận xét về "băng gốc" bên dưới chỉ còn là bối cảnh đối thủ, không còn là định vị kênh. Lượt v2 dùng thêm **10 credit** vidIQ (2 lệnh `youtube_search` tra trùng tên "Spaceflight Chronicles" và "Spaceflight Dossier"): số dư lúc bắt đầu v2 **492** (tài khoản đã được nạp thêm sau v1), lúc kết thúc v2 đọc được **487** (lệch 5 so với phép trừ, có thể do phiên khác dùng hoặc nạp song song).

- **Ngày lấy số:** 2026-12-19 (vidIQ MCP qua connector claude.ai; MCP `vidiq` trong Orca không kết nối được nên dùng connector này).
- **Số dư vidIQ:** trước **502** → sau **397** credit. **Đã dùng 105 credit** (ngân sách 180; sàn dừng 320 chưa chạm).
- **Chi tiết tiêu credit (21 lệnh × 5):** `channel_search` ×5 (2 tìm ngách, 1 tìm kênh thảm họa vũ trụ, 2 tra handle Primal Space / Curious Droid), `similar_channels` ×1, `get_channels_by_ids` ×2, `keyword_research` ×8, `youtube_search` ×3 (1 tra tên trùng, 2 tra playlist; 2 lệnh tra playlist **không trả kết quả**, tốn 10 credit vô ích), `channel_videos` ×2. `vidiq_balance` miễn phí.
- **Phần miễn phí ngoài vidIQ:** kiểm handle bằng cách mở `https://www.youtube.com/@<handle>` (mã HTTP 200 = đã có chủ, 404 = chưa thấy kênh nào); tải ảnh banner công khai của 6 kênh để xem kiểu banner.
- Số "view TB" là **lifetime avg views/video** của vidIQ (tổng view / tổng video). Nhịp đăng tính từ `longVideoCount1y / 52`. Độ dài là `longAvgDuration1y` (video dài trong 12 tháng qua).

## 1. Bảng đối thủ cùng ngách (13 kênh tiếng Anh)

| # | Kênh (handle) | Sub | View TB/video | Video dài/tuần (12 th) | Độ dài TB video dài | Nước | Faceless | Ghi chú định vị |
|---|---|---:|---:|---:|---:|---|---|---|
| 1 | Homemade Documentaries (@jacksontyler) | 118K | 571K | 0,06 (3/năm) | ~154 phút | US | có | Phim tài liệu rất dài dựng từ tư liệu gốc; 34 video nhưng view/video cao nhất nhóm nhỏ. Chứng minh khán giả Mỹ xem lâu tư liệu gốc |
| 2 | lunarmodule5 (@lunarmodule5) | 46K | 25,7K | 0,46 | ~119 phút | GB | có | "Home of Full Mission videos": băng + phim nguyên nhiệm vụ, gần như không biên tập kể chuyện |
| 3 | Retro Space HD (@retrospacehd) | 38,7K | 16,4K | 1,02 | ~22 phút | PT | ? | Phục chế phim cũ + thuyết minh cổ; 694 video |
| 4 | Shuttlesource (@shuttlesource) | 19K | 31,8K | 0,5 | ~4 phút | US | có | Kho phim Shuttle; **breakout** (+63,8% sub, +96% view trong 1 năm) |
| 5 | Apollo Flight Journal (@apollofj) | 23,3K | 44K | 1,31 | ~5 phút | — | ? | Clip đồng bộ băng + phim cho Apollo Flight Journal |
| 6 | **Radio-Active** (@radioactivearchive) | 15,9K | 41K | 0,31 | ~10 phút | US | ? | **Đối thủ định vị trực tiếp:** "Real audio from real moments: Mission Control tapes… rebuilt in 3D", không lời dẫn. Gốc là kênh ATC; loạt Apollo mới (video Apollo 11 ngày 6/12/2026: 47 view) |
| 7 | **GO / NO-GO** (kênh UCnA9BP…) | 3,7K | 115K* | ~1/tuần (78 video từ 27/9/2026) | 7–11 phút | AT | ? | **Đối thủ mới, gần nhất về chất:** kể "the calls that decided spaceflight", nguồn NASA/NARA public domain, "Sources are listed under every video". *View TB do Shorts kéo; video dài 179–6.270 view |
| 8 | Manned Space (@mannedspace1187) | 3,35K | 3,3K | 0,06 | ~2,4 phút | US | ? | Mercury–Gemini–Apollo, "vintage NASA footage and audio" |
| 9 | Mark Gray (@destispace) | 24,8K | 260K | — (ngưng đăng) | — | — | ? | "The History of Space and Aerospace on Video" |
| 10 | Primal Space (@primalspace) | 1,95M | 2,88M | 0,19 | ~11 phút | GB | có | Kênh tham chiếu cấu trúc (reference-dna-en.md); hoạt hình, không băng gốc |
| 11 | Curious Droid (@curiousdroid) | 1,15M | 948K | 0,19 | ~17 phút | GB | không | Lịch sử hàng không vũ trụ, người dẫn lộ mặt |
| 12 | The Space Race (@thespaceraceyt) | 970K | 506K | 1,02 | ~16 phút | CA | không | Tin + phân tích SpaceX/NASA; nhịp 1 video dài/tuần, 16 phút |
| 13 | Astrovium (UC4niGT…) | 133K | 142K | — | — | US | không | "Space documentaries, presented by a real human… No AI voices" (đứng đối lập với kênh giọng AI) |

**Kênh nhỏ mới cùng kiểu tên "Archive/Files" (tìm theo tên, `youtube_search`):** Orbit Files (135 sub, 114K view, 10 video, mở 11/2026: "real voices from the flight loops"), Spaceflight Files (42 sub, 28 video, mở 9/2026), Orbit Archive (9 sub), Liftoff Archive (1 sub, ghi rõ "Narration is AI-generated"), Space Program Archives (40 sub), Grayfile Archive (0 sub), Zero-G Archive (33 sub). → Kiểu tên "… Archive / … Files" đang **đông kênh mới giọng AI** từ quý 4/2026.

### Rút ra
1. **Khoảng trống còn mở:** các kênh băng gốc (lunarmodule5, Apollo Flight Journal, Shuttlesource) chỉ đăng **tư liệu thô**, không kể chuyện; các kênh kể chuyện lớn (Primal Space, Curious Droid) **không dùng băng gốc làm xương sống**. "Băng gốc + kể chuyện điều tra 12–18 phút" chỉ có Radio-Active (không lời dẫn, nặng ATC) và GO / NO-GO (mới 3 tháng) chen vào.
2. **Nhịp đăng tham chiếu:** kênh tăng tốt ở 16–22 phút đăng ~1 video dài/tuần (Retro Space HD, The Space Race, GO / NO-GO).
3. **Độ dài:** kể chuyện 10–17 phút (Primal Space 11, The Space Race 16, Curious Droid 17) khớp nhóm `12-18` của kênh.
4. **Niềm tin là điểm bán:** mô tả kênh mạnh đều có 3 ý: (a) lời hứa nội dung 1 câu, (b) nguồn tư liệu & cách kiểm chứng ("Sources are listed under every video", "Every caption comes from the original transcript"), (c) tuyên bố độc lập "not affiliated with or endorsed by NASA" (Space Program Archives, Liftoff Archive).

## 2. Cách viết mô tả kênh của đối thủ (trích nguyên văn có chọn lọc)

| Kênh | Câu mở | Mẫu dùng được |
|---|---|---|
| Radio-Active | "Real audio from real moments: Mission Control tapes, cockpit radio and air traffic control, rebuilt in 3D so you can see what you're hearing." | Lời hứa giác quan ("see what you're hearing"); dòng "No narration. Every caption comes from the original transcript" |
| GO / NO-GO | "Every mission comes down to one decision, and somebody has to make it." | Câu mở một ý mạnh; liệt kê 4–5 ví dụ cụ thể; dòng nguồn; nhịp "New episode every week." |
| Shuttlesource | "…an independent historical video archive dedicated to preserving and documenting NASA's Space Shuttle program." | Chữ "independent"; ghi công NASA |
| Astrovium | "Space documentaries, presented by a real human." | Định vị bằng phủ định ("No AI voices") — kênh mình **không** đối đầu kiểu này; mình bán băng gốc |
| Orbit Files | "…built from original NASA film, photographs and mission audio…" | Từ khóa "space history documentary", "NASA history documentaries" lặp tự nhiên |

## 3. Kiểu banner (xem ảnh banner công khai của 6 kênh)

| Kênh | Kiểu |
|---|---|
| Homemade Documentaries | Nền đen trơn, chữ mảnh tên kênh, biểu tượng quỹ đạo nhỏ |
| Retro Space HD | Ảnh thật trạm vũ trụ trên nền sao, không chữ |
| Radio-Active | Nền xám than, **đường sóng âm mảnh** chạy ngang, icon radio xanh lá, tên kênh + "REAL AUDIO · REAL MOMENTS" |
| Primal Space | Tranh minh họa phong cảnh vẽ tay, chữ PRIMAL nhỏ |
| Shuttlesource | Ảnh đen trắng thân tàu Columbia, không chữ |
| lunarmodule5 | Nền sao, LM vẽ phẳng nhiều màu, chữ "LM5" đỏ |

→ Ngách dùng nền tối/không gian + tên kênh; chỉ Radio-Active có slogan kiểu "real audio". **Lưu ý:** banner PA1 của mình cũng dùng sóng âm + slogan, nên đã tách khác rõ (cột sóng âm dày màu hổ phách, chữ Barlow Condensed đậm, khung góc xanh băng, nền sao) — xem `channel-setup.md` mục 5.

## 4. Playlist đối thủ
`youtube_search` lọc playlist theo kênh GO / NO-GO và Radio-Active **không trả kết quả** (có thể vì kênh chưa có playlist công khai hoặc vì giới hạn tìm kiếm). Không tra thêm để giữ credit. Danh sách playlist đề xuất ở `channel-setup.md` dựa trên loạt nội dung E001–E003 và cụm từ khóa có số tìm kiếm.

## 5. Nghiên cứu từ khóa (`vidiq_keyword_research`, country = US)

Thang `volume`/`competition`/`overall` 0–100 của vidIQ (overall cao = dễ thắng hơn so với lượng tìm). `Lượt tìm/tháng` là ước tính toàn cầu; `Tại Mỹ` là countryVolume.

| Cụm từ | Volume | Cạnh tranh | Overall | Lượt tìm/tháng | Tăng nhu cầu | Tại Mỹ |
|---|---:|---:|---:|---:|---:|---:|
| **NASA history** | 74 | **28** | **73** | 90.119 | −49,1% | 2.907 |
| **space disaster** | 76 | 39 | **70** | 116.463 | +35,3% | 14.203 |
| **NASA documentary** | 76 | 55 | 64 | 130.543 | **+127,6%** | 8.333 |
| Apollo documentary | 74 | 44 | 67 | 93.571 | +90,3% | 8.772 |
| space shuttle disaster | 73 | 44 | 67 | 83.101 | +66,3% | 11.872 |
| space shuttle documentary | 67 | 34 | 66 | 29.605 | — | — |
| space shuttle history | 62 | 38 | 62 | 14.612 | — | — |
| space disasters | 63 | 45 | 60 | 17.149 | +100,3% | — |
| space history documentary | 61 | 53 | 56 | 12.632 | −35,5% | — |
| moon documentary | 75 | 44 | 67 | 100.468 | — | 20.094 |
| apollo program | 64 | 48 | 59 | 19.228 | +49,8% | — |
| apollo 11 documentary | 66 | 45 | 62 | 27.044 | +98,1% | — |
| space shuttle columbia disaster | 69 | 38 | 66 | 38.931 | — | 10.618 |
| challenger disaster | 80 | 52 | 67 | 234.862 | — | 18.066 |
| space documentary | 91 | 61 | 70 | 1.233.554 | — | 89.148 |
| space race | 87 | 66 | 66 | 636.483 | — | 98.958 |
| apollo mission audio | 0 | 27 | 29 | < 750 | — | — |
| nasa mission control audio | 0 | 33 | 27 | < 750 | — | — |
| mission control audio | 0 | 29 | 29 | < 750 | — | — |
| space radio chatter | 0 | 25 | 30 | < 750 | — | — |
| nasa radio | 0 | 35 | 26 | < 750 | +80% | — |

(—: vidIQ không trả số; không phải 0.)

### Chọn 3 từ khóa chính
1. **NASA history** — overall cao nhất (73), cạnh tranh thấp nhất (28); đúng bản chất kênh. Nhu cầu đang giảm theo mùa (−49%), nhưng nền 90K/tháng.
2. **space disaster(s)** — overall 70, cạnh tranh 39, nhu cầu tăng (+35% / +100% số nhiều); khớp E001 (sét đánh Apollo 12), E002 (gương Hubble), E003 (cứu Skylab).
3. **NASA documentary** — lượng tìm lớn nhất (130K) và tăng mạnh nhất (+127,6%); cạnh tranh trung bình (55).

**Từ khóa phụ:** spaceflight history, Apollo documentary, space shuttle documentary, space history documentary, Apollo program. (Bản v1 có nhóm "từ khóa định vị" mission audio / mission control audio; đã bỏ ở v2 theo lệnh Sếp. Các cụm này cũng có lượng tìm < 750.)

## 6. Kiểm tên & handle

| Kiểm | Kết quả | Nguồn |
|---|---|---|
| Kênh tên "Spaceflight Archive" (UC2icIev7TKZwVCopfouI91A) | **Đã tồn tại**: 5 sub, 8 video, 97 view, mở 23/6/2025, mô tả "Spaceflight Media & Content Archive." | vidIQ `youtube_search` |
| Handle **@SpaceflightArchive** | **Đã có chủ** (HTTP 200): kênh UCdUs6SArwBbsfRlvpI4FIKg, tên "Spaceflight Archive", 0 video, 0 sub, mở 27/3/2025. Sếp xác nhận 19/12: không phải kênh của Sếp | youtube.com + vidIQ `get_channels_by_ids` |
| @SpaceflightArchives | Có chủ: "Space flight archives" (Uganda, 1 sub, 6 video) | youtube.com + vidIQ |
| @MissionTapes | Có chủ: "Mission Tapes" (Canada, 251 sub, 424 video) | youtube.com + vidIQ |
| @LoopTapes | Có chủ | youtube.com |
| @TheSpaceflightArchive, @SpaceflightArchiveHQ, @SpaceflightArchiveTV, @SpaceflightArchiveEN, @SpaceflightArchiveFiles, @SpaceflightArchiveTapes, @SpaceflightArchiveDocs, @SpaceflightArchiveOfficial, @Spaceflight.Archive, @Spaceflight-Archive, @FlightLoopArchive, @TheFlightLoop, @AirToGroundArchive, @CapcomTapes, @MissionAudioArchive, @TheActualMissionAudio | HTTP **404** (chưa thấy kênh nào dùng) | youtube.com, 2026-12-19 |

**Mức chắc chắn:** 404 nghĩa là hiện không có kênh công khai dùng handle đó → **khả năng còn trống: trung bình–cao**, nhưng không loại trừ handle bị YouTube giữ chỗ/khóa hoặc vừa có người lấy. Chỉ ô chọn handle trong YouTube Studio mới xác nhận chắc chắn.
