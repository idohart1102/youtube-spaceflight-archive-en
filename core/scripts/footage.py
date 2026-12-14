"""Tải tư liệu và khai vào footage.yaml (bước 2a; Neon Low tìm nguồn, máy / 9router GPT tải).

  .venv/bin/python core/scripts/footage.py add E001 --id F03 --url <link> --license "Public Domain (NASA)" \
      --credit NASA --archive "NASA JSC / archive.org" --year 1970 --title "Apollo 13 Splashdown" [--kind video|image|doc|audio]
  .venv/bin/python core/scripts/footage.py probe E001          # liệt kê nguồn: độ dài, khung, năm, giấy phép, file có/thiếu
  .venv/bin/python core/scripts/footage.py preview E001 F03    # ảnh ghép xem nhanh mỗi 20 giây (chọn đoạn dùng được)

- Chỉ nguồn hợp pháp (luật 2): NASA/ESA công cộng, NARA đọc "Use Restriction" từng hồ sơ, CC BY/BY-SA có ghi tên.
  Không có giấy phép rõ thì không thêm. Ghi bằng chứng giấy phép (link trang hồ sơ) vào --url hoặc --license.
- Video từ trang web: yt-dlp; file trực tiếp (archive.org, images.nasa.gov): tải thẳng. Không tải lại file đã có.
- Băng ghi âm lúc tổ bay tử nạn: thêm --death-audio (máy cấm phát, hiến pháp Điều 3 mục 5).
"""
import argparse
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import rz

DIRECT = re.compile(r'\.(mp4|mov|mpg|mpeg|m4v|webm|mp3|wav|jpg|jpeg|png|tif|tiff|pdf)(\?.*)?$', re.I)


def slug(s):
    return re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-')[:60] or 'file'


def cmd_add(a):
    ep = rz.episode_dir(a.episode)
    foot = rz.load_yaml(ep / 'footage.yaml')
    if a.id in foot:
        sys.exit(f'{a.id} đã có trong footage.yaml')
    if not a.license.strip() or a.license.strip().lower() in ('?', 'unknown', 'unklar'):
        sys.exit('thiếu giấy phép rõ ràng: không thêm (luật 2)')
    raw = ep / 'media' / 'raw'
    raw.mkdir(parents=True, exist_ok=True)
    if DIRECT.search(a.url):
        ext = DIRECT.search(a.url).group(1).lower()
        out = raw / f'{a.id}-{slug(a.title)}.{ext}'
        if not out.exists():
            fetch(a.url, out)
    else:
        tpl = str(raw / f'{a.id}-{slug(a.title)}.%(ext)s')
        subprocess.run(['yt-dlp', '-f', 'bv*[height<=1080]+ba/b[height<=1080]/b', '--merge-output-format', 'mp4',
                        '-o', tpl, a.url], check=True)
        hits = sorted(raw.glob(f'{a.id}-*'))
        if not hits:
            sys.exit('yt-dlp không ra file')
        out = hits[0]
    foot[a.id] = {'file': str(out.relative_to(ep)), 'title': a.title, 'archive': a.archive, 'url': a.url, 'license': a.license,
                  'credit': a.credit or a.archive, 'year': a.year, 'kind': a.kind, 'death_audio': a.death_audio}
    rz.save_yaml(ep / 'footage.yaml', foot)
    print(f'{a.id}: {out.name} ({rz.duration(out):.0f} s)' if a.kind in ('video', 'audio') else f'{a.id}: {out.name}')
    import prune  # noqa: PLC0415  luật cứng 13: dọn tư liệu đã đánh rejected cuối bước tư liệu
    prune.auto(ep, 'tu-lieu')


def cmd_refetch(a):
    """Tải lại tư liệu theo footage.yaml (sau khi máy đã dọn media 12 giờ, cần sửa tập hoặc render lại bộ áo khác)."""
    ep = rz.episode_dir(a.episode)
    for k, f in rz.load_yaml(ep / 'footage.yaml').items():
        out = ep / f['file']
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        if DIRECT.search(f['url']):
            fetch(f['url'], out)
        else:
            subprocess.run(['yt-dlp', '-f', 'bv*[height<=1080]+ba/b[height<=1080]/b', '--merge-output-format', 'mp4',
                            '-o', str(out), f['url']], check=True)
        print(f'{k}: {out.name}')
    print('xong; ảnh AI (media/img) và giọng (voice/) tải từ Drive hoặc tạo lại nếu cần')


def cmd_probe(a):
    ep = rz.episode_dir(a.episode)
    tot = 0.0
    print('| Id | Loại | Năm | Giấy phép | Độ dài | File |\n|---|---|---|---|---|---|')
    for k, f in rz.load_yaml(ep / 'footage.yaml').items():
        p = ep / f['file']
        d = rz.duration(p) if p.exists() and f.get('kind', 'video') in ('video', 'audio') else 0
        tot += d if f.get('kind', 'video') == 'video' else 0
        print(f"| {k} | {f.get('kind')} | {f.get('year')} | {f.get('license')} | {d / 60:.1f} ph | {'có' if p.exists() else 'THIẾU'} |")
    print(f'\nTổng video thô: {tot / 60:.0f} phút. Tập 22-26 phút cần khoảng 200-400 cảnh không lặp (sổ tay B.1).')
    import prune  # noqa: PLC0415
    prune.auto(ep, 'tu-lieu')


def fetch(url, out, tries=4, wait=20):
    """Tải có User-Agent (sổ lỗi 32: Wikimedia Commons trả 403 với urllib mặc định). Audit trước E006 (chạy thử E990):
    Commons trả 429 (quá nhiều yêu cầu) làm lệnh chết bằng traceback; tải dở thì file cụt nằm lại và lần sau bị coi là "đã có".
    Nay: ghi vào <file>.part rồi mới đổi tên; 429/5xx thử lại tối đa `tries` lần, chờ theo Retry-After (hoặc 20, 40, 80 s);
    hết lượt thì thoát với lỗi rõ."""
    import time  # noqa: PLC0415
    import urllib.error  # noqa: PLC0415
    part = out.with_name(out.name + '.part')
    for i in range(tries):
        req = urllib.request.Request(url, headers={'User-Agent': 'Raumzeugen-archive-fetch/1.0 (documentary research; python-urllib)'})
        try:
            with urllib.request.urlopen(req, timeout=600) as r, open(part, 'wb') as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            part.replace(out)
            return
        except urllib.error.HTTPError as e:
            part.unlink(missing_ok=True)
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                sys.exit(f'tải lỗi HTTP {e.code} ({url}): {str(e.reason)[:160]}' + (' — máy chủ giới hạn tốc độ, thử lại sau' if e.code == 429 else ''))
            ra = e.headers.get('Retry-After') if e.headers else None
            sl = int(ra) if ra and ra.isdigit() else wait * 2 ** i
            print(f'HTTP {e.code}, chờ {sl} s rồi thử lại ({i + 2}/{tries})', flush=True)
            time.sleep(min(sl, 300))
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            part.unlink(missing_ok=True)
            if i == tries - 1:
                sys.exit(f'tải lỗi ({url}): {e}')
            time.sleep(wait * 2 ** i)


def cmd_preview(a):
    ep = rz.episode_dir(a.episode)
    f = rz.load_yaml(ep / 'footage.yaml')[a.id]
    p = ep / f['file']
    out = ep / 'qa' / 'preview' / f'{a.id}.jpg'
    out.parent.mkdir(parents=True, exist_ok=True)
    n = max(1, int(rz.duration(p) // 20))
    cols = 6
    rows = (n + cols - 1) // cols
    # sổ lỗi 31: ffmpeg của máy thiếu drawtext (không freetype): ghép ô bằng ffmpeg, in mốc giờ bằng PIL
    rz.ff('-i', p, '-vf', f'fps=1/20,scale=320:180:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=320:180:-1:-1,'
          f'tile={cols}x{rows}', '-frames:v', 1, out)
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    im = Image.open(out).convert('RGB')
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(str(rz.CORE / 'remotion/public/fonts/IBMPlexMono-Bold.ttf'), 16)
    for k in range(n):
        t = k * 20
        x, y = (k % cols) * 320 + 6, (k // cols) * 180 + 6
        d.rectangle((x - 2, y - 2, x + 78, y + 18), fill=(0, 0, 0))
        d.text((x, y), f'{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}', font=fnt, fill=(255, 255, 255))
    im.save(out, quality=88)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('add')
    p.add_argument('episode')
    p.add_argument('--id', required=True)
    p.add_argument('--url', required=True)
    p.add_argument('--license', required=True)
    p.add_argument('--credit', required=True, help='ghi công (mô tả video, hồ sơ nội bộ; không in trên hình, luật cứng 14), vd NASA')
    p.add_argument('--archive', required=True, help='kho lưu trữ, vd NASA JSC / archive.org')
    p.add_argument('--year', type=int, required=True)
    p.add_argument('--title', required=True)
    p.add_argument('--kind', default='video', choices=['video', 'image', 'doc', 'audio'])
    p.add_argument('--death-audio', action='store_true')
    sub.add_parser('probe').add_argument('episode')
    sub.add_parser('refetch').add_argument('episode')
    p = sub.add_parser('preview')
    p.add_argument('episode')
    p.add_argument('id')
    a = ap.parse_args()
    globals()[f'cmd_{a.cmd}'](a)


if __name__ == '__main__':
    main()
