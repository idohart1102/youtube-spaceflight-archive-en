# 8b. Spaceflight Archive (EN) — Kênh YouTube tiếng Anh lịch sử sứ mệnh vũ trụ
`AGENTS.md` là bản duy nhất của kênh EN. `CLAUDE.md` chỉ chứa `@AGENTS.md`. "Sếp" là người dùng; MrBeast điều phối studio thay Sếp.

## Nhiệm vụ
- Sản xuất video dài 16:9, faceless, tiếng Anh (khán giả US/UK/CA/AU) cho kênh **Spaceflight Archive** trên Bộ Máy Lõi dùng chung `space-studio-core` (đồng bộ qua `core/scripts/core_sync.py`, kiểm SHA bằng `core/.core-manifest.json`).
- **Định vị cạnh tranh**: *"The Actual Mission Audio"* — mở đầu và dẫn dắt câu chuyện bằng băng ghi âm radio gốc NASA, kết hợp sàn tư liệu thật ≥ 75% và mô hình 3D kỹ thuật có màu vật liệu (0% SVG).
- **Độ dài chuẩn**: nhóm `12-18` phút (cho phép `15-20`, `22-26` khi chất liệu xứng đáng); tốc độ đọc ~155 WPM, giọng **Brian** (`nPczCjzI2devNBz1zQrb`, KingCong TTS `elevenlabs`/`eleven_multilingual_v2`, stability 0.45, similarity 0.80, style 0.15, speed 0.99).
- **Hai chế độ sản xuất**:
  1. **Độc lập EN**: quét sóng đề tài hợp thị trường Mỹ từ đầu, đóng góp mô hình 3D mới vào Kho Chung (`Youtube/00_Space_Studio_Shared/asset_library/`).
  2. **Nhân bản DE → EN**: nạp gói Handoff Pack read-only từ tập Đức (`core/scripts/adaptation/handoff_pack_export.py` → `import_pack.py` → `edl_auto_remap.py`), viết lại kịch bản chuẩn Mỹ giữ neo `[BEAT_XX]`, lấy nguyên văn `transcript_orig` tiếng Anh NASA.
- **Hồ sơ kênh**: mọi tham số đặc thù (ngôn ngữ, giọng, từ điển phát âm, validator kịch bản/metadata, sổ theo dõi, bộ nhận diện `profile/brand/`) khai tại `studio-profile.yaml` và `profile/`. Cấm sửa tay file trong `core/` — mọi thay đổi lõi sửa ở `space-studio-core` rồi chạy `core_sync.py`.
- **Trạng thái lõi (2026-12-17):** `space-studio-core v1.5.0` — bật **Cinema Storytelling & Anti-AI Fingerprint Standard v1.5** từ **`storytelling_v15.from: E002`** (tập `E001` giữ chuẩn cũ theo luật cứng 16/17): L0–L7 + `AI-01…AI-15` (0 `errs` mới, tự sửa 1 lượt `self_fix` + chạy lại `script_check.py`, Mục 5 giữ 14 Native + 6 TTS với nhãn `ai-fingerprint` trần 6 Phương án C), kèm **ngoại lệ L0 > 5 mốc ngày lịch** (nhóm ngắn 12–18p: > 4) cho mốc bản lề đặc biệt quan trọng cần biết chính xác (`docs/script-blueprint-en.md` §5, `docs/review-brief.md`, `docs/decisions.md`, `research/storytelling-v15-calib.md`).
- **Hook Standard v1.7 (2026-12-17, `space-studio-core v1.7.0`):** áp từ **`hook_v17.from: E003`** (E001–E002 giữ chuẩn cũ), thí nghiệm 3 tập: Cold Open theo H1–H6 (cảnh cụ thể 0–7 s; khoảng trống trung tâm ≤ 35 s lời đọc ≈ 90 từ, trước Nhịp 1; con người ≤ 30 s, người có tên ≤ 90 s; hé vật chứng trước Nhịp 1; neo lại mỗi 25–30%; bỏ hook dài 95–140 s); chấm Mục 1 = H1 4 · H2 5 · H3 3 · H4 3, Mục 2 thêm `H5`; máy `hook_v17.py` chỉ cảnh báo (`docs/script-blueprint-en.md`, `docs/review-brief.md`, `docs/decisions.md`).

## Luật cứng
1. **Bốn chốt bảo vệ kênh Đức (Ưu tiên số 1 tuyệt đối)**:
   - **Không tranh máy**: dùng chung khóa `~/.space-studio/locks/heavy.lock` (symlink tới `~/.raumzeugen/heavy.lock`) + Priority Yield nhường kênh DE; chạy tối đa 1 tập EN một lúc.
   - **Không tranh ổ đĩa**: chỉ chạy khi ổ trống ≥ 35 GB, tự dừng cứng khi < 22 GB; trần cache local kho 3D ≤ 2 GB.
   - **Không tranh quỹ tuần Claude**: chỉ chạy khi `quỹ_7_ngày + $140 (dự phòng DE 48h) + đệm_EN ($35 nhân bản / $60 độc lập) ≤ $1.000`; chạm ngưỡng hoặc weekly limit thoát mã `75` dừng sạch tại checkpoint, TUYỆT ĐỐI không tự đổi model thay Opus 5.5 Medium.
   - **Không tranh quỹ TTS & vidIQ**: sàn TTS EN ≥ 55.000 credits; luôn chừa cứng 120 credits vidIQ cho DE (chỉ gọi vidIQ khi số dư ≥ 130).
2. **Bật đủ 100% chuẩn luật ngay từ `E001`** (`from: 1`, `ai_label_last_legacy: 0`):
   - Phân vai Thuần Opus v5.4 (11 vai sáng tạo Opus 5.5 Medium `--max-turns 35 --strict-mcp-config`, dịch `ban-dich-vi.md` bằng Gemini 4 Neon Low, vidIQ MCP qua Neon Medium `agy mcp`).
   - Duyệt đầu tập 2 bước với Sếp: **Chủ đề → Đồng thời Tiêu đề + Hook text 2 dòng trên thumbnail** (lưu `promise.md`).
   - Sàn tư liệu thật ≥ 75% cả tập & 6 phút đầu, ≥ 70% mỗi 6 phút sau; cảnh sa bàn/minh họa chiều sâu < 2:00; 0% SVG (100% PNG nền trong 3D Technical Studio Model có màu vật liệu chuẩn hoặc ảnh thật NASA/ESA tách nền).
   - Chuẩn thumbnail bố cục E008 (`docs/title-thumbnail-rules.md` mục `2.1`, `2.3`, `3.8`), giao kho đủ 2 phương án (`PA1` ≥ 80, `PA2` ≥ 70).
   - Không nhãn AI trên hình/lời đọc; minh bạch đầy đủ ở mục `Transparency` trong mô tả; CC-BY ghi thuần chữ không URL; cấm Content ID claim chéo DE ↔ EN.
3. **Zero-Interference với repo Đức**: TUYỆT ĐỐI không ghi, sửa hay commit bất kỳ file nào vào repo `8. niche Raumfahrt`. Mọi xuất Handoff Pack DE → EN là 100% read-only.
