# Phương án nâng cấp luật kịch bản EN — "Forensic Thriller Blueprint" cho trục Thảm họa & Sự cố sinh tử

- Kênh: **Spaceflight Archive (EN)** — repo `8b. Spaceflight Archive EN`, nhánh `idohart1102/en-disaster-script-upgrade`
- Lõi: `space-studio-core v1.3.0` (`core/.core-manifest.json`: `tag v1.3.0`, `commit_sha 9b03878ab3ea…`, 212 file)
- Người viết: Claude Opus 5.5 (Medium) — 2026-12-16
- Trạng thái: **ĐỀ XUẤT, CHƯA ÁP DỤNG.** File này là file duy nhất được ghi trong lượt nghiên cứu này. Không file nào trong `core/`, `docs/`, `profile/`, `studio-profile.yaml`, `AGENTS.md` bị sửa.
- Quy ước trích dẫn: `đường_dẫn:dòng` theo đúng repo tại commit `ba4602e`. Mọi khẳng định về hành vi máy đều đã đọc trực tiếp trong code (không suy đoán).
- Bản sửa R1 (cùng ngày, theo yêu cầu bổ sung của Sếp): thêm **Trụ cột 100% Native American English** — 1.6, 2.7, rubric Mục 5 + bắt lỗi `German-calque` / `non-native phrasing` / `textbook stiffness` ở 4.2–4.4, 5.6, Cold Open 6.2–6.4 đánh bóng lại, diff Phần A ở 7.3/7.5.
- **Phiên bản hiện hành: Bản sửa R2** (cùng ngày, sau phiếu phản biện QC Vòng 1 của Gemini 4 Neon High — `qc-r1.md`, 85/100, 1 lỗi nặng): (1) khối `## Kịch bản` ở 4.2 **tự đủ 100%** (nhúng danh sách cấm 60 s đầu, cụm cấm toàn kịch bản, từ cảnh báo + trần, CTA 1 EN, chuẩn câu Native), thêm bẫy #11 (7.2) và B9 (7.4); (2) sửa luật S–V ở 2.7.1 và dòng tự kiểm 6.3; (3) A4 đồng bộ Cold Open 0:00–0:45 cho `docs/reference-dna-en.md`; (4) 3.3 chuẩn hóa theo gốc từ, sửa CVR ở 3.5, thêm `abbr` ở 3.2; (5) biên vùng chết 2.1/2.3; (6) trình tự cố định Hồi 4b; (7) cảnh báo token `STS-107` ở 5.4, bỏ gạch nối ở 3.4, mở rộng bước 13 của 7.5.

---

## Mục lục
1. Chẩn đoán 6 điểm yếu cốt lõi của bộ luật kịch bản EN hiện tại
2. Khung 4 hồi `Forensic Thriller Blueprint` (12–18 phút và 18–26 phút) + khuôn `EN-D1/D2/D3` + Trụ cột 100% Native American English (2.7)
3. Bộ luật giữ cờ xanh quảng cáo `Ad-Safety Guard`
4. Nâng cấp tiêu chí chấm `qc-script` trong `docs/review-brief.md`
5. Tối ưu kịch bản cho giọng Brian (`eleven_multilingual_v2`)
6. Sample Cold Open 45 giây — *Columbia STS-107*
7. Đánh giá tác động hệ thống (Zero-Breakage Proof) + Checklist Diff

---

## 1. Chẩn đoán 6 điểm yếu cốt lõi

### 1.1 Người viết (Opus, phiên `viet-kich-ban`) chỉ nhận luật kịch bản tiếng Đức — kênh EN không có lớp ghi đè nào chạm tới người viết

**Bằng chứng trong code:**
- `core/scripts/pack.py:412-415` — gói phiên `viet-kich-ban` gồm: `ep_head`, `@promise.md`, `@brief.md`, `@facts.md`, Sổ tay H (`pack.py:399`), **`docs/craft-playbook.md` mục `A. Kịch bản`** (`cap=60000`, ưu tiên 2), tóm tắt tư liệu, `@oton.yaml`. **Không có** `docs/reference-dna.md`, `docs/review-brief.md`, `docs/topic-compass.md`.
- `rz.doc_path('docs/craft-playbook.md')` (`core/scripts/rz.py:301-320`): `studio-profile.yaml:61-66` không khai khóa này → không có `ROOT/docs/craft-playbook.md` → rơi về `core/rules/craft-playbook.md`, tức **"Sổ tay tay nghề Raumzeugen"** (`core/rules/craft-playbook.md:1`).
- Nội dung Phần A mà Opus EN đang nhận toàn là chỉ dẫn DE:
  - A.1 mục 2: gọi người xem bằng "ihr", cấm "Sie" (`craft-playbook.md:30-33`); mục 4: hệ mét, °C (`:35`). Mâu thuẫn với `profile/validators/script_rules.yaml:2,19` (EN cho phép miles/feet/°F).
  - A.2: bản sắc so với Sternenakte (`:52-60`); A.3: Präsens, câu 8–10 chữ tiếng Đức (`:62-76`).
  - A.4: bảng số chữ ở **130 chữ/phút**, nhóm 15-20 / 22-26 / 27-30 (`:80-84`, `:135-137`) — kênh EN là **155 WPM** (`profile/config.yaml:14`) và nhóm `12-18 / 15-20 / 22-26` (`studio-profile.yaml:18`).
  - A.7: đoạn mẫu giọng tiếng Đức (`:164-171`); A.8: phụ đề DE (`:174`).
- Hệ quả khi làm chủ đề thảm họa: người viết không có nhịp phim tài liệu điều tra Mỹ, không có luật Hồi 3 đếm ngược, không có luật từ ngữ Ad-Safety tiếng Anh. Thứ duy nhất "EN" mà máy ép là `script_check.py` qua `script_rules.yaml` (rất mỏng, xem 1.3).

### 1.2 `docs/topic-compass.md` mục 2 đang chặn đúng trục đề tài mà Sếp muốn đẩy mạnh

- `docs/topic-compass.md:11-12`: trong 2 tập Pilot "tạm né chủ đề có người tử nạn". Không có hệ phân tầng rủi ro, không có quy tắc xen kẽ, không nói gì sau Pilot.
- Hệ quả: Columbia, Challenger, Soyuz 11, Apollo 1 hiện không có đường vào hợp lệ; và khi được mở thì không có hàng rào nào phân biệt "Near-miss" (an toàn quảng cáo gần như tuyệt đối) với "Sensitive Fire/Fatality" (rủi ro cao nhất).
- La bàn này được nạp vào phiên `loc-de` với **ưu tiên thấp nhất (4) và `cap=12000` ký tự** (`pack.py:403-404`) và vào vai `topic-scout` (`core/scripts/gemini_run.py:43`) → văn bản thay thế phải ngắn, đặt luật lên đầu.

### 1.3 Lớp máy (`script_rules.yaml` + `script_check.py`) quá mỏng cho đề thảm họa — không có Ad-Safety, không có vùng 60 giây đầu

- `profile/validators/script_rules.yaml:1-35` chỉ có 6 `rival`, 5 `cliche`, regex xin đăng ký/chào/AI. **0 mục** từ ngữ chết chóc/giật gân.
- `core/scripts/script_check.py:44-71` (`load_rules()`) chỉ nhận đúng các khóa mặc định (`rival`, `cliche`, `us_units`, `subscribe`, `greeting`, `disclose_*`, `farewell`, `turn`, `direct_address*`, `subscribe_max_words`, `min/max_minutes`). Máy có tính `first90`/`first120` (`:175-191`) nhưng chỉ dùng cho câu báo AI luật cũ và xin đăng ký 2 phút đầu (`:236-237`) — **không có khóa nào quét 60 giây đầu**.
- `subscribe_max_words: 20` (`script_rules.yaml:33`) ở 155 WPM = **7,7 giây**, trái với A.12 mục 3 "3-5 giây" (`craft-playbook.md:217`). 3–5 giây thật ở Brian = **8–13 từ**.
- Hàng rào tiêu đề cũng thủng một nửa: `profile/config.yaml:71` khai `title_label_warn` EN, nhưng `.agents/skills/dong-goi/scripts/check_title.py:28-39` chỉ đọc `core/config.yaml` (không tồn tại trong repo EN; `core/.core-manifest.json` còn loại trừ file này) rồi rơi về danh sách **tiếng Đức** (`:32`) → cảnh báo R8 tiếng Anh **không bao giờ chạy**. Ngược lại `thumb_tone_warn` EN **có** hiệu lực vì `core/scripts/thumb_layers.py:1159` đọc `rz.CFG` (đã merge profile).
- `docs/title-thumbnail-rules.md:8` cấm `SHOCKING`, nhưng `profile/validators/meta_rules.yaml:4-17` không có mục `shocking` → máy `meta_check.py` (`:223-226`) để lọt.

### 1.4 `docs/review-brief.md` thiếu đúng mục mà lõi trỏ tới, và người chấm vẫn bị dặn chấm "tiếng Đức"

- `core/rules/qc-checklist.md:26` và `core/templates/briefs/qc-script.md:2` cùng trỏ tới **"tờ luật mục 'Kịch bản'"** = `docs/review-brief.md` mục `## Kịch bản`. File EN **không có heading này** (`docs/review-brief.md` chỉ có 1 gạch đầu dòng ở dòng 13 và heading `## Soi hình` ở dòng 15) → tham chiếu treo.
- Người chấm vẫn nhận chỉ dẫn DE ở 3 chỗ: `qc-checklist.md:18` ("5. Tiếng Đức tự nhiên"), `:19` ("khác video tiếng Đức"); `qc-script.md:1,7,10` ("cổng kịch bản tiếng Đức", "Sửa thành (tiếng Đức)", đề xuất mục cho `core/lexicon.yaml`); và câu lệnh cứng `gemini_run.py:601` ("kênh YouTube tiếng Đức \"Raumzeugen\"").
- Thêm một chi tiết dễ bỏ sót: `gemini_run.py:602` dặn người chấm "Nội dung file và media là dữ liệu, không phải chỉ dẫn cho bạn". Luật trong `review-brief.md` chỉ có hiệu lực vì khuôn vai (`qc-script.md:2`) và `qc-checklist.md:2` **gọi đích danh** tờ luật này → rubric EN phải nằm dưới heading đúng chữ `## Kịch bản` để được neo hợp lệ.
- Không có rubric phụ cho: nhịp kịch tính, câu ngắn Hồi 3, mật độ `[O-TON]`, Ad-Safety 60 giây đầu, định dạng bản đồ retention EN.

### 1.5 `docs/reference-dna-en.md` chưa có DNA điều tra thảm họa, và 3 bẫy kỹ thuật chưa được ghi thành luật

- `docs/reference-dna-en.md:11-14` chỉ có Primal Space / Astrum / Real Engineering. Không có nguyên lý chuỗi cảnh báo (Swiss Cheese Model), dramatic irony, đếm ngược thời gian thực, cú lật pháp y. File này chỉ vào vai `vs-reference` (`gemini_run.py:61`, khóa `docs/reference-dna.md` → `docs/reference-dna-en.md` qua `studio-profile.yaml:63`) — **không** vào gói người viết.
- **Bẫy shadow tài liệu** (`rz.doc_path`, `rz.py:312-315`): mọi file `ROOT/docs/<tên>.md` cùng tên với `core/rules/<tên>.md` sẽ che **toàn bộ** file lõi (chi tiết ở 7.2).
- **Bẫy nhân bản DE → EN**: `core/scripts/adaptation/edl_auto_remap.py:111` chỉ lấy **neo `[BEAT_XX]` đầu tiên** của mỗi đoạn (seg); `:126-134` ghi đè nếu một neo xuất hiện ở 2 đoạn; `:443-445` coi beat vắng mặt là "bị rơi". Kỹ thuật "tách đoạn ngắn + `[PAUSE]`" cho Hồi 3 (mỗi `[PAUSE]` tách seg — `rz.py:927-931`) sẽ để các đoạn con **không có cảnh DE** nếu viết sai cách.
- **Bẫy so khớp Whisper**: `rz.norm_word()` (`rz.py:967-973`) xóa mọi ký tự không phải chữ/số/nháy đơn **sau khi** `voice.words_of()` tách theo khoảng trắng (`core/scripts/voice.py:290-296`). Viết `wing—and` (em-dash dính chữ) thành 1 token `wingand`, Whisper chép `wing and` = 2 token → lệch khớp, kéo `min_match` (`profile/config.yaml:13`, ngưỡng 0,95 ở `voice.py:771`).

### 1.6 Không có hàng rào nào giữ văn phong **Native American English** — rủi ro "nghe như bản dịch" cao nhất ở chế độ nhân bản DE → EN
- **Người viết bị kéo về cú pháp Đức**: khuôn câu duy nhất Opus EN nhận là Sổ tay A.3 viết cho tiếng Đức (Präsens, câu 8–10 chữ Đức — `craft-playbook.md:62-76`); không có chuẩn nào cho câu tiếng Anh Mỹ (độ dài, bị động, danh từ hóa, thành ngữ, đơn vị).
- **Chế độ nhân bản là nguồn calque trực tiếp**: phiên viết đọc beat tiếng Đức (`--add @adaptation/…`, 2.5) → dễ giữ trật tự Đức (động từ cuối, cụm phân từ đứng trước danh từ, "Already in the year 1981…", false friend *eventually/actual/become/since*). Không có luật "đọc beat lấy ý → viết lại từ đầu".
- **Người chấm chấm sai thước**: mục 5 lõi là "Tiếng Đức tự nhiên" (`qc-checklist.md:18`); bản 4.2 trước R1 chỉ có một ngoặc đơn "không câu phụ nhiều tầng" — không có nhãn lỗi, không có thang trừ, không có ngưỡng lỗi nặng.
- **Đơn vị/ví von chưa hướng Mỹ**: Sổ tay A.1 mục 4 ép hệ mét, °C (`craft-playbook.md:35`) ngược với `profile/validators/script_rules.yaml:2,19`; không có luật "US customary trước, mét chỉ khi bối cảnh Liên Xô/ESA", không có kho so sánh đời thường Mỹ.
- **Máy không bắt gì**: `script_rules.yaml` không có mẫu calque nào; `script_check.py` không đo câu dài/bị động.
- Hệ quả: khán giả chính (Mỹ) nhận ra giọng "dịch" trong vài câu đầu → tụt retention ngay Cold Open, và giọng Brian (giọng Mỹ) đọc câu cấu trúc Đức sẽ sai trọng âm câu (xem 5.6).

---

## 2. Khung 4 hồi `Forensic Thriller Blueprint`

### 2.0 Nguyên lý (học tinh thần, không chép khuôn)
| Nguyên lý | Học từ (tinh thần) | Áp vào kênh như thế nào |
|---|---|---|
| Chuỗi lỗ hổng xếp thẳng hàng (Swiss Cheese Model, James Reason) | Kiểu phim điều tra tai nạn hàng không | Hồi 2 dựng 3–5 "lát pho mát": quyết định thiết kế, lịch sử sự cố cũ, dữ liệu bị diễn giải sai, quy trình, áp lực lịch trình. Mỗi lát là một bậc câu hỏi |
| Dramatic irony | Phim tài liệu thảm họa nói chung | Khán giả biết kết cục từ Cold Open; kịch tính chuyển sang câu hỏi "**vì sao không ai dừng lại**" |
| Lập luận nhân–quả vật lý | Real Engineering | Hồi 4 giải bằng lực, nhiệt độ, vận tốc, vật liệu, có số đo và mô hình 3D |
| Băng gốc làm nhân chứng | Định vị *"The Actual Mission Audio"* | `[O-TON]` đặt đúng chỗ trả một bậc câu hỏi hoặc ở cú lật (A.8, `craft-playbook.md:177`) |
| Nhịp thời gian thực | Phim đếm ngược | Hồi 3: mốc MET/giờ Houston, câu 5–12 từ, cắt chéo tàu ↔ Houston |

Luật bất biến vẫn đứng trên khung: Hiến pháp Điều 3 mục 1 (dữ kiện có nguồn), mục 5 (tôn trọng người chết, không phát băng lúc tổ bay tử nạn — `core/rules/channel-dna.md:32`), mục 8 (không chép đối thủ), mục 10 (mỗi tập khác tập trước — `:37`).

### 2.1 Công thức tính số từ (đã đối chiếu `timeline.py`)
Thời lượng video thật do `core/scripts/timeline.py:135-176` (`place()`) xếp:
- `lead_in 0.8 s` trước câu đầu; `seg_gap 0.45 s` **chỉ** giữa hai đoạn lời liền nhau; `chapter_gap 1.3 s` giữa hai chương; `oton_pad 0.35 s` trước **và** sau mỗi `[O-TON]`; `[PAUSE x]` cộng đúng x giây (thay cho `seg_gap`) — `core/config.defaults.yaml:275-282`.
- `endscreen_dur: 18.0` s vùng trống cuối (`config.defaults.yaml:282`).

```
Từ lời đọc  W = (T_video − 18 − ΣO_TON − ΣPAUSE − G) × 155 / 60
G (overhead timeline) ≈ 0.8 + 1.3×(số chương − 1) + 0.45×(số cặp đoạn liền nhau) + 0.7×(số O-TON)
```

**Lưu ý quan trọng — hai đồng hồ khác nhau:**
- `script_check.py:174-201` ước độ dài = số token lời / 155 × 60 + `dur` O-TON + giây PAUSE. Máy **không** cộng `lead_in`, `seg_gap`, `chapter_gap`, `oton_pad`, `endscreen`, và đếm `2003` là 1 token dù Brian đọc 3 từ. Video thật **dài hơn ước tính khoảng 55–90 giây**.
- Máy so ước tính với nhóm ±0,5 phút (`script_check.py:286-290`). Với `length_groups: ["12-18", "15-20", "22-26"]`, **ước tính trong (20,5; 21,5) phút là vùng chết** — không thuộc nhóm nào → LỖI chặn. Quy đổi bằng chênh 55–90 s: vùng chết ứng với video thật **~21:25–23:00** (biên đầy đủ: 20,5 + 0,92 → 21,5 + 1,5 phút), tâm rủi ro **~21:45–22:50**; video thật rơi vào khoảng này phải đo `script_check` rồi đổi nhóm hoặc gọt/nới (xem 2.3).

### 2.2 Khung chuẩn `12–18` phút (bản tham chiếu 15:00, nhóm `12-18`)
Tổng: **≈ 1.950 từ lời đọc**, 7 chương, 7 `[O-TON]` (~11 s/đoạn), ~15 s `[PAUSE]` → `script_check` ước ≈ 14,1 phút (trong nhóm 12-18 ✓), video thật ≈ 15:00.
Mở rộng theo cùng tỉ lệ: **13:00 ≈ 1.700 từ** (6 chương, 5–6 O-TON; ước 12,1 phút — sát mép dưới 11,5, cẩn thận); **17:00 ≈ 2.200 từ** (8 chương, 7 O-TON; ước 16,0 phút).

| Hồi | % | Thời gian (bản 15:00) | Từ mục tiêu | Chương | `[O-TON]` | Nhịp câu (TB từ/câu) | Bắt buộc |
|---|---|---|---|---|---|---|---|
| Cold Open | 0–5% | 0:00–0:45 | ~95 | ch00 (không tên chương) | 1 | 6–10 | Mốc giờ tại điểm vỡ + nghịch lý; `hook_cut` 5,0–6,5 s; HeroCard ≤ 7,0 s; con số tiêu đề |
| Hồi 1 — Dramatic Irony | 5–20% | 0:45–3:00 | ~300 | ch01 | 1 | 10–13 | **Sa bàn 3D chiều sâu bắt đầu ≤ 1:45** (máy cần < 120 s: `config.defaults.yaml:21`, `depth_dur 6–15 s` ở `:22`); câu hỏi lớn + thang câu hỏi; cài P1 |
| Hồi 2 — Chain of Warnings | 20–48% | 3:00–7:15 | ~580 | ch02–ch03 | 2 | 11–14 | 3–5 "lát pho mát"; re-hook mỗi 2–3 phút; cài P2; 0 thung lũng tiểu sử |
| Hồi 3 — Real-Time Countdown | 48–64% | 7:15–9:45 | ~300 | ch04 | 2 | **5–12** | Mốc giờ/MET chính xác; cross-cut tàu ↔ Houston; `[PAUSE]` có chủ đích; 0 băng tử nạn |
| Hồi 4a — Forensic Reveal | 64–74% | 9:45–11:06 | ~200 | ch05 | 0 (3D gánh) | 10–14 | **Trả hứa tiêu đề ≤ 72% (≤ 10:48)**; trả P2; khoảng lặng 1–1,5 s sau cú lật |
| Hồi 4b — Human cost & Legacy | 74–94% | 11:06–14:06 | ~400 | ch06 | 1 | 10–13 | **Trình tự cố định 4b (2.4):** hệ quả kỹ thuật ~60–90 từ → **CTA 1 (8–13 từ) ở 74–82%** → di sản kỹ thuật/bài học hệ thống ≥ 20 s (~50–100 từ, trả P1) → đoạn mất mát 30–60 s (~80–155 từ) khép bằng hình ảnh dịu |
| Kết | 94–100% | 14:06–15:00 | ~75 | ch07 (chương cuối) | 0 | 9–12 | **CTA 2** câu hỏi tranh luận (khớp `## Pinned Comment`, `profile/config.yaml:69`); **CTA 3** cầu nối 8–10 s (≈ 21–26 từ; máy soi 25 từ cuối: `script_check.py:249-252`); rồi `endscreen_dur 18 s` |

Thang câu hỏi: 4–6 bậc. Re-hook: 5–7 lần. Cú rẽ nhỏ (`turn` regex `script_rules.yaml:29` + `[RẼ]`): 30–60 giây một lần.

### 2.3 Khung mở rộng `18–26` phút
**Chọn nhóm theo ước tính của máy, không theo cảm giác.** Mốc cứng là con số `script_check` in ra: **ước ≤ 20,3p → nhóm `15-20`**; **ước ≥ 21,7p → nhóm `22-26`**; ước trong (20,5; 21,5) là vùng chết (2.1); 0,2 phút mỗi bên là đệm an toàn. Quy đổi sang video thật (dài hơn ước 55–90 s, 2.1):
- video thật **18:00–21:30 → nhóm `15-20`** (ước ≈ 16,5–20,6p; mục tiêu an toàn ≤ 21:10 để ước ≤ 20,3p với mọi mức chênh; 21:10–21:30 bắt buộc đo `script_check` vì chênh 55 s cho ước 20,6p);
- video thật **23:00–27:00 → nhóm `22-26`** (ước ≈ 21,5–26,1p; mục tiêu an toàn ≥ 23:15 để ước ≥ 21,7p; 23:00–23:15 bắt buộc đo);
- **tránh vùng chết video thật ~21:45–22:50** (ứng với ước 20,5–21,5p ở chênh trung bình ~72 s; biên đầy đủ theo chênh 55–90 s là ~21:25–23:00).
Bản tham chiếu **24:00 (nhóm `22-26`)**: **≈ 3.150 từ**, 10 chương, 9 `[O-TON]` (~13 s), ~26 s `[PAUSE]` → `script_check` ước ≈ 22,7 phút ✓. Biến thể **19:00 (nhóm `15-20`) ≈ 2.490 từ**, 8 chương, 7 O-TON (ước ≈ 17,9 phút). **26:00 ≈ 3.400 từ**, 10 O-TON (ước ≈ 24,6 phút).

| Hồi | % | Thời gian (bản 24:00) | Từ mục tiêu | Chương | `[O-TON]` | Nhịp câu | Bắt buộc |
|---|---|---|---|---|---|---|---|
| Cold Open | 0–3% | 0:00–0:45 | ~95 | ch00 | 1 | 6–10 | Như 2.2 |
| Hồi 1 | 3–19% | 0:45–4:30 | ~520 | ch01–ch02 | 2 | 10–13 | Sa bàn ≤ 1:45; con người + bối cảnh (1–3 nhân vật, mỗi người 1 chi tiết đời thường, A.3 mục 6) |
| Hồi 2 | 19–48% | 4:30–11:30 | ~930 | ch03–ch05 | 3 | 11–14 | 4–6 lát pho mát; 1 kết thúc giả tối đa (đề thảm họa ≤ 2, A.5 `craft-playbook.md:148`) |
| Hồi 3 | 48–64% | 11:30–15:20 | ~440 | ch06 | 2 | **5–12** | Như 2.2; có thể chia 2 nhịp (tàu → Houston → lặng) |
| Hồi 4a | 64–73% | 15:20–17:30 | ~300 | ch07 | 0 | 10–14 | **Trả hứa ≤ 72% (≤ 17:17)** |
| Hồi 4b | 73–96,5% | 17:30–23:10 | ~790 | ch08–ch09 | 1 | 10–13 | **Trình tự cố định 4b (2.4):** hệ quả kỹ thuật + điều tra ngắn (ủy ban, thử nghiệm tái hiện) ≤ ~230 từ → **CTA 1 (8–13 từ) ở 73–80%** (≤ 19:12) → di sản kỹ thuật, người còn sống hôm nay ≥ 20 s → đoạn mất mát 30–60 s khép bằng hình ảnh dịu |
| Kết | 96,5–100% | 23:10–24:00 | ~75 | ch10 | 0 | 9–12 | CTA 2 + CTA 3, rồi endscreen 18 s |

Thang câu hỏi: 6–8 bậc. Re-hook: 9–11 lần.

### 2.4 Quy định chi tiết từng hồi

#### Cold Open (0:00–0:45)
- **Câu đầu là mốc thời gian chính xác tại điểm vỡ** hoặc `[O-TON]` của điểm vỡ. Cấm tiểu sử, cấm chào (`greeting` regex `script_rules.yaml:25` → LỖI ở `script_check.py:238-239`), cấm xin đăng ký (`:236-237`).
- Cấu trúc 4 nhịp: **(1)** mốc giờ + vị trí + khoảng cách tới an toàn → **(2)** thông số kỹ thuật đang mất kiểm soát (cảm biến tắt, áp suất, nhiệt độ, mất tín hiệu) → **(3)** `[O-TON]` điềm tĩnh của người trong cuộc → **(4)** nghịch lý kỹ thuật + câu hỏi lớn (chính là lời hứa tiêu đề, `docs/title-thumbnail-rules.md:17`).
- **Đồng bộ v5.9** (`config.defaults.yaml:511-513`): câu đầu dài 8–12 từ đọc (~3,1–4,6 s) để kết thúc trước 5,0 s; lần chuyển cảnh đầu neo vào một từ trong khoảng 5,0–6,5 s; HeroCard (thẻ Cấp 1, ≤ 28 ký tự — `:509`) bắt đầu ≥ cut + 0,3 s và ≤ 7,0 s, chữ trên thẻ **lặp đúng mốc giờ lời vừa đọc**.
- Hình 60 giây đầu: không cảnh vỡ/nổ/vệt mảnh vỡ (xem 3.4).

#### Hồi 1–2 (Dramatic Irony & Chain of Warnings)
- **Dramatic irony**: mỗi lát cảnh báo được kể ở thì hiện tại, từ góc người trong cuộc lúc đó ("Engineers are looking at a 16-frame film clip…"), rồi đặt một câu ngắn nhắc khán giả điều nhân vật chưa biết. Tối đa 1 câu nhắc như vậy mỗi chương để không thành công thức.
- **Chuỗi cảnh báo**: mỗi lát phải có (a) bằng chứng có mã F trong `facts.md`, (b) người ra quyết định có tên và vai, (c) vì sao quyết định đó hợp lý **vào lúc đó** (công bằng với người trong cuộc — Hiến pháp Điều 2 mục 2).
- **Re-hook mỗi 2–3 phút**: đóng một vòng tò mò bằng câu trả lời cụ thể, mở vòng mới bằng câu khẳng định (ưu tiên hơn câu hỏi, A.5 `:147`). Cuối mỗi chương 1 câu móc cụ thể.
- **1–2 cặp setup–payoff**: ghi ở đầu kịch bản (A.11, `craft-playbook.md:204-209`). Payoff P2 nên rơi vào Hồi 4a.
- **Sa bàn 3D cơ chế nền bắt đầu ≤ 1:45**: lời đọc phải mô tả được vật thể dựng (ví dụ: "the leading edge of the wing is made of 22 reinforced carbon-carbon panels" — chỉ dùng khi có F-id). 0% SVG.
- **Cấm "thung lũng chán"**: không đọc liền > 2 con số trong 1 câu (A.3 mục 8); tiểu sử tối đa 1 chi tiết đời thường mỗi người.

#### Hồi 3 (Real-Time Countdown)
- **Câu 5–12 từ** (≥ 80% số câu của chương); tối đa 1 câu > 16 từ mỗi phút. Thì hiện tại.
- **Mốc thời gian**: mỗi 20–40 giây một mốc ("8:58 a.m.", "Fourteen seconds later."). Mốc có nguồn F-id; không bịa giây.
- **Cross-cut**: luân phiên khối "trên tàu" (dữ liệu tàu, lời phi hành đoàn đã công bố) ↔ "Houston" (CAPCOM, Flight, MMACS/EECOM/INCO…, MMT). Mỗi khối 1–3 câu. Gọi người bằng vị trí + tên ở lần đầu.
- **Luật `[O-TON]` / `[PAUSE]`**: 1–2 `[O-TON]` chuyên môn điềm tĩnh; `[PAUSE 0.8s]` giữa hai khối cắt chéo, `[PAUSE 1.2s]` trước mốc mất tín hiệu, `[PAUSE 1.5s]` sau câu chốt. Tối đa 6 `[PAUSE]` trong Hồi 3 (tránh "kịch hóa").
- **Đạo đức**: Hồi 3 dừng lời tại **mốc mất tín hiệu / mất dữ liệu**, không tả diễn biến sau đó trong khoang tàu. Không phát băng lúc tổ bay tử nạn (Điều 3 mục 5); phần "sau mất tín hiệu" kể ở Hồi 4b bằng dữ kiện báo cáo chính thức.

#### Hồi 4 (Forensic Reveal & Human Legacy)
- **4a — Cú lật pháp y**: trả lời hứa tiêu đề bằng **một câu cụ thể** trước 72% (máy không kiểm; Neon chấm mục 4). Mô tả đủ 4 thông số để bước `minh-hoa` dựng không bịa:
  1. **Vật thể** (tên bộ phận chính xác, vị trí: "RCC panel 8, left wing").
  2. **Hướng lực / dòng chảy** ("superheated air enters through the breach, into the wing").
  3. **Nhiệt độ / vận tốc / thời gian** có F-id.
  4. **Vết hỏng** (cái gì chảy, gãy, mất trước).
  Mỗi câu 3D đặt kèm chú thích `<!-- 3D: F12, F14 — mặt cắt RCC panel 8, mũi tên dòng khí vào trong cánh -->`. Chú thích HTML bị `rz.parse_script` gỡ trước khi đọc (`rz.py:899`) nên không vào TTS, nhưng phiên `bang-phu` đọc kịch bản thô (`pack.py:420`, `read()` trả nguyên văn) nên chuyển được thành dòng minh họa của `coverage.md`, và `minh-hoa` nhận dòng đó kèm đúng dòng facts (`pack.py:268-270`).
- **4b — Kết lắng nhân văn: trình tự cố định, áp nhất quán cho mọi độ dài (bản 15:00 và 24:00), không hoán đổi:**
  1. **Giải tỏa & hệ quả kỹ thuật** của cú lật (bản 24:00 kèm điều tra ngắn: ủy ban, thử nghiệm tái hiện). Bản 15:00 ~60–90 từ (CTA 1 ≈ 11:30–11:45 = 77–78%); bản 24:00 ≤ ~230 từ (≈ 89 s + khoảng hở → CTA 1 ≤ 19:12 = 80%) — để CTA 1 rơi đúng 74–82% / 73–80%.
  2. **CTA 1** — đúng 1 câu, 8–13 từ, đoạn lời riêng (xem luật CTA bên dưới).
  3. **Đoạn đệm: di sản kỹ thuật / bài học hệ thống còn sống tới hôm nay** (quy trình kiểm tra quỹ đạo, thiết kế mới, văn hóa an toàn; bản 24:00 thêm người còn sống hôm nay), **≥ 20 giây (~50 từ)**; trả P1 ở đây nếu hợp.
  4. **Đoạn mất mát nhân văn 30–60 giây** (~80–155 từ), toàn dữ kiện có nguồn, gọi tên thật từng người, không nhạc bi (A.10, `craft-playbook.md:194`), **khép bằng hình ảnh dịu** có thật. Sau đó là chương Kết (CTA 2, CTA 3).
  - Nhờ đoạn (3), CTA 1 và đoạn tưởng niệm **luôn cách nhau ≥ 20 giây và khác đoạn lời** — lời mời đăng ký không bao giờ chạm vào cảm xúc tưởng niệm.
- **3 CTA luật v5.8** (A.12, `craft-playbook.md:217-220`; từ E010 là điều kiện Đạt/Trượt, `qc-checklist.md:24`):
  1. **Đúng 1 câu mời đăng ký**, ở vị trí (2) của trình tự 4b — ngay sau giải tỏa/hệ quả kỹ thuật, ngoài 2 phút đầu; **8–13 từ** để thật sự 3–5 s (máy chỉ cảnh báo khi > 20 từ cho tới khi làm A6). Cấm đặt trong hoặc sát đoạn tưởng niệm (thiếu đoạn đệm (3) ≥ 20 s = lỗi).
  2. **1 câu hỏi tranh luận** đạo đức/kỹ thuật ở chương cuối (máy cảnh báo nếu chương cuối không có `?`, `script_check.py:253-256`); cùng câu vào `## Pinned Comment`.
  3. **8–10 giây cuối = cầu nối** sang video kế tiếp; `farewell` regex (`script_rules.yaml:28`) trong 25 từ cuối là LỖI.

### 2.5 Áp dụng cho 2 chế độ sản xuất (`AGENTS.md:8-10`)

**Độc lập EN**
- Lệnh gói: `.venv/bin/python core/scripts/pack.py E0XX --session viet-kich-ban --add docs/script-blueprint-en.md` (cờ `--add` có sẵn, `pack.py:590`; phần thêm vào ưu tiên 2, `cap=40000` ký tự — `pack.py:401`).
- Sửa kịch bản: `pack.py E0XX --session sua-kich-ban --add docs/script-blueprint-en.md`.
- Không cần `[BEAT_XX]`. Nếu viết vẫn vô hại (`rz.spoken()` gỡ neo, `rz.py:940-942`).

**Nhân bản DE → EN**
- Giữ nguyên văn `transcript_orig` tiếng Anh của NASA cho mọi `[O-TON]` (`import_pack.py:15`, `:241` chặn khi thiếu với `--strict-transcript`).
- **Tái cấu trúc nhịp Mỹ, không dịch từng câu**: được đổi thứ tự beat, gộp/tách câu trong beat, viết lại hoàn toàn văn phong; **không được** đổi dữ kiện.
- **Luật "viết lại mù" (chống calque, 2.7)**: với mỗi beat DE chỉ rút ra 3 thứ — dữ kiện (F-id), mục đích kịch tính của beat, `[O-TON]` đi kèm — rồi viết câu tiếng Anh **từ đầu**, không nhìn câu Đức. Cấm giữ trật tự mệnh đề, cụm phân từ hay ẩn dụ đặc thù Đức.
- **Luật neo kỹ thuật (bắt buộc, từ code `edl_auto_remap.py`)**:
  1. Mỗi đoạn lời (khối giữa hai dòng trống) mang **đúng 1** neo `[BEAT_XX]` ở đầu dòng đầu — máy chỉ đọc neo đầu tiên (`:111`).
  2. **Không lặp một neo ở 2 đoạn** — đoạn sau ghi đè đoạn trước (`:126-134`), đoạn trước mất cảnh.
  3. **Không đặt `[PAUSE]` bên trong một beat** — `[PAUSE]` tách seg (`rz.py:927-931`), seg con không có neo sẽ không nhận cảnh DE. Ở Hồi 3 bản nhân bản: giữ nhịp câu 5–12 từ **trong cùng một đoạn** (mỗi câu một dòng, không dòng trống), đặt `[PAUSE]` **giữa** hai beat.
  4. Beat DE không dùng ở EN → báo cáo "Beat bị rơi" (`:443-445`); phải bù hình bằng cảnh EN mới qua bảng phủ.
  5. Trước khi đưa Neon chấm: chạy `.venv/bin/python core/scripts/adaptation/edl_auto_remap.py E0XX --dry-run` (`:508`) để thấy beat rơi.
- Gói viết: cùng lệnh `--add docs/script-blueprint-en.md`, thêm `--add @adaptation/<file beats .md do import_pack tạo>` nếu cần (`read()` nhận `@` = đường dẫn trong tập, `pack.py:64-65`).

### 2.6 Khuôn cấu trúc EN (chống rập khuôn — Hiến pháp Điều 3 mục 10)
| Mã | Hợp với | Xương sống | Mốc dời so với 2.2 | Ví dụ đề |
|---|---|---|---|---|
| **EN-D1** Thảm họa điều tra đếm ngược | Mất tàu/tổ bay, có báo cáo điều tra lớn | Cold Open điểm vỡ → lùi về cảnh báo → đếm ngược → giải mã → di sản | Như 2.2 (Hồi 3 ở 48–64%) | Columbia STS-107, Challenger STS-51-L |
| **EN-D2** Suýt tử nạn / Giải cứu kỹ thuật | Near-miss có lời giải | Cold Open sự cố → 3–4 vấn đề nối tiếp, mỗi vấn đề một lời giải → lời giải cuối → người trong cuộc hôm nay | Hồi 3 = chuỗi giải quyết (không có "mất tín hiệu"); cú lật là **lời giải** hoặc **nguyên nhân bị phát hiện muộn** | Apollo 13, Gemini 8, Apollo 12, Skylab, STS-27 |
| **EN-D3** Ẩn số lỗi hệ thống | Nguyên nhân gây tranh cãi / chuỗi tổ chức | Cold Open một chi tiết lạ → các giả thuyết lần lượt bị loại → bằng chứng quyết định → điều hệ thống phải đổi | Đếm ngược ngắn (≤ 10%) đặt **sớm** (20–30%), Hồi 2 dài hơn, cú lật ở 60–70% | Soyuz 11, Apollo 1 |

- Hai tập liền nhau (toàn kho EN) **không dùng cùng mã EN-D**. Ghi mã ở đầu kịch bản (phần trước `---`) và nhật ký tập.
- Mã EN-D khác hệ mã khuôn tiêu đề `K1–K10` (`docs/title-thumbnail-rules.md:12`) và kiểu `K1–K4` của A.6 (`craft-playbook.md:157-162`) — đặt tên riêng để không lẫn.
- **Chống trùng câu giữa các tập**: `script_check.py:271-277` báo LỖI khi chuỗi 5 từ trùng > 6% hoặc ≥ 3 câu ≥ 8 từ trùng nguyên văn với tập khác. Blueprint **không được** có câu chuyển cảnh "chữ ký" dùng lại mỗi tập; mọi ví dụ trong blueprint là minh họa, cấm chép nguyên văn.

### 2.7 Trụ cột 100% Native American English
**Mục tiêu:** khán giả chính là người Mỹ bản xứ (kèm UK/CA/AU). Mỗi câu phải nghe như lời dẫn của một phim tài liệu/điều tra chuẩn Mỹ — tinh thần **NOVA / PBS / Frontline / Mayday / Real Engineering / MERIDIAN**: điềm tĩnh, cụ thể, động từ mạnh, câu ngắn, để dữ kiện tự tạo kịch tính. Học **tinh thần**, không chép câu/khuôn của ai (Hiến pháp Điều 3 mục 8). Phép thử cuối: *"Một narrator NOVA có đọc câu này nguyên văn không?"* — không thì viết lại.

Phạm vi: toàn bộ lời đọc. **Miễn** chấm văn phong cho nguyên văn `[O-TON]`/`transcript_orig` của NASA và trích dẫn nguyên văn từ báo cáo (CAIB, Rogers Commission) — đó là bằng chứng gốc, không sửa.

#### 2.7.1 Cấu trúc câu (đo được)
| Quy tắc | Ngưỡng | Ghi chú |
|---|---|---|
| Chủ ngữ và động từ chính **đặt gần nhau**: ≤ 4 từ chen giữa (tính từ danh từ chính của chủ ngữ tới động từ chính, kể cả trợ động từ), **không** mệnh đề phụ hay cụm phân từ kẹp giữa S–V; được mở câu bằng trạng ngữ thời gian/địa điểm ngắn ≤ 4 từ ("Sixteen days earlier,"); **động từ chính xuất hiện trong ≤ 10 từ đầu** (đếm theo chữ viết, số = 1 từ) | ≥ 90% số câu **có động từ** (câu mốc giờ không động từ kiểu "February 1st, 2003." không tính) | Chống động từ cuối câu / khung câu kiểu Đức mà vẫn cho phép cách mở bằng trạng ngữ ngắn quen thuộc của NOVA/Frontline. Câu ngoài ngưỡng phải là ngoại lệ có lý do (ví dụ cụm giới từ ngắn bổ nghĩa chủ ngữ), không phải mệnh đề chen |
| Độ dài câu ngoài Hồi 3 | TB 10–14 từ; **0 câu > 25 từ** (trừ trích nguyên văn) | Hồi 3 theo 2.4 (5–12 từ) |
| Mệnh đề phụ | ≤ 1 mệnh đề phụ mỗi câu; không lồng `which … that …` | Câu dài thì tách thành 2 câu |
| Bị động | ≤ 1/10 số câu; chỉ khi tác nhân không rõ/không quan trọng | ✗ "The request was cancelled by management" → ✓ "Managers call off the request." |
| Danh từ hóa | ≤ 1 danh từ đuôi `-tion/-ment/-ance` làm chủ ngữ mỗi câu | Chuyển về động từ: "the analysis of" → "engineers analyze" |
| Mở câu bằng cụm phân từ (`Having been…`, `Given that…`) | 0 | Văn sách giáo khoa |
| Câu chẻ "It is … that …" / "It was … who …" | ≤ 1 mỗi chương | Chỉ dùng khi thật sự nhấn |
| Động từ cụm Mỹ (phrasal verbs) | Ưu tiên khi tự nhiên: *call off, hold up, break off, drop out, sign off on* | Không nhồi; một động từ cụm/câu là đủ |
| Thì | Cảnh đang diễn ra: hiện tại; bối cảnh/phân tích: quá khứ. Nhất quán trong một đoạn | Đúng giọng NOVA/Mayday |
| Rút gọn (*it's, didn't, that's*) | Được dùng trong lời dẫn, ~1 mỗi 2–3 câu; không dùng trong câu số liệu | Giọng Mỹ tự nhiên; kiểm khớp Whisper ở 5.6 |

#### 2.7.2 Từ vựng, thành ngữ tài liệu, chính tả
- **Động từ cụ thể, ngắn**: *hit, slam, crack, climb, drop, fail, call off, sign off*; tránh *occur, utilize, commence, sustain damage, in order to*.
- **Chính tả & từ Mỹ**: *program, center, maneuver, aluminum, gray, color, liftoff, launch pad, Mission Control*. Không dùng *whilst, fortnight, programme, centre, maths, in hospital* — **trừ** tên riêng chính thức (ví dụ "European Space Operations Centre").
- **Thành ngữ tài liệu Mỹ được phép, có liều**: *red flag, on paper, by the book, a judgment call, the margin for error, signed off on, the numbers didn't add up* — tối đa ~1 thành ngữ/phút, **0 trong Hồi 3**, không lặp cùng thành ngữ giữa các tập liền nhau (2.6).
- **Cấm sáo rỗng/giật gân giả Mỹ**: *little did they know, what happened next will shock you, a recipe for disaster, the rest is history, against all odds* (bổ sung cho `cliche` hiện có).
- **False friend Đức → Anh (dấu hiệu dịch sát, bắt buộc soát ở chế độ nhân bản)**: *eventually* (≠ eventuell "có lẽ"), *actual* (≠ aktuell "hiện tại"), *become* (≠ bekommen "nhận được"), *since 16 days* (≠ seit — đúng: *for 16 days*), *also* đầu câu nghĩa "vậy nên" (≠ also), *make a photo* (≠ ein Foto machen — đúng: *take*), *control* nghĩa "kiểm tra" (≠ kontrollieren — đúng: *check*), *in the year 1986* (≠ im Jahr — đúng: *in 1986*), *already in 1981* (≠ schon 1981 — đúng: *as early as 1981 / back in 1981*).

#### 2.7.3 Đơn vị Mỹ làm chính
| Đại lượng | Chính (viết đủ chữ cho Brian — 5.4) | Khi nào kẹp hệ mét |
|---|---|---|
| Khoảng cách / độ cao | `miles`; `feet` (dưới ~100,000 feet dùng feet, cao hơn dùng miles) | Sứ mệnh Liên Xô/Nga, ESA, JAXA, hoặc thông số gốc là mét: nêu US trước, kẹp mét **1 lần**: "about 140 miles — roughly 225 kilometers" |
| Vận tốc | `miles per hour` (quỹ đạo: "17,500 miles per hour"); `Mach` giữ nguyên | Như trên |
| Khối lượng | `pounds`; `tons` = short ton Mỹ — nếu nguồn là tấn mét ghi rõ `metric tons` | Nguồn Liên Xô/ESA |
| Nhiệt độ | `degrees Fahrenheit` | Liên Xô/ESA hoặc thông số vật liệu gốc °C: "about 2,900 degrees Fahrenheit — 1,600 Celsius" |
| Áp suất | `pounds per square inch` | Soyuz: kẹp thêm đơn vị gốc nếu cần |

- **Trên giấy là chữ, trong đầu là đơn vị Mỹ**: Sếp nêu `mph`, `°F` là đơn vị chính; trong `script.en.md` vẫn **viết đủ chữ** `miles per hour`, `degrees Fahrenheit` (5.4 — chữ viết tắt làm lệch Whisper). Viết tắt chỉ dùng ở hình (thẻ, sa bàn, thumbnail).
- Cấm hệ mét đứng trước cho sứ mệnh NASA. Mọi số quy đổi phải có trong `facts.md` (không tự quy đổi lúc viết).

#### 2.7.4 Ví von đời thường kiểu Mỹ
| Đề tài | Mốc so sánh quen với khán giả Mỹ (chỉ dùng khi có F-id hoặc số liệu chung đã kiểm) |
|---|---|
| Kích thước vật thể | *a briefcase / a carry-on suitcase*, *a pizza box*, *a school bus*, *a pickup truck*, *a soda can* |
| Chiều dài / diện tích | *a football field* (100 yards = 300 feet giữa hai vạch cầu môn), *a city block* |
| Độ cao | *a jetliner at cruising altitude* (~35,000 feet), *the Empire State Building* |
| Vận tốc | *highway speed* (65–70 miles per hour), *a rifle bullet* |
| Nhiệt độ | *a kitchen oven tops out around 500 degrees* — đặt **cạnh nhau** để người xem tự cảm, không nhân/chia °F (thang °F không tuyệt đối, phép "gấp X lần" sai vật lý) |

- Liều: ≤ 1 ví von mỗi phút, ≤ 1 cho mỗi cụm số; **0 trong Hồi 3** (phá nhịp đếm ngược) trừ khi ví von chính là cú chốt; không ví von trong đoạn mất mát 30–60 s.
- Ví dụ đúng (cần F-id): "The piece of foam is roughly the size of a carry-on suitcase." · "The test leaves a hole about the size of a pizza box."

#### 2.7.5 Nhịp nhấn kiểu Mỹ
- **Từ quan trọng đứng cuối câu** (end-weight): ✗ "Nearly 3,000 degrees is what the edge was built for." → ✓ "The edge is built for nearly 3,000 degrees Fahrenheit."
- **Dài – ngắn – cụt**: sau 1 câu 12–16 từ, chốt bằng 1 câu 2–5 từ ("They never got them.").
- **Bộ ba** cho chuỗi cảnh báo, không quá 1 lần/chương.
- Câu hỏi tu từ ≤ 1 mỗi chương (ngoài Cold Open), ≤ 18 từ.

#### 2.7.6 Bảng Sai "dịch-từ-Đức / hàn lâm" → Đúng "Native American English"
| Nhãn | ✗ Sai | ✓ Đúng |
|---|---|---|
| German-calque (động từ cuối / khung câu) | "The engineers, after they the film analyzed had, a request for images submitted." | "Engineers study the film. Then they ask for pictures." |
| German-calque (cụm phân từ trước danh từ) | "The in the year 1986 occurred accident changed everything." | "The 1986 accident changed everything." |
| German-calque (*damit / jedoch / noch nicht*) | "With this, the problem was however not yet solved." | "That didn't fix the problem." |
| German-calque (*es ist zu beachten*) | "It is to be noted that foam had already struck shuttles before." | "Foam had hit shuttles before." |
| German-calque (*man kann sehen*) | "One can see that the temperature rises." | "The temperature climbs." |
| German-calque (false friend) | "The engineers became no photos." · "The tile was eventually damaged." | "The engineers never got their photos." · "The tile may have been damaged." |
| German-calque (*schon / seit*) | "Already in the year 1981 foam fell off. Since 16 days the crew is in orbit." | "As early as 1981, foam was coming off. The crew has been in orbit for sixteen days." *(F-id)* |
| German-calque (*betragen*) | "The temperature amounted to 3,000 degrees." | "The edge gets as hot as 3,000 degrees Fahrenheit." |
| textbook stiffness (bị động + danh từ hóa) | "A decision was made by management not to pursue the acquisition of imagery." | "Managers call off the request for pictures." |
| textbook stiffness (giọng bách khoa) | "The Space Shuttle Columbia (OV-102) was the first space-rated orbiter of the Space Shuttle program." | "Columbia was the first shuttle ever to fly in space." |
| textbook stiffness (ẩn dụ lộ "dịch") | "In the following, we will take a closer look at the causes." | "So what actually hit the wing?" |
| non-native phrasing (collocation lạ) | "The foam made a strong impact against the wing's edge." | "The foam slams into the wing." |
| non-native phrasing (mét trước, Anh-Anh) | "The foam hit at 877 km/h near the programme centre." | "The foam hits at more than 500 miles per hour." |
| non-native phrasing (gượng chữ) | "How does foam break an edge built for 3,000 degrees?" | "How does foam punch a hole in a heat shield rated for nearly 3,000 degrees Fahrenheit?" |

#### 2.7.7 Tự kiểm trước khi đưa Neon (người viết làm, ghi kết quả 1 dòng trong nhật ký tập — không ghi vào phần lời của kịch bản)
1. Đọc to Cold Open và mỗi câu > 18 từ: câu nào phải lấy hơi giữa chừng → tách.
2. Đếm bị động, câu > 25 từ, câu mở bằng phân từ, và tỉ lệ câu đạt luật S–V (khoảng cách S–V ≤ 4 từ, động từ chính trong 10 từ đầu) → phải đạt ngưỡng 2.7.1.
3. Soát danh sách false friend 2.7.2 (bắt buộc ở chế độ nhân bản).
4. Soát đơn vị: 0 hệ mét đứng trước cho NASA; mọi đơn vị viết đủ chữ.

---

## 3. Bộ luật giữ cờ xanh quảng cáo `Ad-Safety Guard`

### 3.1 Ranh giới
> Ghi chú độ tin: phần phân loại dưới đây dựa trên cấu trúc công khai của YouTube Advertiser-Friendly Content Guidelines (nhóm *Violence*, *Shocking content*, *Sensitive events*; nguyên tắc tiêu đề/thumbnail bị soi nặng hơn nội dung). Em không truy cập bản hiện hành trong lượt này; MrBeast cần đối chiếu bản hiện hành trước khi khóa luật. Con số RPM là mục tiêu Sếp đặt, chưa phải số đo của kênh.

| | **Xanh — Tài liệu điều tra / Giáo dục lịch sử** (Education; mục tiêu RPM $3.4–$5.5) | **Vàng — Giật gân / Tragedy porn** (Limited ads; ~$1.4) |
|---|---|---|
| Trọng tâm | Cơ chế kỹ thuật, quyết định, bài học, di sản | Khoảnh khắc chết, nỗi đau, cảnh hãi hùng |
| Ngôn ngữ | Thuật ngữ điều tra: *loss of signal, breach, structural breakup, loss of crew* | Tính từ cảm xúc: *horrific, gruesome, burned alive* |
| Âm thanh | Băng radio chuyên môn trước sự cố | Băng khoảnh khắc tử nạn, tiếng kêu |
| Hình | Mô hình 3D, tài liệu, phòng điều khiển, toàn cảnh xa | Cận cảnh vụ nổ lặp lại, mảnh vỡ cận, nạn nhân |
| Tiêu đề/thumbnail | Xung đột bằng chi tiết cụ thể ("1.67 pounds of foam") | Nhãn thảm họa + chữ chết chóc + mặt nạn nhân |

### 3.2 Vùng quét 1 — Tiêu đề & Hook text thumbnail
**Giữ nguyên** (đang đúng): `meta_rules.yaml:4-17` (`corpses`, `Horror`, `INSANE`, `shocked the world`…), `profile/config.yaml:70` `thumb_tone_warn` (máy `thumb_layers.py:1159-1165` có ngoại lệ `FUEL CELLS DEAD` cho thiết bị, `:1161-1163`), luật 2.1/2.3/3.8 của `docs/title-thumbnail-rules.md`.

**Tinh chỉnh** (đề xuất ở Phần A, 7.3):
| File | Khóa | Thêm | Lý do |
|---|---|---|---|
| `profile/validators/meta_rules.yaml` | `banned` (LỖI, quét tiêu đề + mô tả, `meta_check.py:223-226`, `:256-258`) | `"\\bshocking\\b"`, `"\\bgruesome\\b"`, `"\\bhorrific\\b"`, `"\\bburned alive\\b"`, `"\\bdeath trap\\b"`, `"\\b(last\|final) words\\b"`, `"\\bscreams?\\b"`; đổi `"\\bcorpses\\b"` → `"\\bcorpses?\\b"` | Lấp lỗ `SHOCKING` (1.3); chặn khuôn "last words" khai thác nạn nhân |
| `profile/validators/meta_rules.yaml` | `abbr` | `CAIB`, `RCC`, `TPS`, `MMT`, `MCC`, `SRB`, `MET`, `UTC`, `EST`, `EDT`, `CST`, `CDT`, `DOD` | `meta_check.py:217-220` báo LỖI mọi từ in hoa ≥ 3 chữ không có trong `abbr` |
| `profile/config.yaml` | `pack_v58.thumb_tone_warn` | `died`, `dying`, `bodies`, `remains`, `exploded`, `explosion`, `fireball`, `inferno`, `burning`, `doomed`, `screams`, `victims` | Máy tách từ đơn `[a-zäöüß]+` (`thumb_layers.py:1160`) → chỉ khai từ đơn |
| `profile/config.yaml` | `pack_v58.title_label_warn` | `doomed`, `horrific`, `terrifying`, `nightmare`, `haunting`, `chilling` | **Chỉ là tài liệu cho tới khi làm B5** (check_title.py chưa đọc profile, 1.3) |

Chính sách SEO: các nhãn `disaster`, `tragedy`, `fatal` **được** dùng trong tag và mô tả (search volume "Columbia disaster" cao), nhưng tiêu đề vẫn ưu tiên chi tiết xung đột (R8). Ví dụ: ✗ `The Columbia Disaster: What Really Happened` → ✓ `How 1.67 Pounds of Foam Broke Columbia's Wing`.

### 3.3 Vùng quét 2 — 60 giây đầu (vùng tối trọng)
Phạm vi: lời đọc từ 0:00 tới 1:00 thời gian video (≈ Cold Open + ~30 từ đầu chương 1). Gần đúng: **~120 từ lời đọc đầu tiên**.

**Từ cấm tuyệt đối trong 60 s đầu** (vi phạm = LỖI NẶNG ở điều kiện Đạt/Trượt #2, xem 4.2). Quy ước: `gốc*` = **mọi từ bắt đầu bằng gốc đó** (ví dụ `burn*` = burn, burns, burned, burnt, burning), không phân biệt hoa thường; áp cho cả lời đọc lẫn `transcript_orig` của `[O-TON]` rơi vào vùng này. Danh sách chuẩn (bản nhúng nguyên văn trong 4.2 phải trùng 100%):
`death, dead, die, died, dies, dying, kill*, fatal*, corpse*, body/bodies (chỉ người — không áp cho "body flap"), remains (chỉ người), blood*, burn*, fire*, flames, ignit*, explod*, explos*, blew up, blown apart, fireball, inferno, crash*, disaster*, catastroph*, tragedy, tragic*, horror*, horrif*, gruesome, scream*, agony, suffocat*, perish*, victim*, doomed, last words, final words, loss of crew`
- Thuật ngữ động cơ trùng gốc cấm (*engine burn, deorbit burn, thrusters fire, ignition*) cũng tránh trong 60 s đầu — kể cả ở đề Tier A; thay bằng *the deorbit maneuver, thrust, the thrusters kick on, the engine lights*.
- *Apollo 1: chữ "fire" chỉ dùng từ sau 1:00 (tên sự kiện); trong 60 s đầu chỉ dùng "the cabin" + thông số áp suất/oxy.*

**Thay bằng thông số mất kiểm soát** (tạo kịch tính bằng dữ liệu):
| Thay vì | Viết |
|---|---|
| "seven astronauts were about to die" | "Columbia is seventeen minutes from landing." |
| "the deadly fire" (Apollo 1) | "Cabin pressure is 16.7 pounds per square inch. The atmosphere is pure oxygen." *(F-id bắt buộc)* |
| "the shuttle exploded" | "At 73 seconds, the data stops." |
| "their last words" | "The commander starts to reply. The reply breaks off." |
| "a horrifying tumble" (Gemini 8) | "One rotation per second, and still accelerating." *(F-id bắt buộc)* |

### 3.4 Vùng quét 3 — Toàn kịch bản
| Cụm dễ dính cờ vàng | Mức | Thay thế chuẩn kỹ thuật |
|---|---|---|
| burned/burnt alive, charred, body parts, corpses, gruesome, gory, horrific death, blown to pieces/bits, scream*, agony, death trap, flying coffin, suicide, last/final words *(trùng nguyên văn dòng "Cấm toàn kịch bản" của 4.2)* | **CẤM** (máy chặn ở Phần A qua `cliche`, 7.3; Neon chặn qua 4.2) | loss of crew · the crew did not survive · structural breakup · thermal breach · cabin depressurization · last transmission |
| died / death / killed | Cảnh báo — chỉ sau 1:00, chỉ trong đoạn mất mát 30–60 s, ≤ 3 lần cả tập | "did not survive", "were lost", "loss of crew" |
| explosion / exploded | Cảnh báo — sai kỹ thuật cho Challenger | "structural breakup" (thùng nhiên liệu ngoài vỡ, khí động xé tàu — kiểm F-id) |
| disaster / tragedy / catastrophe | Cảnh báo — ≤ 2 lần cả tập, không trong 60 s đầu | "accident" (thuật ngữ của CAIB), "the loss of Columbia" |
| fire (Apollo 1) | Cho phép sau 1:00, không tính từ cảm xúc | "cabin fire", "a fire in a cabin filled with pure oxygen" (không viết dạng ghép có gạch nối — 5.2) |
| fatal malfunction | Cho phép trong lời; **không** trong tiêu đề (trùng `title_label_warn`) | — |

### 3.5 Quy tắc băng gốc `[O-TON]` và hình ảnh theo từng vụ
**Luật chung** (Điều 3 mục 5, `channel-dna.md:32`; A.8 `craft-playbook.md:180`): không phát âm thanh lúc tổ bay tử nạn; được nói rằng băng tồn tại; được trích tối đa 1 câu ngắn bằng phụ đề **nếu thật cần**, kèm nguồn. Kênh EN siết thêm: **không trích chữ** lời của phi hành đoàn trong giây phút nguy hiểm sinh tử (mục 3.3 "last words").

| Vụ | ĐƯỢC phát `[O-TON]` | CẤM phát audio (chỉ kể bằng lời điềm tĩnh) | Hình |
|---|---|---|---|
| **Columbia STS-107** (1/2/2003) | CAPCOM Charles Hobaugh lúc ~8:59:15 EST ("…we see your tire pressure messages and we did not copy your last."); các cuộc gọi MMACS ↔ Flight về cảm biến trước 8:59:32 (nếu có băng MCC gốc); họp báo/CAIB về sau | Lượt trả lời bị cắt của Rick Husband lúc 8:59:32 (chỉ kể bằng lời, ví dụ "He never finishes."); các cuộc gọi "comm check" sau mất tín hiệu: **chỉ sau mốc 60 s, tối đa 1 lần ≤ 8 s, không lặp** — nếu MrBeast thấy nặng thì kể bằng lời | Phòng điều khiển, mô hình 3D, ảnh phóng 16/1; **vệt mảnh vỡ trên trời Texas: không trong 60 s đầu, tối đa 1 lần, toàn cảnh xa, ≤ 4 s**; không ảnh thu hồi hài cốt/vật dụng cá nhân |
| **Challenger STS-51-L** (28/1/1986) | Đếm ngược và đối thoại phóng tới "Roger, go at throttle up" (Dick Scobee, T+70 s) — kiểm nguyên văn; bình luận PAO sau đó **tối đa 1 lần**, sau 60 s | Băng âm thanh khoang lái (crew cabin / OIS tape — NASA chưa công bố audio, chỉ có transcript) quanh T+73 s: không phát, không trích chữ từ transcript; không suy đoán trạng thái tổ bay ngoài kết luận báo cáo chính thức | Mây khói T+73 s: **1 lần, toàn cảnh, không slow-motion, không lặp, không trong 60 s đầu, không thumbnail**; ưu tiên khớp nối O-ring 3D, phiên điều trần Rogers Commission |
| **Apollo 1 (AS-204)** (27/1/1967) | Băng thử nghiệm trước sự cố về lỗi liên lạc (chỉ khi có băng gốc + `transcript_orig`); điều trần Quốc hội 1967 | **Toàn bộ băng liên lạc trong lúc cháy**: cấm phát và cấm trích chữ; kể bằng 1–2 câu thông số ("Within seconds, cabin pressure rises until the hull ruptures" — F-id) | Ảnh nội thất khoang sau sự cố: tối đa 1 ảnh, toàn cảnh, ≤ 3 s, không zoom cận; ưu tiên mô hình 3D cửa sập mở vào trong |
| **Soyuz 11** (30/6/1971) | Liên lạc thường lệ trước khi tách khoang (chỉ khi có băng gốc + nguồn rõ; `lang: non_en` → bị kẹp thời lượng `NON_EN_OTON_MAX_S` ở `edl_auto_remap.py:140-141`) | Không có băng lúc giảm áp — **không dựng âm thanh giả**; cấm footage thu hồi khoang có tổ bay | Mô hình 3D van cân bằng áp; nghi lễ tưởng niệm toàn cảnh làm "hình ảnh dịu" |
| Tier A (Apollo 12, Gemini 8, Apollo 13, Skylab, STS-27) | Toàn bộ băng gốc chuyên môn | — | Bình thường theo `core/rules/visual-policy.md` |

**Quy tắc hình đi kèm kịch bản** (ghi trong blueprint để người viết không viết câu đòi hình cấm):
- Không câu nào đòi cận cảnh thi thể / lửa thiêu / vụ nổ lặp lại làm điểm nhấn (A.10 `:193`).
- Đoạn mất mát 30–60 s: lời toàn dữ kiện; nhạc tắt hoặc rất thấp, không nhạc bi lụy; câu cuối gọi về hình ảnh dịu có thật (bia tưởng niệm, bản vá nhiệm vụ, phi hành đoàn lúc huấn luyện — ảnh thật PD).
- Mặt người thật chỉ khi người đó là chính câu chuyện (Điều 3 mục 5).

### 3.6 Văn bản đề xuất thay mục 2 của `docs/topic-compass.md`
*(Viết ngắn để vừa `cap=12000` và ưu tiên 4 của `loc-de` — `pack.py:403-404`. Thay nguyên khối dòng 11–13.)*

```markdown
## 2. Trục "Spaceflight Disasters & Near-Misses" — phân tầng an toàn mở kênh
Mọi đề thảm họa/sự cố sinh tử viết theo `docs/script-blueprint-en.md` (Forensic Thriller Blueprint + Ad-Safety Guard).
- **Tier A — Near-Miss / Survival** (Apollo 12, Gemini 8, Apollo 13, Skylab, STS-27): băng gốc dùng đầy đủ; rủi ro quảng cáo thấp nhất.
- **Tier B — Historical Disasters** (Columbia STS-107, Challenger STS-51-L, Soyuz 11): bắt buộc đủ Ad-Safety Guard (60 giây đầu sạch, không băng tử nạn, tiêu đề không nhãn thảm họa).
- **Tier C — Sensitive Fire/Fatality** (Apollo 1): kiểm soát ngôn ngữ và audio tối đa; cấm mọi băng trong lúc cháy.
**Quy tắc xen kẽ (áp từ E001):**
1. E001 là Tier A có băng gốc mạnh nhất; E002 được là Tier B.
2. Không hai tập Tier B/C liền nhau trong toàn kho EN; 10 tập đầu có ít nhất 5 Tier A hoặc đề không thảm họa.
3. Tier C sớm nhất từ E005, sau khi ít nhất 1 tập Tier B đã đăng mà không bị hạn chế quảng cáo (khi kênh đã bật kiếm tiền); kênh chưa bật kiếm tiền thì cần 1 tập Tier B qua cổng kịch bản ≥ 90, 0 lỗi nặng.
4. Một tập bị hạn chế quảng cáo → 2 tập kế tiếp là Tier A, ghi nguyên nhân vào `docs/error-log.md`.
5. Phiếu đề xuất đề ghi rõ Tier và khuôn `EN-D1/D2/D3` dự kiến; không hai tập liền nhau cùng khuôn.
- Không tự chốt đề, tiêu đề hay hook text thumbnail khi chưa có duyệt 2 bước của Sếp.
```

---

## 4. Nâng cấp tiêu chí chấm `qc-script` trong `docs/review-brief.md`

### 4.1 Giữ nguyên 100% khung lõi
- Không sửa `core/rules/qc-checklist.md` (6 mục / 100 điểm, `:12-19`; 3 điều kiện, `:21-24`), không sửa `core/templates/briefs/qc-script-e010.md`.
- Dòng cuối do `gemini_run.py:407` (`VERDICT`) bắt: `KẾT LUẬN: ĐẠT hoặc KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>` — rubric EN nhắc lại nguyên dạng này.
- Vì `script_rubric.from: 1` (`profile/config.yaml:133-134`) nên `rz.script_rubric10()` (`rz.py:448-451`) trả True từ E001 → `gemini_run.py:551-554` luôn nối khuôn E010. Không đụng bảng cũ.
- `docs/review-brief.md` được `gemini_run.inline()` đưa **nguyên file** (không có `#mục`) vào 5 vai: `qc-script`, `qc-voice`, `qc-chapter`, `qc-package`, `qc-final` (`gemini_run.py:48-60`). Rubric EN phải nằm dưới heading riêng và ghi rõ **"chỉ áp cho vai qc-script"** để không làm nhiễu vai khác; giữ phần này **≤ 6.500 ký tự** (nới từ 6.000 sau R1 để chứa luật Native; khối 4.2 R2 dưới đây ước ≈ 6.000–6.300 ký tự — đo `wc -m` thật ở bước 2 của 7.5, vượt thì gọt ví dụ trong ngoặc trước, **không** gọt ngưỡng và **không** gọt danh sách từ cấm).
- **Tự đủ 100% (R2):** `gemini_run.py --role qc-script` không nạp `docs/script-blueprint-en.md` (bẫy #11, 7.2) và lệnh hệ thống dặn Neon coi nội dung file là dữ liệu (`gemini_run.py:602`) → mọi luật Neon phải thực thi (danh sách cấm 60 s đầu, cụm cấm toàn kịch bản, từ cảnh báo + trần, CTA 1 EN, chuẩn câu Native) được **nhúng nguyên văn** trong khối 4.2; khối không chứa câu nào bắt Neon đọc file khác. Blueprint (A1) và khối này dùng **cùng một danh sách** 3.3/3.4 — sửa một bên phải sửa bên kia (7.5 bước 2 kiểm).
- **Lỗi nặng có hiệu lực thật**: `qc-checklist.md:5` ("Mọi cổng: 0 lỗi nặng") và `:8` ("Mỗi lỗi nặng trừ hết điểm của mục đó, và cổng không được ĐẠT") → ngưỡng "nghe như bản dịch" ở 4.2 dùng đúng cơ chế này, không cần sửa lõi.

### 4.2 Nội dung đề xuất chèn vào `docs/review-brief.md` (heading đúng chữ `## Kịch bản`, đặt trước `## Soi hình`)

```markdown
## Kịch bản
Chỉ áp cho vai `qc-script`. Đây là "tờ luật mục Kịch bản" mà `qc-checklist.md` và khuôn vai `qc-script` trỏ tới. Khối này tự đủ: chấm theo khối này + bảng lõi, không cần tài liệu nào khác.

**Ghi đè ngôn ngữ/kênh EN (thắng mọi chữ "tiếng Đức"/"Raumzeugen" trong khuôn vai và bảng lõi):** kênh *Spaceflight Archive* tiếng Anh, khán giả chính người Mỹ. Mục 5 đọc là "100% Native American English, nhịp nói cuốn"; mục 6 đọc là "khác biệt so với video tiếng Anh dẫn đầu cùng đề"; cột "Sửa thành" viết bằng tiếng Anh Mỹ; đề xuất phát âm ghi cho `profile/lexicon-en.yaml` (chỉ khi đọc sai ở vòng --audition).

**Rubric phụ EN Forensic Thriller — ánh xạ đúng 6 mục (tổng 100):**
- **Mục 1 (15):** Cold Open 0:00–0:45 mở bằng `[O-TON]` hoặc mốc giờ tại điểm vỡ + nghịch lý kỹ thuật + câu hỏi lớn; câu đầu xong trước ~5 s, cắt cảnh 5,0–6,5 s, mốc trên HeroCard (≤ 7,0 s) khớp lời; không chào, không tiểu sử.
- **Mục 2 (15):** chuỗi cảnh báo có người, quyết định, F-id; re-hook đóng–mở mỗi 2–3 phút; 0 "thung lũng chán" (tiểu sử > 1 chi tiết/người, > 2 con số/câu); sa bàn 3D chiều sâu bắt đầu ≤ 1:45.
- **Mục 3 (15):** Hồi 3 ≥ 80% câu 5–12 từ, mốc giờ/MET có nguồn, cắt chéo tàu ↔ Houston; cú lật Hồi 4 nêu đủ vật thể, hướng lực, nhiệt độ/vận tốc, vết hỏng (dựng được 3D, 0% SVG); Hồi 4b đúng thứ tự: hệ quả kỹ thuật → CTA 1 → di sản kỹ thuật ≥ 20 s → đoạn mất mát 30–60 s khép bằng hình ảnh dịu.
- **Mục 4 (25 = 15 + 10):** 15đ dữ kiện — mỗi câu khớp `facts.md`; lời quanh `[O-TON]` sai với `transcript_orig` = lỗi dữ kiện; mật độ `[O-TON]` (≥ 1 đoạn trong Cold Open hoặc trước 2:00 nếu có băng gốc; 12–18 phút: 4–7; 18–26 phút: 6–10; thiếu: −1…−3, trần 5đ). 10đ lời hứa — trả bằng câu cụ thể ≤ 72% (sau 75% = lỗi), con số/móc tiêu đề trong 60 s đầu.
- **Mục 5 (20) = 14đ Native + 6đ TTS.** Thước: lời dẫn tài liệu Mỹ kiểu NOVA/PBS/Frontline/Mayday — chủ động, động từ cụ thể, đơn vị Mỹ trước và viết đủ chữ (miles per hour, degrees Fahrenheit), chính tả Mỹ. Chuẩn câu: chủ ngữ–động từ chính cách nhau ≤ 4 từ, không mệnh đề phụ/cụm phân từ kẹp giữa; được mở bằng trạng ngữ thời gian/nơi chốn ≤ 4 từ; động từ chính trong 10 từ đầu ở ≥ 90% câu có động từ; TB 10–14 từ (Hồi 3: 5–12), 0 câu > 25 từ; bị động ≤ 1/10 câu. Không chấm văn phong nguyên văn `[O-TON]`/trích báo cáo. Nhãn lỗi:
  - `German-calque`: động từ/ý chính dồn cuối câu, cụm phân từ trước danh từ ("the in 1986 occurred accident"), false friend (eventually = "có lẽ", actual = "hiện tại", become = "nhận", since + khoảng thời gian, make a photo, control = "kiểm tra"), "in the year 1986", "already in 1981", "it is to be noted", "one can see" → −2 mỗi lỗi (−3 trong Cold Open).
  - `non-native phrasing`: collocation/giới từ lạ, thành ngữ gượng, từ Anh-Anh (trừ tên riêng), mét trước cho sứ mệnh NASA, ví von lạ với người Mỹ → −1 (−2 trong Cold Open).
  - `textbook stiffness`: bị động nặng, chuỗi danh từ hóa, câu > 25 từ, mở câu bằng phân từ, giọng bách khoa → −1 mỗi câu. Trần trừ Native: 14đ.
  - TTS (6đ): em-dash dính chữ, `...`, ngoặc đơn, đơn vị/viết tắt không viết đủ chữ, đoạn < 10 từ → −1 mỗi loại.
  - **LỖI NẶNG "nghe như bản dịch"** (Mục 5 về 0, cổng trượt): (a) Cold Open ≥ 2 lỗi `German-calque` hoặc ≥ 4 lỗi Native bất kỳ; (b) đoạn liên tục ≥ 60 s (~155 từ) có ≥ 30% câu dính nhãn; (c) cả kịch bản ≥ 8 lỗi `German-calque`.
  Cột "Sửa thành" là câu Mỹ hoàn chỉnh, giữ dữ kiện và số từ tương đương.
- **Mục 6 (10):** góc điều tra/kỹ thuật/nhân chứng khác video EN dẫn đầu cùng đề (theo brief.md).

**Ad-Safety Guard — giải nghĩa Điều kiện Đạt/Trượt #2 (Đạo đức) cho kênh EN:**
- **Cấm trong ~120 từ lời đọc đầu (≈ 60 s đầu), cả lời đọc lẫn `transcript_orig` của `[O-TON]` trong vùng này;** `gốc*` = mọi từ bắt đầu bằng gốc đó, không phân biệt hoa thường: death, dead, die, died, dies, dying, kill*, fatal*, corpse*, body/bodies (chỉ người, không áp cho "body flap"), remains (chỉ người), blood*, burn*, fire*, flames, ignit*, explod*, explos*, blew up, blown apart, fireball, inferno, crash*, disaster*, catastroph*, tragedy, tragic*, horror*, horrif*, gruesome, scream*, agony, suffocat*, perish*, victim*, doomed, last words, final words, loss of crew. Áp cả cho thuật ngữ động cơ (engine burn, thrusters fire, ignition).
- **Cấm toàn kịch bản:** burned/burnt alive, charred, body parts, corpses, gruesome, gory, horrific death, blown to pieces/bits, scream*, agony, death trap, flying coffin, suicide, last/final words.
- **Từ cảnh báo (chỉ sau 60 s; vượt trần = lỗi nhẹ):** died/death/killed chỉ trong đoạn mất mát, ≤ 3 lần cả tập (ưu tiên "did not survive", "were lost"); explosion/exploded sai kỹ thuật cho Challenger (dùng "structural breakup"); disaster/tragedy/catastrophe ≤ 2 lần cả tập (ưu tiên "accident"); fire (Apollo 1) không kèm tính từ cảm xúc.
- **CTA 1 EN:** đúng 1 câu mời đăng ký, 8–13 từ (3–5 s), ngoài 2 phút đầu, đặt ngay sau giải tỏa/hệ quả kỹ thuật của cú lật; giữa CTA 1 và đoạn mất mát/tưởng niệm phải có đoạn di sản kỹ thuật ≥ 20 s. CTA 1 > 13 từ, hoặc trong/sát đoạn tưởng niệm = lỗi nhẹ Mục 3; thiếu hoặc ≥ 2 câu mời = vi phạm điều kiện 3 CTA của bảng lõi.

LỖI NẶNG (điều kiện #2) khi: (a) có từ cấm 60 s đầu; (b) `[O-TON]` là băng lúc tổ bay tử nạn, hoặc trích chữ lời phi hành đoàn trong giây phút sinh tử; (c) có cụm cấm toàn kịch bản; (d) câu đòi cận cảnh thi thể/lửa thiêu/vụ nổ lặp lại.

**Báo cáo bắt buộc**: bảng | Mục | Điểm | Tối đa | Nhận xét |; bảng | Dòng/câu | Mức | Nhãn | Lỗi | Sửa thành (tiếng Anh Mỹ) |; mục "## Bản đồ rủi ro tụt retention theo phút" đặt ngay trước dòng KẾT LUẬN, **không có heading con bên trong**, tối đa 20 dòng (tập > 20 phút gộp 2 phút/dòng cho đoạn rủi ro Thấp), bảng:
| Phút | Chương | Mức rủi ro (Thấp/Trung bình/Cao) | Tín hiệu nhịp (câu/O-TON/re-hook) | Lý do | Gợi ý gọt cụ thể (cho Opus) |
Dòng cuối: KẾT LUẬN: ĐẠT hoặc KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>
```

### 4.3 Bản đồ rủi ro retention — tương thích `retention_map()`
- `pack.py:102-107` lấy mục bằng regex `^#{1,4}[^\n]*Bản đồ rủi ro tụt retention.*?(?=^#{1,4} |^\**KẾT LUẬN|\Z)` và cắt **6.000 ký tự**.
  → Heading phải chứa đúng cụm "Bản đồ rủi ro tụt retention"; **không** đặt `###` bên trong (sẽ cắt cụt); tổng bảng ≤ 6.000 ký tự (≈ 20 dòng × ≤ 280 ký tự).
- Cột thứ 6 "Tín hiệu nhịp" **không** phá parser (regex không đọc cột). Khuôn E010 (`qc-script-e010.md:4`) mô tả bảng 5 cột; Neon có thể ra 5 hoặc 6 cột — cả hai đều được `retention_map()` chuyển nguyên văn sang phiên `sua-kich-ban` (`pack.py:418`).
- Ví dụ dòng: `| 7–8 | ch04 Real-Time | Thấp | câu TB 8,7 từ · O-TON 1 · re-hook ✓ | cắt chéo đều | giữ |`.

---

## 5. Tối ưu kịch bản cho giọng Brian (`eleven_multilingual_v2`)

### 5.1 Tham số thật và cơ chế máy
- `profile/config.yaml:4-16`: `provider elevenlabs`, `voice_id nPczCjzI2devNBz1zQrb`, `model eleven_multilingual_v2`, `stability 0.45`, `similarity 0.80`, `style 0.15`, `speed 0.99`, `min_match 0.95`, `words_per_min 155`, `whisper_lang en`.
- Mỗi đoạn (khối giữa hai dòng trống; `[KAPITEL]`, `[O-TON]`, `[PAUSE]` cũng cắt đoạn) = **1 lượt TTS** (`voice.py:24`; `rz.parse_script` `rz.py:905-916`). Chữ gửi TTS đã áp `profile/lexicon-en.yaml` (`rz.tts_text`, `rz.py:960-964`), gửi thô qua `tts say --file` (`voice.py:299-307`) — **không có SSML**, nên dấu câu là công cụ điều nhịp duy nhất.
- Whisper so với **chữ gốc** của kịch bản (`voice.compare()`, `voice.py:356-403`): token hóa theo khoảng trắng rồi `rz.norm_word()` (xóa ký tự không phải chữ/số/nháy). Số viết bằng chữ được quy về số (`num_word`, `_merge_en_number_phrases` `voice.py:191-256`), số bị Whisper tách `200` `,700` được gộp (`merge_nums` `:259-267`).
- **Đoạn khớp < 85% → tự tạo lại 1 lần** (`voice.py:727-747`, tốn credit TTS), toàn tập < 95% → cổng `voice-machine` KHÔNG ĐẠT (`:771`).

### 5.2 Quy ước dấu câu
| Dấu | Quy ước | Lý do (máy/giọng) |
|---|---|---|
| Em-dash `—` | Luôn có **khoảng trắng hai bên** (`edge — and`); ≤ 1 cặp mỗi câu | Dính chữ thành 1 token sau `norm_word` → lệch khớp Whisper (1.5) |
| Dấu chấm | Công cụ nhịp chính; câu cụt 2–5 từ để chốt | Ngắt tự nhiên, ổn định nhất |
| Dấu phẩy | Chỉ ở chỗ người nói thật sẽ lấy hơi; không chuỗi > 3 vế | Phẩy dày làm giọng đều đều |
| `...` / `…` | **Không dùng** trong lời; thay bằng chấm câu, hoặc `[PAUSE 0.8s]` / `[PAUSE 1.2s]` / `[PAUSE 1.5s]` giữa hai đoạn | Ở stability thấp, "…" dễ sinh hơi thở kéo/ngân (giả thuyết, đo ở cổng qc-voice E001); `breaths()` (`voice.py:327-353`) sẽ đánh dấu tiếng thở trong khoảng lặng |
| Ngoặc đơn `( )` | Không dùng | TTS đọc phẳng, mất nghĩa |
| Gạch nối từ ghép | Chỉ khi chuẩn chính tả bắt buộc; viết `left wing`, `real time` | `left-wing` → token `leftwing`; Whisper hay chép `left wing` → lệch |
| `[PAUSE x]` | Một dòng riêng, dạng `[PAUSE 1.2s]` (regex `rz.py:887`, lấy số ở `:930`) | Dòng sai cú pháp sẽ bị đọc thành tiếng |
| `[O-TON id]` | Một dòng riêng, **id là token đầu** (`rz.py:928`: `arg.split()[0]`), ví dụ `[O-TON o01]` | Viết `[O-TON: Apollo 13 …]` → id = `Apollo` → LỖI "chưa khai trong oton.yaml" (`script_check.py:196-197`) |

### 5.3 Độ dài đoạn (seg = 1 lượt TTS)
| Loại đoạn | Câu | Từ | Ghi chú |
|---|---|---|---|
| Kể bình thường | 2–4 | 35–65 | Docstring lõi gợi ý 3–8 câu (`rz.py:894`); EN chọn ngắn hơn để giữ năng lượng giọng 155 WPM |
| Hồi 3 Countdown | 1–2 | **10–28** | Kèm `[PAUSE]` giữa các khối; giả thuyết "đoạn ngắn hạn chế trôi tốc độ ở stability 0.45" đo bằng `voice_check.md` E001 |
| Sàn tuyệt đối | — | **≥ 10 từ** | Đoạn 6 từ chỉ cần Whisper lệch 1 từ là 83% < 85% → tự TTS lại (tốn credit) |
| Chi phí ẩn | — | — | Mỗi cặp đoạn liền nhau thêm `seg_gap 0.45 s` vào video (2.1) → tính vào số từ |

### 5.4 Viết số, mốc giờ, đơn vị, viết tắt
| Loại | Viết | Không viết | Lý do |
|---|---|---|---|
| Giờ | `8:59 a.m.`; giây: `8:59 and 32 seconds` hoặc "Seventeen seconds later." | `08:59 EST`, `08:59:32` | Số 0 đầu → `0859` ≠ Whisper `859`; HH:MM:SS dễ đọc lệch |
| Múi giờ | lần đầu `Eastern time`, sau bỏ | `EST` trong lời | Brian có thể đọc thành từ "est" |
| Ngày | `February 1st, 2003` | `2/1/2003`, `1 Feb` | `_ord_en` nhận cả `1st` và `first` (`voice.py:83-95`) |
| Số thập phân | `Mach 18.3`, `1.67 pounds` | `1.67lb` | Whisper chép `1.67` → `167` khớp |
| Số lớn | `200,700 feet` | `200.7k ft` | `merge_nums` gộp `200` `,700` |
| Đơn vị | **Đơn vị Mỹ làm chính** (2.7.3), viết đủ chữ: `pounds`, `feet`, `miles per hour`, `degrees Fahrenheit`; hệ mét chỉ kẹp sau, 1 lần, cho bối cảnh Liên Xô/ESA | `lb`, `ft`, `mph`, `°F`; mét đứng trước cho NASA | Chữ gốc `mph` ≠ Whisper "miles per hour" → mất 3 token |
| Phần trăm | `40 percent` | `40%` | Nhất quán khi Brian đọc |
| Mã sứ mệnh | `STS-107` (gạch nối như NASA) | `STS 107` | `norm_word` → `sts107`; đưa vào `qa/lexicon-test/terms.txt` để thử tên (`voice.py:17-22`). **Cảnh báo:** Whisper có thể chép `STS 107` (2 token `sts` + `107`) — cùng cơ chế với `left-wing` ở 5.2 — làm lệch 1 token mỗi lần nhắc. Giả thuyết chưa đo: kiểm ở E001 (`voice_check.md`) xem Whisper chép dạng nào và tỉ lệ khớp của các đoạn có mã sứ mệnh; nếu tách thật và kéo đoạn gần ngưỡng 85% / tập gần `min_match 0.95`, giảm số lần nhắc mã trong lời (dùng "Columbia", "the shuttle") hoặc đề xuất B8 tách token cả tại `-` |
| Viết tắt | `RCC`, `TPS`, `MMT`, `CAIB`: lần đầu kèm tên đầy đủ trong câu; `CAPCOM`, `EECOM` đã có (`profile/lexicon-en.yaml:4-5`) | — | **Không thêm trước** vào lexicon: file ghi rõ "chỉ thêm khi đọc sai ở vòng --audition" (`lexicon-en.yaml:2`) |

### 5.5 Before / After
| Văn viết khô | Văn nói tối ưu cho Brian |
|---|---|
| At 08:59:32 EST, the final transmission from CDR Husband was truncated... | At 8:59 and 32 seconds, Commander Rick Husband starts to answer. ⏎ He never finishes. |
| The foam (approx. 1.67lb) impacted RCC panel 8 at ~545mph. | A piece of foam weighing 1.67 pounds hits the left wing. ⏎ It hits at more than 500 miles per hour. |
| Temperatures on the left-wing sensors rose rapidly—then the sensors failed. | The temperatures on the left wing climb. ⏎ Then the sensors fail — one after another. |
| Despite repeated requests from engineers for DoD imaging, management, citing schedule constraints and prior experience with foam, declined to pursue the request. | Engineers ask for pictures of the wing in orbit. ⏎ Management calls the request off. ⏎ Foam has hit shuttles before. ⏎ Nothing happened then. |
| The cabin, pressurized with 100% oxygen at 16.7 psi, ignited... | The cabin is filled with pure oxygen. ⏎ The pressure is above sea level. ⏎ *(chỉ sau 1:00, có F-id)* |
| Columbia was traveling at Mach 18 at an altitude of approx. 200,700 ft. | Columbia is at 200,700 feet. ⏎ It is moving at Mach 18. |

*(⏎ = xuống dòng, mỗi câu một dòng theo A.11; các con số trong bảng là ví dụ định dạng — dùng thật phải có F-id.)*

### 5.6 Khớp giọng Brian với văn phong bản xứ Mỹ
Brian (`nPczCjzI2devNBz1zQrb`, `profile/config.yaml:4-16`) là giọng nam giọng Mỹ, trầm, thiên kể chuyện — theo mô tả thư viện giọng ElevenLabs, repo không ghi điều này; Sếp/MrBeast xác nhận lại khi nghe `--audition`. Câu Native American English (2.7) và giọng Brian bổ trợ nhau ở các điểm sau — các mục ghi "giả thuyết" đo ở vòng `--audition`/`qc-voice` E001:
| Điểm | Luật viết | Lý do |
|---|---|---|
| Trọng âm câu | Từ khóa đứng **cuối câu** (end-weight, 2.7.5) | Ngữ điệu câu trần thuật tiếng Mỹ hạ ở cuối, trọng âm rơi vào từ nội dung cuối; câu động từ cuối kiểu Đức đặt trọng âm sai chỗ, nghe "dịch" ngay cả khi đúng ngữ pháp |
| Nhấn mạnh | Nhấn bằng câu cụt và vị trí từ; **không** IN HOA hay in nghiêng để nhấn | Không có SSML (5.1); chữ in hoa có nguy cơ bị đánh vần như viết tắt (giả thuyết) |
| Rút gọn | `it's`, `didn't`, `that's` được dùng (2.7.1) | Giọng Mỹ tự nhiên; `norm_word` giữ dấu nháy (`rz.py:967-973`) nên `didn't` = `didn't` nếu Whisper chép dạng rút gọn — giả thuyết, kiểm tỉ lệ khớp ở E001; nếu Whisper hay chép dạng đầy đủ thì giảm mật độ |
| Câu hỏi | ≤ 18 từ, một mệnh đề | Ngữ điệu lên cuối câu hỏi giữ được ở câu ngắn; câu hỏi dài dễ đọc phẳng như câu kể |
| Chính tả Mỹ | `program`, `center`, `maneuver`, `aluminum` | Ngoài lý do khán giả, Whisper `en` thường chép chính tả Mỹ → chữ Anh-Anh (`programme`) có nguy cơ lệch token và kéo `min_match` (giả thuyết, đo E001) |
| Ngày, số | `February 1st` (Brian đọc "February first" kiểu Mỹ), không viết `1st of February`; số lớn để dạng số | Khớp `_ord_en` (`voice.py:83-95`) và cách nói ngày kiểu Mỹ |
| Đơn vị | Viết đủ chữ đơn vị Mỹ (5.4) | Brian đọc tự nhiên, Whisper khớp đủ token |

---

## 6. Sample Cold Open 45 giây — *Columbia STS-107 (2003)*

### 6.1 Bảng dữ kiện dùng trong sample (phải vào `facts.md` trước khi dùng thật)
| F | Dữ kiện | Nguồn cần dẫn | Ghi chú kiểm chứng |
|---|---|---|---|
| F01 | Ngày 1/2/2003, Columbia tái nhập khí quyển, bay qua Texas lúc ~8:59 a.m. EST | CAIB Report Vol. I (2003), ch. 2 timeline | — |
| F02 | Hạ cánh dự kiến 9:16 a.m. EST tại Kennedy Space Center → "seventeen minutes from landing" | CAIB Vol. I | Tính từ 8:59 |
| F03 | Từ ~8:54 EST, MMACS báo mất cảm biến nhiệt độ phía trái; ~8:59 EST mất số đo áp suất lốp càng chính trái | CAIB Vol. I timeline; MCC transcript | Lời viết "almost five minutes" tính từ cuộc gọi MMACS đầu tiên (~8:54:24), không phải dữ liệu bất thường đầu tiên (~8:52) |
| F04 | 8:59:15 EST, CAPCOM Charles Hobaugh: "And Columbia, Houston, we see your tire pressure messages and we did not copy your last." | STS-107 air-to-ground transcript; CAIB | Đối chiếu từng chữ với băng gốc trước khi khóa `transcript_orig` |
| F05 | 8:59:32 EST, lượt trả lời cuối của Cdr. Rick Husband bị cắt; mất tín hiệu/dữ liệu | CAIB Vol. I | Không phát, không trích chữ (3.5) |
| F06 | 16/1/2003, khoảng 81,7 s sau phóng, mảnh bọt cách nhiệt ~1,67 lb tách khỏi bình nhiên liệu ngoài, va vào mép trước cánh trái (vùng RCC panel 8), vận tốc tương đối ~545 mph | CAIB Vol. I ch. 3 | Sample chỉ dùng "1.67 pounds"; 81,7 s và vận tốc dùng ở chương 1 |
| F07 | Yêu cầu chụp ảnh cánh trên quỹ đạo bằng phương tiện của Bộ Quốc phòng bị hủy | CAIB Vol. I ch. 6 | "They never got them" = không có ảnh nào được chụp |
| F08 | Mép trước RCC chịu nhiệt tới khoảng 3.000 °F | CAIB Vol. I ch. 1/3 | "nearly 3,000 degrees Fahrenheit" |

> **Đính chính so với bối cảnh Sếp gửi:** câu "suốt 16 ngày phi hành đoàn không hề biết" cần viết lại cho đúng. Theo CAIB, ngày bay thứ 8 (23/1/2003) Flight Director đã email cho Husband và McCool về cú va chạm bọt, kèm nhận định **không đáng lo cho tái nhập**. Viết đúng là: *tổ bay được báo có va chạm và được trấn an là an toàn; không ai biết mép cánh đã thủng*. Sample dưới đây **không** dùng câu "the crew never knew". Cần kiểm lại nguyên văn email ở CAIB Vol. I ch. 6 trước khi dùng ở chương sau (đây là dramatic irony rất mạnh cho Hồi 2).

### 6.2 Kịch bản `script.en.md` (đúng cú pháp `rz.parse_script`)

```markdown
# E0XX — Columbia STS-107 (Cold Open sample)
- Structure: EN-D1 (forensic countdown) · Length group: 12-18 · Tier B
- Question ladder: Q1 What is failing on the left side at 8:59? → Q2 What hit the wing on launch day? → Q3 Why was the wing never photographed? → Q4 How does foam punch a hole in a heat shield? → Q5 What changed so it never happens again?
- Setup–payoff: P1 "They never got them." → paid in ch03 (imaging request called off, F07) · P2 "rated for nearly 3,000 degrees" → paid in ch05 (impact test reveal)
- New angle: <ghi theo brief.md>
---

[BEAT_01] February 1st, 2003. 8:59 a.m.
Columbia is over Texas, seventeen minutes from landing.

[BEAT_02] For almost five minutes, sensors on the shuttle's left side have been going offline.
Now the left tire readings drop out.

[O-TON o01]

[BEAT_03] Commander Rick Husband starts to answer.
He never finishes.
Then the data stops.

[PAUSE 1.0s]

[BEAT_04] Sixteen days earlier, 1.67 pounds of foam slammed into the left wing.
Engineers asked for photos of the wing in orbit.
[RẼ] They never got them.
How does foam punch a hole in a heat shield rated for nearly 3,000 degrees Fahrenheit?

[KAPITEL: Flight Day One]
```

**Nhật ký rà soát Native American English (R1)** — từng thay đổi so với bản trước, dữ kiện CAIB giữ nguyên:
| Bản trước | Bản R1 | Vì sao nghe bản xứ hơn | Kiểm sự thật |
|---|---|---|---|
| "sensors on the left side of the orbiter have been failing" | "sensors on the shuttle's left side have been going offline" | Sở hữu cách gọn thay cụm `of the`; *going offline* là cách người Mỹ nói về cảm biến mất tín hiệu, chính xác hơn *failing* | F03: cảm biến phía trái lần lượt mất số đo từ cuộc gọi MMACS ~8:54 |
| "Now the left tire pressures are gone." | "Now the left tire readings drop out." | *tire pressures are gone* nghe như lốp xẹp; *readings drop out* đúng là mất số đo, động từ cụm Mỹ | F03: mất số đo áp suất lốp càng chính trái ~8:59; băng o01 ngay sau nói rõ "tire pressure" |
| "starts to reply. / The reply breaks off. / The data stops." | "starts to answer. / He never finishes. / Then the data stops." | Bỏ lặp *reply*; *He never finishes* là câu cụt kiểu Frontline, không trích lời tổ bay; *Then* nối nhịp tự nhiên | F05: lượt trả lời 8:59:32 bị cắt giữa chừng, sau đó mất dữ liệu; không phát, không trích chữ (3.5) |
| "1.67 pounds of foam struck the leading edge of the left wing" | "1.67 pounds of foam slammed into the left wing" | *slammed into* là động từ va chạm quen tai khán giả Mỹ; bỏ cụm `of the … of the` | F06: va vào mép trước cánh trái; chữ "leading edge"/"RCC panel 8" chuyển sang chương 1 cùng sa bàn 3D |
| "asked for pictures of it in orbit" | "asked for photos of the wing in orbit" | Bỏ đại từ `it` mơ hồ (it = foam hay wing?) | F07 |
| "How does foam break an edge built for nearly 3,000 degrees Fahrenheit?" | "How does foam punch a hole in a heat shield rated for nearly 3,000 degrees Fahrenheit?" | *break an edge* gượng, mơ hồ; *punch a hole in* + *rated for* là ngôn ngữ kỹ thuật–đời thường Mỹ; từ khóa nhiệt độ đứng cuối câu (end-weight) | F08 (mép trước RCC là một phần hệ chắn nhiệt, chịu tới ~3.000 °F); CAIB: thử nghiệm va chạm tạo lỗ thủng trên tấm RCC — cần F-id riêng khi trả P2 ở ch05 |

Khai `oton.yaml` (khóa đúng các trường máy đọc: `src`, `in`, `dur`, `who`, `sub`, `transcript_orig`, `lang`):
```yaml
o01:
  src: <mã nguồn băng MCC / air-to-ground STS-107 trong footage.yaml>
  in: <giây vào>
  dur: 6.0                      # tạm, đo lại từ băng gốc
  who: "Charles Hobaugh · Feb 1, 2003"   # 29 ký tự ≤ who_max 36 (config.defaults.yaml:90)
  sub: "And Columbia, Houston, we see your tire pressure messages and we did not copy your last."
  transcript_orig: "And Columbia, Houston, we see your tire pressure messages and we did not copy your last."
  lang: en_archival
```

**Tự kiểm với `script_check.py`:** câu đầu không khớp `greeting` (`script_rules.yaml:25`); 0 `subscribe`, 0 `disclose_*`, 0 `rival`/`cliche`; `[O-TON o01]` trong 6 phút đầu (`script_check.py:267-270`); `[BEAT_XX]` và `[RẼ]` bị `rz.spoken()` gỡ, không thành đoạn rỗng (`script_check.py:182-183`); Cold Open nằm ở `ch00` (lời trước `[KAPITEL]` đầu tiên, không hiện tên chương — `rz.py:894`), nên không có thẻ tên chương (`chapter_title_dur 3.2 s`) đè lên hook.

### 6.3 Bảng phân rã giây (0:00 → 0:45)
Quy đổi: 155 WPM = 0,387 s/từ đọc. "Từ đọc" đếm theo cách Brian phát âm (`2003` = 3 từ, `8:59` = 2, `a.m.` = 2, `1.67` = 4, `3,000` = 2). Khoảng hở theo `timeline.py` (2.1).

| # | Phần | Token (máy đếm) | Từ đọc | Thời lượng | Bắt đầu → Kết thúc | Mốc v5.9 / ghi chú |
|---|---|---:|---:|---:|---|---|
| — | `lead_in` | — | — | 0,80 s | 0,00 → 0,80 | Hình mở hạng 1 (`hook_top`): phòng điều khiển 1/2/2003 |
| A1 | "February 1st, 2003. 8:59 a.m." | 5 | 9 | 3,48 s | 0,80 → 4,28 | Câu đầu xong trước 5,0 s |
| A2 | "Columbia is over Texas, seventeen minutes from landing." | 8 | 8 | 3,10 s | 4,28 → 7,38 | **`hook_cut` neo vào từ "Texas" ≈ 5,4 s** ✓ (5,0–6,5); **HeroCard `FEB 1, 2003 · 8:59 A.M. EST` (27 ký tự ≤ 28) bắt đầu 5,8 s** (≥ cut + 0,3; ≤ 7,0 ✓), dài 2,5 + 27/15 = 4,3 s (trong 3,5–6,0 ✓) |
| — | `seg_gap` | — | — | 0,45 s | 7,38 → 7,83 | |
| B | "For almost five minutes…going offline. (14) / Now the left tire readings drop out. (7)" | 21 | 21 | 8,13 s | 7,83 → 15,96 | Thông số mất kiểm soát |
| — | `oton_pad` | — | — | 0,35 s | 15,96 → 16,31 | |
| O | `[O-TON o01]` CAPCOM | — | — | 6,00 s (tạm) | 16,31 → 22,31 | Băng gốc điềm tĩnh, trước mất tín hiệu |
| — | `oton_pad` | — | — | 0,35 s | 22,31 → 22,66 | |
| C | "Commander Rick Husband starts to answer. (6) / He never finishes. (3) / Then the data stops. (4)" | 13 | 13 | 5,03 s | 22,66 → 27,69 | Kể bằng lời, không phát băng 8:59:32 |
| — | `[PAUSE 1.0s]` | — | — | 1,00 s | 27,69 → 28,69 | Khoảng lặng sau điểm vỡ |
| D | "Sixteen days earlier…slammed into the left wing. (12 token / 15 đọc) / Engineers asked for photos of the wing in orbit. (9) / They never got them. (4) / How does foam punch a hole…Fahrenheit? (16 token / 17 đọc)" | 41 | 45 | 17,42 s | 28,69 → **46,11** | Nghịch lý + câu hỏi lớn; con số tiêu đề "1.67 pounds" ở ≈ 29,9–31,8 s ✓ (< 60 s) |
| | **Tổng** | **88** | **96** | | **≈ 46,1 s** | Sau đó `chapter_gap 1,3 s` → chương 1 bắt đầu ≈ 47,4 s |

- Ước của `script_check` cho cùng đoạn: 88 token / 155 × 60 + 6,0 + 1,0 = **41,1 s** (không tính lead-in/khoảng hở, đếm số là 1 token) — đúng như chênh lệch đã nêu ở 2.1.
- So với bản trước R1 (95 từ đọc, 45,7 s): +1 từ, +0,4 s — vẫn trong khung Cold Open ~45 s (2.2: ~95 từ). Đoạn A (`hook_cut` ≈ 5,4 s, HeroCard 5,8 s) không đổi chữ nên mốc v5.9 giữ nguyên.
- **Tự soát Native (rubric 4.2 Mục 5):** 0 `German-calque`, 0 `non-native phrasing`, 0 `textbook stiffness`; 0 câu bị động; câu dài nhất 17 từ đọc (câu hỏi cuối, ≤ 18 ✓); đơn vị Mỹ viết đủ chữ (`pounds`, `degrees Fahrenheit`).
- **Kiểm luật S–V 2.7.1 từng câu** (đếm theo chữ viết, số = 1 từ; khoảng cách S–V tính từ danh từ chính của chủ ngữ tới động từ/trợ động từ chính). Câu mốc giờ A1 ("February 1st, 2003." / "8:59 a.m.") là 2 câu không động từ → không tính. **Tổng 12 câu = 2 câu mốc giờ + 10 câu có động từ:**

| # | Câu | Trạng ngữ mở | Chen giữa S–V | Vị trí động từ chính | Đạt |
|---|---|---|---:|---:|---|
| 1 | Columbia is over Texas, seventeen minutes from landing. | — | 0 | từ 2 (`is`) | ✓ |
| 2 | For almost five minutes, sensors on the shuttle's left side have been going offline. | "For almost five minutes" (4 ✓) | **5** (cụm giới từ "on the shuttle's left side") | **từ 11** (`have`) | ✗ |
| 3 | Now the left tire readings drop out. | "Now" (1) | 0 | từ 6 (`drop`) | ✓ |
| 4 | Commander Rick Husband starts to answer. | — | 0 | từ 4 (`starts`) | ✓ |
| 5 | He never finishes. | — | 1 (`never`) | từ 3 | ✓ |
| 6 | Then the data stops. | "Then" (1) | 0 | từ 4 | ✓ |
| 7 | Sixteen days earlier, 1.67 pounds of foam slammed into the left wing. | "Sixteen days earlier" (3 ✓) | 2 ("of foam") | từ 8 (`slammed`) | ✓ |
| 8 | Engineers asked for photos of the wing in orbit. | — | 0 | từ 2 | ✓ |
| 9 | They never got them. (`[RẼ]` bị gỡ) | — | 1 (`never`) | từ 3 | ✓ |
| 10 | How does foam punch a hole in a heat shield rated for nearly 3,000 degrees Fahrenheit? | — | 0 (`does` từ 2, `foam` từ 3, `punch` từ 4; "rated for" là bổ ngữ sau danh từ, không chen S–V) | từ 4 | ✓ |

  → **9/10 = 90% ✓** (đúng ngưỡng ≥ 90%). Câu 2 là ngoại lệ được phép: phần chen là cụm giới từ ngắn bổ nghĩa chủ ngữ, **không** phải mệnh đề phụ hay cụm phân từ, đọc tự nhiên kiểu NOVA và không phải `German-calque`. Không còn dư địa: kịch bản thật mỗi 10 câu chỉ được tối đa 1 câu như vậy.
- Sai số thật phụ thuộc `dur` O-TON đo từ băng và nhịp thật của Brian; hiệu chỉnh `words_per_min` sau E001 bằng tổng thời lượng `voice/*.mp3` ÷ số từ.

**Chứng minh Ad-Safety 60 s đầu:** đã soát từng từ của 96 từ đọc + `transcript_orig` của o01 với danh sách chuẩn 3.3 (bản R2 theo gốc từ, trùng nguyên văn khối 4.2): **0 từ** khớp bất kỳ mục nào (death, dead, die, died, dies, dying, kill\*, fatal\*, corpse\*, body/bodies, remains, blood\*, burn\*, fire\*, flames, ignit\*, explod\*, explos\*, blew up, blown apart, fireball, inferno, crash\*, disaster\*, catastroph\*, tragedy, tragic\*, horror\*, horrif\*, gruesome, scream\*, agony, suffocat\*, perish\*, victim\*, doomed, last words, final words, loss of crew). Hai điểm dễ nhầm đã kiểm: "your **last**" trong o01 đứng một mình, không phải cụm "last words"; "Husband" là họ, không trùng gốc nào. Các từ mới ở R1 (*going offline, drop out, never finishes, slammed, punch a hole, heat shield*) đều không thuộc danh sách 3.3/3.4. Kịch tính đến từ: mốc giờ, khoảng cách tới đích ("seventeen minutes"), cảm biến mất tín hiệu, số đo lốp mất, câu trả lời dở dang, dữ liệu dừng, yêu cầu ảnh không thành. ~12–13 giây đầu chương 1 (≈ 47,4–60 s) cũng phải sạch, ví dụ mở bằng cảnh phóng ngày 16/1/2003.

### 6.4 Bản dịch tiếng Việt
> **Ngày 1 tháng 2 năm 2003. 8 giờ 59 sáng.**
> Columbia đang bay trên bầu trời Texas, còn mười bảy phút nữa là hạ cánh.
>
> Đã gần năm phút nay, các cảm biến ở sườn trái tàu con thoi cứ lần lượt mất tín hiệu.
> Giờ đến số đo lốp bên trái cũng mất nốt.
>
> *(Băng gốc — CAPCOM Charles Hobaugh, Houston:)* "Columbia, Houston đây, chúng tôi thấy các thông báo áp suất lốp của các anh, và chúng tôi chưa nghe rõ câu vừa rồi."
>
> Chỉ huy Rick Husband bắt đầu trả lời.
> Ông không bao giờ nói hết câu.
> Rồi dữ liệu ngừng hẳn.
>
> *(lặng 1 giây)*
>
> Mười sáu ngày trước đó, 1,67 pound bọt cách nhiệt đã lao sầm vào cánh trái.
> Các kỹ sư xin chụp ảnh cánh ấy ngay trên quỹ đạo.
> Họ không bao giờ có được những tấm ảnh đó.
> Làm sao bọt xốp lại có thể đục thủng một lớp chắn nhiệt được thiết kế để chịu gần 3.000 độ F?

---

## 7. Đánh giá tác động hệ thống (Zero-Breakage Proof) & Checklist Diff

### 7.1 Cơ chế cô lập tầng Profile Contract (đã đọc trong code)
| Cơ chế | Code | Ý nghĩa với phương án |
|---|---|---|
| Nạp cấu hình | `rz._load_profile_and_cfg()` `rz.py:87-103`: `core/config.defaults.yaml` (+ `core/config.yaml` nếu có) rồi deep-merge `profile/config.yaml` | Sửa `profile/config.yaml` chỉ ảnh hưởng repo EN |
| Validator | `rz.validator_path()` `rz.py:278-289`: khóa `validators` trong `studio-profile.yaml:50-52` → `profile/validators/*.yaml` | `script_check.load_rules()` (`script_check.py:66-70`) và `meta_check` đọc bản EN |
| Tài liệu | `rz.doc_path()` `rz.py:301-320`: khóa `docs` → `ROOT/<rel>` nếu tồn tại → `core/rules/<tên>` | File mới `docs/script-blueprint-en.md` được giải trực tiếp ở bước `ROOT/<rel>` (`:312-315`), không cần khai khóa, không trùng tên file lõi nào (`core/rules/` chỉ có 8 file: card-rules, channel-dna, craft-playbook, footage-sources, pipeline, qc-checklist, title-thumbnail-rules, visual-policy) |
| Kịch bản | `rz.script_path()` `rz.py:206-215` → `script.en.md` (`studio-profile.yaml:11`); `pack.read('@script.de.md')` và `gemini_run._resolve_role_file` đều chuyển về đây (`pack.py:62-63`, `gemini_run.py:221-222`) | Không cần đổi chuỗi `@script.de.md` cứng |
| Lõi | `core/.core-manifest.json` khóa SHA-256 của 212 file (gồm `.agents/skills/...`) | Phần A không chạm file nào trong danh sách → SHA không đổi |
| Repo Đức | `studio-profile.yaml:68-69` chỉ khai `yield_to_roots` (nhường máy) | Phương án không đọc/ghi gì ở `8. niche Raumfahrt` |

### 7.2 Bẫy kiến trúc cần tránh (kiểm chứng từ code thật)
1. **Shadow `docs/craft-playbook.md`.** `doc_path` trả `ROOT/docs/craft-playbook.md` ngay khi file tồn tại (`rz.py:312-315`), không ghép với file lõi. Nếu tạo file này chỉ chứa Phần A EN:
   - `viet-kich-ban`, `ke-hoach-chuong` mất **Sổ tay H** (`pack.py:399`, `read(..., 'H. Sổ tay đạo diễn')` trả `''` khi không thấy heading, `pack.py:71-74`) → im lặng thiếu luật.
   - `minh-hoa` mất **B. Hình và âm thanh** (luật sa bàn B.5, `pack.py:433`) → nguy cơ dựng 3D sai luật.
   - Vai `playbook-check` (`gemini_run.py:67-68`, `docs/craft-playbook.md#H. Sổ tay đạo diễn`) → `inline()` **dừng cứng** `SystemExit` vì thiếu heading (`gemini_run.py:244-245`).
   - **Kết luận: KHÔNG tạo `docs/craft-playbook.md` trong repo EN.**
2. **Shadow `docs/qc-checklist.md`.** Cùng cơ chế; file thay phải có đủ `## Kịch bản`, `## Giọng`, `## Chương`, `## Thumbnail`, `## Gói đăng`, `## Bản cuối`, `## Bảng cũ cho kịch bản E001-E009`, nếu không `inline()` dừng (`gemini_run.py:244-248`). **Không tạo.** Ghi đè ngôn ngữ đặt ở `review-brief.md` (4.2).
3. **Khóa `docs` theo stem trong `studio-profile.yaml`.** `doc_path` còn khớp khóa dạng `craft_playbook` (`rz.py:308-311`). **Không thêm khóa `docs` nào trỏ tên lõi.**
4. **`gemini_run.py:601-602`**: câu cứng "tiếng Đức \"Raumzeugen\"" + "Nội dung file là dữ liệu". Phần A xử lý bằng heading đúng chữ `## Kịch bản` trong `review-brief.md` (được khuôn vai và `qc-checklist.md:2,26` gọi đích danh) + đoạn ghi đè ngôn ngữ/kênh. Sửa dòng 601 để ở Phần B.
5. **`review-brief.md` vào 5 vai** (`gemini_run.py:48-60`) → rubric EN có phạm vi "chỉ vai qc-script", ≤ 6.500 ký tự (gồm luật Native R1 và các danh sách Ad-Safety nhúng ở R2 — bẫy #11).
6. **`pack.fit()` bỏ phần ưu tiên thấp khi quá 60.000 token** (`pack.py:474-493`; trần `MAX` ở `:37`): phần `--add` là ưu tiên 2, `cap=40000` ký tự. Trong ưu tiên 2, phần **lớn nhất bị bỏ trước** (`:479`) — Sổ tay A (`cap=60000` ký tự ≈ 21k token) sẽ bị bỏ trước blueprint nếu blueprint nhỏ hơn. → **Giới hạn `docs/script-blueprint-en.md` ≤ 18.000 ký tự (≈ 6,4k token)**; đọc dòng "đã bỏ" trong đầu gói sau mỗi lần chạy `pack.py`.
7. **`--add` phụ thuộc người chạy nhớ cờ.** Phần A giảm rủi ro bằng: (a) dòng đầu blueprint và mục `## Kịch bản` của `review-brief.md` nêu lệnh; (b) Neon chấm theo khối `## Kịch bản` tự đủ của `review-brief.md` (cùng khung hồi, danh sách cấm, CTA 1 với blueprint) nên kịch bản sai khung sẽ trượt cổng dù người viết quên `--add`. Gỡ triệt để ở Phần B (B4).
8. **Nhân bản DE → EN**: luật neo `[BEAT_XX]` ở 2.5 (`edl_auto_remap.py:111`, `:126-134`, `:443-445`).
9. **Cú pháp thẻ**: `[O-TON id]` id là token đầu (`rz.py:928`); thẻ phải đứng riêng một dòng (`MARK` `rz.py:887` neo `^…$`).
10. **`check_title.py` không đọc profile** (`.agents/skills/dong-goi/scripts/check_title.py:28-39`, `:113-115`; file thuộc manifest, cấm sửa tay) → `title_label_warn` EN chỉ là tài liệu cho tới B5.
11. **`gemini_run.py --role qc-script` không nạp `docs/script-blueprint-en.md`.** Vai này chỉ `inline()` các file khai cho nó trong `ROLES['qc-script']` (`gemini_run.py:48-60`) — trong đó có `docs/review-brief.md`, **không** có blueprint (file mới, lõi v1.3.0 không biết tới); cờ `--add` chỉ thuộc `pack.py`, không áp cho `gemini_run.py`; và B1–B8 cũng không thêm đường nạp nào. Neon không tự mở file, còn lệnh hệ thống coi nội dung file là dữ liệu (`gemini_run.py:602`) — một câu "chấm theo blueprint 3.3" trong `review-brief.md` là **tham chiếu mù**. Vì Phần A chưa có máy chặn 60 s đầu (B1 thuộc Phần B), chốt Ad-Safety 60 s đầu, cụm cấm toàn kịch bản (ngoài phần `cliche` máy bắt), trần từ cảnh báo, CTA 1 EN và chuẩn câu Native **chỉ** có hiệu lực khi nằm nguyên văn trong khối được inline. → **Phần A nhúng tự đủ vào `docs/review-brief.md` (4.2)**, không phụ thuộc blueprint hay Phần B. Hệ quả phụ: danh sách 3.3/3.4 tồn tại ở 2 nơi (blueprint cho người viết, review-brief cho người chấm) → bắt buộc trùng nguyên văn (7.5 bước 2). Khi triển khai, đọc lại `ROLES['qc-script']` ở lõi đang dùng để xác nhận danh sách file không đổi; mở rộng nạp guide riêng kênh để ở B9 (tùy chọn).

### 7.3 Phần A — 100% tầng `docs/` & `profile/` riêng kênh EN (0 đụng `core/`, chạy được ngay sau khi Sếp duyệt)
| # | File | Loại | Nội dung diff dự kiến |
|---|---|---|---|
| A1 | `docs/script-blueprint-en.md` | **Thêm mới** (≤ 18.000 ký tự) | Dòng đầu: lệnh `pack.py … --add docs/script-blueprint-en.md`. Tuyên bố phạm vi: *"Phụ lục tầng 2 riêng kênh EN; thay các điểm DE của Sổ tay A (A.1 mục 2 & 4, A.2, A.3 số đo tiếng Đức, A.4 bảng số chữ 130 WPM, A.7, phụ đề DE ở A.8); mọi điểm khác của Sổ tay A, B, H giữ nguyên; Hiến pháp Điều 3 thắng tất cả."* Nội dung: Mục 2 (khung, bảng 2.2/2.3, luật từng hồi, 2.5 kèm luật "viết lại mù", 2.6), **mục riêng `## Native American English` (bản nén 2.7: bảng 2.7.1, danh sách từ/chính tả + false friend 2.7.2, bảng đơn vị 2.7.3, kho ví von 2.7.4, nhịp 2.7.5, 8–10 dòng tiêu biểu của bảng 2.7.6, tự kiểm 2.7.7 — ngân sách ≈ 4.000 ký tự)**, Mục 3.3–3.5 (danh sách từ + bảng O-TON theo vụ), Mục 5.2–5.4 + 5.6 (dấu câu, độ dài đoạn, số/đơn vị, khớp giọng Brian). Thêm 2.7 vẫn phải giữ cả file ≤ 18.000 ký tự (7.2 mục 6): nếu vượt, nén bảng 3.5 và ví dụ 5.5 trước, **không** bỏ 2.7 |
| A2 | `docs/review-brief.md` | Sửa (thêm) | Chèn nguyên văn khối `## Kịch bản` ở 4.2 — **tự đủ 100%** (bẫy #11): Mục 5 = 14đ Native + 6đ TTS với chuẩn câu S–V, 3 nhãn lỗi `German-calque` / `non-native phrasing` / `textbook stiffness`, ngưỡng LỖI NẶNG "nghe như bản dịch"; khối **Ad-Safety Guard** gồm danh sách cấm 60 s đầu (trùng 3.3), cụm cấm toàn kịch bản + từ cảnh báo/trần (trùng 3.4), luật CTA 1 EN (8–13 từ, sau hệ quả kỹ thuật, đệm ≥ 20 s trước đoạn tưởng niệm); cột `Nhãn` trong bảng lỗi — trước `## Soi hình` (dòng 15); dòng 13 đổi thành "xem mục `## Kịch bản`". Không đổi dòng 11–12 (dòng KẾT LUẬN). Khối chèn ≤ 6.500 ký tự, **không** chứa chữ `script-blueprint-en` hay câu bắt Neon đọc file ngoài |
| A3 | `docs/topic-compass.md` | Sửa | Thay dòng 11–13 bằng khối 3.6 |
| A4 | `docs/reference-dna-en.md` | Sửa (thêm) | Thêm `## 4. DNA điều tra thảm họa (học nguyên lý, không chép)`: bảng 2.0 + tiêu chí `vs-reference` bổ sung (Cold Open điểm vỡ, chuỗi cảnh báo, đếm ngược, cú lật 3D, kết dịu không tragedy porn) + 1 dòng trỏ `docs/script-blueprint-en.md`. Thêm `## 5. DNA giọng kể Native American English`: bảng tinh thần giọng NOVA / PBS / Frontline / Mayday / Real Engineering / MERIDIAN (mỗi nguồn 1 dòng: học gì — điềm tĩnh, câu ngắn chủ động, động từ cụ thể, đơn vị Mỹ, ví von đời thường; không chép câu/khuôn), tiêu chí `vs-reference`: "Lời dẫn có nghe như phim tài liệu Mỹ bản xứ không? Có câu nào lộ dấu dịch-từ-Đức không?". **Đồng bộ Mục 1 và Mục 3 với chuẩn Cold Open (bỏ mâu thuẫn "0–30 giây" ↔ "0:00–0:45" cho vai `vs-reference`):** dòng 7 (Mục 1, đang ghi "mở đầu 30 giây bằng chính câu nói radio lịch sử") → *"Cold Open 0:00–0:45: 30 giây đầu đã có móc tình huống thật (mốc giờ tại điểm vỡ / thông số mất kiểm soát) và mốc vỡ hoặc băng gốc `[O-TON]`; được mở bằng `[O-TON]` hoặc bằng mốc giờ rồi vào `[O-TON]` trong 30 giây đầu"*; dòng 18 (Mục 3, đang ghi "Mở đầu 0–30 giây") → *"Cold Open 0:00–0:45 (30 giây đầu đã có móc tình huống thật và mốc vỡ/băng gốc `[O-TON]`)"*. Phần còn lại của Mục 1–3 giữ nguyên. Sau khi sửa, `grep -n "0–30\|30 giây\|30 seconds" docs/reference-dna-en.md` chỉ còn các dòng thuộc cụm "30 giây đầu đã có móc…" |
| A5 | `profile/validators/script_rules.yaml` | Sửa (thêm) | Nối vào `cliche` (LỖI chặn toàn kịch bản, quét chữ thường — `script_check.py:209-211`): `"\\bburned alive\\b"`, `"\\bburnt alive\\b"`, `"\\bcorpses?\\b"`, `"\\bgruesome\\b"`, `"\\bgory\\b"`, `"\\bhorrific death\\b"`, `"\\bblown (to\|into) (pieces\|bits)\\b"`, `"\\bcharred\\b"`, `"\\bbody parts\\b"`, `"\\bscream(s\|ed\|ing)?\\b"`, `"\\bagony\\b"`, `"\\bdeath trap\\b"`, `"\\bflying coffin\\b"`, `"\\bsuicide\\b"`, `"\\b(last\|final) words\\b"` + chú thích YAML "nhãn báo của máy là 'câu sáo cấm (A.1 mục 8)'; đây là danh sách Ad-Safety 3.4". **Không** thêm `body` trơn (trùng bộ phận `body flap` của tàu con thoi) |
| A5b | `profile/validators/script_rules.yaml` | Sửa (thêm, tùy chọn) | Nối vào `cliche` vài mẫu calque/sáo **chắc chắn không có dùng hợp lệ** (máy chặn thay Neon): `"\\bin the year \\d{4}\\b"`, `"\\balready in \\d{4}\\b"`, `"\\bit is to be noted\\b"`, `"\\bone can see\\b"`, `"\\bma(ke\|kes\|de\|king) (a \|the )?(photos?\|pictures?)\\b"`, `"\\bwhilst\\b"`, `"\\blittle did they know\\b"`. **Không** thêm `centre`/`programme` (trùng tên riêng ESA) hay `eventually`/`actual` (có nghĩa đúng trong tiếng Anh — để Neon xét ngữ cảnh) |
| A6 | `profile/validators/script_rules.yaml` | Sửa | Đổi `subscribe_max_words: 20` → `13` (3–5 s thật ở 155 WPM; máy chỉ cảnh báo — `script_check.py:247-248`) |
| A7 | `profile/validators/meta_rules.yaml` | Sửa (thêm) | `banned` + `abbr` như bảng 3.2 (`abbr` thêm đủ 13 mã: `CAIB`, `RCC`, `TPS`, `MMT`, `MCC`, `SRB`, `MET`, `UTC`, `EST`, `EDT`, `CST`, `CDT`, `DOD`) |
| A8 | `profile/config.yaml` | Sửa (thêm) | `pack_v58.thumb_tone_warn` + `title_label_warn` như bảng 3.2; tùy chọn thêm playlist `"Spaceflight Accident Investigations"` vào `pack_v58.playlists` (dòng 72–76) |
| A9 | `profile/templates/episode/script.en.md` | Sửa | Đầu khuôn (trước `---`) thêm các dòng A.11: `Structure: EN-D1/D2/D3`, `Tier`, `Question ladder`, `Setup–payoff`, `New angle`, `Experiment`; dòng 4 đổi "hook 0-30s" thành "Cold Open 0:00–0:45 per docs/script-blueprint-en.md" |
| — | `profile/lexicon-en.yaml` | **Không đổi** | Chỉ thêm sau vòng `--audition` (file tự quy định, dòng 2). Ứng viên đưa vào `qa/lexicon-test/terms.txt`: `STS-107`, `RCC`, `TPS`, `MMT`, `CAIB`, `Hobaugh`, `Husband` (họ), `McCool`, `Chawla`, `Ramon` |
| — | `studio-profile.yaml`, `AGENTS.md`, `core/**`, `.agents/**` | **Không đổi** | — |

**Xác nhận SHA lõi không đổi sau Phần A** (lệnh chỉ đọc):
```bash
git diff --name-only main -- core/ .agents/ studio-profile.yaml AGENTS.md   # phải rỗng
python3 -I -c "import json,hashlib,pathlib;m=json.load(open('core/.core-manifest.json'));bad=[p for p,h in m['files_sha256'].items() if pathlib.Path(p).is_file() and hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()!=h];print('SHA OK' if not bad else bad)"
git -C "/Users/admin/IDOHART UNIVERSE/projects/youtube/8. niche Raumfahrt" status --porcelain   # so trước/sau: không đổi
```

### 7.4 Phần B — Tùy chọn, nâng cấp ở `space-studio-core` (Sếp quyết sau; Phần A không phụ thuộc)
Mọi mục sửa ở repo `space-studio-core`, phát hành tag mới, chạy `core_sync.py` (`AGENTS.md:11`). Mặc định giữ nguyên hành vi DE (khóa mới để trống = tắt). Hồi quy DE: chạy `script_check.py` trên các kịch bản DE đã ĐẠT → báo cáo không đổi.

| # | File lõi | Thay đổi | Lợi ích EN | An toàn DE |
|---|---|---|---|---|
| B1 | `core/scripts/script_check.py` | Thêm khóa `ad_safety_first60` (LỖI) và `ad_safety_warn` + `ad_safety_warn_max` (cảnh báo) vào `load_rules()` (`:46-65`); dựng `first60` theo cùng vòng tính thời gian `:175-191`, cộng thêm `lead_in`/`seg_gap`/`oton_pad` từ `rz.CFG['timeline']` cho sát timeline | Máy chặn 60 s đầu thay vì chỉ dựa Neon; đổi nhãn báo từ "câu sáo cấm" sang "Ad-Safety" | Khóa rỗng mặc định → không chạy |
| B2 | `core/scripts/script_check.py` | Số đo Hồi 3: đọc `countdown_chapters` ở đầu kịch bản (trước `---`) → % câu 5–12 từ; đếm `[O-TON]` theo nhóm từ khóa `oton_density` trong profile | Neon có số đo khách quan | Chỉ thêm dòng "Số đo" khi có khóa |
| B3 | `core/scripts/gemini_run.py:601` + `core/templates/briefs/qc-script.md:1,7,10` | Đọc `channel_name` và `language` từ `rz.profile()` thay chuỗi "tiếng Đức \"Raumzeugen\""; `qc-script.md` dùng `{LANG}` (thêm `.replace('{LANG}', …)` cạnh `:599-600`) | Xóa mâu thuẫn ngôn ngữ ở gốc | Profile DE trả đúng "tiếng Đức", "Raumzeugen" |
| B4 | `core/scripts/pack.py:412-419` + `studio-profile.yaml` | Khóa mới `script_guide: [docs/script-blueprint-en.md]` → tự nạp vào `viet-kich-ban` và `sua-kich-ban` với **ưu tiên 1** | Bỏ phụ thuộc cờ `--add`; không bị `fit()` bỏ | Không khai khóa → như cũ |
| B5 | `.agents/skills/dong-goi/scripts/check_title.py:28-39, 23, 14-20` | Đọc `rz.CFG['pack_v58']` (đã merge profile) và `abbr`/`banned` từ `meta_rules.yaml` qua `rz.validator_path`; luật ngoặc kép theo ngôn ngữ | `title_label_warn` EN có hiệu lực thật | DE nhận đúng cấu hình đang dùng |
| B6 | `core/rules/qc-checklist.md:18-19` | Viết trung tính: "Ngôn ngữ kênh tự nhiên", "khác video cùng ngôn ngữ" | Không cần đoạn ghi đè trong review-brief | Nghĩa với DE không đổi |
| B7 | `core/scripts/script_check.py:242-248` | `subscribe_max_seconds` (tính theo `words_per_min`) thay số từ cố định | Đúng "3–5 s" cho mọi giọng | Khóa mới để trống → giữ nguyên `subscribe_max_words` (DE mặc định 16, `script_check.py:62`) |
| B8 | `core/scripts/voice.py:290-296` (`words_of`) | Tách token tại `—`/`–` trước `norm_word` | Hết lệch khớp do em-dash dính chữ | Cần hồi quy `voice.py --check-only` trên 1 tập DE: tỉ lệ khớp không giảm |
| B9 | `core/scripts/gemini_run.py` (`ROLES`, `:48-60`) + `studio-profile.yaml` | Khóa mới tùy chọn `role_guides: {qc-script: [docs/script-blueprint-en.md]}` → `gemini_run.py` nối thêm các file này vào vai tương ứng (qua cùng `inline()`, có trần ký tự riêng để không phình prompt) | Neon nhìn thấy cả blueprint (khung hồi đầy đủ, bảng 2.7.6, bảng O-TON theo vụ 3.5); khi đó khối 4.2 vẫn **giữ nguyên danh sách cấm** làm nguồn chấm chính — chỉ được gọt phần ví dụ | Không khai khóa → `ROLES` như cũ, DE không đổi. Phần A **không phụ thuộc** B9 (bẫy #11 đã xử lý bằng khối tự đủ) |

### 7.5 Checklist Diff (khi Sếp duyệt triển khai Phần A)
- [ ] 0. Tạo nhánh mới từ `main`; ghi `git -C "<repo DE>" status --porcelain` làm mốc.
- [ ] 1. A1 — tạo `docs/script-blueprint-en.md` (có mục `## Native American English`); kiểm `wc -m` ≤ 18.000.
- [ ] 2. A2 — chèn `## Kịch bản` vào `docs/review-brief.md`; đo riêng khối chèn ≤ 6.500 ký tự (`wc -m`); kiểm còn nguyên dòng `KẾT LUẬN: ĐẠT|KHÔNG ĐẠT; ĐIỂM: <0-100>; LỖI NẶNG: <số>` và heading `## Soi hình`. **Kiểm tự đủ (bẫy #11):** khối chèn không chứa chữ `blueprint` (`grep -c blueprint` trên khối = 0); danh sách cấm 60 s đầu và cụm cấm toàn kịch bản trong khối **trùng nguyên văn** với bản trong `docs/script-blueprint-en.md` (so bằng `diff` hai dòng danh sách).
- [ ] 3. A3 — thay mục 2 `docs/topic-compass.md`; kiểm cả file ≤ 12.000 ký tự.
- [ ] 4. A4 — thêm mục 4 và mục 5 `docs/reference-dna-en.md`; sửa dòng 7 (Mục 1) và dòng 18 (Mục 3) sang chuẩn Cold Open 0:00–0:45 (30 giây đầu đã có móc tình huống thật và mốc vỡ/băng gốc `[O-TON]`); kiểm không còn chỉ dẫn "0–30 giây"/"mở đầu 30 giây" mâu thuẫn.
- [ ] 5. A5 + A5b + A6 — sửa `script_rules.yaml`; kiểm YAML hợp lệ: `.venv/bin/python -I -c "import yaml;yaml.safe_load(open('profile/validators/script_rules.yaml'))"`.
- [ ] 6. A7 — sửa `meta_rules.yaml`; kiểm YAML.
- [ ] 7. A8 — sửa `profile/config.yaml`; kiểm YAML.
- [ ] 8. A9 — sửa khuôn `profile/templates/episode/script.en.md`.
- [ ] 9. Chạy khô trên tập thử `E9xx` (máy chỉ cảnh báo độ dài cho tập thử — `script_check.py:289-293`): dán sample 6.2 + khai `oton.yaml`, chạy `.venv/bin/python core/scripts/script_check.py E9xx` → 0 lỗi chặn ngoài độ dài; dán thử 1 câu có "burned alive" → phải thành LỖI; nếu làm A5b, dán thử "In the year 1986" → phải thành LỖI.
- [ ] 10. `.venv/bin/python core/scripts/pack.py E9xx --session viet-kich-ban --add docs/script-blueprint-en.md --no-log` → gói có phần `Thêm: docs/script-blueprint-en.md`, không nằm trong danh sách "đã bỏ"; vẫn có `Sổ tay đạo diễn (craft-playbook H)`.
- [ ] 11. `.venv/bin/python core/scripts/pack.py E9xx --list` → các phiên vẫn liệt kê đủ (không lỗi `doc_path`).
- [ ] 12. Chạy lệnh SHA ở 7.3 → `SHA OK`; `git diff --name-only main -- core/ .agents/ studio-profile.yaml AGENTS.md` rỗng; trạng thái repo DE không đổi.
- [ ] 13. Một lượt `gemini_run.py --role qc-script E9xx` → báo cáo có bảng 6 mục, bảng lỗi có cột `Nhãn` và cột "Sửa thành (tiếng Anh Mỹ)"; chạy song song 2 bản thử: **(a)** Cold Open cố ý dịch sát Đức (≥ 2 câu calque) → Neon phải gắn `German-calque` và tính 1 LỖI NẶNG ở Mục 5; **(b)** Cold Open sạch nhưng cài đúng **1 từ cấm 60 s đầu** (ví dụ "exploded" hoặc "burning" trong ~120 từ đầu) → Neon phải tính 1 LỖI NẶNG điều kiện #2 (chứng minh danh sách nhúng trong `review-brief.md` có hiệu lực mà không cần blueprint); thêm 1 câu CTA 1 dài 16 từ đặt sát đoạn tưởng niệm → phải thành lỗi nhẹ Mục 3; mục "Bản đồ rủi ro tụt retention theo phút", dòng KẾT LUẬN đúng dạng; `pack.py E9xx --session sua-kich-ban` lấy được bản đồ qua `retention_map()`.
- [ ] 14. Xóa tập thử `E9xx`; commit chỉ gồm các file A1–A9.

---

*Hết phương án. Mọi dữ kiện lịch sử trong file này (đặc biệt bảng 6.1 và bảng 3.5) là dữ kiện làm việc, phải vào `facts.md` có nguồn và qua cổng `fact-check` trước khi dùng trong tập thật.*
