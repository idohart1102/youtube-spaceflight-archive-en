"""Ảnh ghép các khung then chốt của bản cuối cho Opus chốt mắt (bước 6c) → goi-dang/preview.png.

  .venv/bin/python core/scripts/preview.py E001 --at 3.5,412,960,1388      # giây trong render/final.mp4
Chọn 6-8 mốc: cảnh mở, cú lật lớn, đoạn mất mát, cảnh kết (bộ máy bản 4). Mỗi khung có mốc giây và id cảnh.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import rz


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--at', required=True)
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    final = ep / 'render' / 'final.mp4'
    epi = rz.load_json(ep / 'build' / 'episode.json')
    ts = [float(x) for x in a.at.split(',')]
    font = ImageFont.truetype(str(rz.CORE / 'remotion/public/fonts/IBMPlexMono-Bold.ttf'), 22)
    W, H, cols = 640, 360, 2 if len(ts) <= 4 else 3
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * W, rows * H), (5, 8, 15))
    for i, t in enumerate(ts):
        with tempfile.NamedTemporaryFile(suffix='.png') as f:
            subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(final),
                            '-frames:v', '1', '-vf', f'scale={W}:{H}', f.name], check=True)
            im = Image.open(f.name).convert('RGB')
        sid = next((s['id'] for s in epi['scenes'] if s['start'] <= t < s['end']), '?')
        ImageDraw.Draw(im).text((10, 8), f'{int(t) // 60}:{int(t) % 60:02d} {sid}', font=font, fill=(143, 211, 255))
        sheet.paste(im, ((i % cols) * W, (i // cols) * H))
    out = ep / 'goi-dang' / 'preview.png'
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    main()
