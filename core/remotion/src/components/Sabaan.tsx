// Sa bàn giải thích (craft-playbook.md B.3): lưới xanh băng mờ trên nền tối, mô hình 3D kỹ thuật có màu vật liệu chuẩn (từ E011+; chỉ giữ đất sét trắng cho khối trừu tượng),
// dấu chỉ định HTML/CSS thuần (0 thẻ SVG — khóa luật CẤM SVG 2026-12-13), dấu X đỏ cho chỗ "không được". Mốc 'at' là giây tuyệt đối trong tập.
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {SabaanItem, SabaanMark, Scene} from '../types';
import {C, FONT, clamp, ease, toFrame} from '../theme';
import {Vignette} from './Fx';

const GRID = 'rgba(143,211,255,0.09)';

const Item: React.FC<{it: SabaanItem; startFrame: number}> = ({it, startFrame}) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const a = toFrame(it.at, fps) - startFrame;
  if (frame < a) return null;
  const s = spring({frame: frame - a, fps, config: {damping: 15}});
  let x = it.x;
  let y = it.y;
  if (it.moveTo) {
    const m0 = toFrame(it.moveTo.at, fps) - startFrame;
    const m1 = m0 + Math.max(1, toFrame(it.moveTo.dur, fps));
    const k = ease(interpolate(frame, [m0, m1], [0, 1], clamp));
    x = it.x + (it.moveTo.x - it.x) * k;
    y = it.y + (it.moveTo.y - it.y) * k;
  }
  const w = it.w * W;
  return (
    <div
      style={{
        position: 'absolute',
        left: x * W,
        top: y * H,
        width: w,
        opacity: Math.min(1, s * 1.4),
        transform: `translate(-50%, -50%) translateY(${(1 - s) * 80}px) scale(${0.92 + 0.08 * s})`,
      }}
    >
      <Img src={staticFile(it.src)} style={{width: '100%', display: 'block'}} />
      {it.label ? (
        <div
          style={{
            position: 'absolute',
            top: '100%',
            left: '50%',
            transform: 'translateX(-50%)',
            marginTop: 14,
            whiteSpace: 'nowrap',
            fontFamily: FONT.mono,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: 3,
            color: C.ice,
            textTransform: 'uppercase',
          }}
        >
          {it.label}
        </div>
      ) : null}
    </div>
  );
};

const Bar: React.FC<{x1: number; y1: number; x2: number; y2: number; thickness: number; color: string; opacity?: number}> = ({
  x1, y1, x2, y2, thickness, color, opacity = 1,
}) => {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len <= 0.01 || opacity <= 0) return null;
  const deg = (Math.atan2(dy, dx) * 180) / Math.PI;
  const half = thickness / 2;
  return (
    <div
      style={{
        position: 'absolute',
        left: x1 - half,
        top: y1 - half,
        width: len + thickness,
        height: thickness,
        borderRadius: half,
        background: color,
        opacity,
        transformOrigin: `${half}px ${half}px`,
        transform: `rotate(${deg}deg)`,
        pointerEvents: 'none',
      }}
    />
  );
};

const Mark: React.FC<{m: SabaanMark; startFrame: number}> = ({m, startFrame}) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const a = toFrame(m.at, fps) - startFrame;
  if (frame < a) return null;
  const color = (m.color ?? (m.type === 'cross' ? 'red' : 'ice')) === 'red' ? C.red : C.ice;
  const cx = m.x * W;
  const cy = m.y * H;
  const w = (m.w ?? (m.type === 'dashed-rect' ? 0.2 : 0.07)) * W;
  const h = m.h != null ? m.h * H : w; // không có h: hình vuông theo px
  const draw = ease(interpolate(frame, [a, a + 12], [0, 1], clamp));
  if (m.type === 'cross') {
    const pop = interpolate(frame, [a, a + 6], [1.35, 1], clamp);
    const o = interpolate(frame, [a, a + 4], [0, 1], clamp);
    const diag = Math.hypot(w, w);
    const bar: React.CSSProperties = {
      position: 'absolute',
      left: -diag / 2,
      top: -8,
      width: diag,
      height: 16,
      borderRadius: 8,
      background: color,
    };
    return (
      <div style={{position: 'absolute', left: cx, top: cy, width: 0, height: 0, opacity: o, transform: `scale(${pop})`, pointerEvents: 'none'}}>
        <div style={{...bar, transform: 'rotate(45deg)'}} />
        <div style={{...bar, transform: 'rotate(-45deg)'}} />
      </div>
    );
  }
  if (m.type === 'ring') {
    const deg = draw * 360;
    const mask = `conic-gradient(#000 0deg ${deg}deg, transparent ${deg}deg 360deg)`;
    return (
      <div
        style={{
          position: 'absolute',
          left: cx - w / 2,
          top: cy - w / 2,
          width: w,
          height: w,
          borderRadius: '50%',
          border: `6px solid ${color}`,
          boxSizing: 'border-box',
          WebkitMaskImage: mask,
          maskImage: mask,
          pointerEvents: 'none',
        }}
      />
    );
  }
  if (m.type === 'dashed-rect') {
    return (
      <div
        style={{
          position: 'absolute',
          left: cx - w / 2,
          top: cy - h / 2,
          width: w,
          height: h,
          border: `5px dashed ${color}`,
          boxSizing: 'border-box',
          opacity: draw,
          pointerEvents: 'none',
        }}
      />
    );
  }
  // arrow: từ (x,y) tới to
  const tx = (m.to?.x ?? m.x + 0.1) * W;
  const ty = (m.to?.y ?? m.y) * H;
  const ex = cx + (tx - cx) * draw;
  const ey = cy + (ty - cy) * draw;
  const ang = Math.atan2(ty - cy, tx - cx);
  const hl = 30;
  const p1x = ex - hl * Math.cos(ang - 0.45);
  const p1y = ey - hl * Math.sin(ang - 0.45);
  const p2x = ex - hl * Math.cos(ang + 0.45);
  const p2y = ey - hl * Math.sin(ang + 0.45);
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <Bar x1={cx} y1={cy} x2={ex} y2={ey} thickness={6} color={color} />
      {draw > 0.05 ? (
        <>
          <Bar x1={p1x} y1={p1y} x2={ex} y2={ey} thickness={6} color={color} />
          <Bar x1={p2x} y1={p2y} x2={ex} y2={ey} thickness={6} color={color} />
        </>
      ) : null}
    </div>
  );
};

export const Sabaan: React.FC<{scene: Scene; d: number; startFrame: number}> = ({scene, d, startFrame}) => {
  const frame = useCurrentFrame();
  const cam = interpolate(frame, [0, Math.max(1, d)], [1.0, 1.07], clamp);
  const items = scene.sabaan?.items ?? [];
  const marks = scene.sabaan?.marks ?? [];
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          transform: `scale(${cam})`,
          backgroundImage: `linear-gradient(${GRID} 1px, transparent 1px), linear-gradient(90deg, ${GRID} 1px, transparent 1px)`,
          backgroundSize: '64px 64px',
          backgroundPosition: 'center',
        }}
      />
      <AbsoluteFill style={{transform: `scale(${cam})`}}>
        {items.map((it, i) => (
          <Item key={i} it={it} startFrame={startFrame} />
        ))}
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          {marks.map((m, i) => (
            <Mark key={i} m={m} startFrame={startFrame} />
          ))}
        </AbsoluteFill>
      </AbsoluteFill>
      <Vignette k={0.7} />
    </AbsoluteFill>
  );
};
