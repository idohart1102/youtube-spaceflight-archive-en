// [optin:file] Chú thích kỹ thuật (v5.9, Sếp duyệt 2026-12-09, từ E008 cờ Episode.cards59) kiểu phim tài liệu (thay vòng tròn nét đứt + chữ đè vật):
//  - Callout: điểm neo (chấm + vòng mảnh) trên chi tiết, đường dẫn gập một lần (đoạn chéo 45° rồi đoạn ngang) kéo ra vùng trống,
//    hộp nhãn nền tối mờ có vạch nhấn xanh băng ở cạnh đường dẫn chạm vào. Chữ Mono in hoa, không bo góc, không phát sáng, không mũi tên.
//  - CornerBracket: khung 4 góc (chữ L) ôm chi tiết, thay vòng nét đứt; tâm ngắm "+" mảnh tùy chọn.
// Thuần HTML/CSS div (0 thẻ SVG — khóa luật CẤM SVG 2026-12-13), giữ nguyên 100% thẩm mỹ và hình học v5.9 (viền tối bên dưới để đọc trên vỏ tàu trắng và nền tối).
import React from 'react';
import {Sequence, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, clamp, ease, toFrame} from '../theme';
import type {Bracket59, Callout59} from '../types';
import {V59} from './V59';

export type CalloutSpec = {
  ax: number; ay: number; // điểm neo (px khung 1920x1080)
  ex: number; ey: number; // điểm gập (cuối đoạn chéo 45°)
  lx: number; // mép hộp nhãn nơi đoạn ngang chạm (hộp nằm phải nếu lx > ex, trái nếu lx < ex)
  text: string; sub?: string;
  from?: number; // khung bắt đầu (trong cảnh)
  to?: number; // khung tắt (trong cảnh), mờ ra 8 khung; bỏ trống = hiện tới hết cảnh
  noAnchor?: boolean; // neo ở góc khung 4 góc thì không vẽ chấm
  tone?: 'info' | 'danger';
};

const UNDER_COL = 'rgba(5,8,15,0.6)';

// Đoạn thẳng thuần HTML/CSS div từ (x1, y1) tới (x2, y2) với độ dày w, đầu vuông khớp mượt tại điểm gập 45°/90°.
const Segment: React.FC<{x1: number; y1: number; x2: number; y2: number; w: number; color: string; opacity?: number}> = ({
  x1, y1, x2, y2, w, color, opacity = 1,
}) => {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len <= 0.01 || opacity <= 0) return null;
  const deg = (Math.atan2(dy, dx) * 180) / Math.PI;
  const half = w / 2;
  return (
    <div
      style={{
        position: 'absolute',
        left: x1 - half,
        top: y1 - half,
        width: len + w,
        height: w,
        background: color,
        opacity,
        transformOrigin: `${half}px ${half}px`,
        transform: `rotate(${deg}deg)`,
        pointerEvents: 'none',
      }}
    />
  );
};

// Dữ liệu episode.json (mốc at/until giây tuyệt đối) → khung trong cảnh (startFrame = khung đầu cảnh)
export const CalloutAt: React.FC<{c: Callout59; startFrame: number}> = ({c, startFrame}) => {
  const {fps} = useVideoConfig();
  const fr = (s?: number) => (s == null ? undefined : toFrame(s, fps) - startFrame);
  return <Callout c={{...c, from: fr(c.at) ?? 0, to: fr(c.until)}} />;
};

export const BracketAt: React.FC<{b: Bracket59; startFrame: number}> = ({b, startFrame}) => {
  const {fps} = useVideoConfig();
  return <CornerBracket b={{...b, from: b.at == null ? 0 : toFrame(b.at, fps) - startFrame}} />;
};

// Khung & chú thích kỹ thuật v5.9 cho cảnh ngoài `illus`: bọc trong <Sequence> theo khung tương đối của cảnh
// để useCurrentFrame() khớp với startFrame (tránh callout có `until` bị kOut <= 0 hoặc bật sớm đầu cảnh).
export const SceneCallouts59: React.FC<{
  sceneId: string;
  sceneStart: number;
  sceneEnd: number;
  endF: number;
  brackets?: Bracket59[];
  callouts?: Callout59[];
}> = ({sceneId, sceneStart, sceneEnd, endF, brackets, callouts}) => {
  const {fps} = useVideoConfig();
  if (!(brackets?.length || callouts?.length)) return null;
  const a = toFrame(sceneStart, fps);
  const b = Math.min(toFrame(sceneEnd, fps), endF);
  if (b <= a) return null;
  return (
    <Sequence key={`sc59-${sceneId}`} from={a} durationInFrames={Math.max(1, b - a)} name={`Callouts59 ${sceneId}`}>
      {(brackets ?? []).map((br, i) => <BracketAt key={`sb${i}`} b={br} startFrame={a} />)}
      {(callouts ?? []).map((co, i) => <CalloutAt key={`sc${i}`} c={co} startFrame={a} />)}
    </Sequence>
  );
};

export const Callout: React.FC<{c: CalloutSpec}> = ({c}) => {
  const fr = useCurrentFrame();
  const f = fr - (c.from ?? 0);
  const kOut = c.to != null ? interpolate(fr, [c.to - 8, c.to], [1, 0], clamp) : 1;
  const K = V59.callout;
  const col = c.tone === 'danger' ? C.red : C.ice;
  const kDot = ease(interpolate(f, [0, 8], [0, 1], clamp));
  const kLine = ease(interpolate(f, [5, 17], [0, 1], clamp));
  const kBox = ease(interpolate(f, [14, 24], [0, 1], clamp));
  const right = c.lx >= c.ex;
  const boxH = c.sub ? K.font * 1.1 + K.sub * 1.3 + K.padY * 2 + 4 : K.font * 1.1 + K.padY * 2;
  if (kOut <= 0) return null;

  // Vẽ dần đường dẫn gập 2 đoạn: (ax, ay) -> (ex, ey) -> (lx, ey)
  const len1 = Math.hypot(c.ex - c.ax, c.ey - c.ay);
  const len2 = Math.abs(c.lx - c.ex);
  const total = Math.max(1, len1 + len2);
  const drawn = kLine * total;
  const t1 = len1 > 0 ? Math.min(1, drawn / len1) : 1;
  const t2 = len2 > 0 ? Math.max(0, Math.min(1, (drawn - len1) / len2)) : 0;
  const p1x = c.ax + (c.ex - c.ax) * t1;
  const p1y = c.ay + (c.ey - c.ay) * t1;
  const p2x = c.ex + (c.lx - c.ex) * t2;

  const outerRingR = K.ring + 2;
  const innerRingR = K.ring * (0.6 + 0.4 * kDot);
  const outerDotR = K.dot + 2;

  return (
    <div style={{position: 'absolute', inset: 0, opacity: kOut, pointerEvents: 'none'}}>
      {kLine > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: kLine}}>
          {/* viền tối dưới nét */}
          <Segment x1={c.ax} y1={c.ay} x2={c.ex} y2={c.ey} w={K.under} color={UNDER_COL} />
          <Segment x1={c.ex} y1={c.ey} x2={c.lx} y2={c.ey} w={K.under} color={UNDER_COL} />
          {/* nét chính vẽ dần */}
          <Segment x1={c.ax} y1={c.ay} x2={p1x} y2={p1y} w={K.stroke} color={col} />
          {t2 > 0 ? <Segment x1={c.ex} y1={c.ey} x2={p2x} y2={c.ey} w={K.stroke} color={col} /> : null}
        </div>
      ) : null}
      {c.noAnchor || kDot <= 0 ? null : (
        <div style={{position: 'absolute', inset: 0, opacity: kDot}}>
          <div style={{position: 'absolute', left: c.ax - outerRingR, top: c.ay - outerRingR, width: outerRingR * 2, height: outerRingR * 2,
            borderRadius: '50%', border: '5px solid rgba(5,8,15,0.55)', boxSizing: 'border-box'}} />
          <div style={{position: 'absolute', left: c.ax - innerRingR, top: c.ay - innerRingR, width: innerRingR * 2, height: innerRingR * 2,
            borderRadius: '50%', border: `1.5px solid ${col}`, opacity: 0.75, boxSizing: 'border-box'}} />
          <div style={{position: 'absolute', left: c.ax - outerDotR, top: c.ay - outerDotR, width: outerDotR * 2, height: outerDotR * 2,
            borderRadius: '50%', background: 'rgba(5,8,15,0.7)'}} />
          <div style={{position: 'absolute', left: c.ax - K.dot, top: c.ay - K.dot, width: K.dot * 2, height: K.dot * 2,
            borderRadius: '50%', background: col}} />
        </div>
      )}
      <div
        style={{
          position: 'absolute',
          top: c.ey - boxH / 2,
          ...(right ? {left: c.lx} : {right: 1920 - c.lx}),
          opacity: kBox,
          transform: `translateX(${(right ? -1 : 1) * 10 * (1 - kBox)}px)`,
          background: 'rgba(5,8,15,0.68)',
          backdropFilter: 'blur(8px)',
          [right ? 'borderLeft' : 'borderRight']: `${K.accent}px solid ${col}`,
          padding: `${K.padY}px ${K.padX}px`,
          boxSizing: 'border-box',
          height: boxH,
          whiteSpace: 'nowrap',
          textAlign: right ? 'left' : 'right',
        }}
      >
        <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: K.font, lineHeight: 1.1, letterSpacing: 2.5, color: C.white, textTransform: 'uppercase'}}>
          {c.text}
        </div>
        {c.sub ? (
          <div style={{fontFamily: FONT.mono, fontWeight: 400, fontSize: K.sub, lineHeight: 1.3, letterSpacing: 0.6, color: col, marginTop: 4}}>{c.sub}</div>
        ) : null}
      </div>
    </div>
  );
};

export type BracketSpec = {x: number; y: number; w: number; h: number; from?: number; cross?: boolean; tone?: 'info' | 'danger'};

export const CornerBracket: React.FC<{b: BracketSpec}> = ({b}) => {
  const f = useCurrentFrame() - (b.from ?? 0);
  const K = V59.bracket;
  const col = b.tone === 'danger' ? C.red : C.ice;
  const k = ease(interpolate(f, [0, 11], [0, 1], clamp));
  if (k <= 0) return null;
  const s = 1.12 - 0.12 * k; // khép từ ngoài vào
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;
  const w = b.w * s;
  const h = b.h * s;
  const x0 = cx - w / 2, y0 = cy - h / 2, x1 = cx + w / 2, y1 = cy + h / 2;
  const a = Math.max(K.armMin, Math.min(K.armMax, K.armK * Math.min(b.w, b.h)));
  const arms: [number, number, number, number][] = [
    [x0, y0 + a, x0, y0], [x0, y0, x0 + a, y0],
    [x1 - a, y0, x1, y0], [x1, y0, x1, y0 + a],
    [x1, y1 - a, x1, y1], [x1, y1, x1 - a, y1],
    [x0 + a, y1, x0, y1], [x0, y1, x0, y1 - a],
  ];
  const t = 9;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: k, pointerEvents: 'none'}}>
      {arms.map(([ax1, ay1, ax2, ay2], i) => (
        <Segment key={`u${i}`} x1={ax1} y1={ay1} x2={ax2} y2={ay2} w={K.under} color={UNDER_COL} />
      ))}
      {arms.map(([ax1, ay1, ax2, ay2], i) => (
        <Segment key={`f${i}`} x1={ax1} y1={ay1} x2={ax2} y2={ay2} w={K.stroke} color={col} />
      ))}
      {b.cross ? (
        <>
          <Segment x1={cx - t} y1={cy} x2={cx + t} y2={cy} w={5} color={UNDER_COL} />
          <Segment x1={cx} y1={cy - t} x2={cx} y2={cy + t} w={5} color={UNDER_COL} />
          <Segment x1={cx - t} y1={cy} x2={cx + t} y2={cy} w={1.5} color={col} opacity={0.85} />
          <Segment x1={cx} y1={cy - t} x2={cx} y2={cy + t} w={1.5} color={col} opacity={0.85} />
        </>
      ) : null}
    </div>
  );
};
