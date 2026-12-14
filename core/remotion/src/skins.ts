// Bộ áo theo kênh (Sếp chốt 2026-12-05: mỗi kênh một bộ áo riêng).
// Một bộ áo = bảng màu, font, xử lý màu phim, kiểu tên chương. Code dựng là một; tập chọn bộ áo bằng episode.json "skin".
// Thêm bộ áo mới: thêm một mục ở đây (+ file font OFL vào public/fonts và fonts.ts nếu dùng font mới),
// ghi vào docs/bo-ao.md, chạy thử một tập giả dưới 60 giây trước khi dùng cho tập thật.
import {C, FONT, LOOK} from './theme';
import type {LogoSkin} from './components/LogoBug'; // [logo]
import {EXTRA_SKINS} from './skins.extra'; // [optin]

export type Skin = {
  name: string;
  channel: string; // kênh được gán (Sếp gán), để trống nếu chưa gán
  colors: typeof C;
  fonts: typeof FONT;
  look: typeof LOOK;
  grain: number;
  logo?: LogoSkin; // [logo] logo góc phải trên (bug); không có thì không vẽ
};

export const SKINS: Record<string, Skin> = {
  raumzeugen: {
    name: 'raumzeugen',
    channel: 'Raumzeugen',
    colors: {bg: '#05080f', ice: '#8fd3ff', red: '#ff5a4f', white: '#e9eef5', box: 'rgba(5,8,15,0.72)'},
    fonts: {
      title: '"Barlow Condensed", sans-serif',
      sans: '"IBM Plex Sans", sans-serif',
      mono: '"IBM Plex Mono", monospace',
      serif: '"IBM Plex Serif", serif',
    },
    look: {clipFilter: 'saturate(0.9) contrast(1.04)', stillFilter: 'contrast(1.03)', titleWeight: 600, titleCase: 'none'},
    grain: 0.06,
    logo: {src: 'brand/raumzeugen-r-bug-color-256.png', size: 88, right: 52, top: 44, opacity: 0.8, fade: 0}, // [logo] Sếp chốt 2026-12-06: 3 màu, đậm 80% (Sếp đổi từ 85% cùng ngày); Sếp sửa 2026-12-06: hiện liên tục cả video, không ẩn, không mờ
  },
};
Object.assign(SKINS, EXTRA_SKINS); // [optin]

export const applySkin = (name?: string): Skin => {
  const sk = SKINS[name ?? 'raumzeugen'];
  if (!sk) throw new Error(`Bộ áo "${name}" chưa có trong skins.ts`);
  Object.assign(C, sk.colors);
  Object.assign(FONT, sk.fonts);
  Object.assign(LOOK, sk.look);
  return sk;
};
