import React from 'react';
import {Composition} from 'remotion';
import {Episode} from './Episode';
import type {Episode as EpisodeProps} from './types';

// Bộ props nhỏ để Studio mở được khi chưa có tập nào (không cần media, chỉ cần public/fonts).
const fixture: EpisodeProps = {
  episode: 'E000',
  fps: 30,
  width: 1920,
  height: 1080,
  duration: 12,
  scenes: [
    {id: 's001', ch: 'ch01', start: 0, end: 6, kind: 'black', caption: 'Foto: 17. April 1970'},
    {id: 's002', ch: 'ch01', start: 6, end: 12, kind: 'black'},
  ],
  chapters: [{id: 'ch01', num: 1, title: 'Ein Knall im All', start: 0.3}],
  otons: [{start: 6.2, dur: 2.5, sub: 'Okay, Houston, wir haben hier ein Problem.', who: 'Jim Lovell, 1970'}],
  cards: [{text: '321.860 km', sub: 'Entfernung zur Erde', kind: 'fact', at: 3.6, dur: 2.5}],
  quotes: [],
  sources: {start: 9, dur: 1.5, lines: ['NASA, Apollo 13 Mission Report (1970)']},
  endscreen: {start: 10.5},
};

export const Root: React.FC = () => (
  <Composition
    id="Episode"
    component={Episode}
    defaultProps={fixture}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={Math.round(fixture.duration * fixture.fps)}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(1, Math.round(props.duration * props.fps)),
      fps: props.fps,
      width: props.width,
      height: props.height,
    })}
  />
);
