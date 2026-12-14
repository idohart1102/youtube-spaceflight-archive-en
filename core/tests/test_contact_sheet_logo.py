"""Ảnh ghép có logo R như bản render (sổ lỗi 70): GPT soi ảnh ghép đánh trượt cảnh vì "thiếu logo" khi contact_sheet.py không vẽ.

  .venv/bin/python core/tests/test_contact_sheet_logo.py [<thư mục thử>]

Tập giả trong thư mục thử (không đụng episodes/ thật): E902 logo bật (cảnh ảnh + cảnh clip), E903 status.yaml logo: false,
E001 (trước E002, không logo). Ca: (1) ô logo của bộ áo đọc từ skins.ts đúng thông số LogoBug; (2) E902: mọi ô có logo đúng chỗ,
khớp bản tham chiếu (dán logo lên khung 1920x1080 như LogoBug rồi thu nhỏ); ngoài ô logo không đổi; (3) E903 và E001 không logo.
Ảnh ghép thử: <thư mục thử>/root/episodes/E902_test/qa/sheet/page_01.jpg.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-sheetlogo-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import rz, contact_sheet as cs  # noqa: E402,E401
cs.preflight = lambda ep: []  # test logo: tập giả không chạy timeline/plan_lint/prep_assets (cổng ở test_sheet_preflight)

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
BG = (30, 60, 90)


def mk(code, **st):
    ep = rz.EPISODES / f'{code}_test'
    pub = ep / 'build' / 'public'
    (pub / 'clips').mkdir(parents=True)
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '4c', 'skin': 'raumzeugen', **st})
    (ep / 'log.md').write_text('')
    Image.new('RGB', (1920, 1080), BG).save(pub / 'still.png')
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x1e3c5a:s=1920x1080:d=3:r=25',
                    '-pix_fmt', 'yuv420p', str(pub / 'clips' / 'c1.mp4')], check=True)
    rz.save_json(pub / 'clips' / 'c1.json', {'hash': 'thu'})  # như prep_assets đã cắt (sổ lỗi 79: ảnh ghép đòi dấu cắt)
    scenes = [{'id': 's001', 'ch': 'c1', 'start': 0.0, 'end': 4.0, 'kind': 'still', 'src': 'still.png'},
              {'id': 's002', 'ch': 'c1', 'start': 4.0, 'end': 7.0, 'kind': 'clip', 'src': 'clips/c1.mp4'}]
    rz.save_json(ep / 'build' / 'episode.json', {'skin': 'raumzeugen', 'scenes': scenes, 'endscreen': {'start': 100.0}})
    rz.save_json(ep / 'build' / 'timeline.json', {'scenes_ctx': [{'id': s['id'], 'line': 'Testzeile.', 'year': 1962} for s in scenes]})
    rz.save_json(ep / 'build' / 'cuts.json', [{'id': 's002', 'src': 'c1', 'in': 0, 'dur': 3.0, 'speed': 1}])
    for f in ('footage.yaml', 'images.yaml'):
        (ep / f).write_text('{}\n')
    return ep


def run(ep):
    argv = sys.argv
    sys.argv = ['contact_sheet.py', str(ep)]
    try:
        cs.main()
    finally:
        sys.argv = argv
    return np.asarray(Image.open(ep / 'qa' / 'sheet' / 'page_01.jpg').convert('RGB')).astype(float)


def tile(page, row, k):
    y, x = 8 + row * (cs.TH + 14), cs.LEFT + k * (cs.TW + 8)
    return page[y:y + cs.TH, x:x + cs.TW]


# bản tham chiếu: khung 1920x1080 nền BG, dán logo như LogoBug (right/top/size/opacity của bộ áo), thu nhỏ về cỡ ô
cfg = cs.skin_logo('raumzeugen')
check('1 ô logo bộ áo = LogoBug (88, right 52, top 44, đậm 0,80, ảnh 3 màu)',
      (cfg['src'], cfg['size'], cfg['right'], cfg['top'], cfg['opacity'])
      == ('brand/raumzeugen-r-bug-color-256.png', 88, 52, 44, 0.8), str(cfg))
full = Image.new('RGB', (1920, 1080), BG)
lg = Image.open(REPO / 'core/remotion/public' / cfg['src']).convert('RGBA').resize((88, 88), Image.LANCZOS)
lg.putalpha(lg.getchannel('A').point(lambda v: round(v * 0.8)))
full.paste(lg, (1920 - 52 - 88, 44), lg)  # bản tham chiếu độc lập: dán lên khung đầy đủ rồi thu nhỏ cả khung
ref = np.asarray(full.resize((cs.TW, cs.TH), Image.LANCZOS)).astype(float)
k = cs.TW / 1920
bx0, by0 = int((1920 - 52 - 88) * k) - 2, int(44 * k) - 2
bx1, by1 = int((1920 - 52) * k) + 3, int((44 + 88) * k) + 3
mask = np.zeros((cs.TH, cs.TW), bool)
mask[by0:by1, bx0:bx1] = True
bgv = np.array(BG, float)

p = run(mk('E902'))
for row, name, n in ((0, 'ảnh', 1), (1, 'clip', 3)):
    for kk in range(n):
        t = tile(p, row, kk)
        logo_d = np.abs(t[mask] - bgv).mean()
        ref_d = np.abs(t[mask] - ref[mask]).mean()
        out_d = np.abs(t[~mask] - bgv).mean()
        check(f'2 E902 cảnh {name} ô {kk + 1}: có logo góc phải trên, khớp tham chiếu, ngoài ô logo không đổi',
              logo_d > 12 and ref_d < 6 and out_d < 4, f'lệch nền {logo_d:.1f}, lệch tham chiếu {ref_d:.1f}, ngoài {out_d:.1f}')

for code, st, why in (('E903', {'logo': False}, 'status.yaml logo: false'), ('E001', {}, 'E001 trước E002')):
    t = tile(run(mk(code, **st)), 0, 0)
    check(f'3 {code} ({why}): không logo', np.abs(t[mask] - bgv).mean() < 4, f'{np.abs(t[mask] - bgv).mean():.1f}')

print(f'\n{len(OK)} ĐẠT, {len(BAD)} TRƯỢT · ảnh ghép thử: {rz.EPISODES / "E902_test/qa/sheet/page_01.jpg"}')
sys.exit(1 if BAD else 0)
