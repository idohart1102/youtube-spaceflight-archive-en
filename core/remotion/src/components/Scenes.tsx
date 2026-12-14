// Hình nền từng cảnh: clip, still, ai, doc, sabaan, black.
// Mọi chuyển động tính từ khung hình và dữ liệu, không có trạng thái ngẫu nhiên.
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Scene} from '../types';
import {C, clamp, ease, toFrame, LOOK} from '../theme';
import {Vignette} from './Fx';
import {Sabaan} from './Sabaan';
import {Illus} from './Illus';

type P = {scene: Scene; d: number};

// Tư liệu chạy thẳng như phim tài liệu (rà "khuôn mẫu" 2026-12-06, Fable 5.2 SỬA M4): đứng yên ở 1,03 (đủ cắt mép);
// đẩy chậm 1,03 → 1,06 chỉ khi cảnh khai push (plan_lint: cảnh ≥ 6 s, tối đa 1/5 số clip). Viền tối nhẹ (CLIP_VIG).
// Hình hiện đại/mô phỏng (scene.modern): không lọc màu, không viền tối (M5).
const CLIP_VIG = {k: 0.25, inner: 65};
const Clip: React.FC<P> = ({scene, d}) => {
  const frame = useCurrentFrame();
  const sc = scene.push ? interpolate(frame, [0, Math.max(1, d)], [1.03, 1.06], clamp) : 1.03;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <OffthreadVideo
        src={staticFile(scene.src!)}
        muted
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${sc})`, filter: scene.modern ? undefined : LOOK.clipFilter}}
      />
      {scene.modern ? null : <Vignette {...CLIP_VIG} />}
    </AbsoluteFill>
  );
};

// Máy quay chậm trên ảnh tĩnh (Ken Burns) theo scene.motion
const kenBurns = (motion: Scene['motion'], k: number) => {
  switch (motion ?? 'in') {
    case 'out':
      return {s: interpolate(k, [0, 1], [1.14, 1.04]), x: 0};
    case 'left':
      return {s: 1.1, x: interpolate(k, [0, 1], [3, -3])};
    case 'right':
      return {s: 1.1, x: interpolate(k, [0, 1], [-3, 3])};
    case 'none':
      return {s: 1.04, x: 0};
    default:
      return {s: interpolate(k, [0, 1], [1.04, 1.14]), x: 0};
  }
};

const Still: React.FC<P> = ({scene, d}) => {
  const frame = useCurrentFrame();
  const {s, x} = kenBurns(scene.motion, Math.min(1, frame / Math.max(1, d)));
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <Img
        src={staticFile(scene.src!)}
        style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: scene.anchor ? `${scene.anchor.x * 100}% ${scene.anchor.y * 100}%` : '50% 50%',
          transform: `scale(${s}) translateX(${x}%)`, filter: scene.modern ? undefined : LOOK.stillFilter}}
      />
      {scene.modern ? null : <Vignette {...CLIP_VIG} />}
    </AbsoluteFill>
  );
};

// Tài liệu gốc: nguyên tờ trên giấy sáng, đặt trên nền tối, máy đẩy chậm.
// focus.x/y: tỉ lệ 0..1 của khung hình (1920x1080), điểm đó trượt về giữa khung và phóng tới focus.scale.
const Doc: React.FC<P & {startFrame: number}> = ({scene, d, startFrame}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  let sc = interpolate(frame, [0, Math.max(1, d)], [1.0, 1.06], clamp);
  let ox = 0;
  let oy = 0;
  const F = scene.focus;
  if (F) {
    const a = toFrame(F.at, fps) - startFrame;
    const e = ease(interpolate(frame, [a, a + 18], [0, 1], clamp));
    sc *= 1 + (F.scale - 1) * e;
    ox = (0.5 - F.x) * 100 * e;
    oy = (0.5 - F.y) * 100 * e;
  }
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${sc}) translate(${ox}%, ${oy}%)`, alignItems: 'center', justifyContent: 'center'}}>
        <Img
          src={staticFile(scene.src!)}
          style={{
            // phóng tờ nhỏ lên cao 860 px; tờ quá rộng thì giới hạn 1500 px, phần dư là giấy (không méo)
            height: 860,
            width: 'auto',
            maxWidth: 1500,
            objectFit: 'contain',
            background: '#f2efe6',
            padding: 24,
            boxShadow: '0 20px 60px rgba(0,0,0,0.6)',
            filter: 'contrast(1.05)', // bỏ sepia giả (M7)
          }}
        />
      </AbsoluteFill>
      <Vignette k={0.6} />
    </AbsoluteFill>
  );
};

export const SceneView: React.FC<P & {startFrame: number}> = ({scene, d, startFrame}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const fi = scene.fadeIn ? Math.max(1, toFrame(scene.fadeIn, fps)) : 0;
  const opacity = fi ? interpolate(frame, [0, fi], [0, 1], clamp) : 1;
  let body: React.ReactNode;
  switch (scene.kind) {
    case 'clip':
      body = <Clip scene={scene} d={d} />;
      break;
    case 'still':
    case 'ai':
      body = <Still scene={scene} d={d} />;
      break;
    case 'doc':
      body = <Doc scene={scene} d={d} startFrame={startFrame} />;
      break;
    case 'sabaan':
      body = <Sabaan scene={scene} d={d} startFrame={startFrame} />;
      break;
    case 'illus':
      body = <Illus scene={scene} d={d} startFrame={startFrame} />;
      break;
    default:
      body = <AbsoluteFill style={{background: C.bg}} />;
  }
  return <AbsoluteFill style={{opacity}}>{body}</AbsoluteFill>;
};
