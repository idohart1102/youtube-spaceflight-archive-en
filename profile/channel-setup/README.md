# profile/channel-setup — Hồ sơ kênh YouTube Spaceflight Archive (bản nháp)

- `channel-setup.md` — toàn bộ hồ sơ (tên/handle, mô tả, từ khóa, logo, banner, watermark, playlist, trailer, cài đặt đăng, mẫu mô tả video, liên hệ). Tiếng Anh kèm bản dịch tiếng Việt.
- `research.md` — số liệu vidIQ ngày 2026-12-19 (đối thủ, từ khóa, kiểm handle), số dư vidIQ trước/sau.
- `assets/` — logo PA1/PA2 (800×800), banner PA1 (PNG) / PA2 (JPG) 2560×1440, watermark 150×150.
- `assets/previews/` — bản thu nhỏ đúng cỡ hiển thị (logo cắt tròn 176–24 px, banner theo vùng TV/máy tính/điện thoại, watermark trên nền tối/sáng).
- `tools/make_brand.py` — script dựng lại toàn bộ ảnh. Chạy: `python make_brand.py <assets_dir> core/remotion/public/fonts <earthrise.jpg>`; cần Pillow + numpy, font `BarlowCondensed-ExtraBold.ttf` (OFL) đặt ở `/tmp/sa-build/`, ảnh Earthrise tải từ kho ảnh NASA (mã AS08-14-2383, public domain).
