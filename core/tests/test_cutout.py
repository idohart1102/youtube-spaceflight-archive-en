"""Kiểm thử khô check_cutout.py (LUẬT DỰNG SA BÀN, Sếp chốt 2026-12-06). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_cutout.py [<thư mục thử>]

Ca: (1) mép mềm sạch ĐẠT; (2) viền trắng 2 px TRƯỢT (halo); (3) viền tối TRƯỢT; (4) mép nhị phân TRƯỢT (răng cưa);
(5) ảnh không alpha TRƯỢT ở chế độ file, bỏ qua (nền đặc) ở chế độ tập; (6) chủ thể trắng (bộ đồ phi hành gia) mép sạch
không bị báo halo nhầm; (7) soften sửa được viền trắng và mép cứng; (8) check_episode giải tên như prep_assets và ghi qa/cutout.json,
chặn từ sabaan_assets.from; (9) lib-add: đòi nguồn + giấy phép, chặn 9router cho tàu có tên, chặn asset chưa ĐẠT, ghi index.yaml;
(10) plan_lint: sa bàn minh họa có chiều sâu không có lớp PNG là lỗi từ tập 'from', cảnh báo trước đó.
"""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-cutout-'))).resolve()
SCR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
os.environ['RZ_ASSET_LIB'] = str(SCR / 'lib')
import check_cutout as cc  # noqa: E402
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


def disc(path, fill=(70, 90, 120), ring=None, ring_w=2, hard=False, size=320, r=110, alpha=True):
    """Đĩa tròn trên nền trong. Mép khử răng cưa (vẽ 4x rồi thu nhỏ) trừ khi hard. ring: màu viền ngoài (giả halo)."""
    S = 1 if hard else 4
    im = Image.new('RGBA', (size * S, size * S), (255, 255, 255, 0) if alpha else (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    c = size * S / 2
    if ring:
        R = (r + ring_w) * S
        d.ellipse([c - R, c - R, c + R, c + R], fill=ring + (255,))
    d.ellipse([c - r * S, c - r * S, c + r * S, c + r * S], fill=fill + (255,))
    if S > 1:
        im = im.resize((size, size), Image.LANCZOS)
    if not alpha:
        im = im.convert('RGB')
    im.save(path)
    return Path(path)


# 1-6: đo
clean = disc(SCR / 'clean.png')
r = cc.check_file(clean)
check('1 mép mềm sạch ĐẠT', r['verdict'] == 'ĐẠT', r)
white = disc(SCR / 'white-halo.png', ring=(250, 250, 250), ring_w=2)
r = cc.check_file(white)
check('2 viền trắng TRƯỢT', r['verdict'] == 'TRƯỢT' and any('viền sáng' in e for e in r['errors']), r)
dark = disc(SCR / 'dark-halo.png', fill=(200, 200, 190), ring=(10, 10, 10), ring_w=2)
r = cc.check_file(dark)
check('3 viền tối TRƯỢT', r['verdict'] == 'TRƯỢT' and any('viền tối' in e for e in r['errors']), r)
hard = disc(SCR / 'hard.png', hard=True)
r = cc.check_file(hard)
check('4 mép nhị phân TRƯỢT răng cưa', r['verdict'] == 'TRƯỢT' and any('răng cưa' in e for e in r['errors']), r)
opaque = disc(SCR / 'opaque.png', alpha=False)
r = cc.check_file(opaque)
check('5a không alpha TRƯỢT (file)', r['verdict'] == 'TRƯỢT' and 'nền trong' in r['errors'][0], r)
r = cc.check_file(opaque, need_alpha=False)
check('5b không alpha = nền đặc (tập)', r['verdict'] == 'NỀN ĐẶC' and not r['errors'], r)
suit = disc(SCR / 'white-suit.png', fill=(240, 240, 236))
r = cc.check_file(suit)
check('6 chủ thể trắng mép sạch không báo nhầm', r['verdict'] == 'ĐẠT', r)

# 7: làm mềm
for src in (white, hard):
    b, a = cc.soften_file(src, SCR / f'{src.stem}-soft.png')
    check(f'7 soften {src.stem}: TRƯỢT → ĐẠT', b['verdict'] == 'TRƯỢT' and a['verdict'] == 'ĐẠT', (b['metrics'], a['metrics']))

# 8: theo tập (tập giả E905 > from, E904 < from nếu from = 5)
frm = int(rz.CFG['sabaan_assets']['from'])
check('8a config sabaan_assets.from = 5 (E005 trở đi)', frm == 5, frm)
for code, block in (('E905_test-cutout', True), ('E004_test-cutout', False)):
    ep = SCR / 'episodes' / code
    (ep / 'media' / 'img').mkdir(parents=True, exist_ok=True)
    shutil.copy(white, ep / 'media' / 'img' / 'ai01.png')
    shutil.copy(clean, ep / 'media' / 'img' / 'cut01.png')
    shutil.copy(opaque, ep / 'media' / 'img' / 'bg01.png')
    rz.save_yaml(ep / 'images.yaml', {'ai01': {'kind': 'sabaan', 'prompt': 'Erde'}, 'bg01': {'kind': 'illustration', 'prompt': 'Himmel'}})
    rz.save_yaml(ep / 'footage.yaml', {'cut01': {'file': 'media/img/cut01.png', 'license': 'PD (NASA)', 'cutout': True}})
    rz.save_json(ep / 'edl.json', {'scenes': [
        {'id': 's1', 'kind': 'sabaan', 'sabaan': {'items': [{'img': 'ai01', 'at': 'ch01_1:x'}]}},
        {'id': 's2', 'kind': 'illus', 'illus': {'method': 'b', 'layers': [{'img': 'bg01', 'depth': 0}, {'img': 'cut01', 'depth': 1}]}}]})
    res = cc.check_episode(ep)
    names = {x['name']: x['verdict'] for x in res['rows']}
    check(f'8b {code}: giải tên images/footage, nền đặc bỏ qua',
          names == {'ai01': 'TRƯỢT', 'cut01': 'ĐẠT', 'bg01': 'NỀN ĐẶC'}, names)
    check(f'8c {code}: qa/cutout.json', (ep / 'qa' / 'cutout.json').exists())
    check(f'8d {code}: chặn = {block}', cc.blocking(ep) is block)
    if block:
        res = cc.check_episode(ep, soften=True)
        check('8e --soften sửa tại chỗ + ghi log.md', not res['errors'] and 'check_cutout --soften' in (ep / 'log.md').read_text(encoding='utf-8'),
              res['errors'])

# 9: kho asset chung
def must_fail(fn):
    try:
        fn()
    except SystemExit:
        return True
    return False


check('9a thiếu nguồn/giấy phép bị chặn', must_fail(lambda: cc.lib_add(clean, 'x1', 'Erde', 'a', '', '')))
check('9b 9router cho tàu có tên thiếu ref/soi bị chặn',
      must_fail(lambda: cc.lib_add(clean, 'x2', 'Saturn V', 'c', '9router', 'eigene KI-Grafik', prompt='p', model='m', named=True)))
check('9b2 9router vật có tên có ref + soi ĐẠT thì qua',
      not must_fail(lambda: cc.lib_add(clean, 'x2b', 'Saturn V', 'c', '9router', 'eigene KI-Grafik', prompt='p', model='m', named=True,
                                       refs='NASA S-IC Zeichnung', review_ok=True)))
check('9c 9router thiếu prompt/model bị chặn', must_fail(lambda: cc.lib_add(clean, 'x3', 'Wolken', 'c', '9router', 'eigene')))
check('9d asset chưa ĐẠT bị chặn', must_fail(lambda: cc.lib_add(white, 'x4', 'Erde', 'a', 'NASA AS17-148-22727', 'PD (NASA)')))
dst = cc.lib_add(clean, 'mond-seitlich', 'Mond, seitlich', 'a', 'NASA AS08-14-2383', 'PD (NASA)', edit='bearbeitet: freigestellt',
                 episode='E905')
idx = rz.load_yaml(SCR / 'lib' / 'index.yaml')
row = idx.get('mond-seitlich') or {}
check('9e vào kho + index.yaml có nguồn, giấy phép, bearbeitet, real_footage',
      dst.exists() and row.get('license') == 'PD (NASA)' and row.get('real_footage') is True and 'bearbeitet' in row.get('edit', ''), row)
check('9e2 index.yaml ghi origin real_cutout, không tool (sổ lỗi 80)', row.get('origin') == 'real_cutout' and 'tool' not in row, row)
cc.lib_add(clean, 'wolken-c', 'Wolken', 'c', '9router', 'eigene', prompt='p', model='m1', episode='E905')
row = (rz.load_yaml(SCR / 'lib' / 'index.yaml') or {}).get('wolken-c') or {}
check('9e3 asset 9router: origin ai + tool 9router/<model>', row.get('origin') == 'ai' and row.get('tool') == '9router/m1', row)
check('9f không ghi đè id đã có', must_fail(lambda: cc.lib_add(clean, 'mond-seitlich', 'x', 'a', 's', 'l')))

# 10: plan_lint sa bàn không có PNG (tập cũ E004-E010) & luật CẤM SVG từ E011+
import plan_lint  # noqa: E402
for code, want_err in (('E005_x', True), ('E004_x', False)):
    E, W = [], []
    scenes = [{'id': 'd1', 'kind': 'illus', 'start': 30.0, 'end': 40.0, 'illus': {'method': 'a', 'layers': []}},
              {'id': 'd2', 'kind': 'illus', 'start': 40.0, 'end': 48.0, 'illus': {'method': 'b', 'layers': [{'src': 'img/cut01.png'}]}},
              {'id': 'd3', 'kind': 'illus', 'start': 48.0, 'end': 56.0, 'illus': {'method': 'a', 'layers': []}}]
    ctx = {'d1': {'depth': True}, 'd2': {'depth': True}, 'd3': {}}
    plan_lint.sabaan_asset_checks(Path(code), scenes, ctx, E, W)
    hit = [x for x in (E if want_err else W) if 'd1' in x]
    check(f'10 {code}: sa bàn không PNG → {"lỗi" if want_err else "cảnh báo"}, cảnh có PNG/không chiều sâu không báo',
          len(hit) == 1 and not [x for x in E + W if 'd2' in x or 'd3' in x], (E, W))

E11, W11 = [], []
scenes11 = [{'id': 'd1', 'kind': 'illus', 'start': 30.0, 'end': 40.0, 'illus': {'method': 'a', 'layers': []}},
            {'id': 'd2', 'kind': 'illus', 'start': 40.0, 'end': 48.0, 'illus': {'method': 'b', 'layers': [{'src': 'img/cut01.png'}]}},
            {'id': 'd3', 'kind': 'illus', 'start': 48.0, 'end': 56.0, 'illus': {'method': 'a', 'under': [{'src': 'img/bg01.png'}], 'layers': []}}]
plan_lint.sabaan_asset_checks(Path('E011_x'), scenes11, {'d1': {'depth': True}, 'd2': {'depth': True}, 'd3': {}}, E11, W11)
check('10b E011+: chặn mọi cảnh illus method=a / thiếu chủ thể PNG (không tính under), d2 đạt',
      any('d1' in x for x in E11) and any('d3' in x for x in E11) and not any('d2' in x for x in E11 + W11), (E11, W11))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {", ".join(BAD)}' if BAD else ''))
print(json.dumps({'scratch': str(SCR)}))
sys.exit(1 if BAD else 0)
