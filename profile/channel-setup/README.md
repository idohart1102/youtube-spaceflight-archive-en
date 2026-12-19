# profile/channel-setup — Hồ sơ kênh YouTube Spaceflight Archive (bản nháp v2)

v2 (19/12/2026): bỏ hẳn ý "audio", kênh định vị là kênh phim tài liệu lịch sử bay vũ trụ. Bản v1 xem trong lịch sử Git (commit e7fc768).

- `channel-setup.md` — toàn bộ hồ sơ (tên/handle, slogan, mô tả, từ khóa, logo, banner, watermark, playlist, trailer, cài đặt đăng, mẫu mô tả video, liên hệ). Tiếng Anh kèm bản dịch tiếng Việt.
- `research.md` — số liệu vidIQ (đối thủ, từ khóa, kiểm handle), số dư vidIQ.
- `assets/` — logo PA1/PA2: avatar 800×800 + logo bug nền trong 256 px và 512 px; banner PA1/PA2 2560×1440; watermark 150×150.
- `assets/previews/` — avatar cắt tròn 176–24 px; logo bug đặt lên 2 khung 1920×1080 (tối: NASA sts061-73-040; sáng: NASA/MSFC 8552025); banner theo vùng TV/máy tính/điện thoại; watermark trên nền tối/sáng.
- `tools/make_brand.py` — script dựng lại toàn bộ ảnh: `python make_brand.py <assets_dir> core/remotion/public/fonts <BarlowCondensed-ExtraBold.ttf> <khung_tối.jpg> <khung_sáng.jpg> <ảnh_banner.jpg>`; cần Pillow + numpy. Ảnh nguồn là tư liệu NASA public domain đã khai trong `footage.yaml` của E002 (F44 = sts061-73-040, F55 = 8552025).
