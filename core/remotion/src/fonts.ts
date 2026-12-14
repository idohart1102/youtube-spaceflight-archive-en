// Font OFL đặt tại public/fonts (lúc render, render.py nối tắt thư mục này vào <publicDir>/fonts).
// Nạp bằng FontFace và giữ render (delayRender) tới khi nạp xong: không khung nào dùng font dự phòng.
import {useEffect, useState} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

type Face = {family: string; file: string; weight: string; style?: 'normal' | 'italic'};

const FACES: Face[] = [
  {family: 'Barlow Condensed', file: 'BarlowCondensed-SemiBold.ttf', weight: '600'},
  {family: 'Barlow Condensed', file: 'BarlowCondensed-Bold.ttf', weight: '700'},
  {family: 'IBM Plex Sans', file: 'IBMPlexSans-Variable.ttf', weight: '100 700'},
  {family: 'IBM Plex Mono', file: 'IBMPlexMono-Regular.ttf', weight: '400'},
  {family: 'IBM Plex Mono', file: 'IBMPlexMono-Medium.ttf', weight: '500'},
  {family: 'IBM Plex Mono', file: 'IBMPlexMono-Bold.ttf', weight: '700'},
  {family: 'IBM Plex Serif', file: 'IBMPlexSerif-Italic.ttf', weight: '400', style: 'italic'},
  {family: 'IBM Plex Serif', file: 'IBMPlexSerif-MediumItalic.ttf', weight: '500', style: 'italic'},
];

let loading: Promise<void> | null = null;

export const loadFonts = (): Promise<void> => {
  if (!loading) {
    loading = Promise.all(
      FACES.map(async (f) => {
        const face = new FontFace(f.family, `url('${staticFile(`fonts/${f.file}`)}') format('truetype')`, {
          weight: f.weight,
          style: f.style ?? 'normal',
        });
        await face.load();
        (document.fonts as unknown as {add: (f: FontFace) => void}).add(face);
      }),
    ).then(() => undefined);
  }
  return loading;
};

// Gọi một lần ở gốc composition.
export const useFonts = () => {
  const [handle] = useState(() => delayRender('Raumzeugen fonts', {timeoutInMilliseconds: 60000}));
  useEffect(() => {
    loadFonts()
      .then(() => document.fonts.ready)
      .then(() => continueRender(handle))
      .catch((e) => cancelRender(new Error(`Font nicht geladen (public/fonts fehlt?): ${e}`)));
  }, [handle]);
};
