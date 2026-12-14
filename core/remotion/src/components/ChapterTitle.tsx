// Tên chương đè lên tư liệu ở góc dưới trái (không có thẻ đen kín khung).
// Sếp chốt 2026-12-06: chỉ tên chương, không chữ "KAPITEL" và không số chương trên hình (kiểu phim tài liệu).
// Vạch xanh băng ở trên tên chương giữ làm dấu mở chương; khối neo đáy nên tên chương không đổi chỗ.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, FONT, clamp, LOOK} from '../theme';
import {useFade} from './Fx';

export const ChapterTitle: React.FC<{num?: number; title: string; d: number}> = ({title, d}) => {
  const frame = useCurrentFrame();
  const o = useFade(d, 12, 15);
  const rise = interpolate(frame, [0, 15], [16, 0], clamp);
  const line = interpolate(frame, [4, 22], [0, 1], clamp);
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: o}}>
      {/* dải tối mềm sau chữ, không phải thẻ */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 55% at 0% 100%, rgba(5,8,15,0.88) 0%, rgba(5,8,15,0.6) 45%, rgba(5,8,15,0) 100%)'}} />
      <div style={{position: 'absolute', left: 96, bottom: 176, transform: `translateY(${rise}px)`, maxWidth: 1300}}>
        <div style={{height: 3, width: 120 * line, background: C.ice, margin: '0 0 18px'}} />
        <div
          style={{
            fontFamily: FONT.title,
            fontWeight: LOOK.titleWeight,
            textTransform: LOOK.titleCase,
            fontSize: 96,
            lineHeight: 1.0,
            color: C.white,
            textShadow: '0 2px 4px rgba(0,0,0,0.7), 0 0 28px rgba(0,0,0,0.75)',
          }}
        >
          {title}
        </div>
      </div>
    </AbsoluteFill>
  );
};
