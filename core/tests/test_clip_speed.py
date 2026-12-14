"""Kiểm thử khô khoảng nguồn của cảnh clip có speed (edl.json scene.speed; E005 phát phim 16 mm Apollo 11 F01, F03 ở 0,5×).
Khoảng nguồn là in .. in + dur × speed, khớp prep_assets.py (need = dur × speed). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_clip_speed.py [<thư mục thử>]

Ca: (1) rz.src_span / speed_problem; (2) speed 1: plan_lint chồng đoạn, danh mục cảnh, dHash, sổ tư liệu đã dùng không đổi hành vi;
(3) speed 0,5: khoảng nguồn đúng, không báo chồng giả, không báo vắt qua cảnh danh mục giả, vẫn bắt chồng thật; (4) speed ngoài
0,25-4 bị chặn; (5) không script nào còn tính khoảng nguồn clip bằng in + dur.
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-speed-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import plan_lint  # noqa: E402
import checks  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'

# (1) hàm chung
check('1 src_span speed mặc định 1: in..in+dur', rz.src_span({'in': 10, 'dur': 4}) == (10.0, 14.0))
check('1b src_span speed None coi là 1', rz.src_span({'in': 10, 'dur': 4, 'speed': None}) == (10.0, 14.0))
check('1c src_span speed 0,5: cảnh 4 s lấy 2 s nguồn', rz.src_span({'in': 10, 'dur': 4, 'speed': 0.5}) == (10.0, 12.0))
check('1d src_span speed 2: cảnh 4 s lấy 8 s nguồn', rz.src_span({'in': 10, 'dur': 4, 'speed': 2}) == (10.0, 18.0))
check('1e speed hợp lệ 0,25 / 1 / 4 / không có; từ chối 0,2 / 5 / 0 / chữ / bool',
      all(not rz.speed_problem(v) for v in (0.25, 1, 1.0, 4, None))
      and all(rz.speed_problem(v) for v in (0.2, 5, 0, -1, '0.5', True)))

# (2)(3) chồng đoạn (plan_lint.reuse_errors)
def cut(i, t0, dur, speed=None, src='F01'):
    c = {'id': i, 'src': src, 'in': t0, 'dur': dur}
    if speed is not None:
        c['speed'] = speed
    return c


plan = {}
# speed 1: hai cảnh 4 s, in 10 và 12 → chồng thật (10-14 và 12-16)
e1 = plan_lint.reuse_errors([cut('s1', 10, 4), cut('s2', 12, 4)], plan)
e1b = plan_lint.reuse_errors([cut('s1', 10, 4), cut('s2', 14, 4)], plan)
check('2 speed 1: chồng thật vẫn bị bắt, nối liền không báo (hành vi cũ)', len(e1) == 1 and 'dùng chồng đoạn' in e1[0] and not e1b,
      f'{e1} {e1b}')
# speed 0,5: cảnh 4 s in 10 dùng nguồn 10-12; cảnh tiếp in 12 không chồng (luật cũ in+dur báo giả)
e2 = plan_lint.reuse_errors([cut('s1', 10, 4, 0.5), cut('s2', 12, 4, 0.5), cut('s3', 14, 6, 0.5)], plan)
check('3 speed 0,5: ba cảnh nối tiếp nguồn 10-12, 12-14, 14-17 không báo chồng giả', not e2, str(e2))
e2b = plan_lint.reuse_errors([cut('s1', 10, 4, 0.5), cut('s2', 11, 4, 0.5)], plan)
check('3b speed 0,5: chồng thật (10-12 và 11-13) vẫn bị bắt', len(e2b) == 1, str(e2b))
e2c = plan_lint.reuse_errors([cut('s1', 10, 4, 2), cut('s2', 16, 4)], plan)
check('3c speed 2: cảnh 4 s in 10 dùng nguồn 10-18 nên chồng cảnh in 16', len(e2c) == 1, str(e2c))
e2d = plan_lint.reuse_errors([cut('s1', 10, 4, 0.5), cut('s2', 11, 4, 0.5)], {'s2': {'reuse_ok': 'cần'}})
check('3d reuse_ok vẫn cho qua', not e2d, str(e2d))
e4 = plan_lint.reuse_errors([cut('s1', 10, 4, 0.1), cut('s2', 30, 4, 5)], plan)
check('4 speed 0,1 và 5 bị chặn ở plan_lint', len(e4) == 2 and all('speed' in x for x in e4), str(e4))

# danh mục cảnh: cảnh nguồn F01 10-13 s; clip 4 s phát 0,5× từ 10 s dùng nguồn 10-12, nằm trọn
ep = rz.EPISODES / 'E990_speed'
(ep / 'qa').mkdir(parents=True)
(ep / 'build').mkdir()
rz.save_yaml(ep / 'status.yaml', {'episode': 'E990'})
(ep / 'log.md').write_text('')
rz.save_json(ep / 'qa' / 'shots.json', {'F01#1': {'src': 'F01', 'start': 10.0, 'end': 13.0, 'vat': 'LM'},
                                         'F01#2': {'src': 'F01', 'start': 13.0, 'end': 30.0, 'vat': 'LM'}})


def shot_errs(cuts):
    rz.save_json(ep / 'build' / 'cuts.json', cuts)
    scenes = [{'id': c['id'], 'kind': 'clip', 'start': 5.0 * k, 'end': 5.0 * k + c['dur']} for k, c in enumerate(cuts)]
    E, W = [], []
    plan_lint.v3_checks(ep, {'scenes': scenes, 'cards': [], 'otons': []}, {}, {}, {}, 999, E, W)
    return [x for x in E if 'cảnh danh mục' in x and 'không nằm trọn' in x]


ea = shot_errs([cut('s1', 10, 4, 0.5), cut('s2', 20, 4)])
eb = shot_errs([cut('s1', 10, 4), cut('s2', 20, 4)])
check('3e speed 0,5: clip 4 s từ 10 s (nguồn 10-12) nằm trọn cảnh danh mục 10-13, không báo vắt giả', not ea, str(ea))
check('2b speed 1: clip 4 s từ 10 s (nguồn 10-14) vắt qua điểm cắt 13 s vẫn bị bắt (hành vi cũ)', len(eb) == 1 and 's1' in eb[0], str(eb))

# dHash: khoảng nguồn đưa vào ffmpeg; speed 1 giữ khóa cache cũ
calls = []
orig = checks._dhash_frames
checks._dhash_frames = lambda src, t0, dur: calls.append((round(t0, 3), round(dur, 3))) or [1, 2, 3]
(ep / 'media').mkdir()
(ep / 'media' / 'f01.mp4').write_bytes(b'x' * 10)
foot = {'F01': {'file': 'media/f01.mp4'}}
checks.dhashes(ep, [cut('s1', 10, 4), cut('s2', 20, 4, 0.5)], foot)
cache = rz.load_json(ep / 'media' / '.dhash.json', {})
checks._dhash_frames = orig
check('2c dHash speed 1 giữ khóa cache cũ (v2|src|size|in|dur), speed 0,5 đọc 2 s nguồn',
      calls == [(10.0, 4.0), (20.0, 2.0)] and 'v2|F01|10|10.00|4.00' in cache, f'{calls} {list(cache)}')
# checks.copies cùng nguồn: hai cảnh 0,5× nguồn 10-12 và 12-14 liền nhau là cắt nối, không phải lặp
cc = [cut('a', 10, 4, 0.5), cut('b', 12, 4, 0.5)]
check('3f checks.copies: cảnh 0,5× nối tiếp cùng cú máy không bị coi là lặp',
      checks.copies(cc, {'a': [5, 5, 5, 5], 'b': [5, 5, 5, 5]}, same_src=True) == [])
# a dùng nguồn 10-12 (0,5×), b dùng 13-15, không liền nhau trên dòng thời gian: là lặp cùng nguồn khác mốc, phải được so
# (luật cũ coi a là 10-14, chồng b nên bỏ qua không so)
cc = [cut('a', 10, 4, 0.5), cut('x', 50, 4, src='F02'), cut('b', 13, 2)]
hits = checks.copies(cc, {'a': [5, 5, 5, 5], 'x': [None, None, None, None], 'b': [5, 5, 5, 5]}, same_src=True)
check('3g checks.copies: khoảng 0,5× đúng nên lặp cùng nguồn khác mốc được so và bắt', [h[:2] for h in hits] == [('a', 'b')], str(hits))

# (5) không còn chỗ tính khoảng nguồn clip bằng in + dur
pat = re.compile(r"""\[['"]in['"]\]\)?\s*\+\s*(?:float\()?[\w\[\]'"]*\[['"]dur['"]\]""")  # bắt được cả 8 chỗ cũ trên origin/main
hits = []
for f in sorted((REPO / 'core' / 'scripts').glob('*.py')):
    for n, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        if pat.search(l) and 'hook' not in l and "get('in')" not in l:
            hits.append(f'{f.name}:{n}: {l.strip()[:90]}')
check('5 không script nào còn tính khoảng nguồn clip bằng in + dur (dùng rz.src_span)', not hits, ' | '.join(hits))
src = {n: (REPO / 'core' / 'scripts' / n).read_text(encoding='utf-8') for n in ('plan_lint.py', 'checks.py', 'deliver.py',
                                                                               'gpt_review.py', 'prep_assets.py', 'timeline.py')}
check('5b plan_lint, checks, deliver, gpt_review, prep_assets dùng rz.src_span / clip_speed; timeline chặn speed sai',
      all('rz.src_span' in src[n] for n in ('plan_lint.py', 'checks.py', 'deliver.py', 'gpt_review.py', 'prep_assets.py'))
      and 'rz.clip_speed(sc)' in src['prep_assets.py'] and 'rz.speed_problem' in src['timeline.py'])

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
