"""v1.7.2 (Sếp duyệt 2026-12-19, sau sự cố hết RAM 06:54): giới hạn việc nặng toàn máy bằng semaphore file + flock.

  .venv/bin/python core/tests/test_heavy_slots.py [<thư mục thử>]

Ca (tiến trình thật, thư mục trạng thái tạm, không đụng ~/.local/state hay ~/.raumzeugen của máy):
(1) 4 tiến trình tranh 2 slot: không lúc nào quá 2, tiến trình thứ 3 chờ tới khi có slot nhả;
(2) khóa cũ heavy.lock (lõi cũ) bị giữ thì chỉ còn 1 slot mới cho lõi mới (hai cơ chế đếm chung);
(3) RAM dưới ngưỡng (giả lập ngưỡng cao) thì chờ rồi thoát mã 76, không chạy; áp lực vàng/đỏ cũng chặn;
(4) chế độ đêm: tập thứ 2 chờ, cùng tập vẫn dùng được slot thứ 2;
(5) tiến trình giữ slot bị kill -9: slot tự nhả, file holder của pid chết được dọn;
(6) việc vừa mở (< ramp_s) chặn mở việc kế; (7) thứ tự cấu hình env > <state>/config.yaml > config;
(8) rz.heavy_slot đi qua semaphore (2 slot) và lồng nhau không lấy slot hai lần; gemini_run giới hạn số chương song song theo slot.
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / 'core' / 'scripts' if HERE.parent.name == 'core' else HERE.parent / 'scripts'
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-heavy-slots-'))).resolve()
SCR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SCRIPTS))

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def env_for(case: str, **kw) -> dict:
    d = SCR / case
    d.mkdir(parents=True, exist_ok=True)
    e = {k: v for k, v in os.environ.items() if not k.startswith('SS_HEAVY_') and k not in ('RZ_HEAVY_HELD', 'RZ_HEAVY_LOCK')}
    e.update({'SS_HEAVY_STATE_DIR': str(d / 'state'), 'RZ_HEAVY_LOCK': str(d / 'heavy.lock'), 'SS_HEAVY_RAM_MIN_GB': '0',
              'SS_HEAVY_PRESSURE_MAX': '4', 'SS_HEAVY_NIGHT_HOURS': 'off', 'SS_HEAVY_POLL_S': '0.1', 'SS_HEAVY_RAMP_S': '0',
              'SS_HEAVY_WAIT_MAX_MIN': '1', 'SS_HEAVY_MAX_SLOTS': '2'})
    e.update({k: str(v) for k, v in kw.items()})
    return e


WORKER = f"""
import json, os, sys, time
sys.path.insert(0, {str(SCRIPTS)!r})
import heavy_slots
name, ep, hold, log = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
def w(ev):
    with open(log, 'a') as f:
        f.write(json.dumps({{'n': name, 'ev': ev, 't': time.time(), 'ep': ep}}) + '\\n')
w('start')
with heavy_slots.acquire('thu-' + name, ep, channel='test'):
    w('in')
    time.sleep(hold)
    w('out')
"""
(SCR / 'worker.py').write_text(WORKER, encoding='utf-8')


def spawn(env, name, ep, hold, log, delay=0.0):
    if delay:
        time.sleep(delay)
    return subprocess.Popen([sys.executable, str(SCR / 'worker.py'), name, ep, str(hold), str(log)], env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def events(log: Path) -> list[dict]:
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []


def max_conc(ev: list[dict]) -> int:
    cur = mx = 0
    for e in sorted((e for e in ev if e['ev'] in ('in', 'out')), key=lambda e: (e['t'], e['ev'] == 'in')):
        cur += 1 if e['ev'] == 'in' else -1
        mx = max(mx, cur)
    return mx


# (1) 4 tiến trình, 2 slot
env = env_for('c1')
log = SCR / 'c1' / 'ev.jsonl'
ps = [spawn(env, f'P{i}', f'E90{i}', 1.5, log, delay=0.05 * (i > 0)) for i in range(4)]
outs = [p.communicate(timeout=60) for p in ps]
ev = events(log)
ins = sorted(e['t'] for e in ev if e['ev'] == 'in')
outs_t = sorted(e['t'] for e in ev if e['ev'] == 'out')
check('1a 4 tiến trình tranh 2 slot: không lúc nào quá 2 việc nặng', max_conc(ev) == 2, f'max={max_conc(ev)}')
check('1b tiến trình thứ 3 chờ tới khi có slot nhả (vào sau lượt ra đầu tiên)', len(ins) == 4 and ins[2] >= outs_t[0] - 0.01,
      f'ins={ins} outs={outs_t}')
check('1c cả 4 đều chạy xong (rc=0) và có log CHỜ rõ lý do "đủ 2/2 slot"',
      all(p.returncode == 0 for p in ps) and any('đủ 2/2 slot' in o for o, _ in outs), str([p.returncode for p in ps]))
hl = (SCR / 'c1' / 'state' / 'heavy.log').read_text()
check('1d nhật ký máy ghi ACQUIRE/WAIT/RELEASE', hl.count('ACQUIRE') == 4 and hl.count('RELEASE') == 4 and 'WAIT' in hl, hl[-300:])

# (2) khóa cũ heavy.lock đang bị lõi cũ giữ: chỉ còn 1 slot mới
env = env_for('c2')
legacy = SCR / 'c2' / 'heavy.lock'
old = subprocess.Popen([sys.executable, '-c', f"""
import fcntl, time, json
f = open({str(legacy)!r}, 'a'); fcntl.flock(f, fcntl.LOCK_EX)
open({str(legacy.with_suffix('.holder.json'))!r}, 'w').write(json.dumps({{'pid': __import__('os').getpid(), 'what': 'render', 'ep': 'E012', 'root': '/x'}}))
print('held', flush=True); time.sleep(4)
"""], stdout=subprocess.PIPE, text=True)
old.stdout.readline()
log = SCR / 'c2' / 'ev.jsonl'
ps = [spawn(env, f'N{i}', f'E91{i}', 1.0, log) for i in range(2)]
[p.communicate(timeout=60) for p in ps]
old.wait()
ev = events(log)
check('2 heavy.lock cũ bị giữ: lõi mới chỉ chạy 1 việc một lúc (tổng không quá 2)', max_conc(ev) == 1, f'max={max_conc(ev)}')

# (3) RAM dưới ngưỡng: chờ rồi thoát 76, không chạy
env = env_for('c3', SS_HEAVY_RAM_MIN_GB='100000', SS_HEAVY_WAIT_MAX_MIN='0.03')
log = SCR / 'c3' / 'ev.jsonl'
p = spawn(env, 'R', 'E920', 0.1, log)
o, e = p.communicate(timeout=60)
check('3a RAM trống dưới ngưỡng (giả lập 100000 GB): không vào slot, thoát mã 76',
      p.returncode == 76 and not any(x['ev'] == 'in' for x in events(log)), f'rc={p.returncode}')
check('3b log nói rõ lý do RAM và việc không chạy', 'RAM trống' in o and 'KHÔNG chạy' in e, (o + e)[-300:])
import heavy_slots  # noqa: E402
os.environ.update(env_for('c3u'))
s = heavy_slots.settings({})
snap0 = {'slots': [], 'ram_free_gb': 8.0, 'pressure': 1, 'night': False}
check('3c áp lực bộ nhớ VÀNG/ĐỎ chặn mở việc mới khi pressure_max=1',
      'VÀNG' in heavy_slots.admit_reason({**s, 'pressure_max': 1}, {**snap0, 'pressure': 2}, {'pid': 1, 'ep': 'E1'})
      and 'ĐỎ' in heavy_slots.admit_reason({**s, 'pressure_max': 1}, {**snap0, 'pressure': 4}, {'pid': 1, 'ep': 'E1'})
      and heavy_slots.admit_reason({**s, 'pressure_max': 1}, snap0, {'pid': 1, 'ep': 'E1'}) == '')
real = heavy_slots.measure()
check('3d đo thật được RAM trống (vm_stat) và mức áp lực (sysctl/memory_pressure)',
      real['ram_free_gb'] is not None and real['pressure'] in (1, 2, 4), str(real))

# (4) chế độ đêm: chỉ 1 tập
h = time.localtime().tm_hour
env = env_for('c4', SS_HEAVY_NIGHT_HOURS=f'{h}-{(h + 1) % 24}')
log = SCR / 'c4' / 'ev.jsonl'
pa = spawn(env, 'A1', 'E930', 2.0, log)
time.sleep(0.4)
pa2 = spawn(env, 'A2', 'E930', 0.5, log)     # cùng tập: được vào slot thứ 2
pb = spawn(env, 'B1', 'E931', 0.5, log, delay=0.1)  # tập khác: chờ tới khi E930 nhả hết
ob = pb.communicate(timeout=60)
[x.communicate(timeout=60) for x in (pa, pa2)]
ev = events(log)
t_in = {e['n']: e['t'] for e in ev if e['ev'] == 'in'}
t_out = {e['n']: e['t'] for e in ev if e['ev'] == 'out'}
check('4a đêm: cùng tập E930 vẫn chạy 2 việc song song', t_in.get('A2', 9e9) < t_out.get('A1', 0), str(t_in))
check('4b đêm: tập E931 chờ tới khi tập E930 xong hết', t_in.get('B1', 0) >= max(t_out.get('A1', 9e9), t_out.get('A2', 9e9)) - 0.01,
      f'{t_in} {t_out}')
check('4c log đêm nói rõ "chế độ đêm"', 'chế độ đêm' in ob[0], ob[0][-300:])
s2 = heavy_slots.settings({})
check('4d giờ đêm vắt qua nửa đêm 22–7: 23h, 3h là đêm; 12h không',
      heavy_slots.is_night({**s2, 'night_hours': [22, 7]}, __import__('datetime').datetime(2026, 12, 19, 23))
      and heavy_slots.is_night({**s2, 'night_hours': [22, 7]}, __import__('datetime').datetime(2026, 12, 19, 3))
      and not heavy_slots.is_night({**s2, 'night_hours': [22, 7]}, __import__('datetime').datetime(2026, 12, 19, 12)))

# (5) kill -9 khi đang giữ slot: tự nhả + dọn holder
env = env_for('c5')
log = SCR / 'c5' / 'ev.jsonl'
pk = spawn(env, 'K', 'E940', 30, log)
for _ in range(100):
    if any(e['ev'] == 'in' for e in events(log)):
        break
    time.sleep(0.05)
os.kill(pk.pid, signal.SIGKILL)
pk.wait()
os.environ.update(env)
snap = heavy_slots.snapshot(heavy_slots.settings({}), measure_fn=lambda: {'ram_free_gb': 8.0, 'pressure': 1})
holders = list((SCR / 'c5').rglob('*.holder.json')) + list((SCR / 'c5' / 'state').glob('slot-*.json'))
check('5 tiến trình giữ slot bị kill -9: slot tự nhả, file holder pid chết được dọn', snap['held'] == 0 and not holders,
      f"held={snap['held']} holders={holders}")

# (6) ramp + (7) cấu hình
young = {'slots': [{'held': True, 'holder': {'what': 'whisper', 'ep': 'E1', 't': time.time()}}], 'ram_free_gb': 8.0,
         'pressure': 1, 'night': False}
check('6 việc vừa mở < ramp_s thì chưa mở việc kế (đợi nó nạp RAM)',
      'chưa nạp xong RAM' in heavy_slots.admit_reason({**s, 'ramp_s': 45}, young, {'pid': 1, 'ep': 'E2'})
      and heavy_slots.admit_reason({**s, 'ramp_s': 0}, young, {'pid': 1, 'ep': 'E2'}) == '')
os.environ.update(env_for('c7'))
for k in [k for k in os.environ if k.startswith('SS_HEAVY_') and k != 'SS_HEAVY_STATE_DIR']:
    del os.environ[k]
(SCR / 'c7' / 'state').mkdir(parents=True, exist_ok=True)
(SCR / 'c7' / 'state' / 'config.yaml').write_text('max_slots: 3\nram_min_gb: 4\n', encoding='utf-8')
a7 = heavy_slots.settings({'max_slots': 5, 'ram_free_min_gb': 1.0, 'slots_night_hours': [22, 7]})
os.environ['SS_HEAVY_MAX_SLOTS'] = '1'
os.environ['SS_HEAVY_NIGHT_HOURS'] = 'off'
b7 = heavy_slots.settings({'max_slots': 5})
check('7 cấu hình: config.yaml máy đè config kênh; env SS_HEAVY_* đè tất cả',
      a7['max_slots'] == 3 and a7['ram_min_gb'] == 4 and a7['night_hours'] == [22, 7] and b7['max_slots'] == 1 and b7['night_hours'] is None,
      f'{a7} {b7}')
check('7b mặc định: 2 slot, RAM 2 GB, đêm 22–7, 1 tập', heavy_slots.DEFAULTS['max_slots'] == 2 and heavy_slots.DEFAULTS['ram_min_gb'] == 2.0
      and heavy_slots.DEFAULTS['night_hours'] == [22, 7] and heavy_slots.DEFAULTS['night_max_episodes'] == 1)

# (8) rz.heavy_slot đi qua semaphore; lồng nhau không lấy 2 lần
env = env_for('c8')
log8 = SCR / 'c8' / 'ev.jsonl'
RZW = f"""
import json, os, sys, time
sys.path.insert(0, {str(SCRIPTS)!r}); os.environ['RZ_CORE_ANY'] = '1'
import rz
rz.PROFILE.pop('priority', None)
rz.CFG.setdefault('v4', {{}})['heavy'] = {{'swap_max_gb': 10 ** 6, 'disk_free_min_gb': 0, 'disk_low_gb': 0, 'poll_s': 0.1}}
def w(ev):
    open({str(log8)!r}, 'a').write(json.dumps({{'n': sys.argv[1], 'ev': ev, 't': time.time()}}) + '\\n')
with rz.heavy_slot('rz-thu', sys.argv[1]):
    w('in')
    with rz.heavy_slot('long-nhau', sys.argv[1]):
        w('nested')
    time.sleep(1.0)
    w('out')
"""
ps = [subprocess.Popen([sys.executable, '-c', RZW, f'E95{i}'], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
      for i in range(3)]
r8 = [p.communicate(timeout=90) for p in ps]
ev = events(log8)
check('8a rz.heavy_slot: 3 tiến trình, không quá 2 cùng lúc, cả 3 xong',
      max_conc(ev) == 2 and all(p.returncode == 0 for p in ps), f'max={max_conc(ev)} rc={[p.returncode for p in ps]} {r8[0][1][-300:]}')
check('8b heavy_slot lồng nhau không lấy slot lần 2 (không tự khóa chết)', sum(e['ev'] == 'nested' for e in ev) == 3)
src = (SCRIPTS / 'gemini_run.py').read_text(encoding='utf-8')
check('8c gemini_run: lô chấm chương giới hạn theo slot + media chấm (ffmpeg/Whisper) đi qua heavy_slot',
      'rz.heavy_max_slots()' in src and "heavy_slot(f'qc-media" in src and "heavy_slot(f'qc-stage" in src)
wrapped = {f: "heavy_slot(" in (SCRIPTS / f).read_text(encoding='utf-8') for f in
           ('frame_check.py', 'render.py', 'prep_assets.py', 'voice.py', 'contact_sheet.py')}
check('8d frame_check, render (chunk, ghép bản cuối, 3 đoạn 480p), prep_assets, voice, contact_sheet đi qua heavy_slot',
      all(wrapped.values()) and "heavy_slot('final-concat'" in (SCRIPTS / 'render.py').read_text(encoding='utf-8')
      and "heavy_slot('review-parts'" in (SCRIPTS / 'render.py').read_text(encoding='utf-8'), str(wrapped))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
if not BAD:
    import shutil
    shutil.rmtree(SCR, ignore_errors=True)
sys.exit(0 if not BAD else 1)
