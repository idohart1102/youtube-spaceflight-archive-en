"""Giới hạn việc nặng TOÀN MÁY (v1.7.2, Sếp duyệt 2026-12-19 sau sự cố hết RAM 06:54): semaphore bằng file + flock.

Luật:
1. Tối đa `max_slots` (mặc định 2) việc nặng cùng lúc trên cả máy, gộp mọi tập, mọi worktree, cả kênh DE và EN.
2. Chỉ mở thêm 1 việc nặng khi RAM trống (vm_stat: free + inactive + speculative + purgeable) ≥ `ram_min_gb` (2 GB)
   và macOS không báo áp lực bộ nhớ vàng/đỏ (sysctl kern.memorystatus_vm_pressure_level, dự phòng `memory_pressure -Q`).
   Vừa có việc nặng khởi động (< `ramp_s` giây) thì chờ nó nạp xong RAM rồi mới đo để mở việc tiếp.
3. Ban đêm (`night_hours`, mặc định 22–7) chỉ 1 TẬP nặng một lúc (cùng tập vẫn dùng được đủ slot).
Không đủ điều kiện thì CHỜ (log rõ lý do), quá `wait_max_min` thì thoát mã 76, không chạy cố.

Slot: slot 0 chính là khóa cũ ~/.raumzeugen/heavy.lock (tập trên lõi cũ vẫn lấy khóa này, nên hai cơ chế đếm chung, không
đá nhau); slot 1..N-1 là <state>/slot-N.lock. Giữ slot = giữ flock trên file; tiến trình chết thì nhân tự nhả khóa, file
holder (pid, tập, bước, giờ) của pid chết được dọn khi đọc. Quyết định cho vào đi qua <state>/admit.lock để hai tiến trình
không cùng đo RAM rồi cùng chạy.

Cấu hình (ưu tiên từ trên xuống): biến môi trường SS_HEAVY_* > <state>/config.yaml (dùng chung cả máy, cả 2 kênh)
> config v4.heavy (max_slots, ram_free_min_gb, slots_*) > mặc định ở DEFAULTS.
  SS_HEAVY_STATE_DIR      thư mục trạng thái (mặc định ~/.local/state/space-studio/heavy)
  SS_HEAVY_MAX_SLOTS      số slot (2)
  SS_HEAVY_RAM_MIN_GB     RAM trống tối thiểu để mở thêm (2.0)
  SS_HEAVY_PRESSURE_MAX   mức áp lực tối đa còn cho chạy: 1 = chỉ bình thường (mặc định), 2 = cho cả vàng, 4 = tắt kiểm
  SS_HEAVY_NIGHT_HOURS    "22-7" hoặc "off"
  SS_HEAVY_NIGHT_MAX_EPISODES  số tập nặng ban đêm (1)
  SS_HEAVY_WAIT_MAX_MIN   phút chờ tối đa (120)
  SS_HEAVY_POLL_S         giây giữa hai lần thử (10)
  SS_HEAVY_RAMP_S         giây chờ việc vừa mở nạp RAM trước khi đo để mở việc kế (45)
Xem trạng thái: `heavy.py status` (hoặc `heavy.py status --json`), `doctor.py`.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

WAIT_EXIT = 76  # chờ slot quá hạn: thoát mã riêng (75 là weekly limit Claude)

DEFAULTS = {
    'max_slots': 2,
    'ram_min_gb': 2.0,
    'pressure_max': 1,
    'night_hours': [22, 7],
    'night_max_episodes': 1,
    'wait_max_min': 120,
    'poll_s': 10.0,
    'ramp_s': 45.0,
}
ENV = {
    'max_slots': ('SS_HEAVY_MAX_SLOTS', int),
    'ram_min_gb': ('SS_HEAVY_RAM_MIN_GB', float),
    'pressure_max': ('SS_HEAVY_PRESSURE_MAX', int),
    'night_hours': ('SS_HEAVY_NIGHT_HOURS', str),
    'night_max_episodes': ('SS_HEAVY_NIGHT_MAX_EPISODES', int),
    'wait_max_min': ('SS_HEAVY_WAIT_MAX_MIN', float),
    'poll_s': ('SS_HEAVY_POLL_S', float),
    'ramp_s': ('SS_HEAVY_RAMP_S', float),
}
PRESSURE_NAME = {1: 'bình thường', 2: 'VÀNG', 4: 'ĐỎ'}


def legacy_lock() -> Path:
    """Slot 0 = khóa heavy.lock cũ (đường dẫn thật, đã resolve symlink ~/.space-studio/locks/heavy.lock)."""
    if os.environ.get('RZ_HEAVY_LOCK'):
        return Path(os.environ['RZ_HEAVY_LOCK'])
    return Path.home() / '.raumzeugen' / 'heavy.lock'


def state_dir() -> Path:
    if os.environ.get('SS_HEAVY_STATE_DIR'):
        return Path(os.environ['SS_HEAVY_STATE_DIR'])
    if os.environ.get('RZ_HEAVY_LOCK'):  # khóa cũ bị đổi (test, máy thử): trạng thái slot đi theo, không đụng máy thật
        return Path(os.environ['RZ_HEAVY_LOCK']).parent / 'space-studio-heavy'
    return Path.home() / '.local' / 'state' / 'space-studio' / 'heavy'


def _parse_hours(v) -> list[int] | None:
    if v in (None, '', False) or str(v).strip().lower() in ('off', 'none', 'no', 'false', '0'):
        return None
    if isinstance(v, (list, tuple)) and len(v) == 2:
        return [int(v[0]) % 24, int(v[1]) % 24]
    m = re.match(r'^\s*(\d{1,2})\s*[-–:,]\s*(\d{1,2})\s*$', str(v))
    return [int(m.group(1)) % 24, int(m.group(2)) % 24] if m else None


def settings(cfg_heavy: dict | None = None) -> dict:
    """Gộp cấu hình: DEFAULTS < config v4.heavy < <state>/config.yaml < SS_HEAVY_*."""
    s = dict(DEFAULTS)
    k = cfg_heavy or {}
    for src, dst in (('max_slots', 'max_slots'), ('ram_free_min_gb', 'ram_min_gb'), ('slots_pressure_max', 'pressure_max'),
                     ('slots_night_hours', 'night_hours'), ('slots_night_max_episodes', 'night_max_episodes'),
                     ('slots_wait_max_min', 'wait_max_min'), ('slots_poll_s', 'poll_s'), ('slots_ramp_s', 'ramp_s')):
        if src in k:
            s[dst] = k[src]
    f = state_dir() / 'config.yaml'
    if f.is_file():
        try:
            import yaml  # noqa: PLC0415
            s.update({kk: vv for kk, vv in (yaml.safe_load(f.read_text(encoding='utf-8')) or {}).items() if kk in DEFAULTS})
        except Exception as e:  # noqa: BLE001
            print(f'heavy_slots: bỏ qua {f} (đọc lỗi: {e})', file=sys.stderr)
    for key, (var, typ) in ENV.items():
        if os.environ.get(var, '') != '':
            s[key] = os.environ[var] if typ is str else typ(os.environ[var])
    s['night_hours'] = _parse_hours(s.get('night_hours'))
    s['max_slots'] = max(1, int(s['max_slots']))
    return s


def is_night(s: dict, now: dt.datetime | None = None) -> bool:
    h = s.get('night_hours')
    if not h:
        return False
    hr = (now or dt.datetime.now()).hour
    a, b = h
    return (a <= hr < b) if a < b else (hr >= a or hr < b)


# ---------- đo máy ----------

def ram_free_gb() -> float | None:
    try:
        vm = subprocess.run(['vm_stat'], capture_output=True, text=True, timeout=5).stdout
        page = int(re.search(r'page size of (\d+)', vm).group(1))
        pages = {kk: int(v) for kk, v in re.findall(r'^(Pages [a-z ]+):\s+(\d+)\.', vm, re.M)}
        free = sum(pages.get(f'Pages {x}', 0) for x in ('free', 'inactive', 'speculative', 'purgeable'))
        return round(free * page / 2 ** 30, 2)
    except (OSError, AttributeError, subprocess.SubprocessError, ValueError):
        return None


def pressure_level() -> int | None:
    """1 = bình thường, 2 = vàng (warn), 4 = đỏ (critical). sysctl trước, `memory_pressure -Q` dự phòng."""
    try:
        v = subprocess.run(['sysctl', '-n', 'kern.memorystatus_vm_pressure_level'], capture_output=True, text=True,
                           timeout=5).stdout.strip()
        if v:
            return int(v)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    try:
        out = subprocess.run(['memory_pressure', '-Q'], capture_output=True, text=True, timeout=10).stdout
        m = re.search(r'free percentage:\s*(\d+)%', out)
        if m:
            pct = int(m.group(1))
            return 1 if pct >= 25 else (2 if pct >= 10 else 4)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None


def measure() -> dict:
    return {'ram_free_gb': ram_free_gb(), 'pressure': pressure_level()}


# ---------- slot ----------

def slot_paths(s: dict) -> list[Path]:
    """Các file slot dùng được (đúng max_slots file: không bao giờ quá trần dù có tranh chấp)."""
    sd = state_dir()
    return [legacy_lock()] + [sd / f'slot-{i}.lock' for i in range(1, s['max_slots'])]


def _all_slot_paths(s: dict) -> list[Path]:
    """Mọi slot có thể đang bị giữ (kể cả slot cao hơn trần mới khi vừa hạ max_slots)."""
    seen = {str(p): p for p in slot_paths(s)}
    sd = state_dir()
    if sd.is_dir():
        for p in sorted(sd.glob('slot-*.lock')):
            seen.setdefault(str(p), p)
    return list(seen.values())


def _holder_file(lock: Path) -> Path:
    if lock == legacy_lock():
        return lock.resolve().with_suffix('.holder.json')  # chỗ lõi cũ đọc (rz.heavy_holder, Priority Yield)
    return lock.with_suffix('.json')


def _pid_alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def _is_held(lock: Path) -> bool:
    if not lock.exists():
        return False
    try:
        with open(lock, 'a') as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            fcntl.flock(f, fcntl.LOCK_UN)
            return False
    except OSError:
        return False


def _read_holder(lock: Path) -> dict | None:
    hf = _holder_file(lock)
    try:
        h = json.loads(hf.read_text(encoding='utf-8')) if hf.is_file() else None
    except (OSError, ValueError):
        h = None
    return h if isinstance(h, dict) else None


def _channel_of_root(root: str | None) -> str:
    if not root:
        return '?'
    try:
        txt = (Path(root) / 'studio-profile.yaml').read_text(encoding='utf-8')
        m = re.search(r'^channel_id:\s*["\']?([\w.-]+)', txt, re.M)
        if m:
            return m.group(1)
    except OSError:
        pass
    return Path(root).name


def episode_key(h: dict | None) -> str:
    """Khóa 'tập' để đếm luật đêm: kênh + mã tập (E002 DE khác E002 EN). Không mã tập thì mỗi tiến trình là một việc riêng."""
    if not h:
        return 'không-rõ'
    ep = str(h.get('ep') or '').split('_')[0].upper()
    if not ep:
        return f"pid:{h.get('pid')}"
    return f"{h.get('channel') or _channel_of_root(h.get('root'))}:{ep}"


def snapshot(s: dict | None = None, measure_fn=None) -> dict:
    """Ảnh chụp trạng thái slot + máy. Dọn file holder của pid đã chết / slot không còn ai giữ."""
    s = s or settings()
    rows = []
    for i, lock in enumerate(_all_slot_paths(s)):
        held = _is_held(lock)
        h = _read_holder(lock)
        if h and (not held or (h.get('pid') and not _pid_alive(h['pid']))):
            if not held:  # tự dọn: pid đã chết hoặc khóa đã nhả mà file holder còn sót
                with contextlib.suppress(OSError):
                    _holder_file(lock).unlink()
            h = None
        rows.append({'slot': i, 'path': str(lock), 'held': held, 'holder': h if held else None,
                     'in_cap': lock in slot_paths(s)})
    m = (measure_fn or measure)()
    return {'max_slots': s['max_slots'], 'held': sum(r['held'] for r in rows), 'slots': rows,
            'ram_free_gb': m.get('ram_free_gb'), 'pressure': m.get('pressure'), 'night': is_night(s),
            'settings': s, 'state_dir': str(state_dir())}


def admit_reason(s: dict, snap: dict, me: dict, now_ts: float | None = None) -> str:
    """'' nếu được mở thêm một việc nặng; ngược lại là lý do phải chờ."""
    why = []
    held = [r for r in snap['slots'] if r['held']]
    if len(held) >= s['max_slots']:
        who = ', '.join(f"{(r['holder'] or {}).get('ep') or '?'}/{(r['holder'] or {}).get('what') or '?'}" for r in held)
        why.append(f"đủ {len(held)}/{s['max_slots']} slot ({who})")
    ram = snap.get('ram_free_gb')
    if ram is not None and ram < float(s['ram_min_gb']):
        why.append(f"RAM trống {ram} GB < {s['ram_min_gb']} GB")
    pr = snap.get('pressure')
    if pr is not None and int(pr) > int(s['pressure_max']):
        why.append(f"áp lực bộ nhớ macOS {PRESSURE_NAME.get(int(pr), pr)}")
    t = time.time() if now_ts is None else now_ts
    young = [r for r in held if r['holder'] and t - float(r['holder'].get('t', 0)) < float(s['ramp_s'])]
    if young:
        why.append(f"việc vừa mở {young[0]['holder'].get('what')} chưa nạp xong RAM (< {int(s['ramp_s'])} s)")
    if snap.get('night'):
        mine = episode_key(me)
        eps = {episode_key(r['holder']) for r in held}
        eps.discard(mine)
        if len(eps) >= int(s['night_max_episodes']):
            why.append(f"chế độ đêm {s['night_hours'][0]}h–{s['night_hours'][1]}h: chỉ {s['night_max_episodes']} tập nặng, "
                       f"đang có {', '.join(sorted(eps))}")
    return '; '.join(why)


def _log(line: str) -> None:
    try:
        sd = state_dir()
        sd.mkdir(parents=True, exist_ok=True)
        with open(sd / 'heavy.log', 'a', encoding='utf-8') as f:
            f.write(f"{dt.datetime.now().isoformat(timespec='seconds')} pid={os.getpid()} {line}\n")
    except OSError:
        pass


@contextlib.contextmanager
def acquire(what: str, ep: str = '', channel: str = '', root: str = '', cfg_heavy: dict | None = None,
            measure_fn=None, extra_check=None):
    """Chờ tới khi được một slot rồi giữ nó trong khối with. Hết hạn chờ thì SystemExit(WAIT_EXIT)."""
    s = settings(cfg_heavy)
    sd = state_dir()
    sd.mkdir(parents=True, exist_ok=True)
    legacy_lock().parent.mkdir(parents=True, exist_ok=True)
    me = {'pid': os.getpid(), 'what': what, 'ep': ep, 'channel': channel, 'root': root}
    t0 = time.time()
    wait_max = float(s['wait_max_min']) * 60
    last_said, last_why = 0.0, None
    fh = lock = None
    while True:
        with open(sd / 'admit.lock', 'a') as adm:
            fcntl.flock(adm, fcntl.LOCK_EX)
            try:
                snap = snapshot(s, measure_fn)
                why = admit_reason(s, snap, me)
                if not why and extra_check:
                    why = extra_check() or ''
                if not why:
                    for cand in slot_paths(s):
                        f = open(cand, 'a')
                        try:
                            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        except BlockingIOError:
                            f.close()
                            continue
                        fh, lock = f, cand
                        break
                    if fh is None:
                        why = 'slot vừa bị tiến trình khác (lõi cũ) lấy'
                if fh is not None:
                    rec = {**me, 'slot': slot_paths(s).index(lock), 'ts': dt.datetime.now().isoformat(timespec='seconds'),
                           't': time.time(), 'ram_free_gb_at_start': snap.get('ram_free_gb'), 'pressure_at_start': snap.get('pressure')}
                    _holder_file(lock).write_text(json.dumps(rec, ensure_ascii=False), encoding='utf-8')
            finally:
                fcntl.flock(adm, fcntl.LOCK_UN)
        if fh is not None:
            break
        waited = time.time() - t0
        if waited >= wait_max:
            msg = (f'hàng đợi nặng: chờ quá {s["wait_max_min"]} phút, KHÔNG chạy {what} ({ep or "-"}): {why}. '
                   'Xem heavy.py status; chạy lại khi máy rảnh')
            _log(f'TIMEOUT what={what} ep={ep} why={why}')
            print(msg, file=sys.stderr, flush=True)
            raise SystemExit(WAIT_EXIT)
        if why != last_why or time.time() - last_said >= 300:
            print(f'hàng đợi nặng: CHỜ {what} ({ep or "-"}) — {why} [đã chờ {int(waited)} s, tối đa {int(wait_max)} s]', flush=True)
            _log(f'WAIT what={what} ep={ep} why={why}')
            last_said, last_why = time.time(), why
        time.sleep(float(s['poll_s']))
    idx = slot_paths(s).index(lock)
    _log(f'ACQUIRE slot={idx} what={what} ep={ep} waited={round(time.time() - t0, 1)}s')
    try:
        yield {'slot': idx, 'waited_s': time.time() - t0}
    finally:
        with contextlib.suppress(OSError):
            _holder_file(lock).unlink()
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        _log(f'RELEASE slot={idx} what={what} ep={ep}')


def format_status(snap: dict) -> str:
    s = snap['settings']
    nh = s.get('night_hours')
    night = f"{nh[0]}h–{nh[1]}h, {s['night_max_episodes']} tập" if nh else 'không cấu hình'
    lines = [f"slot việc nặng: {snap['held']}/{snap['max_slots']} đang giữ (thư mục {snap['state_dir']})",
             f"máy: RAM trống {snap['ram_free_gb']} GB (ngưỡng {s['ram_min_gb']}), áp lực "
             f"{PRESSURE_NAME.get(snap['pressure'], snap['pressure'])} (tối đa {PRESSURE_NAME.get(int(s['pressure_max']), s['pressure_max'])}), "
             f"đêm {'BẬT' if snap['night'] else 'tắt'} ({night})"]
    for r in snap['slots']:
        h = r['holder'] or {}
        tag = '' if r['in_cap'] else ' (ngoài trần mới)'
        if r['held']:
            lines.append(f"  slot {r['slot']}{tag}: GIỮ — pid {h.get('pid', '? (lõi cũ)')} {h.get('ep') or '-'} {h.get('what') or '-'} "
                         f"từ {h.get('ts') or '?'}")
        else:
            lines.append(f"  slot {r['slot']}{tag}: trống")
    return '\n'.join(lines)
