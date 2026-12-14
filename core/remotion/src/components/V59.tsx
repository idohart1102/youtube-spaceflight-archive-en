// [optin:file] Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09, áp từ E008, cờ Episode.cards59; docs/card-rules.md mục 8).
// File chọn bật: không vào băm bộ mẫu chung (render.code_sha), cảnh tập cũ giữ nguyên băm; tập cards59 băm thêm render.optin_sha().
// Thẻ Cấp 1 (HeroCard): hook ≤ 7,0 s + mốc trọng đại. Thẻ Cấp 2 (InfoCard2): thẻ thông tin/chú thích Mono 38, đáy 104 px.
// Thanh chương ChapterBar59: đáy 40 px, Mono 26, màn tối đáy 170 px. Vùng 0-40 px đáy luôn trống (thanh YouTube).
import React from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, SAFE, clamp, toFrame} from '../theme';
import type {Hero59} from '../types';
import {useFade} from './Fx';

// Thông số chữ trên hình bản 5.9 (research/visual-v59-proto/proposal-qc.md; chỉ dùng khi Episode.cards59).
// Vùng an toàn đáy: 0-40 px dành cho thanh điều khiển/thanh tiến độ YouTube (web + di động) và ảnh chụp màn hình bị xén; không chữ nào ở đây.
export const V59 = {
  bottomSafe: 40,
  bar: {bottom: 40, height: 30, font: 26, dot: 10},
  tier2: {font: 38, bottom: 104, left: 64, padY: 10, padL: 22, padR: 84, accent: 3},
  tier1: {kicker: 30, head: 104, sub: 36, left: 96, bottom: 150, top: 132, maxW: 1240},
  callout: {font: 32, sub: 24, stroke: 2.5, under: 7, dot: 6, ring: 15, padX: 18, padY: 10, accent: 3},
  bracket: {stroke: 3, under: 7, armMin: 16, armMax: 44, armK: 0.22, pad: 14},
} as const;

// Thẻ Cấp 2 (thẻ thông tin người/mốc/vật + chú thích hình khó hiểu): Mono 38 px (thay 32), đáy chữ ở 104 px (thay 58),
// vạch nhấn xanh băng 3 px bên trái cho thẻ thông tin (chú thích hình giữ kiểu không vạch). Một dòng, ≤ 70 ký tự (70 × 22,8 px ≈ 1.596 px < 1.792).
// Có phụ đề tiếng gốc: lên góc trên trái (như cũ). Vùng đáy 0-40 px để trống cho thanh YouTube.
export const InfoCard2: React.FC<{text: string; opacity: number; top: boolean; accent?: boolean}> = ({text, opacity, top, accent = true}) => {
  if (!text || opacity <= 0) return null;
  const K = V59.tier2;
  const pos: React.CSSProperties = top ? {left: K.left - K.padL, top: SAFE.y + 8} : {left: K.left - K.padL, bottom: K.bottom};
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          ...pos,
          opacity,
          padding: `${K.padY}px ${K.padR}px ${K.padY}px ${K.padL}px`,
          borderLeft: accent ? `${K.accent}px solid ${C.ice}` : undefined,
          background: 'linear-gradient(90deg, rgba(5,8,15,0.74) 0%, rgba(5,8,15,0.55) 65%, rgba(5,8,15,0) 100%)',
          fontFamily: FONT.mono,
          fontWeight: 500,
          fontSize: K.font,
          lineHeight: 1.2,
          letterSpacing: 0.3,
          color: C.white,
          whiteSpace: 'nowrap',
          maxWidth: 1920 - 2 * K.left + K.padL,
          overflow: 'hidden',
          boxSizing: 'border-box',
          textShadow: '0 1px 2px rgba(0,0,0,0.95), 0 0 10px rgba(0,0,0,0.6)',
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

// Thanh dòng thời gian chương: đáy ở 40 px (thay 18), chữ Mono 26 px (thay 18), cao 30 px → chiếm 40-70 px;
// không bị xén khi ảnh chụp/trình phát cắt ~20 px đáy; nằm dưới thẻ Cấp 2 (đáy 104 px), khe 34 px.
export const ChapterBar59: React.FC<{left: string; right: string; progress: number; opacity: number}> = ({left, right, progress, opacity}) => {
  if (opacity <= 0) return null;
  const K = V59.bar;
  const p = Math.max(0, Math.min(1, progress));
  const txt: React.CSSProperties = {
    fontFamily: FONT.mono,
    fontWeight: 500,
    fontSize: K.font,
    lineHeight: 1,
    letterSpacing: 0.4,
    color: C.white,
    opacity: 0.9,
    whiteSpace: 'nowrap',
    textShadow: '0 1px 2px rgba(0,0,0,0.95), 0 0 6px rgba(0,0,0,0.7)',
  };
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {/* màn tối mờ dần ở đáy (170 px): thanh và thẻ Cấp 2 đọc được cả trên nền sáng (đế sa bàn trắng, sàn xưởng) */}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 170, opacity, background: 'linear-gradient(0deg, rgba(5,8,15,0.78) 0%, rgba(5,8,15,0.5) 38%, rgba(5,8,15,0) 100%)'}} />
      <div style={{position: 'absolute', left: SAFE.x, right: SAFE.x, bottom: K.bottom, height: K.height, display: 'flex', alignItems: 'center', gap: 18, opacity}}>
        <div style={txt}>{left}</div>
        <div style={{position: 'relative', flex: 1, height: 2, background: 'rgba(255,255,255,0.3)', boxShadow: '0 0 0 1px rgba(5,8,15,0.35)'}}>
          <div style={{position: 'absolute', left: 0, top: 0, height: 2, width: `${p * 100}%`, background: C.ice}} />
          <div style={{position: 'absolute', left: `calc(${p * 100}% - ${K.dot / 2}px)`, top: -(K.dot - 2) / 2, width: K.dot, height: K.dot, borderRadius: K.dot / 2, background: C.white, boxShadow: '0 0 0 2px rgba(5,8,15,0.7)'}} />
        </div>
        <div style={txt}>{right}</div>
      </div>
    </AbsoluteFill>
  );
};

// Thẻ Cấp 1 (thẻ hook trong 8 s đầu + mốc năm/con số trọng đại): kiểu phim tài liệu lớn, không hộp:
// dòng trên Mono 30 px xanh băng in hoa (ngày · giờ · nơi), dòng chính Barlow Condensed 104 px trắng, dòng phụ Plex Sans 36 px.
// Một vạch đứng xanh băng 4 px bên trái cả khối; nền là màn tối mờ dần (không hộp chữ nhật). Vị trí: dưới trái (mặc định) hoặc
// trên trái khi dưới trái chạm vật (vùng cấm); không bao giờ góc phải trên (logo R). Vào: vạch mọc 0,3 s, chữ trượt 12 px + mờ vào 0,4 s.
export const HeroCard: React.FC<{kicker: string; head: string; sub?: string; d: number; at?: 'bl' | 'tl'; tone?: 'info' | 'danger'}> = ({
  kicker,
  head,
  sub,
  d,
  at = 'bl',
  tone = 'info',
}) => {
  const frame = useCurrentFrame();
  const K = V59.tier1;
  const o = useFade(d, 12, 12);
  const kBar = interpolate(frame, [0, 9], [0, 1], clamp);
  const kTxt = interpolate(frame, [5, 17], [0, 1], clamp);
  const accent = tone === 'danger' ? C.red : C.ice;
  const pos: React.CSSProperties = at === 'tl' ? {left: K.left, top: K.top} : {left: K.left, bottom: K.bottom};
  const scrim =
    at === 'tl'
      ? 'radial-gradient(ellipse 1500px 560px at 0% 0%, rgba(5,8,15,0.62) 0%, rgba(5,8,15,0.35) 45%, rgba(5,8,15,0) 75%)'
      : 'radial-gradient(ellipse 1500px 560px at 0% 100%, rgba(5,8,15,0.62) 0%, rgba(5,8,15,0.35) 45%, rgba(5,8,15,0) 75%)';
  return (
    <AbsoluteFill style={{opacity: o, pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: scrim}} />
      <div style={{position: 'absolute', ...pos, maxWidth: K.maxW, display: 'flex', gap: 26}}>
        <div style={{width: 4, background: accent, transformOrigin: 'top', transform: `scaleY(${kBar})`, boxShadow: '0 0 0 1px rgba(5,8,15,0.4)'}} />
        <div style={{opacity: kTxt, transform: `translateY(${12 * (1 - kTxt)}px)`, textShadow: '0 2px 4px rgba(0,0,0,0.85), 0 0 18px rgba(0,0,0,0.5)'}}>
          <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: K.kicker, letterSpacing: 3, color: accent, textTransform: 'uppercase', lineHeight: 1.2}}>
            {kicker}
          </div>
          <div style={{fontFamily: FONT.title, fontWeight: 600, fontSize: K.head, lineHeight: 1.0, color: C.white, marginTop: 10, letterSpacing: 0.5, textTransform: 'uppercase'}}>
            {head}
          </div>
          {sub ? (
            <div style={{fontFamily: FONT.sans, fontWeight: 400, fontSize: K.sub, lineHeight: 1.25, color: C.white, opacity: 0.92, marginTop: 12}}>{sub}</div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Thẻ Cấp 1 từ dữ liệu episode.json: hiện [start, start + dur) gọn trong cảnh (cắt ở sceneEnd và đầu màn hình kết endF).
export const HeroAt: React.FC<{hero: Hero59; sceneEnd: number; endF: number}> = ({hero, sceneEnd, endF}) => {
  const {fps} = useVideoConfig();
  const a = toFrame(hero.start, fps);
  const b = Math.min(toFrame(Math.min(hero.start + hero.dur, sceneEnd), fps), endF);
  if (b <= a) return null;
  return (
    <Sequence from={a} durationInFrames={b - a} name="Hero">
      <HeroCard kicker={hero.kicker} head={hero.head} sub={hero.sub} at={hero.at} tone={hero.tone} d={b - a} />
    </Sequence>
  );
};
