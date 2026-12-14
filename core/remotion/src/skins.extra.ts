// [optin:file]
// Extra channel skins outside the default DE skin (raumzeugen).
// Because this file starts with `// [optin:file]`, DE episodes using `raumzeugen` keep their exact `code_sha`.
import type {Skin} from './skins';

export const EXTRA_SKINS: Record<string, Skin> = {
  spaceflight_archive: {
    name: 'spaceflight_archive',
    channel: 'Spaceflight Archive',
    colors: {
      bg: '#060a12',
      ice: '#7cc4ff',
      red: '#e85d3f',
      white: '#f0f4f8',
      box: 'rgba(6,10,18,0.78)',
    },
    fonts: {
      title: '"Barlow Condensed", sans-serif',
      sans: '"IBM Plex Sans", sans-serif',
      mono: '"IBM Plex Mono", monospace',
      serif: '"IBM Plex Serif", serif',
    },
    look: {
      clipFilter: 'saturate(0.92) contrast(1.05)',
      stillFilter: 'contrast(1.04)',
      titleWeight: 600,
      titleCase: 'uppercase',
    },
    grain: 0.05,
    logo: {
      src: 'brand/logo-sa/sa-bug-256.png',
      size: 88,
      right: 52,
      top: 44,
      opacity: 0.8,
      fade: 0,
    },
  },
};
