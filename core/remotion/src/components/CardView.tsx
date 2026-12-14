// Thẻ trên hình theo docs/card-rules.md: dòng chính ≥ 58 px, nhãn ≥ 24 px, dải tối phía sau, góc dưới trái.
// kind 'number' đặt giữa khung. Màu viền: xanh băng = thông tin, đỏ = nguy hiểm/sai (tone 'danger').
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import type {Card} from '../types';
import {C, FONT, clamp} from '../theme';
import {useFade} from './Fx';

export const CardView: React.FC<{card: Card; d: number}> = ({card, d}) => {
  const frame = useCurrentFrame();
  const o = useFade(d, 8, 10);
  const slide = interpolate(frame, [0, 12], [-24, 0], clamp);
  const accent = card.tone === 'danger' ? C.red : C.ice;
  const pos = card.pos ?? (card.kind === 'number' ? 'center' : 'bl');

  if (pos === 'center') {
    const big = card.kind === 'number';
    return (
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o, pointerEvents: 'none'}}>
        <div style={{background: C.box, padding: '30px 56px', textAlign: 'center', borderBottom: `4px solid ${accent}`, maxWidth: 1400}}>
          <div style={{fontFamily: big ? FONT.mono : FONT.sans, fontWeight: 500, fontSize: big ? 120 : 64, lineHeight: 1.1, color: big ? accent : C.white}}>
            {card.text}
          </div>
          {card.sub ? (
            <div style={{fontFamily: FONT.sans, fontWeight: 400, fontSize: 34, color: C.white, marginTop: 12, opacity: 0.9}}>{card.sub}</div>
          ) : null}
        </div>
      </AbsoluteFill>
    );
  }

  const isQuote = card.kind === 'quote';
  const isPlace = card.kind === 'place';
  const box: React.CSSProperties =
    pos === 'left'
      ? {position: 'absolute', left: 96, top: '50%', transform: `translate(${slide}px, -50%)`}
      : {position: 'absolute', left: 96, bottom: 176, transform: `translateX(${slide}px)`};
  return (
    <AbsoluteFill style={{opacity: o, pointerEvents: 'none'}}>
      <div style={{...box, maxWidth: 1100, background: C.box, borderLeft: `4px solid ${accent}`, padding: '18px 30px 20px'}}>
        <div
          style={{
            fontFamily: isQuote ? FONT.serif : isPlace ? FONT.mono : FONT.sans,
            fontStyle: isQuote ? 'italic' : 'normal',
            fontWeight: 500,
            fontSize: isPlace ? 48 : 58,
            lineHeight: 1.15,
            letterSpacing: isPlace ? 2 : 0,
            color: C.white,
          }}
        >
          {isQuote ? `„${card.text}“` : card.text}
        </div>
        {card.sub ? (
          <div
            style={{
              fontFamily: isPlace ? FONT.mono : FONT.sans,
              fontWeight: 400,
              fontSize: 30,
              color: isPlace ? accent : C.white,
              opacity: isPlace ? 1 : 0.88,
              marginTop: 8,
            }}
          >
            {card.sub}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
