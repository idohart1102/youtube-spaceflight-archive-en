// Màn hình ghi nguồn cuối tập: nền tối, danh sách chữ mono. Nhiều dòng thì chia hai cột và thu cỡ chữ.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, FONT} from '../theme';
import {useFade} from './Fx';

export const Sources: React.FC<{lines: string[]; d: number}> = ({lines, d}) => {
  const o = useFade(d, 9, 9);
  const n = lines.length;
  const cols = n > 14 ? 2 : 1;
  const perCol = Math.ceil(n / cols);
  const size = perCol > 22 ? 18 : perCol > 16 ? 22 : 26;
  return (
    <AbsoluteFill style={{background: C.bg, opacity: o}}>
      <div style={{position: 'absolute', left: 140, right: 140, top: 110}}>
        <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 28, letterSpacing: 8, color: C.ice}}>QUELLEN</div>
        <div style={{height: 2, width: 120, background: C.ice, margin: '16px 0 34px'}} />
        <div style={{columnCount: cols, columnGap: 80, fontFamily: FONT.mono, fontWeight: 400, fontSize: size, lineHeight: 1.55, color: C.white}}>
          {lines.map((l, i) => (
            <div key={i} style={{breakInside: 'avoid', opacity: 0.92}}>
              {l}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
