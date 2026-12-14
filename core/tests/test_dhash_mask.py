"""Kiểm thử mặt nạ vùng tĩnh khi so dHash (checks.static_pairs; E005 F01/F03/F04 camera gắn cố định bị báo 67 cặp lặp giả).
Dựng video tổng hợp bằng ffmpeg trong thư mục thử, không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_dhash_mask.py [<thư mục thử>]

Nguồn "cố định": 90% khung là khung tĩnh (nền tối, khối sáng như khung cửa sổ LM), 10% là cửa sổ động (mẫu "life" ngẫu nhiên, thay
cho mặt đất). Nội dung cửa sổ: 0-10 s mẫu A, 10-20 s mẫu B, 20-30 s lại đúng mẫu A, 30-40 s mẫu C.
Ca: (1) so cả khung (luật cũ) báo trùng giả giữa đoạn A và đoạn B; (2) có mặt nạ: A với B, A với C không báo; (3) A với bản lặp
đúng của A (cùng "mặt đất") vẫn báo; (4) nguồn bình thường (mandelbrot, cả khung động): không có mặt nạ, kết quả y như cũ, lặp thật vẫn báo;
(5) khóa cache cũ v2|... giữ nguyên; lần chạy thứ hai dùng cache.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-mask-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import checks  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def ff(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *map(str, a)], check=True)


shutil.rmtree(SCR / 'ep', ignore_errors=True)
ep = SCR / 'ep'
raw = ep / 'media' / 'raw'
raw.mkdir(parents=True)
tmp = SCR / 'parts'
shutil.rmtree(tmp, ignore_errors=True)
tmp.mkdir()


def life(seed, w, h, out):
    ff('-f', 'lavfi', '-i', f'life=s={w // 4}x{h // 4}:mold=0:r=25:ratio=0.5:seed={seed}:death_color=#202020:life_color=#e0e0e0',
       '-vf', f'scale={w}:{h}:flags=neighbor,format=yuv420p', '-t', 10, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 18, out)


def fixed(seed, out):
    """Khung tĩnh 1280x720 kiểu cửa sổ LM, cửa sổ động 128 px bên phải chạy mẫu life."""
    life(seed, 128, 720, tmp / f'win{seed}.mp4')
    ff('-f', 'lavfi', '-i', 'color=c=0x2a2a30:s=1280x720:r=25:d=10', '-i', tmp / f'win{seed}.mp4', '-filter_complex',
       '[0]drawbox=x=90:y=80:w=520:h=330:c=0xd8d8d8:t=fill,drawbox=x=680:y=380:w=330:h=250:c=0x8a8a8a:t=fill,'
       'drawbox=x=0:y=0:w=60:h=720:c=black:t=fill,drawbox=x=1220:y=0:w=60:h=720:c=black:t=fill[bg];[bg][1]overlay=x=1080:y=0',
       '-t', 10, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 18, out)


def concat(parts, out):
    lst = tmp / (out.stem + '.txt')
    lst.write_text(''.join(f"file '{p}'\n" for p in parts))
    ff('-f', 'concat', '-safe', 0, '-i', lst, '-c', 'copy', out)


for sd in (1, 2, 3):
    fixed(sd, tmp / f'fix{sd}.mp4')
concat([tmp / 'fix1.mp4', tmp / 'fix2.mp4', tmp / 'fix1.mp4', tmp / 'fix3.mp4'], raw / 'fixed.mp4')
ff('-f', 'lavfi', '-i', 'mandelbrot=s=640x360:r=25', '-vf', 'format=yuv420p', '-t', 20, '-c:v', 'libx264', '-preset', 'veryfast',
   '-crf', 18, tmp / 'mandel.mp4')  # nguồn bình thường: cả khung đổi theo thời gian (mandelbrot phóng dần)
ff('-i', tmp / 'mandel.mp4', '-t', 10, '-c', 'copy', tmp / 'full4.mp4')
ff('-ss', 10, '-i', tmp / 'mandel.mp4', '-t', 10, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 18, tmp / 'full5.mp4')
concat([tmp / 'full4.mp4', tmp / 'full5.mp4', tmp / 'full4.mp4'], raw / 'normal.mp4')

foot = {'F01': {'file': 'media/raw/fixed.mp4'}, 'F02': {'file': 'media/raw/normal.mp4'}}
# xen cảnh nguồn khác giữa các cảnh cùng nguồn để không bị coi là "cắt nối liền nhau"
cuts = [{'id': 'a', 'src': 'F01', 'in': 2.0, 'dur': 3}, {'id': 'n1', 'src': 'F02', 'in': 2.0, 'dur': 3},
        {'id': 'b', 'src': 'F01', 'in': 12.0, 'dur': 3}, {'id': 'n2', 'src': 'F02', 'in': 12.0, 'dur': 3},
        {'id': 'c', 'src': 'F01', 'in': 22.0, 'dur': 3}, {'id': 'n3', 'src': 'F02', 'in': 22.0, 'dur': 3},
        {'id': 'd', 'src': 'F01', 'in': 32.0, 'dur': 3}]

h = checks.dhashes(ep, cuts, foot)
old = {tuple(sorted(x[:2])) for x in checks.copies(cuts, dict(h), same_src=True)}
new = {tuple(sorted(x[:2])) for x in checks.copies(cuts, h, same_src=True)}
print('  so cả khung:', sorted(old), '| có mặt nạ:', sorted(new))
check('1 so cả khung (luật cũ) báo trùng giả giữa hai đoạn khác nhau của nguồn khung tĩnh lớn', ('a', 'b') in old and ('a', 'd') in old,
      str(sorted(old)))
check('2 có mặt nạ: đoạn khác nhau (A-B, A-C, B-C) không còn báo trùng',
      not {('a', 'b'), ('a', 'd'), ('b', 'c'), ('b', 'd'), ('c', 'd')} & new, str(sorted(new)))
check('3 lặp thật cùng "mặt đất" (A ở 2 s và A ở 22 s) vẫn báo trùng', ('a', 'c') in new, str(sorted(new)))
check('3b cặp A-B được so trên vùng động (có mặt nạ cặp, vùng tĩnh ≥ 30%)', frozenset(('a', 'b')) in h.pairs)
check('4 nguồn bình thường (cả khung động): không cặp nào dùng mặt nạ, kết quả như luật cũ, lặp thật n1-n3 vẫn báo',
      not any(k & {'n1', 'n2', 'n3'} for k in h.pairs) and ('n1', 'n3') in new and ('n1', 'n2') not in new
      and {p for p in old if p[0].startswith('n')} == {p for p in new if p[0].startswith('n')}, f'{sorted(old)} {sorted(new)}')
cache = rz.load_json(ep / 'media' / '.dhash.json', {})
size = (raw / 'fixed.mp4').stat().st_size
check('5 khóa cache cũ v2|nguồn|cỡ|in|dur giữ nguyên', f'v2|F01|{size}|2.00|3.00' in cache and any(k.startswith('dyn2|') for k in cache))
calls = []
orig = checks._dhash_frames
checks._dhash_frames = lambda *a, **k: calls.append(a) or orig(*a, **k)
h2 = checks.dhashes(ep, cuts, foot)
checks._dhash_frames = orig
check('5b lần chạy thứ hai dùng cache, kết quả giống hệt', not calls
      and {tuple(sorted(x[:2])) for x in checks.copies(cuts, h2, same_src=True)} == new, f'{len(calls)} lần băm lại')
check('6 copies nhận dict thường (không mặt nạ) như cũ', {tuple(sorted(x[:2])) for x in checks.copies(cuts, dict(h2), same_src=True)} == old)

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
