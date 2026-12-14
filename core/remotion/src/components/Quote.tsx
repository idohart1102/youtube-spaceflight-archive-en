// Lời trích tài liệu: IBM Plex Serif Italic với „…“, nền tối dịu để đọc được trên mọi tư liệu.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, FONT, clamp} from '../theme';
import {useFade} from './Fx';

export const Quote: React.FC<{text: string; who: string; d: number}> = ({text, who, d}) => {
  const frame = useCurrentFrame();
  const o = useFade(d, 12, 12);
  const rise = interpolate(frame, [0, 18], [12, 0], clamp);
  const t = text.replace(/^[„"“]+|[“"”]+$/g, '');
  const size = t.length > 160 ? 46 : t.length > 90 ? 54 : 62;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: o}}>
      <AbsoluteFill style={{background: 'rgba(5,8,15,0.62)'}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{maxWidth: 1400, padding: '0 80px', transform: `translateY(${rise}px)`}}>
          <div style={{fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 400, fontSize: size, lineHeight: 1.3, color: C.white}}>
            „{t}“
          </div>
          <div style={{fontFamily: FONT.mono, fontWeight: 400, fontSize: 26, letterSpacing: 1, color: C.ice, marginTop: 28}}>— {who}</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
