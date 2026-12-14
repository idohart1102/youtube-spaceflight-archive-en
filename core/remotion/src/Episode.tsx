// Composition "Episode": dựng hình cả tập từ episode.json (xem types.ts). Không có tiếng.
// Thứ tự lớp: cảnh -> nhãn -> tên chương -> thẻ -> lời trích -> phụ đề tiếng gốc -> màn nguồn -> hạt phim.
// Từ endscreen.start tới hết: không chữ, không lớp phủ nào (chỉ tối nhẹ viền), để gắn màn hình kết lúc đăng.
// [logo] Ngoại lệ: logo R góc phải trên hiện liên tục cả video, kể cả hook, tên chương, màn nguồn, end screen (Sếp sửa 2026-12-06).
import React from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Episode as EpisodeProps} from './types';
import {C, clamp, toFrame} from './theme';
import {useFonts} from './fonts';
import {applySkin} from './skins';
import {Grain, Vignette} from './components/Fx';
import {SceneView} from './components/Scenes';
import {ChapterBar, CornerLabels, DocCaption, KiLabel} from './components/Labels';
import {ChapterTitle} from './components/ChapterTitle';
import {CardView} from './components/CardView';
import {OTonSub} from './components/OTonSub';
import {Quote} from './components/Quote';
import {Sources} from './components/Sources';
import {LogoBug} from './components/LogoBug'; // [logo]
import {UnifyLayer, resolveUnify} from './components/Unify'; // [optin]
import {ChapterBar59, HeroAt, InfoCard2} from './components/V59'; // [optin] v5.9 (từ E008, cờ ep.cards59)
import {SceneCallouts59} from './components/Callout'; // [optin]

export const CHAPTER_TITLE_DUR = 3.2;
// người đọc lời phim vô danh (Off-Sprecher): không hiện tên dưới phụ đề (rà "khuôn mẫu" 2026-12-06, M1)
export const ANON_WHO = /sprecher|erzähler|kommentar|des films|narrator/i;

export const Episode: React.FC<EpisodeProps> = (ep) => {
  const skin = applySkin(ep.skin); // phải chạy trước khi vẽ lớp con
  useFonts();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const F = (s: number) => toFrame(s, fps);
  const endF = F(ep.endscreen?.start ?? ep.duration);

  // Khoảng [start, start+dur) đổi ra khung, cắt ở đầu màn hình kết; null nếu rỗng
  const span = (start: number, dur: number) => {
    const a = F(start);
    const b = Math.min(F(start + dur), endF);
    return b > a ? {from: a, durationInFrames: b - a} : null;
  };

  const inOTon = ep.otons.some((o) => frame >= F(o.start) && frame < F(o.start + o.dur));
  const scene = frame < endF ? ep.scenes.find((s) => frame >= F(s.start) && frame < F(s.end)) : undefined;
  // rà "khuôn mẫu" 2026-12-06 (Fable 5.2 SỬA M6): không vẽ nhãn góc khi tên chương đang hiện (+0,3 s), tránh hai lớp chữ chồng nhau
  const inTitle = ep.chapters.some((c) => frame >= F(c.start) && frame < F(c.start + (c.titleDur ?? CHAPTER_TITLE_DUR) + 0.3));
  const corner: string[] = [];
  if (ep.legacySymbolbild && scene?.label === 'symbolbild') corner.push('Symbolbild'); // chỉ E001
  if (scene?.caption && !inTitle && !ep.labels3) corner.push(scene.caption);
  // từ E003 (Sếp chốt 2026-12-06): chú thích hiện captionShow giây đầu cảnh, mờ vào/ra; tên chương đang hiện thì dời tới sau tên chương
  let capOpacity = 0;
  if (ep.labels3 && scene?.caption) {
    const titleEnd = Math.max(
      scene.start,
      ...ep.chapters
        .filter((c) => c.start < scene.end && c.start + (c.titleDur ?? CHAPTER_TITLE_DUR) + 0.3 > scene.start)
        .map((c) => c.start + (c.titleDur ?? CHAPTER_TITLE_DUR) + 0.3),
    );
    const a = F(titleEnd);
    const b = Math.min(F(titleEnd + (ep.captionShow ?? 3.5)), F(scene.end), endF);
    const fd = Math.max(1, Math.min(F(ep.captionFade ?? 0.5), Math.floor((b - a) / 2)));
    if (b - a > 2 && frame >= a && frame < b) capOpacity = interpolate(frame, [a, a + fd, b - fd, b], [0, 1, 1, 0], clamp);
  }
  // thẻ thông tin (từ E006, Sếp chốt 2026-12-07): hiện đúng [start, start + dur) do timeline tính, mờ vào/ra cardFade; nằm gọn trong cảnh
  // (plan_lint chặn thẻ tràn cảnh, chồng chú thích, chồng tên chương). Có phụ đề tiếng gốc thì lên góc trên trái như chú thích.
  let ic = scene?.infocard && ep.cards6 ? scene.infocard : undefined;
  let icOpacity = 0;
  if (ic) {
    const a = F(ic.start);
    const b = Math.min(F(ic.start + ic.dur), F(scene!.end), endF);
    const fd = Math.max(1, Math.min(F(ep.cardFade ?? 0.4), Math.floor((b - a) / 2)));
    if (b - a > 2 && frame >= a && frame < b) icOpacity = interpolate(frame, [a, a + fd, b - fd, b], [0, 1, 1, 0], clamp);
    else ic = undefined;
  }
  // thanh dòng thời gian chương: từ sau tên chương (+0,3 s) tới hết chương, mờ vào/ra 0,5 s, tắt ở vùng màn hình kết
  const barCh = ep.cards6 && frame < endF ? ep.chapters.find((c) => c.bar && frame >= F(c.start) && frame < F(c.end ?? c.start)) : undefined;
  let barOpacity = 0;
  let barProgress = 0;
  if (barCh?.bar) {
    const a = F(barCh.start + (barCh.titleDur ?? CHAPTER_TITLE_DUR) + 0.3);
    const b = Math.min(F(barCh.end ?? barCh.start), endF);
    if (b - a > 30 && frame >= a) {
      barOpacity = interpolate(frame, [a, a + 15, b - 15, b], [0, 1, 1, 0], clamp);
      barProgress = (frame - F(barCh.start)) / Math.max(1, F(barCh.end ?? barCh.start) - F(barCh.start));
    }
  }
  // [optin] v5.9 (Sếp duyệt 2026-12-09, từ E008): cùng mốc/độ mờ, nhưng vẽ bằng bộ thẻ mới (Cấp 2 Mono 38 đáy 104 px, thanh chương đáy 40 px); tắt bản cũ
  const cap59 = ep.cards59 ? capOpacity : 0, ic59 = ep.cards59 ? ic : undefined, ic59o = ep.cards59 ? icOpacity : 0, bar59 = ep.cards59 ? barOpacity : 0; // [optin]
  if (ep.cards59) { capOpacity = 0; ic = undefined; barOpacity = 0; } // [optin]
  // tên người nói + ngày dưới khối phụ đề đầu tiên của lời trích: timeline.who_plan quyết (o.showWho; Sếp chốt 2026-12-06: lần đầu,
  // lời trích then chốt, người nói quay lại). Dữ liệu cũ thiếu showWho: lần đầu mỗi người có tên; người đọc vô danh không hiện (M1)
  const whoFirst = new Set<number>();
  {
    const seen = new Set<string>();
    ep.otons.forEach((o, i) => {
      const w = (o.who ?? '').trim();
      if (!w || ANON_WHO.test(w)) return;
      const k = w.split(/[·,(]/)[0].trim().toLowerCase();
      if (!seen.has(k)) {
        seen.add(k);
        whoFirst.add(i);
      }
    });
  }
  const endDark = interpolate(frame, [endF, endF + 12], [0, 1], clamp);

  return (
    <AbsoluteFill style={{background: C.bg}}>
      {ep.scenes.map((s) => {
        const a = F(s.start);
        const d = F(s.end) - a;
        if (d <= 0) return null;
        return (
          <Sequence key={s.id} from={a} durationInFrames={d} name={`${s.id} ${s.kind}`}>
            <SceneView scene={s} d={d} startFrame={a} />
          </Sequence>
        );
      })}

      {endDark > 0 ? (
        <AbsoluteFill style={{opacity: endDark}}>
          <Vignette k={0.75} inner={35} />
        </AbsoluteFill>
      ) : null}

      {ep.legacyAiLabel && scene?.label === 'ki' ? <KiLabel /> : null}
      <CornerLabels lines={corner} top={inOTon} />
      {ep.labels3 && scene?.caption ? <DocCaption text={scene.caption} opacity={capOpacity} top={inOTon} /> : null}
      {ic ? <DocCaption text={ic.text} opacity={icOpacity} top={inOTon} /> : null}
      {barCh?.bar && bar59 > 0 ? <ChapterBar59 left={barCh.bar.left} right={barCh.bar.right} progress={barProgress} opacity={bar59} /> : null /* [optin] */}
      {ep.labels3 && scene?.caption && cap59 > 0 ? <InfoCard2 text={scene.caption} opacity={cap59} top={inOTon} accent={false} /> : null /* [optin] */}
      {ic59 ? <InfoCard2 text={ic59.text} opacity={ic59o} top={inOTon} /> : null /* [optin] */}
      {ep.cards59 && scene && scene.kind !== 'illus' ? <SceneCallouts59 sceneId={scene.id} sceneStart={scene.start} sceneEnd={scene.end} endF={endF} brackets={scene.brackets} callouts={scene.callouts} /> : null /* [optin] */}
      {ep.cards59 && scene?.hero ? <HeroAt hero={scene.hero} sceneEnd={scene.end} endF={endF} /> : null /* [optin] thẻ Cấp 1 trên Cấp 2 */}
      {barCh?.bar && barOpacity > 0 ? <ChapterBar left={barCh.bar.left} right={barCh.bar.right} progress={barProgress} opacity={barOpacity} /> : null}

      {ep.chapters.map((c) => {
        const sp = span(c.start, c.titleDur ?? CHAPTER_TITLE_DUR);
        return sp ? (
          <Sequence key={c.id} {...sp} name={`Kapitel ${c.num}`}>
            <ChapterTitle num={c.num} title={c.title} d={sp.durationInFrames} />
          </Sequence>
        ) : null;
      })}

      {ep.cards.map((c, i) => {
        const sp = span(c.at, c.dur);
        return sp ? (
          <Sequence key={`card${i}`} {...sp} name={`Karte ${i + 1}`}>
            <CardView card={c} d={sp.durationInFrames} />
          </Sequence>
        ) : null;
      })}

      {(ep.quotes ?? []).map((q, i) => {
        const sp = span(q.start, q.dur);
        return sp ? (
          <Sequence key={`q${i}`} {...sp} name={`Zitat ${i + 1}`}>
            <Quote text={q.text} who={q.who} d={sp.durationInFrames} />
          </Sequence>
        ) : null;
      })}

      {ep.otons.map((o, i) => {
        const sp = span(o.start, o.dur);
        return sp ? (
          <Sequence key={`o${i}`} {...sp} name={`O-Ton ${i + 1}`}>
            <OTonSub sub={o.sub} who={o.who} showWho={o.showWho ?? whoFirst.has(i)} d={sp.durationInFrames} strong={!!ep.labels3} />
          </Sequence>
        ) : null;
      })}

      {ep.sources
        ? (() => {
            const sp = span(ep.sources.start, ep.sources.dur);
            return sp ? (
              <Sequence {...sp} name="Quellen">
                <Sources lines={ep.sources.lines} d={sp.durationInFrames} />
              </Sequence>
            ) : null;
          })()
        : null}

      {ep.unify || scene?.unify ? <UnifyLayer cfg={resolveUnify(ep.unify, scene)} seed={scene ? frame - F(scene.start) : 0} /> : null /* [optin] lớp phủ đồng bộ sa bàn, trên cảnh + thẻ + nhãn, dưới logo */}
      {ep.logo && skin.logo ? <LogoBug plan={ep.logo} cfg={skin.logo} /> : null /* [logo] logo góc phải trên, dưới lớp hạt phim */}
      {/* minh họa không hạt phim (craft-playbook.md B.4: rõ là đồ họa, không giả phim thật) */}
      {/* hình hiện đại (nguồn từ 1990) và mô phỏng: không hạt phim (Fable 5.2 SỬA M5) */}
      <Grain opacity={scene?.kind === 'illus' || scene?.modern ? 0 : ep.grain ?? skin.grain} seed={scene ? frame - F(scene.start) : frame - endF} />
    </AbsoluteFill>
  );
};
