"""Bản đồ id của edl chính không bị lần chạy nháp làm hỏng; lượt trượt theo dấu vân tay cảnh (sổ lỗi 78).

  .venv/bin/python core/tests/test_scene_id_draft.py [<thư mục thử>]

Tái hiện E004 (2026-12-06): chép edl nháp đè edl.json, chạy timeline.py, trả edl chính về, chạy lại timeline.py → bản cũ cấp id
mới cho cảnh không đổi, bộ đếm lượt ở qa/sheet_rounds.json về 0. Tập giả E909 trong thư mục thử, GPT giả. Ca:
 (1) nháp chép đè (không cờ) rồi trả edl chính: mọi cảnh giữ id + h0 (giữ duyệt), lượt giữ nguyên, --stale không có cảnh nào.
 (2) timeline.py --plan <nháp>: edl.json không đổi một byte, sổ 'main' + 'seen' không đổi.
 (3) cảnh cùng nội dung bị đổi id (--raw-ids): trượt tiếp thì lượt = lượt cũ + 1, không về 1.
 (4) cảnh đổi nội dung giữ id theo vị trí/nguồn: lượt tính tiếp; cảnh mới thật sự: lượt từ 1.
 (5) scene_ids.py restore: tập đã lỡ bị cấp id mới (chưa có qa/scene_map.json, như E004) → khôi phục id cũ, h0 khớp duyệt cũ.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-iddraft-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import scene_ids  # noqa: E402
import timeline  # noqa: E402
import contact_sheet as cs  # noqa: E402
import gpt_review as gr  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
ep = rz.EPISODES / 'E909_test'
for sub in ('voice', 'qa', 'media', 'build/public/clips', 'research'):
    (ep / sub).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep / 'status.yaml', {'episode': 'E909', 'step': '4b', 'skin': 'raumzeugen', 'logo': False})
(ep / 'log.md').write_text('')
(ep / 'script.de.md').write_text('notiz\n---\nEins zwei drei vier fünf sechs sieben acht.\n\n[KAPITEL: Weiter]\n'
                                 'Neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn.\n', encoding='utf-8')
for seg, words in (('ch00_1', 'Eins zwei drei vier fünf sechs sieben acht.'),
                   ('ch01_1', 'Neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn.')):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '12',
                    str(ep / 'voice' / f'{seg}.mp3')], check=True)
    rz.save_json(ep / 'voice' / f'{seg}.words.json', {'words': [{'w': w, 's': k * 1.4, 'e': k * 1.4 + 1.0}
                                                               for k, w in enumerate(words.split())]})
rz.save_yaml(ep / 'footage.yaml', {f'F0{k}': {'file': f'media/F0{k}.mp4', 'year': 1973, 'title': f'Film {k}'} for k in range(1, 4)})
rz.save_yaml(ep / 'images.yaml', {})
rz.save_yaml(ep / 'oton.yaml', {})
CLIP = SCR / 'tiny.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x1e3c5a:s=320x180:d=30:r=25',
                '-pix_fmt', 'yuv420p', str(CLIP)], check=True)

MAIN = [('s001', 'ch00_1', 'F01', 10.0), ('s002', 'ch00_1+4.0', 'F01', 30.0), ('s003', 'ch00_1+8.0', 'F02', 5.0),
        ('s004', 'ch01_1', 'F02', 40.0), ('s005', 'ch01_1+4.0', 'F03', 2.0), ('s006', 'ch01_1+8.0', 'F03', 20.0)]
# nháp kiểu E004 lượt 8: chèn cảnh, cảnh sau dời > 1 s và đổi độ dài, một nguồn+điểm vào dùng 2 lần
DRAFT = [('s001', 'ch00_1', 'F01', 10.0), ('n01', 'ch00_1+1.5', 'F01', 31.0), ('s002', 'ch00_1+5.5', 'F01', 30.0),
         ('s003', 'ch00_1+8.0', 'F02', 5.0), ('s004', 'ch01_1', 'F02', 40.0), ('n02', 'ch01_1+2.0', 'F03', 2.0),
         ('s005', 'ch01_1+5.5', 'F03', 2.0), ('s006', 'ch01_1+8.0', 'F03', 20.0)]


def edl(rows, path=None):
    d = {'year': 1973, 'scenes': [{'id': i, 'at': at, 'kind': 'clip', 'src': src, 'in': tin, 'year': 1973} for i, at, src, tin in rows],
         'music': [], 'sfx': [], 'bed': [], 'cards': [], 'quotes': []}
    rz.save_json(path or ep / 'edl.json', d)


def run(mod, *args):
    argv = sys.argv
    sys.argv = [mod.__name__ + '.py', *args]
    try:
        mod.main()
    finally:
        sys.argv = argv


def prep():
    for c in rz.load_json(ep / 'build' / 'cuts.json'):
        shutil.copy(CLIP, ep / 'build' / 'public' / 'clips' / f"{c['id']}.mp4")
        rz.save_json(ep / 'build' / 'public' / 'clips' / f"{c['id']}.json",
                     {'hash': rz.sha(c['src'], c['in'], c['dur'], c.get('speed', 1.0))})
    # như plan_lint.py + prep_assets.py ĐẠT đúng bản hiện tại (cổng ảnh ghép, sổ lỗi 79)
    import sigs  # noqa: PLC0415
    for g, by in (('plan-lint', 'plan_lint.py'), ('prep-assets', 'prep_assets.py')):
        rz.gate_log(ep, g, 'ĐẠT', by, in_sha=sigs.current(ep, g))


def h0s():
    epi = rz.load_json(ep / 'build' / 'episode.json')
    ctx = {c['id']: c for c in rz.load_json(ep / 'build' / 'timeline.json')['scenes_ctx']}
    return {s['id']: cs.scene_h0(ep, s, ctx[s['id']]) for s in epi['scenes']}


def ids_now():
    return [s['id'] for s in rz.load_json(ep / 'edl.json')['scenes']]


FAIL, calls = set(), []


def fake_codex(prompt, imgs, schema):
    ids = prompt.split('bỏ qua, không trả): ')[1].split('.')[0].split(', ')
    calls.append(ids)
    return {'scenes': [{'id': i, 'verdict': 'SỬA' if i in FAIL else 'ĐẠT', 'severity': 'major', 'issue': 'thử', 'fix': 'thử'}
                       for i in ids]}


gr.codex = fake_codex
gr.jlog = lambda ep, rec: None
gr.rules = lambda: 'LUẬT (thử)'


class A:
    pages = ''
    jobs = 1


def review(fail):
    FAIL.clear()
    FAIL.update(fail)
    calls.clear()
    run(cs, 'E909', '--stale')
    rz.set_status(ep, can_sep=False, sep_cap_override={'sheet-run': 10})  # kịch bản thử 5 lượt soi liên tiếp để kiểm scene_ids (v1.2.0)
    gr.do_sheet(A, ep)
    rz.set_status(ep, can_sep=False)


def stale_after_sheet():
    out = subprocess.run([sys.executable, '-c', f'''
import os, sys; sys.path.insert(0, {str(REPO / "core" / "scripts")!r}); os.environ["RZ_CORE_ANY"] = "1"
import rz; from pathlib import Path
rz.ROOT = Path({str(root)!r}); rz.EPISODES = rz.ROOT / "episodes"
import contact_sheet as cs; sys.argv = ["contact_sheet.py", "E909", "--stale"]; cs.main()'''], capture_output=True, text=True)
    return 'mọi cảnh đã duyệt' in out.stdout, out.stdout + out.stderr[-300:]


# ---- lượt soi 1-2 trên edl chính: s002, s004 trượt 2 lượt, s003 trượt 1 lượt rồi đạt
edl(MAIN)
run(timeline, 'E909')
prep()
run(cs, 'E909')
gr.do_sheet  # noqa: B018
FAIL.update({'s002', 's003', 's004'})
gr.do_sheet(A, ep)
rz.set_status(ep, can_sep=False)
edl([(i, at, src, (31.0 if i == 's002' else 41.0 if i == 's004' else 6.0 if i == 's003' else tin)) for i, at, src, tin in MAIN])
run(timeline, 'E909')
prep()
review({'s002', 's004'})
R0 = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('0 chuẩn bị: lượt s002=2, s003=1, s004=2', R0 == {'s002': 2, 's003': 1, 's004': 2}, str(R0))
MAIN2 = rz.load_json(ep / 'edl.json')
H0 = h0s()
OK0 = rz.load_json(ep / 'qa' / 'sheet_ok.json')
check('0b scene_map.json có bản đã soi', len(scene_ids.reviewed(ep).get('scenes') or []) == 6)

# ---- (1) kịch bản E004: chép nháp đè edl.json, chạy timeline (không cờ), trả edl chính về, chạy lại
shutil.copy(ep / 'edl.json', ep / 'research' / 'edl_main_backup.json')
edl([(i, at, src, (31.0 if i == 's002' else 41.0 if i == 's004' else 6.0 if i == 's003' else tin)) for i, at, src, tin in DRAFT])
run(timeline, 'E909')
prep()
shutil.copy(ep / 'research' / 'edl_main_backup.json', ep / 'edl.json')
run(timeline, 'E909')
prep()
check('1 trả edl chính sau nháp: id cảnh như trước nháp (s001..s006)', ids_now() == [s['id'] for s in MAIN2['scenes']], str(ids_now()))
H1 = h0s()
check('1b mọi cảnh giữ h0 (băm cảnh không đổi, giữ duyệt)', H1 == H0, str({k: H1.get(k) == v for k, v in H0.items()}))
check('1c sheet_ok.json không đổi', rz.load_json(ep / 'qa' / 'sheet_ok.json') == OK0)
check('1d sheet_rounds.json không đổi sau nháp', rz.load_json(ep / 'qa' / 'sheet_rounds.json') == R0)
review({'s002'})
R1 = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('1e lượt soi kế: chỉ 2 cảnh đang trượt (s002, s004) gửi GPT; s002 trượt tiếp thành 3 lượt (không về 1), s004 đạt',
      calls == [['s002', 's004']] and R1 == {'s002': 3, 's003': 1, 's004': 2}, f'{calls} {R1}')
ok, det = stale_after_sheet()
check('1f sau đó chỉ s002 còn phải soi (các cảnh khác giữ duyệt qua lần nháp)', 'mọi cảnh' not in det and '1 cảnh' in det, det)

# ---- (2) --plan: nháp ở tệp riêng không đụng edl chính và bản đồ id
edl_bytes = (ep / 'edl.json').read_bytes()
st0 = rz.load_json(ep / 'build' / 'scene_ids.json')
edl([(i, at, src, tin) for i, at, src, tin in DRAFT], ep / 'research' / 'edl_nhap.json')
run(timeline, 'E909', '--plan', str(ep / 'research' / 'edl_nhap.json'))
check('2 --plan: edl.json không đổi một byte', (ep / 'edl.json').read_bytes() == edl_bytes)
st1 = rz.load_json(ep / 'build' / 'scene_ids.json')
check("2b --plan: build/scene_ids.json ('main', 'seen') không đổi", st1 == st0)
run(timeline, 'E909')
prep()
check('2c chạy lại edl chính: id + h0 như cũ', ids_now() == [s['id'] for s in MAIN2['scenes']] and h0s() == H0)

# ---- (3) cảnh cùng nội dung đổi id (--raw-ids, edl đánh số lại): lượt đi theo dấu vân tay, không về 0
ren = {'s002': 's102', 's004': 's104'}
plan = rz.load_json(ep / 'edl.json')
for s in plan['scenes']:
    s['id'] = ren.get(s['id'], s['id'])
rz.save_json(ep / 'edl.json', plan)
run(timeline, 'E909', '--raw-ids')
prep()
review({'s102', 's104'})
R3 = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('3 cùng nội dung, id mới: lượt = lượt cũ + 1 (s102=4, s104=3), không về 1',
      R3.get('s102') == 4 and R3.get('s104') == 3, str(R3))
over = rz.status(ep).get('can_sep')
rz.set_status(ep, can_sep=False)

# ---- (4) cảnh đổi nội dung giữ id theo vị trí → lượt tính tiếp; cảnh mới thật sự → lượt 1
plan = rz.load_json(ep / 'edl.json')
for s in plan['scenes']:
    if s['id'] == 's104':
        s['in'] = 47.0
plan['scenes'].insert(5, {'id': 's900', 'at': 'ch01_1+6.5', 'kind': 'clip', 'src': 'F02', 'in': 70.0, 'year': 1973})
rz.save_json(ep / 'edl.json', plan)
run(timeline, 'E909')
prep()
idx = ids_now()
check('4 cảnh đổi điểm vào giữ id s104 (theo vị trí), cảnh chèn nhận id mới', 's104' in idx and len(set(idx)) == 7, str(idx))
newid = [i for i in idx if i not in ('s001', 's102', 's003', 's104', 's005', 's006')][0]
review({'s104', newid})
R4 = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check(f'4b s104 đổi nội dung: lượt tính tiếp (4); cảnh mới {newid}: lượt 1', R4.get('s104') == 4 and R4.get(newid) == 1, str(R4))
rz.set_status(ep, can_sep=False)

# ---- (5) khôi phục tập đã lỡ bị cấp id mới khi chưa có bản đồ (như E004 trước bản sửa)
(ep / 'qa' / 'scene_map.json').unlink()
st = rz.load_json(ep / 'build' / 'scene_ids.json')
st.pop('main', None)
rz.save_json(ep / 'build' / 'scene_ids.json', st)
Hb = h0s()
OKb = rz.load_json(ep / 'qa' / 'sheet_ok.json')
Rb = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
plan = rz.load_json(ep / 'edl.json')
for s in plan['scenes']:
    s['id'] = {'s102': 's309', 's003': 's310'}.get(s['id'], s['id'])
rz.save_json(ep / 'edl.json', plan)
run(timeline, 'E909', '--raw-ids')  # trạng thái hỏng: cảnh không đổi mang id mới, lượt/duyệt nằm ở id cũ
prep()
bad = ids_now()
r = subprocess.run([sys.executable, '-c', f'''
import os, sys; sys.path.insert(0, {str(REPO / "core" / "scripts")!r}); os.environ["RZ_CORE_ANY"] = "1"
import rz; from pathlib import Path
rz.ROOT = Path({str(root)!r}); rz.EPISODES = rz.ROOT / "episodes"
import scene_ids; sys.argv = ["scene_ids.py", "restore", "E909", "s309=s102", "s310=s003"]; scene_ids.main()'''],
                   capture_output=True, text=True)
check('5 scene_ids.py restore chạy được', r.returncode == 0, r.stdout + r.stderr[-400:])
run(timeline, 'E909')
prep()
check('5b sau restore + timeline: id cũ trở lại (s102, s003)', 's102' in ids_now() and 's003' in ids_now()
      and 's309' not in ids_now(), f'{bad} → {ids_now()}')
check('5c h0 khớp duyệt cũ, sheet_ok + sheet_rounds không bị sửa', h0s() == Hb
      and rz.load_json(ep / 'qa' / 'sheet_ok.json') == OKb and rz.load_json(ep / 'qa' / 'sheet_rounds.json') == Rb)
check('5d log.md ghi lần khôi phục', 'scene_ids restore: s309→s102' in (ep / 'log.md').read_text())
r = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'scene_ids.py'), 'restore', 'E909', 's001=s003'],
                   capture_output=True, text=True, env={**os.environ})
check('5e restore từ chối id cũ đang là id cảnh khác', r.returncode != 0)

# ---- (6) carry: cảnh mới thay cảnh cũ cùng vị trí (id mới) tính tiếp lượt của vị trí, chỉ tăng
rz.save_json(ep / 'qa' / 'sheet_rounds.json', {**Rb, 's900': 1})
out = scene_ids.carry(ep, {'s900': 's102', 's005': 's900'})
R6 = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('6 carry: s900 nhận lượt của s102 (4), id cũ giữ dòng; không giảm lượt', R6.get('s900') == 4 and R6.get('s102') == 4
      and R6.get('s005', 0) == 4 and out['s900'] == (1, 4), f'{R6} {out}')
check('6b carry ghi log.md', 'scene_ids carry (lượt theo vị trí): s900←s102 1→4' in (ep / 'log.md').read_text())

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
