// Lớp phủ chung: hạt phim (mẫu PNG lặp cố định theo seed, 0 thẻ SVG) và viền tối.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

// Mẫu nhiễu hạt phim PNG 64x64 xám trung tính quanh mức 128 (hòa mix-blend-mode: overlay không lệch sáng),
// đổi vị trí lặp cố định theo (seed ?? frame) % 12 nên render từng đoạn vẫn giống hệt render liền.
const GRAIN_PNG =
  'data:image/png;base64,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';

const OX = [0, 37, 19, 53, 11, 43, 29, 61, 7, 47, 23, 59];
const OY = [0, 23, 59, 13, 41, 17, 53, 31, 47, 11, 37, 29];

// Hạt phim: nhiễu PNG lặp, đổi tọa độ theo khung (frame % 12) nên render từng đoạn vẫn giống render liền.
export const Grain: React.FC<{opacity: number; seed?: number}> = ({opacity, seed}) => {
  const frame = useCurrentFrame();
  // mầm hạt theo khung TƯƠNG ĐỐI trong cảnh (Episode truyền vào): cảnh dời thời gian vẫn ra đúng hình cũ, cache theo cảnh dùng lại được
  if (opacity <= 0) return null;
  const s = (((seed ?? frame) % 12) + 12) % 12;
  return (
    <AbsoluteFill
      style={{
        opacity,
        mixBlendMode: 'overlay',
        pointerEvents: 'none',
        backgroundImage: `url(${GRAIN_PNG})`,
        backgroundRepeat: 'repeat',
        backgroundSize: '128px 128px',
        backgroundPosition: `${OX[s]}px ${OY[s]}px`,
      }}
    />
  );
};

export const Vignette: React.FC<{k?: number; inner?: number}> = ({k = 0.55, inner = 55}) => (
  <AbsoluteFill
    style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) ${inner}%, rgba(0,0,0,${k}) 100%)`, pointerEvents: 'none'}}
  />
);

// Độ mờ vào/ra cho lớp chữ: d = số khung của lớp, a/b = số khung mờ vào/ra
export const useFade = (d: number, a = 9, b = 9) => {
  const frame = useCurrentFrame();
  if (d <= 1) return 1;
  const fa = Math.max(1, Math.min(a, Math.floor(d / 2)));
  const fb = Math.max(1, Math.min(b, Math.floor(d / 2)));
  return interpolate(frame, [0, fa, d - fb, d], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};
