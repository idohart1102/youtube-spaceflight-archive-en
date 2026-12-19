# Spaceflight Archive — logo trong video (`logo-sa`)

`sa-bug-256.png` là logo chính thức của kênh EN: bug 256 px của logo **PA2 "quỹ đạo phóng"** (bản v3, nét đậm) mà Sếp chốt ngày 19/12/2026. File 256×256 RGBA nền trong, đạt `check_cutout.py`. Bộ áo `spaceflight_archive` (`core/remotion/src/skins.extra.ts`) đặt nó ở góc trên bên phải video: cỡ 88 px, cách phải 52, cách trên 44, đậm 80%.

- Nguồn và các cỡ khác (avatar 800, bug 512, watermark 150): `profile/channel-setup/assets/`, dựng bằng `profile/channel-setup/tools/make_brand.py`.
- Đổi file này làm mất cache render của bộ áo (`render._skin_logo_bytes` băm nội dung logo), đúng thiết kế. Không cần sửa Bộ Máy Lõi.
