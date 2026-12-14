// Logo góc màn hình (bug) của kênh. Sếp chốt 2026-12-06: mọi tập từ E002 có logo R 3 màu góc phải trên, đậm 80% (Sếp đổi từ 85%, 2026-12-06).
// Thông số ảnh, cỡ, lề, độ đậm nằm ở bộ áo (skins.ts, ô logo); bộ áo không có logo thì không vẽ.
// Sếp sửa 2026-12-06: logo hiện LIÊN TỤC từ khung đầu tới khung cuối (hook, tên chương, lời trích, màn nguồn, end screen),
// không ẩn, không mờ vào/ra, không động. Phần tử nào đụng góc phải trên thì dời phần tử đó, không dời logo.
// episode.json "logo" (core/scripts/logo.py): chỉ dùng boost (cảnh sáng → quầng tối); start/end/hide giữ cho dữ liệu cũ, không dùng. Phương án: research/brand/logo-r/on-video.md.
// Mọi dòng chạm tới logo ở file khác mang dấu [logo] để chữ ký cổng chương bỏ qua lớp này (render.py code_sha).
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type LogoSkin = {src: string; size: number; right: number; top: number; opacity: number; fade: number};
export type LogoPlan = {start: number; end: number; hide: [number, number][]; boost?: [number, number][]};

// cảnh có góc phải trên sáng (logo.py đo): thêm quầng tối quanh logo để đủ tương phản, không đổi cỡ, màu, độ đậm
const HALO = 'drop-shadow(0 0 3px rgba(5,8,15,0.95)) drop-shadow(0 0 9px rgba(5,8,15,0.8))';

export const LogoBug: React.FC<{plan: LogoPlan; cfg: LogoSkin}> = ({plan, cfg}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const boost = (plan.boost ?? []).some(([a, b]) => t >= a && t < b);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <Img
        src={staticFile(cfg.src)}
        style={{position: 'absolute', right: cfg.right, top: cfg.top, width: cfg.size, height: cfg.size, opacity: cfg.opacity, filter: boost ? HALO : undefined}}
      />
    </AbsoluteFill>
  );
};
