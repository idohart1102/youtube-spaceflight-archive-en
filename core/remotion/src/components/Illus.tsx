// Cảnh minh họa (luồng v3, craft-playbook.md B.4-B.5; khóa luật CẤM SVG 2026-12-13 từ E011+):
// TUYỆT ĐỐI không dùng thẻ SVG: mọi đối tượng dựng bằng lớp PNG nền trong (ưu tiên #1 3D Technical Studio Model 9router → #2 ảnh thật NASA/ESA xóa nền),
// trượt theo độ sâu (parallax) + chuyển động máy quay Remotion + khung 4 góc / chú thích kỹ thuật HTML/CSS v5.9.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import type {IllusLayer, Scene} from '../types';
import {C, ease} from '../theme';
import {BracketAt, CalloutAt} from './Callout'; // [optin]

const GRID = 'rgba(143,211,255,0.07)';

const Layer: React.FC<{ly: IllusLayer; k: number}> = ({ly, k}) => {
  const dx = (ly.depth ?? 0) * (ly.pan ?? 40) * (k - 0.5); // lớp gần (depth lớn) trượt nhiều hơn
  return (
    <Img src={staticFile(ly.src)} style={{position: 'absolute', left: `${(ly.x - ly.w / 2) * 100}%`, top: `${(ly.y - (ly.h ?? ly.w) / 2) * 100}%`,
      width: `${ly.w * 100}%`, transform: `translateX(${dx}px) scale(${1 + (ly.depth ?? 0) * 0.04 * k})`}} />
  );
};

export const Illus: React.FC<{scene: Scene; d: number; startFrame: number}> = ({scene, d, startFrame}) => {
  const frame = useCurrentFrame();
  const il = scene.illus!;
  const k = Math.min(1, frame / Math.max(1, d));
  const cf = il.camera?.from ?? {x: 0, y: 0, s: 1, tilt: 0};
  const ct = il.camera?.to ?? cf;
  const e = ease(k);
  const lerp = (a = 0, b = 0) => a + (b - a) * e;
  const s = lerp(cf.s ?? 1, ct.s ?? 1);
  const tilt = lerp(cf.tilt ?? 0, ct.tilt ?? 0);
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden', perspective: 1600}}>
      <AbsoluteFill style={{transform: `rotateX(${tilt}deg) scale(${s}) translate(${lerp(cf.x, ct.x)}px, ${lerp(cf.y, ct.y)}px)`,
        transformOrigin: '50% 60%'}}>
        <AbsoluteFill style={{backgroundImage: `linear-gradient(${GRID} 1px, transparent 1px), linear-gradient(90deg, ${GRID} 1px, transparent 1px)`,
          backgroundSize: '80px 80px'}} />
        {(il.under ?? []).map((ly, i) => <Layer key={`u${i}`} ly={ly} k={k} />) /* [optin] lớp PNG nền (role "bg") vẽ dưới chủ thể */}
        {(il.layers ?? []).map((ly, i) => <Layer key={i} ly={ly} k={k} />)}
        {(il.brackets ?? []).map((b, i) => <BracketAt key={`b${i}`} b={b} startFrame={startFrame} />) /* [optin] v5.9 khung 4 góc */}
        {(il.callouts ?? []).map((c, i) => <CalloutAt key={`c${i}`} c={c} startFrame={startFrame} />) /* [optin] v5.9 chú thích kỹ thuật */}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
