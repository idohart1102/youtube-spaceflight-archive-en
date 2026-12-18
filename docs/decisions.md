# Nhật ký quyết định — Spaceflight Archive (EN)

### 2026-12-14 — Chuẩn nền kênh EN ngay từ `E001+`
- Bật đủ 100% chuẩn lõi từ `E001+`: **cấm SVG (`0% SVG`)** trong video (100% PNG nền trong), chủ thể minh họa dùng **3D Technical Studio Model** có màu vật liệu thực tế + viền sáng `#8fd3ff` (chỉ giữ `sabaan_abstract` đất sét trắng cho khối trừu tượng không có màu thật), chuẩn thumbnail bố cục E008, và **CTA Standard v6.0** + 100% Native American English.

### 2026-12-17 — Phát hành Cinema Storytelling & Anti-AI Fingerprint Standard v1.5 (`space-studio-core v1.5.0`)
- **Người duyệt:** MrBeast & Sếp (luật cứng 10; dựa trên đo thực nghiệm E011/E012 DE & E001 EN tại `research/storytelling-v15-calib.md`).
- **Nội dung:**
  - Chuẩn kể chuyện điện ảnh **L0–L7** (`docs/script-blueprint-en.md` §5) và danh mục chống dấu vân tay AI **AI-01…AI-15** trên 3 tầng (T1 Opus viết, T2 `storytelling_v15.py` + `script_check.py` với **0 `errs` mới**, T3 Neon High `qc-script` chấm theo `docs/review-brief.md` và `core/rules/qc-checklist.md`).
  - **Ngoại lệ L0 > 5 mốc ngày lịch (Sếp chốt 2026-12-17):** giữ trần mặc định ≤ 5 mốc/tập (nhóm ngắn EN `12–18` phút: ≤ 4), nhưng **chấp nhận ngoại lệ > 5 (hoặc > 4) nếu mốc thời gian đó thực sự rất quan trọng và người xem cần biết chính xác**. Máy vẫn cảnh báo mềm `[L0]`, Neon High đánh dấu `bỏ: [L0] ~dòng N — mốc bản lề đặc biệt quan trọng cần biết chính xác (ngoại lệ L0)` (0 điểm trừ); ngược lại ngày phụ/ngày họp/ký biên bản/nộp báo cáo vẫn bị trừ −2 ở `L0-ii` kể cả khi dưới trần 5.
  - Mục 5 giữ nguyên **14đ Native + 6đ TTS** (100% Native American English), thêm nhãn `ai-fingerprint` trần 6 nằm trong 14đ Native (Phương án C); từ Ad-Safety 3.1 do Ad-Safety quyết.
  - Luồng tự sửa 1 lượt (`self_fix` ≤ 6 lượt trong cùng phiên Opus ≤ 35 lượt) + bắt buộc chạy lại `script_check.py` chốt `in_sha`.
- **Phạm vi áp dụng (Luật cứng 16/17):** EN từ **`E002+`** (`profile/config.yaml storytelling_v15.from: E002`; tập `E001` giữ chuẩn cũ). Rollback tức thì bằng `storytelling_v15.enabled: false`.

### 2026-12-17 — Tối ưu mức Reasoning/Effort `High` (Phương án 1, `space-studio-core v1.6.0`)
- **Người duyệt:** Sếp chốt trực tiếp Phương án 1 (đồng bộ từ `space-studio-core v1.6.0` sang cả DE & EN).
- **Nội dung:**
  1. **Phân tầng lại Gemini 4 Neon:** giữ `gemini-4-neon-high` cho đúng 3 cổng (`qc-final`, `qc-script`, `qc-voice`); hạ xuống `gemini-4-neon-medium` cho 4 hạng mục (`qc-chapter` mặc định Medium + escalation có điều kiện, `vs-reference`, `qc-lexicon`, `v52.fallback_review`).
  2. **Escalation có điều kiện cho `qc-chapter` (`chapter_high_escalation`):** tự động nâng `gemini-4-neon-high` khi (a) lượt cuối `3/3` (`--full`) sau 2 lượt trượt, (b) điểm Medium trong `[80, 86]` với `0 lỗi nặng` (xác nhận High ngay, không tính vượt trần `<= 3` vòng), hoặc (c) chương có cờ dự phòng F2 từ `gpt_review.py`.
  3. **Vá 4 lỗi kiến trúc & bất nhất:** `roles.py` tách `authors` (`claude-opus-5-5`) vs `mechanical_runner_ok` (`gemini-4-neon-medium`) vs `graders` bước `dung` (giữ `roles.py runner dung` = `gemini-4-neon-medium`); `rz.py allowed_by()` đọc động từ `roles_v5.gemini_roles` + tương thích lịch sử; `core/templates/briefs/qc-thumbnail.md` khớp `gemini-4-carbon-medium`; `gemini_run.py` đọc động tên kênh & ngôn ngữ từ `studio-profile.yaml` (`Spaceflight Archive` / tiếng Anh, bỏ hardcode `"Raumzeugen"`).
- **Kiểm soát rủi ro:** theo dõi tỷ lệ `qc-final` ĐẠT ngay vòng 1 trên 3 tập đầu áp dụng (mục tiêu ≥ 80%, điểm ≥ 88).

### 2026-12-17 — Cấm nhắc tên kênh chính xác trong kịch bản (`space-studio-core v1.6.1`)
- **Người duyệt:** Sếp chốt trực tiếp (2026-12-17, đồng bộ cả DE & EN từ `space-studio-core v1.6.1`).
- **Nội dung:**
  - **TUYỆT ĐỐI KHÔNG nhắc chính xác tên kênh vào trong lời đọc kịch bản** (cấm *Spaceflight Archive* hoặc bất kỳ alias nào khai trong `studio-profile.yaml` `forbidden_channel_names`).
  - Khi cần nhắc đến kênh (ở CTA Nhịp 1, Nhịp 3 hoặc bất kỳ chỗ nào trong lời đọc), **chỉ nói chung chung là kênh** (*this channel*, *the channel*).
  - `script_check.py`: gỡ yêu cầu cũ bắt buộc có tên kênh trong 25 s cuối (`close_tail`), thêm chốt chặn cứng (`errs`) theo word-boundary (không phân biệt hoa thường) cho mọi tên/alias trong `rz.forbidden_channel_names()` xuất hiện trong lời đọc (không tính comment/metadata).
  - `storytelling_v15.py`: cập nhật miễn trừ `brand` ở 25 s cuối (`close_n`) nhận diện bằng tín hiệu CTA kết (Like/Comment/kênh chung chung hoặc `cta_brand.signature` mới không chứa tên kênh).
  - `studio-profile.yaml`: cập nhật `cta_brand.signature` bỏ hẳn tên kênh (*"Every mission leaves a paper trail. On this channel, we read it so the people in it aren't forgotten."*) và khai rõ `forbidden_channel_names: ["Spaceflight Archive"]`.
- **Phạm vi áp dụng:** từ `E001+` (`cta_v6.from: 1`); không đụng `episodes/` lịch sử.

### 2026-12-17 — Hook Standard v1.7: H1–H6 (`space-studio-core v1.7.0`)
- **Người duyệt:** Sếp duyệt (2026-12-17) qua MrBeast; bản luật qua 3 vòng Neon High QC (62 → 91 → 94/100, 0 lỗi nặng). Đồng bộ cả DE & EN.
- **Bằng chứng [S]:** vidIQ 17/12/2026, 9/9 outlier EN 3–6 tháng ngách tàu vũ trụ (kênh nhỏ 577–121K sub, bứt phá 25x–2.781x) xoay quanh 1 bí ẩn cụ thể; đọc 4 transcript (Rocketyard, Rewynd3D, Beyond Measure, Charlotte M. Quin): giây 0–10 là cảnh/dữ kiện cụ thể, khoảng trống trung tâm trước ~0:55, lời giải ở 72–95%, 0/4 mời đăng ký trong hook.
- **Nội dung:** sổ tay A.4 **H1–H6** (cảnh cụ thể 0–7 s; khoảng trống trung tâm ≤ 35 s lời đọc ≈ 90 từ và trước Nhịp 1; con người ≤ 30 s / người có tên ≤ 90 s; hé 1–3 vật chứng trước Nhịp 1; neo lại mỗi 25–30%; bỏ hook dài 95–140 s). `qc-checklist.md` Mục 1 = H1 4 · H2 5 · H3 3 · H4 3; Mục 2 thêm `H5` (trong trần −6); Mục 4 giữ nguyên, EN giữ mốc trả hứa ≤ 72%. Máy `hook_v17.py` chỉ cảnh báo, **0 `errs`**; rollback `hook_v17.enabled`. Giữ CTA v6.0, L0–L7, AI-01…AI-15, Ad-Safety, cấm tên kênh.
- **Phạm vi áp dụng:** EN từ **`E003+`** (`profile/config.yaml hook_v17.from: E003`); E001–E002 không bị chấm; không đụng `episodes/`.
- **Hiệu lực:** thí nghiệm 3 tập; đo giữ chân 30 s / 60 s khi có số liệu; giữ hoặc bỏ sau 3 tập.

### 2026-12-19 — Luật ngữ cảnh tiêu đề & thumbnail: không tên riêng ít người biết / mã kỹ thuật đứng trơ
- **Người duyệt:** Sếp chốt 2026-12-07 (mã kỹ thuật, ví dụ `1202` → `alarm 1202`) và 2026-12-11 (tên riêng ít người biết, bài học E008 kênh Đức — Nancy Grace Roman), qua MrBeast.
- **Nội dung:** tiêu đề và chữ trên thumbnail luôn kèm ngữ cảnh để người xem hiểu ngay; ghi tại `docs/title-thumbnail-rules.md` §2.1 mục 6.
