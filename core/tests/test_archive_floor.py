"""Kiểm thử khô: sàn tư liệu thật cộng cả ảnh chụp / trang tài liệu gốc có chuyển động camera (Sếp chốt 2026-12-06, mọi tập
đang làm và về sau). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_archive_floor.py [<thư mục thử>]

Ca: (1) ảnh gốc footage.yaml kind image, motion mặc định: cộng; (2) doc gốc: cộng; (3) motion "none": không; (4) đứng thay: không;
(5) images.yaml (9router/AI/cắt nền): không, kể cả khai archival: true; (6) cờ cutout/nasa3d/simulation/artwork ở footage.yaml:
không; (7) archival: false: không; (8) footage kind video/thiếu kind: không (không chắc thì không cộng); (9) sabaan/illus/ai/card:
không; (10) real_archive_seconds tách video và ảnh, cắt theo đoạn; (11) coverage: đoạn "đứng thay" chỉ có ảnh không cộng sàn,
"đúng" có ảnh cộng; (12) plan_lint đi qua rz.real_archive_seconds, không còn tự cộng riêng kind clip cho sàn, in video thuần riêng.
"""
import io
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-arcfloor-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


FOOT = {
    'F01': {'kind': 'video', 'year': 1973},
    'I01': {'kind': 'image', 'year': 1973},
    'I02': {'kind': 'doc', 'year': 1973},
    'I03': {'kind': 'image', 'year': 1973, 'cutout': True},
    'I04': {'kind': 'image', 'year': 1973, 'nasa3d': True},
    'I05': {'kind': 'image', 'year': 1973, 'simulation': True},
    'I06': {'kind': 'image', 'year': 1973, 'artwork': True},
    'I07': {'year': 1973},  # thiếu kind: footage.py mặc định video, không chắc là ảnh gốc
}
IMGS = {'ai01': {'kind': 'photoreal'}, 'cut-x': {'kind': 'sabaan'}}
P = rz.archive_still_problem
check('1 ảnh gốc image, motion mặc định (in): cộng', P({'kind': 'still', 'src': 'I01'}, FOOT, IMGS) == '')
check('1b ảnh gốc khai qua "img" (kiểu E005), motion left: cộng', P({'kind': 'still', 'img': 'I01', 'motion': 'left'}, FOOT, IMGS) == '')
check('2 trang tài liệu gốc (doc, máy đẩy chậm): cộng', P({'kind': 'doc', 'src': 'I02'}, FOOT, IMGS) == '')
check('2b ảnh khai still trỏ tài liệu kind doc: cộng', P({'kind': 'still', 'src': 'I02', 'motion': 'out'}, FOOT, IMGS) == '')
check('3 motion "none": không cộng', 'motion' in P({'kind': 'still', 'src': 'I01', 'motion': 'none'}, FOOT, IMGS))
check('4 đứng thay: không cộng', 'đứng thay' in P({'kind': 'still', 'src': 'I01', 'stand_in': 'khác năm'}, FOOT, IMGS))
check('4b doc đứng thay: không cộng', P({'kind': 'doc', 'src': 'I02', 'stand_in': True}, FOOT, IMGS) != '')
check('5 ảnh images.yaml (AI/9router): không cộng', 'images.yaml' in P({'kind': 'still', 'img': 'ai01'}, FOOT, IMGS))
check('5b images.yaml khai archival: true vẫn không cộng', P({'kind': 'still', 'img': 'cut-x', 'archival': True}, FOOT, IMGS) != '')
for k in ('I03', 'I04', 'I05', 'I06'):
    check(f'6 footage {k} ({[x for x in FOOT[k] if x not in ("kind", "year")][0]}): không cộng',
          P({'kind': 'still', 'src': k, 'archival': True}, FOOT, IMGS) != '')
check('6b cảnh khai simulation: không cộng', P({'kind': 'still', 'src': 'I01', 'simulation': True}, FOOT, IMGS) != '')
check('7 archival: false: không cộng', 'archival' in P({'kind': 'still', 'src': 'I01', 'archival': False}, FOOT, IMGS))
check('8 footage kind video làm ảnh tĩnh: không cộng', P({'kind': 'still', 'src': 'F01'}, FOOT, IMGS) != '')
check('8b footage thiếu kind: không cộng', P({'kind': 'still', 'src': 'I07'}, FOOT, IMGS) != '')
check('8c khóa không có ở đâu: không cộng', P({'kind': 'still', 'src': 'X99'}, FOOT, IMGS) != '')
check('9 sabaan / illus / ai / card / black: không cộng',
      all(P({'kind': k, 'src': 'I01'}, FOOT, IMGS) for k in ('sabaan', 'illus', 'ai', 'card', 'black')))

# (10) giây theo episode.json
scenes = [
    {'id': 'a', 'kind': 'clip', 'start': 0, 'end': 50},
    {'id': 'b', 'kind': 'still', 'start': 50, 'end': 60},    # ảnh gốc, cộng
    {'id': 'c', 'kind': 'sabaan', 'start': 60, 'end': 70},   # sa bàn từ ảnh thật: không
    {'id': 'd', 'kind': 'still', 'start': 70, 'end': 80},    # motion none: không
    {'id': 'e', 'kind': 'doc', 'start': 80, 'end': 90},      # tài liệu gốc, cộng
    {'id': 'f', 'kind': 'still', 'start': 90, 'end': 100},   # 9router: không
    {'id': 'g', 'kind': 'clip', 'start': 100, 'end': 130},   # quá mốc nội dung 120 một phần
]
plan = {'b': {'src': 'I01'}, 'c': {'sabaan': {'items': [{'img': 'I03'}]}}, 'd': {'src': 'I01', 'motion': 'none'},
        'e': {'src': 'I02'}, 'f': {'img': 'ai01'}, 'g': {'src': 'F01'}}
v, a = rz.real_archive_seconds(scenes, plan, FOOT, IMGS, 120)
check('10 cả nội dung: video 70 s, ảnh/tài liệu gốc 20 s (tư liệu thật 90/120 = 75%)', (v, a) == (70, 20), f'{v} {a}')
v, a = rz.real_archive_seconds(scenes, plan, FOOT, IMGS, 120, 55, 85)
check('10b đoạn 55-85: video 0, ảnh 5 + tài liệu 5', (v, a) == (0, 10), f'{v} {a}')

# (11) coverage dự kiến
shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'


def mk(code, foot):
    ep = rz.EPISODES / f'{code}_test'
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': code, 'step': '3-kich-ban', 'can_sep': False})
    rz.save_yaml(ep / 'footage.yaml', foot)
    (ep / 'log.md').write_text('')
    return ep


def quiet(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        r = fn(*a, **kw)
    return r, out.getvalue()


import coverage  # noqa: E402

ss = [(f'ch01_{i}', 'Das Wort ' * 20) for i in range(10)]


def floor_errs(rows):
    ep = mk(f'E9{len(list(rz.EPISODES.iterdir())) + 20}', FOOT)
    E, W = [], []
    _, out = quiet(coverage.v3_check, ep, ss, rows, E, W)
    return [x for x in E if 'tư liệu thật dự kiến' in x], out


# 6 đoạn video đúng + 2 đoạn ảnh gốc đúng + 2 minh họa = 80% tư liệu thật (video thuần 60%)
rows = {i: ({'kind': 'đúng', 'refs': 'F01 0:00-0:10'} if n < 6 else {'kind': 'đúng', 'refs': 'I01'} if n < 8
            else {'kind': 'minh họa', 'refs': 'a: sa bàn', 'note': 'sa bàn'}) for n, (i, _) in enumerate(ss)}
e, out = floor_errs(rows)
check('11 coverage: ảnh gốc "đúng" cộng sàn (80% đạt 75%), in riêng phần đoạn có video', e == [] and 'đoạn có video 60%' in out, f'{e} {out}')
# đổi 2 đoạn ảnh thành đứng thay: 60% < 75%
rows2 = {i: ({**r, 'kind': 'đứng thay'} if r.get('refs') == 'I01' else r) for i, r in rows.items()}
e, _ = floor_errs(rows2)
check('11b coverage: đoạn "đứng thay" chỉ có ảnh không cộng sàn (60% trượt cả tập và 6 phút đầu)', len(e) == 2, str(e))
rows3 = {i: ({**r, 'kind': 'đứng thay'} if r.get('refs', '').startswith('F01') and i.endswith(('_0', '_1')) else r) for i, r in rows.items()}
e, _ = floor_errs(rows3)
check('11c coverage: đoạn "đứng thay" có video vẫn cộng như cũ', e == [], str(e))

# (12) plan_lint đi qua hàm chung
src = (REPO / 'core' / 'scripts' / 'plan_lint.py').read_text(encoding='utf-8')
check('12 plan_lint tính sàn bằng rz.real_archive_seconds (cả tập và từng đoạn 6 phút)', src.count('rz.real_archive_seconds(') >= 2)
check('12b plan_lint không còn tự cộng kind clip cho tỉ lệ sàn',
      "if s['kind'] == 'clip' and s['start'] < content_end)" not in src and "for s in epi['scenes'] if s['kind'] == 'clip')" not in src)
check('12c plan_lint ghi real_ratio, video_ratio (video thuần) và still_ratio vào status', all(x in src for x in ('real_ratio=', 'video_ratio=round(vratio', 'still_ratio=')))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
