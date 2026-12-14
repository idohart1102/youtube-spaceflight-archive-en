"""Kiểm thử thứ tự lớp PNG trong minh họa (role bg → illus.under, dưới SVG) và lớp phủ đồng bộ màu + hạt (unify) của luật sa bàn
(Sếp chốt 2026-12-06; MrBeast giao 2026-12-06). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_unify.py [<thư mục thử>] [--no-render]

Ca:
 1. strip_optin: dòng [optin] và file [optin:file] không vào băm bộ mẫu; render.code_sha và sigs.code_sha_at(HEAD) khớp nhau
    khi cây làm việc sạch ở core/remotion/src.
 2. Mọi dòng [optin] trong bộ mẫu là dạng "không dữ liệu thì không vẽ" (import, kiểu, `? … : null`, `(x ?? []).map`).
 3. timeline.unify_cfg: E003/E004 mặc định tắt; E005+ lấy config; status/edl ghi đè, false = tắt.
 4. render.plan_chunks: tập không bật gì giữ nguyên băm cũ; bật unify chỉ đổi băm cảnh sa bàn/minh họa (cảnh tư liệu giữ);
    cảnh có illus.under đổi băm và băm cả ảnh nền.
 5. (Remotion thật, bỏ bằng --no-render) lớp role bg nằm dưới SVG, lớp không khai role nằm trên như cũ; unify đổi màu khung
    sa bàn; cảnh khai unify: false giống hệt không phủ.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
args = [a for a in sys.argv[1:] if not a.startswith('--')]
NO_RENDER = '--no-render' in sys.argv
SCR = (Path(args[0]) if args else Path(tempfile.mkdtemp(prefix='rz-unify-'))).resolve()
SCR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import render  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402
import timeline  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


# 1. strip_optin
src = b'a\nb // [optin] x\nc\n'
check('1a dòng [optin] bị bỏ', render.strip_optin('x.tsx', src) == b'a\nc\n')
check('1b file [optin:file] bị bỏ cả file', render.strip_optin('x.tsx', b'// [optin:file] y\nz\n') == b'')
check('1c file không phải ts/tsx giữ nguyên', render.strip_optin('x.mjs', src) == src)
dirty = subprocess.run(['git', '-C', str(REPO), 'status', '--porcelain', 'core/remotion/src', 'core/remotion/render_chunks.mjs'],
                       capture_output=True, text=True).stdout.strip()
if not dirty:
    check('1d render.code_sha(neutral) = sigs.code_sha_at(HEAD)', render.code_sha(neutral=True) == sigs.code_sha_at('HEAD'))
else:
    print('BỎ QUA 1d (core/remotion/src đang sửa dở, chưa commit)')

# 2. dòng [optin] an toàn
SAFE = [r'^\s*import .* // \[optin\]', r'^\s*export type \w+ = \{.*\}; // \[optin\]', r'^\s*\w+\?: .*; // \[optin\]',
        r'\? <[A-Z]\w* .*/> : null /\* \[optin\]', r'\(\w+(\.\w+)? \?\? \[\]\)\.map\(',
        r'^\s*// \[optin\]',  # dòng chú giải
        r'^\s*Object\.assign\(SKINS, EXTRA_SKINS\); // \[optin\]',  # skins.extra.ts: không đổi dòng nào của raumzeugen khi strip_optin
        r'\bep\.cards59 \?|^\s*if \(ep\.cards59\) \{']  # v5.9 (từ E008): chỉ chạy khi episode.json có cờ cards59, tập cũ không đổi
bad = []
for f in sorted((REPO / 'core' / 'remotion' / 'src').rglob('*.ts*')):
    lines = f.read_text(encoding='utf-8').splitlines()
    if lines and '[optin:file]' in lines[0]:
        continue
    for ln in lines:
        if '[optin]' in ln and not any(re.search(p, ln) for p in SAFE):
            bad.append(f'{f.name}: {ln.strip()[:90]}')
check('2 mọi dòng [optin] là dạng không dữ liệu thì không vẽ', not bad, bad)

# 3. unify_cfg
K = rz.CFG['sabaan_assets']


def fake_ep(code, status=None):
    ep = SCR / 'episodes' / code
    ep.mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', status or {})
    return ep


check('3a E003 mặc định tắt', timeline.unify_cfg(fake_ep('E003_x'), {}) is None)
check('3b E004 mặc định tắt', timeline.unify_cfg(fake_ep('E004_x'), {}) is None)
check('3c E005 lấy config', timeline.unify_cfg(fake_ep('E005_x'), {}) == K['unify'])
check('3d edl false = tắt (E005)', timeline.unify_cfg(fake_ep('E005_x'), {'unify': False}) is None)
check('3e status bật cho E004 (ghi đè từng khóa)',
      timeline.unify_cfg(fake_ep('E004_y', {'unify': {'grain': 0.03}}), {}) == {**K['unify'], 'grain': 0.03})
check('3f edl thắng status', timeline.unify_cfg(fake_ep('E005_z', {'unify': {'grain': 0.03}}), {'unify': False}) is None)

# 4. băm cảnh
ep = fake_ep('E905_unify')
pub = ep / 'build' / 'public' / 'img'
pub.mkdir(parents=True, exist_ok=True)
Image.new('RGBA', (1920, 1080), (200, 30, 30, 255)).save(pub / 'bg.png')
Image.new('RGBA', (400, 400), (30, 30, 220, 255)).save(pub / 'subj.png')
Image.new('RGB', (64, 36), (90, 90, 90)).save(pub / 'still.png')


def epi(unify=None, under=False, scene_unify=None):
    il = {'method': 'b', 'items': [],
          'camera': {}, 'layers': [{'src': 'img/subj.png', 'x': 0.5, 'y': 0.5, 'w': 0.25}]}
    if under:
        il['under'] = [{'src': 'img/bg.png', 'x': 0.5, 'y': 0.5, 'w': 1.0}]
    else:
        il['layers'] = il['layers'] + [{'src': 'img/bg.png', 'x': 0.5, 'y': 0.5, 'w': 1.0}]
    s2 = {'id': 's2', 'ch': 'ch01', 'start': 1.0, 'end': 2.0, 'kind': 'illus', 'illus': il}
    if scene_unify is not None:
        s2['unify'] = scene_unify
    e = {'episode': 'E905', 'skin': 'raumzeugen', 'fps': 30, 'width': 1920, 'height': 1080, 'duration': 3.0,
         'scenes': [{'id': 's1', 'ch': 'ch01', 'start': 0.0, 'end': 1.0, 'kind': 'still', 'src': 'img/still.png', 'motion': 'none'}, s2,
                    {'id': 's3', 'ch': 'ch01', 'start': 2.0, 'end': 3.0, 'kind': 'still', 'src': 'img/still.png', 'motion': 'none'}],
         'chapters': [], 'otons': [], 'cards': [], 'quotes': [], 'sources': None, 'endscreen': {'start': 3.0}, 'grain': 0.0, 'logo': None}
    if unify:
        e['unify'] = unify
    return e


def hashes(e):
    ch, _ = render.plan_chunks(ep, e, 'final')
    return {c['id']: c['hash'] for c in ch}


h0 = hashes(epi())
code, full = render.code_sha(neutral=True), render.code_sha()
old = {}
for s in epi()['scenes']:  # công thức băm trước luật sa bàn (không có phần chọn bật)
    f0, f1 = round(s['start'] * render.FPS), round(s['end'] * render.FPS) - 1
    assets = [s.get('src')] + [l['src'] for l in (s.get('illus') or {}).get('layers', [])]
    ash = [rz.file_sha(ep / 'build' / 'public' / x) for x in assets if x]
    old[s['id']] = rz.sha(render.rel(s, f0), render.rel({'ch': [], 'cards': [], 'otons': [], 'quotes': [], 'src': None, 'end': None}, f0),
                          ash, code, 'raumzeugen', 0.0, rz.CFG['render']['final'], f1 - f0)
check('4a không bật gì: băm cảnh = công thức cũ', h0 == old, (h0, old))
hu = hashes(epi(unify=K['unify']))
check('4b bật unify: chỉ cảnh minh họa đổi băm', hu['s1'] == h0['s1'] and hu['s3'] == h0['s3'] and hu['s2'] != h0['s2'], hu)
hb = hashes(epi(under=True))
check('4c illus.under: cảnh đổi băm, cảnh khác giữ', hb['s2'] != h0['s2'] and hb['s1'] == h0['s1'], hb)
Image.new('RGBA', (1920, 1080), (190, 30, 30, 255)).save(pub / 'bg.png')
check('4d đổi ảnh nền under thì băm đổi', hashes(epi(under=True))['s2'] != hb['s2'])
Image.new('RGBA', (1920, 1080), (200, 30, 30, 255)).save(pub / 'bg.png')

# 5. Remotion thật
NM = REPO / 'core' / 'remotion' / 'node_modules'
if NO_RENDER or not NM.exists():
    print('BỎ QUA 5 (--no-render hoặc thiếu core/remotion/node_modules)')
else:
    os.symlink(rz.CORE / 'remotion' / 'public' / 'fonts', ep / 'build' / 'public' / 'fonts') if not (ep / 'build' / 'public' / 'fonts').exists() else None
    cases = {'old': epi(), 'under': epi(under=True), 'unify': epi(under=True, unify=K['unify']),
             'off': epi(under=True, unify=K['unify'], scene_unify=False)}
    px = {}
    for name, e in cases.items():
        pf = SCR / f'props-{name}.json'
        pf.write_text(json.dumps(e), encoding='utf-8')
        out = SCR / f'still-{name}.jpg'
        job = SCR / f'job-{name}.json'
        job.write_text(json.dumps({'comp': 'Episode', 'stills': [{'frame': 45, 'out': str(out)}], 'publicDir': str(ep / 'build' / 'public'),
                                   'propsFile': str(pf), 'opts': {}}), encoding='utf-8')
        r = subprocess.run(['node', str(rz.CORE / 'remotion' / 'render_chunks.mjs'), str(job)], cwd=rz.CORE / 'remotion',
                           capture_output=True, text=True)
        if not out.exists():
            check(f'5 render {name}', False, r.stderr[-400:])
            continue
        im = Image.open(out).convert('RGB')
        W, H = im.size
        px[name] = (im, im.getpixel((W // 2, H // 2)), im.getpixel((W * 1500 // 1920, H * 900 // 1080)))
    if len(px) == 4:
        blue = lambda p: p[2] > 150 and p[0] < 100  # noqa: E731
        red = lambda p: p[0] > 150 and p[2] < 100  # noqa: E731
        check('5a không role (cũ): ảnh nền vẽ TRÊN chủ thể (giữa khung đỏ)', red(px['old'][1]), px['old'][1])
        check('5b role bg: ảnh nền DƯỚI chủ thể (giữa khung xanh, ngoài khung đỏ)', blue(px['under'][1]) and red(px['under'][2]),
              (px['under'][1], px['under'][2]))
        diff = max(abs(a - b) for a, b in zip(px['unify'][2], px['under'][2]))
        check('5c unify đổi màu khung sa bàn', diff >= 4, (px['unify'][2], px['under'][2]))
        from PIL import ImageChops  # noqa: PLC0415
        bbox = ImageChops.difference(px['off'][0], px['under'][0]).getbbox()
        check('5d cảnh unify: false giống hệt không phủ', bbox is None, bbox)

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {", ".join(BAD)}' if BAD else ''))
print(json.dumps({'scratch': str(SCR)}))
sys.exit(1 if BAD else 0)
