"""Khám nhanh bộ máy Raumzeugen (luồng v4, V13). Chạy đầu mỗi phiên điều phối và trong kiểm thử khô; chỉ đọc, không sửa gì.

  .venv/bin/python core/scripts/doctor.py            # máy + bảng làn tập + lint chữ luật cũ + vai Gemini
  .venv/bin/python core/scripts/doctor.py --strict   # mã thoát 1 khi còn chữ luật cũ hoặc vai Gemini trỏ file không có

1. Máy: RAM trống, swap, ổ, số tiến trình claude/codex/agy, ai đang giữ hàng đợi nặng (heavy.py), có đủ chỗ cho việc nặng không.
2. Bảng làn: mọi tập trên mọi worktree của repo (git worktree list): bước, cờ dừng, core_ver, hạn xóa media. Mỗi tập lấy bản
   status.yaml mới nhất (một tập có thể có bản chép cũ ở worktree khác).
3. Lint chữ luật cũ (config v4.retired): câu của luật đã thay còn sót trong AGENTS.md, docs/, skill. Dòng ghi rõ là luật cũ
   (có "thay", "luật cũ", "E001"...) thì bỏ qua.
4. Vai Gemini (gemini_run.ROLES): mọi file luật đưa vào lời nhắc phải có thật (sổ lỗi 65: thiếu dấu phẩy làm người chấm chương
   và bản cuối không nhận tờ luật).
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import rz

LEGACY_HINTS = ('thay luật', 'đã thay', 'luật cũ', 'E001', 'thay 3 giây', 'thay cho', 'trước đó', 'thay min_scene', '(thay ', 'v3 cũ')


def procs() -> dict:
    out = {'claude': 0, 'codex': 0, 'agy': 0, 'remotion': 0}
    try:
        ps = subprocess.run(['ps', '-Ao', 'command='], capture_output=True, text=True, timeout=5).stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        return out
    for l in ps:
        if '/bin/claude' in l or l.startswith('claude '):
            out['claude'] += 1
        elif 'codex' in l.lower():
            out['codex'] += 1
        elif re.search(r'(^|/)agy(\s|$)', l):
            out['agy'] += 1
        elif 'render_chunks.mjs' in l:
            out['remotion'] += 1
    return out


def worktrees() -> list[Path]:
    try:
        txt = subprocess.run(['git', '-C', str(rz.ROOT), 'worktree', 'list', '--porcelain'], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return [rz.ROOT]
    return [Path(l[9:]) for l in txt.splitlines() if l.startswith('worktree ')] or [rz.ROOT]


STAGES = [  # (tiền tố cổng, bước) theo thứ tự luồng; bước của tập = bước xa nhất đã có lượt chấm (ô step trong status.yaml hay bị cũ)
    (('promise', 'facts', 'script', 'coverage', 'hook'), '3-kich-ban'),
    (('lexicon', 'voice'), '4a-giong'),
    (('plan-lint', 'reuse'), '4b-ke-hoach'),
    (('prep-assets', 'asset', 'sheet'), '4c-4d-dung'),
    (('audio-master', 'frame-check:', 'chapter:'), '4e-chuong'),
    (('render-check', 'final', 'vs-reference', 'package', 'meta'), '6-ban-cuoi'),
]


def heavy_phase_warning(rows: list[dict] | None = None) -> str:
    """F5 v5.2: cảnh báo khi phát hiện ≥ 2 tập đang cùng ở bước nặng 4c–4e (nhắc chạy lệch pha 5–6 giờ)."""
    rows = board() if rows is None else rows
    heavy = [r for r in rows if not r.get('can_sep') and re.match(r'^4[cde](?:\b|-)', str(r.get('buoc') or ''))]
    if len(heavy) >= 2:
        who = ', '.join(f"{r['ma']} ({r['buoc']})" for r in heavy)
        return (f'CẢNH BÁO lệch pha (F5 v5.2): {len(heavy)} tập đang cùng ở bước nặng 4c–4e ({who}) — '
                'chạy lệch pha 5–6 giờ (tập B chỉ vào render khi tập A đã qua chấm chương; xem heavy.py status)')
    return ''


def step_of(ep: Path, st: dict) -> str:
    if str(st.get('step', '')).startswith('trong-kho') or st.get('published'):
        return str(st.get('step') or 'trong-kho')
    best = -1
    try:
        for g in rz.gates(ep):
            for i, (pre, _) in enumerate(STAGES):
                if any(g['gate'].startswith(x) for x in pre):
                    best = max(best, i)
    except Exception:  # noqa: BLE001
        pass
    return STAGES[best][1] if best >= 0 else str(st.get('step', '') or '2-tu-lieu')


def setup_misses() -> list[str]:
    """Worktree thiếu nối tắt .venv hoặc core/remotion/node_modules (V15): script không chạy được hoặc phải cài lại (tốn ổ)."""
    miss = []
    wts = worktrees()
    active = {r['worktree'] for r in board() if not str(r['buoc']).startswith('trong-kho')}
    for wt in wts[1:]:  # wts[0] là repo chính (git worktree list in trước), nơi giữ bản .venv/node_modules gốc
        if wt.name not in active:
            continue
        if not (wt / '.venv' / 'bin' / 'python').exists():
            miss.append(f'{wt.name}: thiếu .venv (nối tắt: ln -s "<repo chính>/.venv" .venv)')
        nm = wt / 'core' / 'remotion' / 'node_modules'
        if (wt / 'core' / 'remotion').exists() and not nm.exists():
            miss.append(f'{wt.name}: thiếu core/remotion/node_modules (nối tắt tới bản ở repo chính)')
        elif nm.exists() and not nm.is_symlink():
            miss.append(f'{wt.name}: core/remotion/node_modules là bản riêng (tốn ổ), nên nối tắt')
    return miss


def board() -> list[dict]:
    best = {}
    for wt in worktrees():
        for st_p in sorted((wt / 'episodes').glob('E[0-9][0-9][0-9]_*/status.yaml')):
            try:
                st = rz.load_yaml(st_p)
            except Exception:  # noqa: BLE001  một file hỏng không làm hỏng cả bảng
                continue
            code = st_p.parent.name[:4]
            row = {'ma': code, 'buoc': step_of(st_p.parent, st), 'can_sep': bool(st.get('can_sep')), 'core_ver': st.get('core_ver', ''),
                   'purge_at': '' if st.get('purged') else st.get('purge_at', ''), 'updated': str(st.get('updated', '')), 'worktree': wt.name}
            if code not in best or row['updated'] > best[code]['updated']:
                best[code] = row
    return [best[k] for k in sorted(best)]


def retired_hits() -> list[str]:
    pats = [(re.compile(r['pat'], re.I), r['note']) for r in ((rz.CFG.get('v4') or {}).get('retired') or [])]
    files = ([rz.ROOT / 'AGENTS.md'] if (rz.ROOT / 'AGENTS.md').exists() else []) + \
        sorted((rz.ROOT / 'docs').glob('*.md')) + \
        sorted((rz.ROOT / 'profile' / 'docs').glob('*.md')) + \
        sorted((rz.ROOT / '.agents' / 'skills').glob('*/SKILL.md'))
    hits = []
    for f in files:
        if not f.exists() or f.name in ('decisions.md', 'error-log.md'):  # sổ ghi lịch sử: được nhắc luật cũ
            continue
        for n, line in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            if any(h in line for h in LEGACY_HINTS) or re.match(r'\s*- \d+\.\d+ \(\d{4}-', line):  # dòng lịch sử phiên bản
                continue
            for p, note in pats:
                if p.search(line):
                    hits.append(f'{f.relative_to(rz.ROOT)}:{n}: {note}: "{line.strip()[:110]}"')
    return hits


def script_refs() -> list[str]:
    """Tên script .py được nhắc trong luật, skill, brief, cấu hình và code mà không có file (audit trước E006: render.py nhắc
    script dựng tập không tồn tại). Sổ lịch sử (decisions, error-log) được nhắc tên cũ."""
    have = {p.name for d in (rz.CORE / 'scripts', rz.CORE / 'scripts' / 'adaptation', rz.CORE / 'tests') for p in d.glob('*.py')} | \
        {p.name for p in (rz.ROOT / '.agents' / 'skills').rglob('*.py')}
    files = [rz.ROOT / 'AGENTS.md', rz.CORE / 'config.yaml', rz.CORE / 'config.defaults.yaml', rz.CORE / 'runner_perms.yaml'] + \
        sorted((rz.ROOT / 'docs').glob('*.md')) + sorted((rz.ROOT / 'profile' / 'docs').glob('*.md')) + \
        sorted((rz.ROOT / '.agents' / 'skills').glob('*/SKILL.md')) + sorted((rz.CORE / 'templates' / 'briefs').glob('*.md')) + \
        sorted((rz.CORE / 'scripts').glob('*.py'))
    out = []
    for f in files:
        if f.name in ('decisions.md', 'error-log.md') or not f.exists():
            continue
        for n, line in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            for m in re.finditer(r'\b([a-z][a-z0-9_]+\.py)\b', line):
                if m.group(1) not in have:
                    out.append(f'{f.relative_to(rz.ROOT)}:{n}: nhắc {m.group(1)} (không có file)')
    return out


def role_misses() -> list[str]:
    import gemini_run  # noqa: PLC0415
    miss = []
    for role, spec in gemini_run.ROLES.items():
        for sp in spec[2]:
            path = sp.partition('#')[0]
            if path.startswith('@'):
                continue
            resolved = rz.lexicon_path() if path == 'core/lexicon.yaml' else rz.doc_path(path)
            if not resolved.exists():
                miss.append(f'{role}: {path}')
            elif '#' in sp and '## ' + sp.partition('#')[2] not in resolved.read_text(encoding='utf-8'):
                miss.append(f'{role}: {path} không có mục "## {sp.partition("#")[2]}" (người chấm nhận cả file, sổ lỗi 65)')
    return miss


def core_manifest_problems() -> list[str]:
    """Kiểm khớp SHA256 từng file trong core/.core-manifest.json (cấm sửa tay lệch Bộ Máy Lõi; loại trừ lexicon*.yaml)."""
    mp = rz.CORE / '.core-manifest.json'
    if not mp.exists():
        return []
    man = rz.load_json(mp, {}) or {}
    files_sha = man.get('files_sha256') or {}
    bad = []
    import hashlib  # noqa: PLC0415
    for rel, want in sorted(files_sha.items()):
        if Path(rel).name in rz.DATA_SHARED:
            continue
        p = rz.ROOT / rel
        if not p.exists():
            bad.append(f'{rel}: thiếu file (khai trong core/.core-manifest.json)')
            continue
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if got != want:
            bad.append(f'{rel}: SHA256 lệch Lõi ({got[:12]} ≠ {want[:12]}); sửa ở space-studio-core rồi chạy core_sync.py')
    return bad


def _parse_semver(tag: str) -> tuple[int, int, int] | None:
    m = re.match(r'^v?(\d+)\.(\d+)\.(\d+)', str(tag or '').strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def core_lag_warning() -> str:
    """Cảnh báo nếu kênh tụt sau tag Lõi mới nhất > 1 phiên bản phụ (Profile Contract mục 12)."""
    mp = rz.CORE / '.core-manifest.json'
    if not mp.exists():
        return ''
    man = rz.load_json(mp, {}) or {}
    cur = _parse_semver(man.get('tag', ''))
    if not cur:
        return ''
    core_repo = rz.profile().get('core_repo') or str(rz.ROOT.parent / 'space-studio-core')
    cp = Path(core_repo) if Path(core_repo).is_absolute() else (rz.ROOT / core_repo)
    if not (cp / '.git').exists():
        return ''
    try:
        tags = subprocess.run(['git', '-C', str(cp), 'tag', '--list', 'v*'], capture_output=True, text=True, timeout=5).stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        return ''
    parsed = [(v, t) for t in tags if (v := _parse_semver(t)) is not None]
    if not parsed:
        return ''
    latest_v, latest_t = max(parsed, key=lambda x: x[0])
    if latest_v[0] > cur[0] or (latest_v[0] == cur[0] and latest_v[1] - cur[1] > 1):
        return (f"CẢNH BÁO tụt phiên bản Lõi: kênh đang ở {man.get('tag')} trong khi space-studio-core đã có {latest_t} "
                '(lệch > 1 phiên bản phụ); chạy core_sync.py ở khoảng nghỉ giữa tập')
    return ''


def en_quota_guard(q: dict | None = None, mode: str = 'standalone') -> dict:
    """Công thức chặn cứng Quỹ tuần Claude cho kênh phụ/EN (Final v7.0 mục 4 & Phụ lục C):
    quỹ_7_ngày + $140 (dự phòng DE 48h) + đệm_EN ($35 adapt / $60 standalone) <= $1.000 (exit 75 nếu vượt)."""
    q = q or claude_quota()
    qcfg = ((rz.CFG.get('v54') or {}).get('quota') or {})
    de_res = float(qcfg.get('de_reserve_usd', 140.0))
    buf = float(qcfg.get('en_buffer_adapt_usd', 35.0) if mode == 'adapt' else qcfg.get('en_buffer_standalone_usd', 60.0))
    cap = float(qcfg.get('en_cap_usd', 1000.0))
    projected = round(float(q['total_usd']) + de_res + buf, 2)
    ok = projected <= cap
    return {
        'ok': ok,
        'mode': mode,
        'total_usd': q['total_usd'],
        'de_reserve_usd': de_res,
        'en_buffer_usd': buf,
        'projected_usd': projected,
        'cap_usd': cap,
        'exit_code': 0 if ok else 75,
        'detail': (f"quỹ 7 ngày ${q['total_usd']:,.2f} + dự phòng DE ${de_res:,.0f} + đệm EN ({mode}) ${buf:,.0f} "
                   f"= ${projected:,.2f} {'≤' if ok else '>'} trần ${cap:,.0f}"),
    }


def auto_purge(ms: dict | None = None, dry: bool = False) -> list[str]:
    """A9 (tổng kết E001-E005): ổ trống dưới v4.heavy.disk_low_gb (30) thì tự chạy deliver.py --purge-due ở mọi worktree có tập
    đã giao kho chưa dọn. deliver.py xóa tập đến hạn 12 giờ, và (B7, Sếp duyệt 2026-12-08) tập chưa đến hạn khi video đã trên
    Drive và đối chiếu md5 xong. Ổ dưới v4.heavy.disk_free_min_gb (10) sau khi dọn thì hàng đợi nặng chặn cứng. Trả các dòng đã làm."""
    k = (rz.CFG.get('v4') or {}).get('heavy') or {}
    ms = ms or rz.machine_state()
    low = k.get('disk_low_gb', 30)
    if ms['disk_free_gb'] >= low:
        return []
    today = dt.datetime.now().isoformat(timespec='minutes')
    done = []
    for wt in {r['worktree']: r for r in board() if r['purge_at']}:  # B7: cả tập chưa đến hạn (deliver.py tự xét md5 + ổ)
        root = next((w for w in worktrees() if w.name == wt), None)
        py = root / '.venv' / 'bin' / 'python' if root else None
        if not py or not py.exists():
            done.append(f'{wt}: bỏ qua, thiếu .venv')
            continue
        cmd = [str(py), str(root / 'core' / 'scripts' / 'deliver.py'), '--purge-due'] + (['--dry-run'] if dry else [])
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=1800)
        done.append(f'{wt}: deliver.py --purge-due{" --dry-run" if dry else ""} → ' + (r.stdout.strip().replace(chr(10), '; ') or r.stderr[-200:]))
    if done:
        print(f'ổ trống {ms["disk_free_gb"]} GB < {low} GB: tự dọn media đến hạn')
        for d in done:
            print('  ' + d)
    return done


def tmp_leak(limit_gb: float = 1.0) -> str:
    """Thư mục rz-* do test/script để lại trong thư mục tạm (audit trước E006: ~4 GB sót, ổ còn 16 GB). Chỉ báo, không xóa."""
    import tempfile  # noqa: PLC0415
    tot, n = 0, 0
    for d in Path(tempfile.gettempdir()).glob('rz-*'):
        if d.is_dir():
            n += 1
            tot += sum(f.stat().st_size for f in d.rglob('*') if f.is_file() and not f.is_symlink())
    gb = tot / 2 ** 30
    return f'{n} thư mục rz-* trong {tempfile.gettempdir()} chiếm {gb:.1f} GB (> {limit_gb} GB): xem rồi xóa tay' if gb > limit_gb else ''


# ---------- V2 (v5.4): Cảnh báo sớm hạn mức Claude tuần toàn máy (--quota) ----------
# Đơn giá theo research/model-roles-v5-data/gia-claude.md ($ / 1 triệu token):
# (in, out, cache_read, cache_write_5m, cache_write_1h)
CLAUDE_RATES = {
    'opus': (4.00, 20.00, 0.20, 5.00, 8.00),
    'sonnet': (2.00, 10.00, 0.10, 2.50, 4.00),
    'haiku': (0.10, 0.50, 0.01, 0.125, 0.20),
    'fable': (8.00, 40.00, 0.20, 10.00, 16.00),
    'mythos': (8.00, 40.00, 0.20, 10.00, 16.00),
}


def _claude_rate(model: str) -> tuple[float, float, float, float, float]:
    ml = str(model or '').lower()
    for k, r in CLAUDE_RATES.items():
        if k in ml:
            return r
    return CLAUDE_RATES['sonnet']


def _msg_cost_usd(model: str, usage: dict) -> float:
    r_in, r_out, r_read, r_w5, r_w1h = _claude_rate(model)
    n_in = int(usage.get('input_tokens') or 0)
    n_out = int(usage.get('output_tokens') or 0)
    n_read = int(usage.get('cache_read_input_tokens') or 0)
    cc = usage.get('cache_creation') if isinstance(usage.get('cache_creation'), dict) else {}
    if cc and ('ephemeral_5m_input_tokens' in cc or 'ephemeral_1h_input_tokens' in cc):
        n_w5 = int(cc.get('ephemeral_5m_input_tokens') or 0)
        n_w1h = int(cc.get('ephemeral_1h_input_tokens') or 0)
    else:
        n_w5 = 0
        n_w1h = int(usage.get('cache_creation_input_tokens') or 0)
    return (n_in * r_in + n_out * r_out + n_read * r_read + n_w5 * r_w5 + n_w1h * r_w1h) / 1_000_000.0


def _parse_iso_utc(ts: str) -> dt.datetime | None:
    if not ts:
        return None
    try:
        s = str(ts).strip()
        if s.endswith('Z'):
            s = s[:-1] + '+00:00'
        d = dt.datetime.fromisoformat(s)
        return d.astimezone(dt.timezone.utc) if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def claude_quota(days: int | None = None, base_dir: Path | None = None, now: dt.datetime | None = None,
                 warn_usd: float | None = None, red_usd: float | None = None) -> dict:
    """V2 (v5.4): đọc ~/.claude/projects/*/*.jsonl và */subagents/*.jsonl trong `days` ngày gần nhất,
    loại trùng theo message.id, quy đổi API-eq USD theo research/model-roles-v5-data/gia-claude.md."""
    qcfg = ((rz.CFG.get('v54') or {}).get('quota') or {})
    days = int(days if days is not None else qcfg.get('window_days', 7))
    warn_usd = float(warn_usd if warn_usd is not None else qcfg.get('warn_usd', 1000.0))
    red_usd = float(red_usd if red_usd is not None else qcfg.get('red_usd', 1400.0))
    now_utc = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    cutoff = now_utc - dt.timedelta(days=days)
    root = Path(base_dir) if base_dir is not None else (Path.home() / '.claude' / 'projects')

    seen: dict[str, tuple[int, str, str, float]] = {}  # msg_id -> (rank_out, day, project, usd)
    anon_idx = 0
    if root.exists():
        files = list(root.glob('*/*.jsonl')) + list(root.glob('*/*/subagents/*.jsonl'))
        min_mtime = cutoff.timestamp() - 86400
        for p in files:
            try:
                if p.stat().st_mtime < min_mtime:
                    continue
                proj = p.relative_to(root).parts[0]
                fh = p.open('r', encoding='utf-8', errors='ignore')
            except OSError:
                continue
            with fh:
                for line in fh:
                    if '"usage"' not in line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    t = _parse_iso_utc(rec.get('timestamp', ''))
                    if t is None or t < cutoff or t > now_utc + dt.timedelta(minutes=5):
                        continue
                    msg = rec.get('message') if isinstance(rec.get('message'), dict) else {}
                    usage = msg.get('usage') if isinstance(msg.get('usage'), dict) else None
                    if not usage:
                        continue
                    mid = str(msg.get('id') or '')
                    if not mid:
                        anon_idx += 1
                        mid = f'_anon_{p.name}_{anon_idx}'
                    model = str(msg.get('model') or rec.get('model') or '')
                    usd = _msg_cost_usd(model, usage)
                    rank = int(usage.get('output_tokens') or 0) * 10**9 + int(usage.get('cache_creation_input_tokens') or 0) + int(usage.get('cache_read_input_tokens') or 0)
                    day = t.astimezone().strftime('%Y-%m-%d')
                    prev = seen.get(mid)
                    if prev is None or rank >= prev[0]:
                        seen[mid] = (rank, day, proj, usd)

    by_day: dict[str, float] = {}
    by_project: dict[str, float] = {}
    total = 0.0
    for _, day, proj, usd in seen.values():
        total += usd
        by_day[day] = by_day.get(day, 0.0) + usd
        by_project[proj] = by_project.get(proj, 0.0) + usd
    total = round(total, 2)
    level = 'ĐỎ' if total >= red_usd else ('VÀNG' if total >= warn_usd else 'XANH')
    return {
        'days': days,
        'total_usd': total,
        'level': level,
        'warn_usd': warn_usd,
        'red_usd': red_usd,
        'messages': len(seen),
        'by_day': {k: round(v, 2) for k, v in sorted(by_day.items())},
        'by_project': sorted(((k, round(v, 2)) for k, v in by_project.items()), key=lambda kv: -kv[1]),
    }


def format_quota(q: dict) -> str:
    lines = [
        f"== Hạn mức tuần Claude toàn máy ({q['days']} ngày gần nhất, V2 v5.4)",
        f"Tổng API-eq: ${q['total_usd']:,.2f} ({q['messages']:,} lượt, mức {q['level']}; VÀNG ≥ ${q['warn_usd']:,.0f}, ĐỎ ≥ ${q['red_usd']:,.0f})",
    ]
    if q['level'] == 'ĐỎ':
        lines.append('CẢNH BÁO ĐỎ: gần chạm weekly limit Claude — cân nhắc giãn phiên Opus và KHÔNG tự đổi model khi chạm limit (luật v5.4).')
    elif q['level'] == 'VÀNG':
        lines.append('CẢNH BÁO VÀNG: đã vượt ngưỡng cảnh báo tuần — gom 2 chương/phiên Opus (V1) và ưu tiên chốt tập đang chạy.')
    if q['by_day']:
        lines.append('Theo ngày: ' + ', '.join(f'{d}: ${v:,.2f}' for d, v in q['by_day'].items()))
    if q['by_project']:
        top = ', '.join(f'{p}: ${v:,.2f}' for p, v in q['by_project'][:6])
        lines.append(f'Top dự án: {top}')
    return '\n'.join(lines)


# ---------- V7 (v5.4): Pre-flight kiểm tra tài nguyên & credit trước khi mở tập (--preflight) ----------
def _probe_tts(min_credits: int) -> dict:
    strict_sec = rz.profile().get('priority') == 'secondary'
    if not shutil.which('tts'):
        return {'status': 'ĐỎ' if strict_sec else 'CẢNH BÁO', 'ok': not strict_sec, 'credits': None,
                'detail': 'không thấy lệnh tts trong PATH' + (' (kênh phụ bắt buộc đọc được số dư TTS)' if strict_sec else '')}
    try:
        r = subprocess.run(['tts', 'credits'], capture_output=True, text=True, timeout=4)
        raw = (r.stdout or '') + '\n' + (r.stderr or '')
        credits = None
        m_json = re.search(r'\{.*\}', raw, re.S)
        if m_json:
            try:
                obj = json.loads(m_json.group(0))
                data = obj.get('data') if isinstance(obj.get('data'), dict) else obj
                if isinstance(data, dict) and data.get('credits') is not None:
                    credits = float(data['credits'])
            except (json.JSONDecodeError, ValueError, TypeError):
                pass
        if credits is None:
            m_num = re.search(r'credits["\']?\s*[:=]\s*([\d.,]+)', raw, re.I)
            if m_num:
                credits = float(m_num.group(1).replace(',', ''))
        if credits is None:
            return {'status': 'ĐỎ' if strict_sec else 'CẢNH BÁO', 'ok': not strict_sec, 'credits': None,
                    'detail': f'không đọc được số dư KingCong TTS (rc={r.returncode}): {raw.strip()[:120]}'}
        if credits < min_credits:
            return {'status': 'ĐỎ', 'ok': False, 'credits': credits,
                    'detail': f'KingCong TTS chỉ còn {credits:,.0f} credits (< {min_credits}): nạp thêm trước khi mở tập'}
        return {'status': 'XANH', 'ok': True, 'credits': credits, 'detail': f'KingCong TTS còn {credits:,.0f} credits (≥ {min_credits})'}
    except (OSError, subprocess.SubprocessError) as e:
        return {'status': 'ĐỎ' if strict_sec else 'CẢNH BÁO', 'ok': not strict_sec, 'credits': None,
                'detail': f'không gọi được `tts credits`: {e}'}


def _probe_agy() -> dict:
    if not shutil.which('agy'):
        return {'status': 'ĐỎ', 'ok': False, 'detail': 'không thấy lệnh agy trong PATH (cần cho Neon Med/High/Low)'}
    try:
        r = subprocess.run(['agy', '--version'], capture_output=True, text=True, timeout=3)
        ver = (r.stdout or r.stderr or '').strip().splitlines()[:1]
        if r.returncode == 0:
            return {'status': 'XANH', 'ok': True, 'detail': f"agy sẵn sàng ({ver[0] if ver else 'ok'})"}
        return {'status': 'ĐỎ', 'ok': False, 'detail': f'agy lỗi (rc={r.returncode}): {ver[0] if ver else ""}'}
    except (OSError, subprocess.SubprocessError) as e:
        return {'status': 'ĐỎ', 'ok': False, 'detail': f'agy không phản hồi: {e}'}


def _probe_ninerouter() -> dict:
    base = os.environ.get('NINEROUTER_BASE_URL', 'http://localhost:20128/v1').rstrip('/')
    url = f'{base}/models'
    headers = {'User-Agent': 'raumzeugen-preflight/1.0'}
    try:
        import gpt_review  # noqa: PLC0415
        key = gpt_review.ninerouter_key()
        if key:
            headers['Authorization'] = f'Bearer {key}'
    except Exception:  # noqa: BLE001
        key = os.environ.get('NINEROUTER_API_KEY', '').strip()
        if key:
            headers['Authorization'] = f'Bearer {key}'
    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            body = resp.read().decode('utf-8', 'ignore')
            want = rz.CFG['models'].get('gpt_review', 'cx/gpt-6.2-sol')
            has_model = want in body
            return {'status': 'XANH', 'ok': True,
                    'detail': f'9router {base} HTTP {resp.status}' + (f' (có {want})' if has_model else '')}
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return {'status': 'CẢNH BÁO', 'ok': True, 'detail': f'9router {base} sống (HTTP {e.code}, kiểm tra NINEROUTER_API_KEY)'}
        return {'status': 'ĐỎ', 'ok': False, 'detail': f'9router {base} lỗi HTTP {e.code}'}
    except (OSError, urllib.error.URLError, TimeoutError) as e:
        return {'status': 'ĐỎ', 'ok': False, 'detail': f'9router {base} không kết nối được: {e}'}


def _probe_vidiq(min_credits: int) -> dict:
    raw = os.environ.get('VIDIQ_CREDITS', '').strip()
    if not raw:
        p = Path.home() / '.vidiq' / 'credits.json'
        if p.exists():
            try:
                d = json.loads(p.read_text(encoding='utf-8'))
                if isinstance(d, dict) and d.get('credits') is not None:
                    raw = str(d['credits'])
            except (OSError, json.JSONDecodeError):
                pass
    if not raw:
        return {'status': 'THÔNG TIN', 'ok': True, 'credits': None, 'suggest_hold': False,
                'detail': f'chưa cấu hình số dư vidIQ tự động (nếu < {min_credits} gợi ý đặt thumb_hold_vidiq=true)'}
    try:
        val = float(raw)
    except ValueError:
        return {'status': 'CẢNH BÁO', 'ok': True, 'credits': None, 'suggest_hold': False,
                'detail': f'VIDIQ_CREDITS không hợp lệ: {raw}'}
    if val < min_credits:
        return {'status': 'VÀNG', 'ok': True, 'credits': val, 'suggest_hold': True,
                'detail': f'vidIQ còn {val:g} credits (< {min_credits}): gợi ý đặt thumb_hold_vidiq: true'}
    return {'status': 'XANH', 'ok': True, 'credits': val, 'suggest_hold': False,
            'detail': f'vidIQ còn {val:g} credits (≥ {min_credits})'}


def vidiq_en_allowed(need_credits: int = 10, n_episodes: int = 1, probe_fn=None) -> tuple[bool, str]:
    """Chốt bảo vệ quỹ vidIQ cho kênh phụ EN (B4): luôn chừa cứng `vidiq_de_reserve` (120) cho DE.
    Cần số dư rõ ràng >= max(vidiq_min_credits (130), 120 + need_credits * n_episodes).
    Không đọc được số dư hoặc dưới sàn -> trả (False, lý do) để ép rẽ Nhánh B (allow_mcp=False)."""
    if rz.profile().get('priority') != 'secondary':
        return True, 'kênh chính'
    pcfg = ((rz.CFG.get('v54') or {}).get('preflight') or {})
    de_res = int(pcfg.get('vidiq_de_reserve', 120))
    en_min = int(pcfg.get('vidiq_min_credits', 130))
    req = max(en_min, de_res + int(need_credits) * max(1, int(n_episodes)))
    res = (probe_fn or _probe_vidiq)(req)
    cr = res.get('credits')
    if cr is None:
        return False, f'không đọc được số dư vidIQ (cần ≥ {req}, chừa {de_res} cho DE) -> rẽ Nhánh B (tắt MCP)'
    if float(cr) < req:
        return False, f'vidIQ chỉ còn {cr:g} credits < {req} (chừa {de_res} cho DE) -> rẽ Nhánh B (tắt MCP)'
    return True, f'vidIQ còn {cr:g} credits (≥ {req})'


def preflight(probe_tts=None, probe_agy=None, probe_9router=None, probe_quota=None, probe_vidiq=None, mode: str = 'standalone') -> dict:
    """V7 (v5.4) + chốt bảo vệ đa kênh: kiểm nhanh tài nguyên, credit, sàn TTS/vidIQ và công thức quỹ tuần EN."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
    pcfg = ((rz.CFG.get('v54') or {}).get('preflight') or {})
    tts_min = int(pcfg.get('tts_min_credits', 250))
    vidiq_min = int(pcfg.get('vidiq_min_credits', 10))
    with ThreadPoolExecutor(max_workers=5) as ex:
        f_tts = ex.submit(probe_tts or _probe_tts, tts_min)
        f_agy = ex.submit(probe_agy or _probe_agy)
        f_nr = ex.submit(probe_9router or _probe_ninerouter)
        f_q = ex.submit(probe_quota or claude_quota)
        f_vq = ex.submit(probe_vidiq or _probe_vidiq, vidiq_min)
        tts_r, agy_r, nr_r, q_r, vq_r = f_tts.result(), f_agy.result(), f_nr.result(), f_q.result(), f_vq.result()
    eq = en_quota_guard(q_r, mode=mode) if rz.profile().get('priority') == 'secondary' else None
    ok = bool(tts_r['ok'] and agy_r['ok'] and nr_r['ok'] and (eq is None or eq['ok']))
    return {
        'ok': ok,
        'tts': tts_r,
        'agy': agy_r,
        'ninerouter': nr_r,
        'quota': q_r,
        'en_quota': eq,
        'vidiq': vq_r,
    }


def format_preflight(pf: dict) -> str:
    q = pf['quota']
    lines = [
        '== Pre-flight trước khi mở tập (V7 v5.4)',
        f"- TTS (KingCong): [{pf['tts']['status']}] {pf['tts']['detail']}",
        f"- Antigravity (agy): [{pf['agy']['status']}] {pf['agy']['detail']}",
        f"- 9router (GPT soi): [{pf['ninerouter']['status']}] {pf['ninerouter']['detail']}",
        f"- Claude tuần (7 ngày): [{q['level']}] ${q['total_usd']:,.2f} / VÀNG ${q['warn_usd']:,.0f} / ĐỎ ${q['red_usd']:,.0f}",
    ]
    if pf.get('en_quota'):
        eq = pf['en_quota']
        lines.append(f"- Chốt quỹ EN ({eq['mode']}): [{'XANH' if eq['ok'] else 'ĐỎ (exit 75)'}] {eq['detail']}")
    lines += [
        f"- vidIQ: [{pf['vidiq']['status']}] {pf['vidiq']['detail']}",
        f"Kết luận pre-flight: {'ĐẠT' if pf['ok'] else 'CHẶN (có mục ĐỎ)'}",
    ]
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--no-board', action='store_true')
    ap.add_argument('--no-purge', action='store_true', help='ổ thấp: chỉ chạy thử --purge-due, không xóa')
    ap.add_argument('--quota', action='store_true', help='V2 v5.4: báo cáo hạn mức tuần Claude toàn máy (7 ngày gần nhất, API-eq USD)')
    ap.add_argument('--preflight', action='store_true', help='V7 v5.4: kiểm tra nhanh tài nguyên & credit trước khi mở tập (< 10 s)')
    ap.add_argument('--mode', choices=['adapt', 'standalone'], default='standalone', help='chế độ tập EN để tính đệm quỹ tuần Claude ($35/$60)')
    a = ap.parse_args()
    if a.quota and not a.preflight and not a.strict:
        q = claude_quota()
        print(format_quota(q))
        if rz.profile().get('priority') == 'secondary':
            eq = en_quota_guard(q, mode=a.mode)
            print(f"Chốt quỹ EN ({a.mode}): {'ĐẠT' if eq['ok'] else 'CHẶN'} — {eq['detail']}")
            if not eq['ok']:
                sys.exit(eq['exit_code'])
        return
    if a.preflight:
        pf = preflight(mode=a.mode)
        print(format_preflight(pf))
        if not pf['ok']:
            sys.exit(75 if pf.get('en_quota') and not pf['en_quota']['ok'] else 1)
        if not a.strict:
            return
    ms = rz.machine_state()
    why = rz.heavy_ready({**ms, 'ram_free_gb': None})  # RAM + áp lực do heavy_slots kiểm (v1.7.2)
    print('== Máy')
    print(f"RAM trống {ms['ram_free_gb']} GB, swap {ms['swap_used_gb']} GB, ổ trống {ms['disk_free_gb']} GB; tiến trình {procs()}")
    low = ((rz.CFG.get('v4') or {}).get('heavy') or {}).get('disk_low_gb', 30)
    if ms['disk_free_gb'] < low:
        print(f'CẢNH BÁO ổ trống {ms["disk_free_gb"]} GB < {low} GB (A9): dọn media đến hạn' + (' (chạy thử)' if a.no_purge else ''))
        auto_purge(ms, dry=a.no_purge)
    import heavy_slots  # noqa: PLC0415  v1.7.2: slot việc nặng toàn máy
    hsnap = heavy_slots.snapshot(heavy_slots.settings((rz.CFG.get('v4') or {}).get('heavy') or {}),
                                 measure_fn=lambda: {'ram_free_gb': ms.get('ram_free_gb'), 'pressure': ms.get('pressure')})
    hwhy = heavy_slots.admit_reason(hsnap['settings'], hsnap, {'pid': os.getpid(), 'ep': ''}, None)
    why = '; '.join(x for x in (hwhy, why) if x)
    print(heavy_slots.format_status(hsnap))
    print(f"việc nặng mới: {'CHỜ (' + why + ')' if why else 'chạy được'}")
    if not a.no_board:
        print('\n== Bảng làn tập (mọi worktree)')
        today = dt.datetime.now().isoformat(timespec='minutes')
        rows = board()
        for r in rows:
            due = ' XÓA MEDIA ĐẾN HẠN' if r['purge_at'] and str(r['purge_at']) <= today else ''
            print(f"{r['ma']}  {r['buoc'] or '-':<14} {'DỪNG ' if r['can_sep'] else ''}core {r['core_ver'] or '-'}  [{r['worktree']}]{due}")
        hpw = heavy_phase_warning(rows)
        if hpw:
            print(hpw)
    hits = retired_hits()
    print(f'\n== Chữ luật cũ còn sót: {len(hits)}')
    for h in hits:
        print('  ' + h)
    sm = setup_misses()
    print(f'\n== Worktree thiếu nối tắt: {len(sm)}')
    for m in sm:
        print('  ' + m)
    sr = script_refs()
    print(f'\n== Nhắc script không có file: {len(sr)}')
    for m in sr:
        print('  ' + m)
    miss = role_misses()
    print(f'\n== Vai Gemini trỏ file không có: {len(miss)}')
    for m in miss:
        print('  ' + m)
    import roles  # noqa: PLC0415
    import runner  # noqa: PLC0415
    rp = roles.check() + runner.check()
    print(f'\n== Phân vai v5 (roles_v5, runner_perms): {len(rp)} vấn đề')
    for m in rp:
        print('  ' + m)
    import errlog  # noqa: PLC0415
    ec = errlog.clashes(errlog.sources(), home_from=('origin/main', f'worktree {rz.ROOT.name}', 'worktree'))
    print(f'\n== Sổ lỗi trùng số giữa main và nhánh tập: {len(ec)}')
    for num, ks in ec:
        print(f'  số {num}: ' + ' | '.join(f'"{k[:60]}" ở {", ".join(w)}' for k, w in ks.items()))
    import undef_names  # noqa: PLC0415
    un = undef_names.check() + undef_names.check(sorted((rz.CORE / 'tests').glob('*.py')))
    print(f'\n== Tên dùng mà không định nghĩa trong core/scripts, core/tests: {len(un)}')
    for m in un:
        print('  ' + m)
    cm = core_manifest_problems()
    print(f'\n== Khớp SHA Bộ Máy Lõi (.core-manifest.json): {len(cm)} lệch')
    for m in cm:
        print('  ' + m)
    clag = core_lag_warning()
    if clag:
        print(f'\n{clag}')
    tl = tmp_leak()
    if tl:
        print(f'\nCẢNH BÁO thư mục thử sót: {tl}')
    if a.strict and (hits or miss or rp or ec or sr or un or cm):
        sys.exit(1)


if __name__ == '__main__':
    main()
