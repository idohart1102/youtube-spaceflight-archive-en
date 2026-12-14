"""Kiểm thử khô sàn tư liệu thật riêng theo tập (status.yaml floor_override, rz.floors; Sếp quyết 2026-12-06 cho E005 Apollo 11).
Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_floor.py [<thư mục thử>]

Ca: (1) không có ô thì sàn chung config v3 (0.75 / 0.75 / 0.70); (2) ô hợp lệ thì dùng sàn riêng, in và ghi log tập một lần;
(3) thiếu "Sếp quyết" thì bị từ chối (rz bỏ qua ô, status.py floor không ghi); (4) sàn dưới 0.5 bị từ chối; (5) coverage.py máy
kiểm dùng sàn riêng; (6) không script nào còn đọc thẳng v3.video_min_*; (7) status.py floor --clear trả về sàn chung.
"""
import argparse
import io
import os
import re
import shutil
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-floor-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
K = rz.CFG['v3']


def mk(code, **st):
    ep = rz.EPISODES / f'{code}_test'
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': code, 'step': '3-kich-ban', 'can_sep': False, **st})
    (ep / 'log.md').write_text('')
    return ep


def quiet(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            r = fn(*a, **kw)
        except SystemExit as e:
            r = e
    return r, out.getvalue(), err.getvalue()


import status  # noqa: E402


def floor_cmd(ep, reason, total=None, first6=None, window=None, clear=False):
    return quiet(status.cmd_floor, argparse.Namespace(episode=str(ep), total=total, first6=first6, window=window, clear=clear,
                                                       reason=reason))


# (1) không có ô
ep1 = mk('E910')
F = rz.floors(ep1, 'test')
check('1 không có floor_override: sàn chung 0.75 / 0.75 / 0.70, by rỗng',
      (F['video_min_total'], F['video_min_first6'], F['video_min_window'], F['by']) ==
      (K['video_min_total'], K['video_min_first6'], K['video_min_window'], '') and K['video_min_total'] == 0.75, str(F))
check('1b không có ô: không ghi log', (ep1 / 'log.md').read_text() == '')

# (2) ô hợp lệ, ghi bằng status.py floor
ep2 = mk('E911')
r, out, err = floor_cmd(ep2, 'Sếp quyết 2026-12-06: thử sàn riêng', 0.65, 0.65, 0.60)
ov = rz.status(ep2).get('floor_override') or {}
check('2 status.py floor ghi ô floor_override', not isinstance(r, SystemExit) and ov.get('video_min_total') == 0.65
      and ov.get('video_min_window') == 0.60 and 'Sếp quyết' in ov.get('by', ''), f'{r} {ov} {err}')
_, o1, _ = quiet(rz.floors, ep2, 'coverage.py')
F, o2, _ = quiet(rz.floors, ep2, 'coverage.py')
check('2b dùng sàn riêng 0.65 / 0.65 / 0.60', (F['video_min_total'], F['video_min_first6'], F['video_min_window']) == (0.65, 0.65, 0.60)
      and 'Sếp quyết' in F['by'], str(F))
logt = (ep2 / 'log.md').read_text()
check('2c in một dòng sàn riêng mỗi lần chạy, ghi log tập đúng một lần',
      'sàn tư liệu thật riêng' in o1 and 'sàn tư liệu thật riêng' in o2 and logt.count('sàn tư liệu thật riêng của tập (coverage.py)') == 1,
      logt)
ep2b = mk('E912')
floor_cmd(ep2b, 'Sếp quyết 2026-12-06: chỉ hạ cả tập', total=0.68)
F = rz.floors(ep2b)
check('2d chỉ đặt --total: hai sàn còn lại giữ sàn chung', (F['video_min_total'], F['video_min_first6'], F['video_min_window']) ==
      (0.68, K['video_min_first6'], K['video_min_window']), str(F))

# (3) thiếu "Sếp quyết"
ep3 = mk('E913')
r, _, _ = floor_cmd(ep3, 'MrBeast quyết 2026-12-06: hạ sàn', 0.65, 0.65, 0.60)
check('3 status.py floor từ chối lý do không có "Sếp quyết"', isinstance(r, SystemExit) and r.code
      and 'floor_override' not in rz.status(ep3), str(r))
ep3b = mk('E914', floor_override={'video_min_total': 0.6, 'video_min_first6': 0.6, 'video_min_window': 0.6, 'by': 'MrBeast quyết'})
F, _, err = quiet(rz.floors, ep3b, 'coverage.py')
check('3b ô sửa tay thiếu "Sếp quyết": rz.floors bỏ qua, cảnh báo, giữ sàn chung, không ghi log sàn riêng',
      F['video_min_total'] == K['video_min_total'] and not F['by'] and 'Sếp quyết' in err
      and 'sàn tư liệu thật riêng' not in (ep3b / 'log.md').read_text(), f'{F} {err}')

# (4) dưới 0.5
ep4 = mk('E915')
r, _, _ = floor_cmd(ep4, 'Sếp quyết 2026-12-06: thử', 0.45, 0.65, 0.60)
check('4 sàn dưới 0.5 bị từ chối', isinstance(r, SystemExit) and 'floor_override' not in rz.status(ep4), str(r))
check('4b floor_problem: 0.5 nhận, 0.49 / 1.2 / chữ / không sàn nào bị từ chối',
      not rz.floor_problem({'video_min_total': 0.5, 'by': 'Sếp quyết x'})
      and all(rz.floor_problem({'video_min_total': v, 'by': 'Sếp quyết x'}) for v in (0.49, 1.2, '0.6', True))
      and rz.floor_problem({'by': 'Sếp quyết x'}))
r, _, _ = floor_cmd(ep4, 'Sếp quyết 2026-12-06: thử', None, None, None)
check('4c status.py floor không có sàn nào bị từ chối', isinstance(r, SystemExit) and 'floor_override' not in rz.status(ep4), str(r))

# (5) coverage máy kiểm dùng sàn riêng: 7 đoạn "đúng" + 3 đoạn minh họa = 70% tư liệu thật
import coverage  # noqa: E402
ss = [(f'ch01_{i}', 'Das Wort ' * 20) for i in range(10)]
rows = {i: {'kind': 'đúng' if n < 7 else 'minh họa', 'refs': 'F01 0:00-0:10' if n < 7 else 'a: sa bàn', 'note': 'sa bàn'}
        for n, (i, _) in enumerate(ss)}


def floor_errs(ep):
    E, W = [], []
    quiet(coverage.v3_check, ep, ss, rows, E, W)
    return [x for x in E if 'tư liệu thật dự kiến' in x]


ep5a, ep5b = mk('E916'), mk('E917')
floor_cmd(ep5b, 'Sếp quyết 2026-12-06: thử', 0.65, 0.65, 0.60)
ea, eb = floor_errs(ep5a), floor_errs(ep5b)
check('5 coverage: 70% tư liệu thật trượt sàn chung 75% (cả tập và 6 phút đầu)', len(ea) == 2, str(ea))
check('5b coverage: 70% đạt sàn riêng 65%', eb == [], str(eb))

# (6) không còn chỗ đọc thẳng v3.video_min_*
hits = []
for f in sorted((REPO / 'core' / 'scripts').glob('*.py')):
    for n, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        if re.search(r"\[['\"]video_min_(total|first6|window)['\"]\]", l) and f.name != 'rz.py' and not re.search(r'\bF\[', l):
            hits.append(f'{f.name}:{n}')
check('6 chỉ rz.floors đọc v3.video_min_* (coverage.py, plan_lint.py, gemini_run.py đi qua hàm chung)', not hits, ', '.join(hits))
src = {n: (REPO / 'core' / 'scripts' / n).read_text(encoding='utf-8') for n in ('coverage.py', 'plan_lint.py', 'gemini_run.py')}
check('6b coverage.py, plan_lint.py, gemini_run.py gọi rz.floors', all('rz.floors(' in s for s in src.values()))

# (7) --clear
r, _, _ = floor_cmd(ep2, 'MrBeast quyết: về sàn chung', clear=True)
F = rz.floors(ep2)
check('7 status.py floor --clear: về sàn chung, ghi log', F['video_min_total'] == K['video_min_total'] and not F['by']
      and 'bỏ sàn tư liệu thật riêng' in (ep2 / 'log.md').read_text(), str(F))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
