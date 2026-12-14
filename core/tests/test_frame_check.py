"""Kiểm thử khô frame_check.py (cổng soi khung render cảnh có chuyển động, sổ lỗi 83, E004 ch00). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_frame_check.py [<thư mục thử>]

Ca: (1) khung 3/4 đen sau chuyển động đẩy trang TRƯỢT; (2) cảnh tối chủ đích từ đầu không trượt; (3) asset lệch tâm / bị cắt mép
sau camera TRƯỢT (hộp alpha thật, không phải hộp ảnh), asset ở giữa ĐẠT; (4) sa bàn vật sát mép TRƯỢT, moveTo trôi tâm TRƯỢT;
(5) chữ tràn khung TRƯỢT; (6) cảnh tĩnh (clip không push, ảnh motion none, màn đen) không cần kiểm và khung sáng ĐẠT;
(7) cả chương với file render thật (ffmpeg): lỗi → cổng KHÔNG ĐẠT chỉ ra cảnh, ảnh ghép + báo cáo, sửa thì ĐẠT, cảnh không đổi giữ
kết quả theo vân tay, đổi vân tay thì cổng mất hiệu lực; (8) gemini_run.py chặn qc-chapter khi chưa ĐẠT.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-fc-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import frame_check as fc  # noqa: E402
import render  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def bright():
    rng = np.random.default_rng(1)
    return (rng.integers(90, 200, (fc.SH, fc.SW, 3))).astype(np.uint8)


def quarter():
    f = np.zeros((fc.SH, fc.SW, 3), np.uint8)
    f[:fc.SH // 4 + 5, :fc.SW // 4 + 5] = 150
    return f


shutil.rmtree(SCR / 'root', ignore_errors=True)
pub = SCR / 'root' / 'pub'
pub.mkdir(parents=True)
# asset: đĩa 400x400 ở giữa ảnh 1000x1000 trong suốt (hộp ảnh lớn hơn hộp alpha thật)
im = Image.new('RGBA', (1000, 1000), (0, 0, 0, 0))
ImageDraw.Draw(im).ellipse((300, 300, 700, 700), fill=(60, 120, 200, 255))
im.save(pub / 'earth.png')

# (1) khung 3/4 đen
iss, _ = fc.pixel_issues([bright(), bright(), quarter()], 'doc')
check('1 khung 3/4 đen sau chuyển động bị bắt', any('trống/đen' in x for x in iss), iss)
iss, _ = fc.pixel_issues([bright(), bright(), bright()], 'doc')
check('1b khung sáng đạt', not iss, iss)
# (2) tối chủ đích; ca báo sai thật của E004 (sổ lỗi 84)
def bg(): return np.full((fc.SH, fc.SW, 3), 6, np.uint8)
def text_card(n):
    """Thẻ chữ trên nền lưới tối: n ô lưới 16x9 có chữ sáng, còn lại là nền."""
    f = bg()
    for k in range(n):
        r, c = divmod(k, 16)
        f[r * 30 + 5:r * 30 + 25, c * 30 + 3:c * 30 + 27] = 200
    return f
card = {'kind': 'illus', 'illus': {'method': 'a', 'items': [{'tag': 'text', 'x': 100, 'y': 100, 'text': 'x'}]}}
iss, _ = fc.pixel_issues([bg(), text_card(12), text_card(13)], 'illus', card)
check('2 thẻ chữ/sơ đồ nền tối (khung đầu trống 100%, chữ vài % khung): đạt', not iss, iss)
iss, _ = fc.pixel_issues([bg(), text_card(4), text_card(4)], 'illus', card)
check('2a thẻ chữ rất thưa (97% trống) cả cảnh: đạt', not iss, iss)
iss, _ = fc.pixel_issues([bg(), text_card(12), bg()], 'illus', card)
check('2b nội dung bị đẩy ra, cuối chỉ còn nền, cảnh khai có phần tử: bị bắt', bool(iss))
iss, _ = fc.pixel_issues([bg()] * 3, 'illus', card)
check('2c minh họa chỉ nền cả cảnh dù khai phần tử: bị bắt', bool(iss))
space = np.zeros((fc.SH, fc.SW, 3), np.uint8)
space[100:150, 150:300] = 180  # ảnh thật Earthrise: phần lớn không gian đen
iss, _ = fc.pixel_issues([space, space, space], 'still', {'kind': 'still'})
check('2d ảnh thật vốn tối (Earthrise, ~93% đen): đạt', not iss, iss)
dark_push = [space, space, np.zeros_like(space)]
iss, _ = fc.pixel_issues(dark_push, 'still', {'kind': 'still'})
check('2e ảnh thật vốn tối nhưng chuyển động đẩy hẳn ra ngoài (cuối đen): bị bắt', bool(iss))
doc0 = bright()
doc0[:, :fc.SW * 3 // 8] = 0
doc0[:, fc.SW * 5 // 8:] = 0
iss, _ = fc.pixel_issues([doc0, bright(), bright()], 'doc', {'kind': 'doc'})
check('2f doc mở bằng cả trang (hai dải đen) rồi đẩy vào: đạt', not iss, iss)
iss, _ = fc.pixel_issues([bright(), bright(), quarter()], 'illus', card)
check('2g ca 3/4 đen vẫn bị bắt ở minh họa', bool(iss))

# (2h) file render thật của E004 (chỉ đọc; bỏ qua nếu máy không có)
E4 = Path(os.environ.get('RZ_E004', '/Users/admin/orca/workspaces/8. niche Raumfahrt/tuna/episodes/E004_skylab4-weihnachten'))
ch = E4 / 'build' / 'chunks'
if (E4 / 'build' / 'episode.json').exists() and ch.exists():
    epi4 = rz.load_json(E4 / 'build' / 'episode.json')
    sc4 = {s['id']: s for s in epi4['scenes']}
    bad, n = [], 0
    for sid in ('s043', 's334', 's056', 's094', 's102', 's070', 's248', 's084', 's129', 's254', 's149', 's154', 's179', 's193', 's197',
                's200', 's259', 's208', 's277', 's101', 's015', 's289', 's295', 's296', 's209'):
        fs = sorted(ch.glob(f'{sid}__final_*.mp4'))
        if not fs or sid not in sc4:
            continue
        s = sc4[sid]
        nf = round((s['end'] - s['start']) * 30)
        fr = fc.grab_frames(fs[-1], nf)
        n += 1
        iss, _ = fc.pixel_issues(fr, s['kind'], s)
        if iss:
            bad.append((sid, iss))
    check(f'2h {n} cảnh E004 từng bị báo sai (thẻ chữ illus, Earthrise s101, doc mở cả trang): đều đạt', not bad, bad)
else:
    print('BỎ QUA 2h (không có file render E004)')

# (3) minh họa: Trái Đất
def illus(cam, x=0.5, y=0.5, w=0.5):
    return {'id': 's1', 'kind': 'illus', 'start': 10.0, 'end': 16.0,
            'illus': {'method': 'c', 'layers': [{'src': 'earth.png', 'x': x, 'y': y, 'w': w}], 'camera': cam}}
iss, met = fc.geom_issues(illus({'from': {'s': 1}, 'to': {'s': 1.1}}), pub)
check('3 Trái Đất ở giữa, camera nhẹ: đạt', not iss, iss)
iss, met = fc.geom_issues(illus({'from': {'x': 0, 's': 1}, 'to': {'x': -900, 's': 1}}), pub)
check('3b camera đẩy lệch làm Trái Đất lệch tâm/trôi: bị bắt', any('lệch' in x or 'trôi' in x or 'cắt' in x for x in iss), iss)
iss, _ = fc.geom_issues(illus({'from': {'s': 1}, 'to': {'s': 1}}, x=0.96), pub)
check('3c Trái Đất sát mép phải: bị bắt', bool(iss), iss)
# hộp alpha thật: ảnh w=0.9 ở giữa, hộp ảnh tràn khung nhưng đĩa thật nằm trong khung → đạt
iss, _ = fc.geom_issues(illus({'from': {'s': 1}, 'to': {'s': 1}}, w=0.9), pub)
check('3d dùng hộp alpha thật (ảnh rộng, phần trong suốt tràn khung): đạt', not iss, iss)

# (4) sa bàn
sab = {'id': 's2', 'kind': 'sabaan', 'start': 0.0, 'end': 8.0, 'sabaan': {'items': [{'src': 'earth.png', 'x': 0.5, 'y': 0.5, 'w': 0.4, 'at': 0}]}}
iss, _ = fc.geom_issues(sab, pub)
check('4 sa bàn vật giữa khung: đạt', not iss, iss)
sab2 = {**sab, 'sabaan': {'items': [{'src': 'earth.png', 'x': 0.5, 'y': 0.5, 'w': 0.4, 'at': 0,
                                      'moveTo': {'x': 0.98, 'y': 0.5, 'at': 1, 'dur': 5}}]}}
iss, _ = fc.geom_issues(sab2, pub)
check('4b vật trôi ra sát mép: bị bắt', bool(iss), iss)

# (5) chữ tràn
t = {'id': 's3', 'kind': 'illus', 'start': 0.0, 'end': 5.0, 'illus': {'method': 'a', 'items': [
    {'tag': 'text', 'x': 1700, 'y': 500, 'text': 'RAUMSTATION ALPHA ZWEI', 'size': 40}]}}
check('5 chữ tràn khung phải bị bắt', bool(fc.text_issues(t)))
t['illus']['items'][0]['x'] = 200
check('5b chữ trong khung: đạt', not fc.text_issues(t))

# (6) cảnh tĩnh
check('6 clip không push, ảnh motion none, màn đen: không cần kiểm',
      not fc.needs_check({'kind': 'clip'}) and not fc.needs_check({'kind': 'still', 'motion': 'none'}) and not fc.needs_check({'kind': 'black'})
      and not fc.needs_check({'kind': 'doc'}))
check('6b sa bàn, minh họa, doc focus, ảnh motion mặc định, push, unify: cần kiểm',
      all(fc.needs_check(s) for s in ({'kind': 'sabaan'}, {'kind': 'illus'}, {'kind': 'doc', 'focus': {'at': 0, 'scale': 2}}, {'kind': 'still'},
                                      {'kind': 'clip', 'push': True}, {'kind': 'clip', 'unify': {'grain': 1}})))

# (7) cả chương với file render thật
root = SCR / 'root'
ep = root / 'episodes' / 'E901_test'
(ep / 'build').mkdir(parents=True)
(ep / 'qa').mkdir()
rz.EPISODES = root / 'episodes'
FPS = 30


def mk(path, vf, secs=2):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f"{vf}{':' if '=' in vf else '='}s=640x360:r={FPS}:d={secs}", '-pix_fmt', 'yuv420p', str(path)], check=True)


(ep / 'build' / 'chunks').mkdir()
good = ep / 'build' / 'chunks' / 'good.mp4'
mk(good, 'testsrc2')
badv = ep / 'build' / 'chunks' / 'bad.mp4'
# 1 s sáng rồi 1 s đen (đẩy trang lệch): ghép hai đoạn
mk(ep / 'build' / 'chunks' / 'a.mp4', 'testsrc2', 1)
mk(ep / 'build' / 'chunks' / 'b.mp4', 'color=c=black', 1)
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(ep / 'build' / 'chunks' / 'a.mp4'), '-i', str(ep / 'build' / 'chunks' / 'b.mp4'),
                '-filter_complex', '[0][1]concat=n=2:v=1:a=0', str(badv)], check=True)
epi = {'scenes': [{'id': 's001', 'ch': 'ch00', 'start': 0, 'end': 2, 'kind': 'doc', 'focus': {'at': 0, 'x': .5, 'y': .5, 'scale': 2}},
                  {'id': 's002', 'ch': 'ch00', 'start': 2, 'end': 4, 'kind': 'doc', 'focus': {'at': 2, 'x': .5, 'y': .5, 'scale': 2}},
                  {'id': 's003', 'ch': 'ch00', 'start': 4, 'end': 6, 'kind': 'clip'}], 'chapters': []}
rz.save_json(ep / 'build' / 'episode.json', epi)
state = {'bad': 'bad.mp4'}


def fake_chunks(ep_, epi_, mode, code=None):
    ch = [{'id': 's001', 'ch': 'ch00', 'from': 0, 'to': 59, 'hash': 'h1', 'sig': 'sigA1', 'out': str(good)},
          {'id': 's002', 'ch': 'ch00', 'from': 60, 'to': 119, 'hash': 'h2', 'sig': 'sigB' + state['bad'], 'out': str(ep / 'build' / 'chunks' / state['bad'])},
          {'id': 's003', 'ch': 'ch00', 'from': 120, 'to': 179, 'hash': 'h3', 'sig': 'sigC', 'out': str(good)}]
    return ch, {}


render.plan_chunks = fake_chunks
r = fc.check_chapter(ep, 'ch00')
check('7 chương có cảnh đen hóa: KHÔNG ĐẠT, chỉ ra s002', (not r['ok']) and [x['id'] for x in r['rows'] if x['issues']] == ['s002'],
      [(x['id'], x['issues']) for x in r['rows']])
check('7b cảnh tĩnh s003 không vào danh sách kiểm', {x['id'] for x in r['rows']} == {'s001', 's002'})
check('7c có ảnh ghép + báo cáo', r['page'].exists() and r['report'].exists() and 's002' in r['report'].read_text(encoding='utf-8'))
ok, why = sigs.state(ep, 'frame-check:ch00')
check('7d cổng ghi KHÔNG ĐẠT', not ok, why)
r2 = fc.check_chapter(ep, 'ch00')
check('7e cảnh không đổi giữ kết quả theo vân tay', all(x['cached'] for x in r2['rows']), [(x['id'], x['cached']) for x in r2['rows']])
state['bad'] = 'good.mp4'
mk(ep / 'build' / 'chunks' / 'good.mp4', 'testsrc2')
r3 = fc.check_chapter(ep, 'ch00')
check('7f sửa cảnh (đổi vân tay) rồi kiểm lại: ĐẠT, chỉ cảnh đổi bị kiểm lại',
      r3['ok'] and {x['id']: x['cached'] for x in r3['rows']} == {'s001': True, 's002': False}, {x['id']: x['cached'] for x in r3['rows']})
ok, why = sigs.state(ep, 'frame-check:ch00')
check('7g cổng ĐẠT ở bản hiện tại', ok, why)
state['bad'] = 'bad.mp4'
ok, why = sigs.state(ep, 'frame-check:ch00')
check('7h đổi cảnh sau khi ĐẠT thì cổng mất hiệu lực', not ok, why)

# (8) gemini_run chặn chấm chương khi chưa ĐẠT
src = (REPO / 'core' / 'scripts' / 'gemini_run.py').read_text(encoding='utf-8')
check('8 gemini_run.py kiểm frame-check trước qc-chapter', "frame-check:{a.chapter}" in src and 'frame_check.applies(ep)' in src)
import status  # noqa: E402
check('8b status.needed đòi frame-check từng chương (tập từ frame_check.from)', fc.applies(ep) and 'frame-check:ch00' in status.needed(ep))

print(f'\n{len(OK)} đạt, {len(BAD)} trượt')
sys.exit(1 if BAD else 0)
