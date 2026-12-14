// Phụ đề tiếng gốc: chữ trắng trên hộp đen mờ, giữa phía dưới; tên người nói chữ mono xanh băng.
// Kiểu phụ đề TV Đức (rà "khuôn mẫu" 2026-12-06, Fable 5.2 SỬA M1-M2): không ngoặc kép bao ngoài; mỗi khối tối đa 2 dòng
// (~42 ký tự/dòng, ≤ 84 ký tự), khối dài tự chia theo câu/dấu phẩy, thời lượng chia theo số ký tự; tên người nói + ngày chỉ ở
// khối đầu tiên của lời trích, và chỉ khi Episode bảo (timeline.who_plan, Sếp chốt 2026-12-06: lần đầu người đó nói, lời trích
// then chốt, người nói quay lại sau người khác hoặc sau ~60 s; người đọc lời phim vô danh không hiện).
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, FONT} from '../theme';
import {useFade} from './Fx';

export const OTON_BOTTOM = 96;
export const SUB_MAX = 84;

const stripQuotes = (s: string) => s.trim().replace(/^[„"“»«‚']+/, '').replace(/[“"”«»‘']+(?=[.!?…]?$)/, '').trim();

// chia câu dài thành khối ≤ SUB_MAX ký tự: ưu tiên ranh giới câu, rồi dấu phẩy/gạch, cuối cùng theo từ
export const chunkSub = (text: string, max = SUB_MAX): string[] => {
  const t = stripQuotes(text).replace(/\s+/g, ' ');
  if (t.length <= max) return [t];
  const split = (s: string, re: RegExp) => s.split(re).map((x) => x.trim()).filter(Boolean);
  const pieces: string[] = [];
  for (const sent of split(t, /(?<=[.!?…])\s+/)) {
    if (sent.length <= max) {
      pieces.push(sent);
      continue;
    }
    for (const cl of split(sent, /(?<=[,;:–—])\s+/)) {
      if (cl.length <= max) {
        pieces.push(cl);
        continue;
      }
      let cur = '';
      for (const w of cl.split(' ')) {
        if (cur && (cur + ' ' + w).length > max) {
          pieces.push(cur);
          cur = w;
        } else cur = cur ? cur + ' ' + w : w;
      }
      if (cur) pieces.push(cur);
    }
  }
  const out: string[] = [];
  for (const p of pieces) {
    const last = out[out.length - 1];
    if (last && (last + ' ' + p).length <= max) out[out.length - 1] = last + ' ' + p;
    else out.push(p);
  }
  return out;
};

// strong (từ E003, Episode.labels3; Sếp chốt 2026-12-06): dòng tên/vai trò to hơn (34 px ở 1080p, ~15 px ở 480p), chữ trắng đậm vừa
// thay chữ xanh băng nhỏ (bản E002 khó đọc trên điện thoại); người vô danh ghi "Sprecher, US-Militärfilm · 1962".
export const OTonSub: React.FC<{sub: string; who?: string; showWho?: boolean; d: number; strong?: boolean}> = ({
  sub,
  who,
  showWho = true,
  d,
  strong = false,
}) => {
  const frame = useCurrentFrame();
  const o = useFade(d, 6, 6);
  const chunks = chunkSub(sub);
  const total = chunks.reduce((a, c) => a + c.length, 0) || 1;
  let acc = 0;
  let idx = chunks.length - 1;
  for (let i = 0; i < chunks.length; i++) {
    acc += chunks[i].length;
    if (frame < (acc / total) * d) {
      idx = i;
      break;
    }
  }
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: OTON_BOTTOM, display: 'flex', justifyContent: 'center', opacity: o}}>
        <div style={{background: strong ? 'rgba(0,0,0,0.7)' : 'rgba(0,0,0,0.62)', padding: '14px 30px 12px', maxWidth: 1100, textAlign: 'center'}}>
          <div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 46, lineHeight: 1.25, color: C.white}}>{chunks[idx]}</div>
          {who && showWho && idx === 0 ? (
            strong ? (
              <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 34, lineHeight: 1.2, color: C.white, marginTop: 10, letterSpacing: 0.3}}>
                {who}
              </div>
            ) : (
              <div style={{fontFamily: FONT.mono, fontWeight: 400, fontSize: 24, color: C.ice, marginTop: 6}}>{who}</div>
            )
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
