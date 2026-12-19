"""Kiểm thử khô luồng v4 (research/pipeline-v4-proposal.md mục 5): không gọi model, không đụng episodes/ thật, Drive hay sổ kho.

  .venv/bin/python core/tests/test_v4.py [<thư mục thử>]

Ca: (1) vai Gemini trỏ đúng file (sổ lỗi 65); (2) khóa ghi theo tập: 3 tiến trình ghi gates.jsonl + status.yaml cùng lúc không mất
dòng, không hỏng yaml; (3) hàng đợi nặng: 2 tiến trình tranh khóa chạy lần lượt; (4) coverage chấm có phạm vi: dòng không đổi giữ
kết luận cũ (kể cả SAI), dòng đổi gửi lại, --full gửi cả bảng; (5) SFX < 1/phút là lỗi từ v4.from, cảnh báo ở tập cũ;
(6) signoff cảnh báo nguồn ảnh nền thumbnail không có trong edl.json; (7) doctor.py chạy trọn, 0 chữ luật cũ, 0 vai trỏ file không có;
(8) render_concurrency không vào mã băm cảnh.
"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-v4-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
os.environ['RZ_HEAVY_LOCK'] = str(SCR / 'heavy.lock')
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


def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '4e', 'skin': 'raumzeugen'})
    (ep / 'log.md').write_text('')
    return ep


# (1) vai Gemini
import doctor  # noqa: E402
rz_root = rz.ROOT
rz.ROOT = REPO
miss = doctor.role_misses()
check('1 vai Gemini trỏ file có thật (qc-chapter, qc-final nhận review-brief + visual-policy)', not miss, '; '.join(miss))
import gemini_run  # noqa: E402
specs = gemini_run.ROLES['qc-chapter'][2] + gemini_run.ROLES['qc-final'][2]
check('1b qc-chapter và qc-final có đủ review-brief.md và visual-policy.md',
      specs.count('docs/review-brief.md') == 2 and specs.count('docs/visual-policy.md') == 2)
hits = doctor.retired_hits()
check('7 lint chữ luật cũ = 0 trên repo', not hits, '; '.join(hits[:3]))
rz.ROOT = rz_root

# (2) khóa ghi theo tập
ep = mk('E906')
code = f"""
import os, sys; sys.path.insert(0, {str(REPO / 'core' / 'scripts')!r}); os.environ['RZ_CORE_ANY'] = '1'
import rz; from pathlib import Path
rz.ROOT = Path({str(root)!r}); rz.EPISODES = rz.ROOT / 'episodes'
ep = rz.EPISODES / 'E906_test'
k = sys.argv[1]
for i in range(25):
    rz.gate_log(ep, f'chapter:ch0{{k}}', 'ĐẠT', 'test', note=str(i))
    rz.set_status(ep, **{{f'dem_{{k}}': i}})
"""
ps = [subprocess.Popen([sys.executable, '-c', code, str(k)]) for k in (1, 2, 3)]
[p.wait() for p in ps]
G = rz.gates(ep)
st = rz.status(ep)
rounds_ok = all(sorted(g['round'] for g in G if g['gate'] == f'chapter:ch0{k}') == list(range(1, 26)) for k in (1, 2, 3))
check('2 ba tiến trình ghi song song: đủ 75 dòng sổ cổng, số lượt liền, status.yaml đủ 3 khóa',
      len(G) == 75 and rounds_ok and all(st.get(f'dem_{k}') == 24 for k in (1, 2, 3)),
      f'{len(G)} dòng, {st}')

# (3) hàng đợi nặng
hv = f"""
import os, sys, time; sys.path.insert(0, {str(REPO / 'core' / 'scripts')!r}); os.environ['RZ_CORE_ANY'] = '1'
import rz
rz.CFG.setdefault('v4', {{}})['heavy'] = {{'ram_free_min_gb': 0, 'swap_max_gb': 10 ** 6, 'disk_free_min_gb': 0, 'poll_s': 0.2,
    'max_slots': 1, 'slots_poll_s': 0.2, 'slots_ramp_s': 0, 'slots_pressure_max': 4, 'slots_night_hours': 'off'}}  # v1.7.2: 1 slot = chạy lần lượt
with rz.heavy_slot('thu', sys.argv[1]):
    open({str(SCR / 'heavy.log')!r}, 'a').write(f'{{sys.argv[1]}} vao {{time.time()}}\\n'); time.sleep(1.2)
    open({str(SCR / 'heavy.log')!r}, 'a').write(f'{{sys.argv[1]}} ra {{time.time()}}\\n')
"""
(SCR / 'heavy.log').unlink(missing_ok=True)
ps = [subprocess.Popen([sys.executable, '-c', hv, n]) for n in ('A', 'B')]
[p.wait() for p in ps]
ev = [l.split() for l in (SCR / 'heavy.log').read_text().splitlines()]
seq = [e[1] for e in ev]
check('3 hàng đợi nặng: hai việc chạy lần lượt (vào, ra, vào, ra)', seq == ['vao', 'ra', 'vao', 'ra'] and ev[0][0] == ev[1][0], str(ev))
h = rz.heavy_holder()
check('3b hết việc thì hàng đợi trống', h is None, str(h))

# (4) coverage có phạm vi
import coverage  # noqa: E402
sent = []
rows = {'ch01_1': {'kind': 'đúng', 'refs': 'F01 0:10-0:20'}, 'ch01_2': {'kind': 'đúng', 'refs': 'F01 1:00-1:10'},
        'ch01_3': {'kind': 'đứng thay', 'refs': 'F02 0:05-0:12'}}
ss = [('ch01_1', 'Erster Satz.'), ('ch01_2', 'Zweiter Satz.'), ('ch01_3', 'Dritter Satz.')]
ep4 = mk('E907')
rz.save_yaml(ep4 / 'footage.yaml', {'F01': {'title': 't', 'year': 1990}, 'F02': {'title': 'u', 'year': 1991}})
coverage.frames_strip = lambda ep, foot, ref, p: (p.write_bytes(b'x'), True)[1]
verdicts = {'ch01_1': 'ĐÚNG', 'ch01_2': 'SAI', 'ch01_3': 'ĐỨNG THAY'}


class FakeGPT:
    @staticmethod
    def codex(prompt, imgs, schema):
        segs = [l.split('đoạn ')[1].split(',')[0] for l in prompt.splitlines() if l.startswith('Ảnh ')]
        sent.append(segs)
        return {'rows': [{'img': k + 1, 'verdict': verdicts[s], 'note': 'thử'} for k, s in enumerate(segs)]}

    @staticmethod
    def jlog(ep, rec):
        pass


sys.modules['gpt_review'] = FakeGPT
import sigs  # noqa: E402
sigs.current = lambda ep, gate: 'x'
coverage.review(ep4, ss, rows)
first = list(sent)
sent.clear()
coverage.review(ep4, ss, rows)   # không đổi gì: không gửi lại dòng nào
same = list(sent)
sent.clear()
ss2 = [ss[0], ('ch01_2', 'Zweiter Satz, neu geschrieben.'), ss[2]]
coverage.review(ep4, ss2, rows)  # đổi lời ch01_2: chỉ gửi ch01_2
changed = list(sent)
sent.clear()
coverage.review(ep4, ss2, rows, full=True)
full = list(sent)
last = [json.loads(l) for l in (ep4 / 'qa' / 'gates.jsonl').read_text().splitlines()]
check('4 coverage lượt 1 gửi cả 3 dòng', sum(len(x) for x in first) == 3, str(first))
check('4b lượt 2 không đổi gì: 0 dòng gửi lại, SAI cũ vẫn SAI (không chấm lại để chọn kết quả)',
      sum(len(x) for x in same) == 0 and last[1]['verdict'] == 'KHÔNG ĐẠT', f'{same} {last[1]}')
check('4c đổi lời một đoạn: chỉ gửi đoạn đó', [s for x in changed for s in x] == ['ch01_2'], str(changed))
check('4d --full gửi lại cả bảng', sum(len(x) for x in full) == 3, str(full))

# (5) SFX
import plan_lint  # noqa: E402
src = (REPO / 'core' / 'scripts' / 'plan_lint.py').read_text(encoding='utf-8')
check('5 plan_lint: SFX < 1/phút là lỗi khi rz.v4(ep), cảnh báo ở tập cũ',
      "(E if rz.v4(ep) else W).append(f'SFX" in src)
_v4_from = int((rz.CFG.get('v4') or {}).get('from', 6))
check(f'5b E{_v4_from:03d} thuộc v4' + (f', E{_v4_from - 1:03d} không' if _v4_from > 1 else ''),
      rz.v4(Path(f'E{_v4_from:03d}_x')) and (_v4_from <= 1 or not rz.v4(Path(f'E{_v4_from - 1:03d}_x'))))

# (6) signoff: nguồn thumbnail
import status  # noqa: E402
ep6 = mk('E908')
(ep6 / 'edl.json').write_text(json.dumps({'scenes': [{'id': 's001', 'src': 'F05'}, {'id': 's002', 'kind': 'illus',
                                                    'illus': {'layers': [{'img': 'I07'}]}}]}))
w1 = status.thumb_source_warn(ep6, {'offer': {'1': {'nguon': 'F05 NASA, PD'}, '2': {'nguon': 'I07 NASA S73-1'}}})
w2 = status.thumb_source_warn(ep6, {'offer': {'1': {'nguon': 'F05 NASA'}, '2': {'nguon': 'I21 NASA sl4'}}})
check('6 nguồn thumbnail có trong edl.json: không cảnh báo', not w1, str(w1))
check('6b nguồn I21 không có trong edl.json: cảnh báo phương án 2', len(w2) == 1 and 'I21' in w2[0], str(w2))

# (7) doctor chạy trọn
r = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'doctor.py'), '--strict'], capture_output=True, text=True, cwd=REPO)
check('7b doctor.py --strict chạy trọn, mã thoát 0', r.returncode == 0, (r.stdout + r.stderr)[-400:])

# (8) render_concurrency không vào băm
rsrc = (REPO / 'core' / 'scripts' / 'render.py').read_text(encoding='utf-8')
check('8 concurrency chỉ thêm vào job khi render, không vào opts băm', "rz.render_concurrency()" in rsrc
      and "sig = rz.sha(rel(s, f0), rel(over, f0), ash, code, epi.get('skin'), epi.get('grain'), opts, f1 - f0, *opt)" in rsrc)  # *opt: lớp chọn bật của luật sa bàn, rỗng ở cảnh không dùng

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
