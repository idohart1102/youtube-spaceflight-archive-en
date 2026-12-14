// [optin:file] Lớp phủ đồng bộ (luật sa bàn mục 5, Sếp chốt 2026-12-06): một lớp màu + hạt chung phủ cả cảnh sa bàn/minh họa
// cùng thẻ chữ, nhãn nằm trên nó, để asset PNG khác nguồn (ảnh thật cắt nền, mô hình 3D, 9router) và đồ thị code trông cùng một
// bộ. Chỉ vẽ khi episode.json có `unify` (tập) hoặc cảnh có `unify`; cảnh khai unify: false thì tắt. Hạt đổi mẫu theo khung
// tương đối trong cảnh (như Grain) để render từng đoạn giống render liền. Cả file nằm ngoài băm bộ mẫu chung (render.code_sha);
// cảnh dùng lớp này băm thêm render.optin_sha().
import React from 'react';
import {AbsoluteFill} from 'remotion';
import type {Scene, Unify} from '../types';
import {Grain} from './Fx';

export const UNIFY_KINDS = new Set(['illus', 'sabaan']);

// Cấu hình hiệu lực của một cảnh: cảnh false = tắt; cảnh có object = ghi đè lên của tập; cảnh không khai: của tập nếu là sa bàn/minh họa.
export const resolveUnify = (ep?: Unify | null, scene?: Scene | null): Unify | null => {
  if (!scene) return null;
  if (scene.unify === false) return null;
  if (scene.unify) return {...(ep ?? {}), ...scene.unify};
  return ep && UNIFY_KINDS.has(scene.kind) ? ep : null;
};

export const UnifyLayer: React.FC<{cfg: Unify | null; seed: number}> = ({cfg, seed}) => {
  if (!cfg) return null;
  const tint = cfg.tint && (cfg.tintOpacity ?? 0) > 0;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {tint ? (
        <AbsoluteFill style={{background: cfg.tint, opacity: cfg.tintOpacity, mixBlendMode: (cfg.blend ?? 'soft-light') as React.CSSProperties['mixBlendMode']}} />
      ) : null}
      <Grain opacity={cfg.grain ?? 0} seed={seed} />
    </AbsoluteFill>
  );
};
