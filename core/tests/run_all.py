"""Chạy mọi test core một lượt, mỗi file một tiến trình riêng có trần thời gian; in bảng ĐẠT/TRƯỢT và thoát 1 khi có file trượt.

  .venv/bin/python core/tests/run_all.py                 # mọi core/tests/test_*.py
  .venv/bin/python core/tests/run_all.py regress v5      # chỉ file có tên chứa một trong các chuỗi
  .venv/bin/python core/tests/run_all.py --timeout 900

Không cần media của tập: test nào thiếu dữ liệu thật thì tự bỏ qua ca đó (in "bỏ qua"), không tính trượt.
Log từng file ở $TMPDIR/rz-tests/<tên>.log. Mỗi file chạy với TMPDIR riêng (rz-run-*), ĐẠT thì xóa ngay, TRƯỢT thì giữ để xem
(audit trước E006: test để lại ~4 GB thư mục tạm rz-* vì mkdtemp không dọn; doctor.py báo khi còn sót > 1 GB).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if HERE.parent.name == 'core':
    REPO = HERE.parents[1]
    SCRIPTS = REPO / 'core' / 'scripts'
else:
    REPO = HERE.parent
    SCRIPTS = REPO / 'scripts'


def smoke_test_plan_lint_autofix(timeout: int = 120) -> tuple[int, str]:
    """V8 (v5.4, sổ lỗi #117): chạy smoke-test `plan_lint.py --auto-fix --dry-run` và `--auto-fix` trên fixture
    rút gọn có cấu trúc như edl.json thật (E008/E010: cards59, shots, cuts, sfx, chapter_forbid_tags, infocard, hero, callouts)
    để bắt lỗi tích hợp/biến bị ghi đè trước khi đẩy lên main."""
    tmp = Path(tempfile.mkdtemp(prefix='rz-smoke-plan-lint-'))
    try:
        ep = tmp / 'E911_smoke'
        for d in ('build/public/img', 'qa'):
            (ep / d).mkdir(parents=True, exist_ok=True)
        (ep / 'status.yaml').write_text('code: E911\nstep: 4b-ke-hoach\nskin: raumzeugen\ncan_sep: false\ncards59: true\n', encoding='utf-8')
        (ep / 'log.md').write_text('# E911 smoke\n', encoding='utf-8')
        (ep / 'facts.md').write_text('| F01 | 20. Oktober 2018 · Kourou · 7 Jahre Flugzeit | ESA |\n', encoding='utf-8')
        (ep / 'footage.yaml').write_text(
            'F01:\n  file: media/raw/F01.mp4\n  title: Ariane 5 Start\n  year: 2018\n  kind: video\n  license: CC BY-SA 3.0 IGO (ESA)\n  tags: [launch]\n',
            encoding='utf-8',
        )
        (ep / 'images.yaml').write_text('', encoding='utf-8')
        (ep / 'oton.yaml').write_text('', encoding='utf-8')
        edl = {
            'year': 2018,
            'chapter_forbid_tags': {'ch02': ['has_mtm']},
            'sfx': [{'name': 'subhit', 'at': 5.6, 'vol': 0.08}],
            'scenes': [
                {'id': 's001', 'at': 0.0, 'kind': 'clip', 'src': 'F01', 'in': 0.0},
                {'id': 's002', 'at': 5.6, 'kind': 'clip', 'src': 'F01', 'in': 10.0,
                 'hero': {'at': 0.4, 'dur': 4.0, 'kicker': '20. Oktober 2018 · Kourou', 'head': '7 Jahre Flugzeit', 'pos': 'bl'},
                 'infocard': {'type': 'time', 'text': '20. Oktober 2018', 'at': 0.4, 'dur': 3.5}},
                {'id': 's003', 'at': 12.0, 'kind': 'clip', 'src': 'F01', 'in': 20.0},
            ],
        }
        (ep / 'edl.json').write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding='utf-8')
        tl = {
            'sources_start': 20.0, 'endscreen_start': 20.0, 'duration': 38.0,
            'chapters': [{'id': 'ch00', 'start': 0.0, 'title': '', 'titleDur': 0.0}],
            'segs': {'ch00_1': {'start': 0.0, 'end': 20.0, 'words': [{'w': 'Start', 's': 0.5, 'e': 1.0}]}},
            'scenes_ctx': [
                {'id': 's001', 'src': 'F01', 'year': 2018},
                {'id': 's002', 'src': 'F01', 'year': 2018},
                {'id': 's003', 'src': 'F01', 'year': 2018},
            ],
        }
        epi = {
            'cards59': True, 'duration': 38.0, 'endscreen': {'start': 20.0}, 'chapters': [], 'cards': [], 'otons': [], 'quotes': [],
            'scenes': [
                {'id': 's001', 'ch': 'ch00', 'start': 0.0, 'end': 5.6, 'kind': 'clip', 'src': 'clips/s001.mp4'},
                {'id': 's002', 'ch': 'ch00', 'start': 5.6, 'end': 12.0, 'kind': 'clip', 'src': 'clips/s002.mp4',
                 'hero': {'start': 6.0, 'dur': 4.0, 'kicker': '20. Oktober 2018 · Kourou', 'head': '7 Jahre Flugzeit', 'at': 'bl'},
                 'infocard': {'type': 'time', 'text': '20. Oktober 2018', 'start': 6.0, 'dur': 3.5}},
                {'id': 's003', 'ch': 'ch00', 'start': 12.0, 'end': 20.0, 'kind': 'clip', 'src': 'clips/s003.mp4'},
            ],
        }
        cuts = [
            {'id': 's001', 'src': 'F01', 'in': 0.0, 'dur': 5.6},
            {'id': 's002', 'src': 'F01', 'in': 10.0, 'dur': 6.4},
            {'id': 's003', 'src': 'F01', 'in': 20.0, 'dur': 8.0},
        ]
        aud = {'duration': 38.0, 'voice': [], 'oton': [], 'music': [], 'bed': [], 'speech': [[0.0, 20.0]],
               'sfx': [{'name': 'subhit', 'start': 5.6, 'vol': 0.08}]}
        (ep / 'build' / 'timeline.json').write_text(json.dumps(tl), encoding='utf-8')
        (ep / 'build' / 'episode.json').write_text(json.dumps(epi), encoding='utf-8')
        (ep / 'build' / 'cuts.json').write_text(json.dumps(cuts), encoding='utf-8')
        (ep / 'build' / 'audio_plan.json').write_text(json.dumps(aud), encoding='utf-8')
        (ep / 'qa' / 'shots.json').write_text(json.dumps({
            'F01_001': {'src': 'F01', 'start': 0.0, 'end': 9.0, 'vat': 'Start'},
            'F01_002': {'src': 'F01', 'start': 9.5, 'end': 19.0, 'vat': 'Flug'},
            'F01_003': {'src': 'F01', 'start': 19.5, 'end': 30.0, 'vat': 'Orbit'},
        }), encoding='utf-8')
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'RZ_CORE_ANY': '1', 'TMPDIR': str(tmp)}
        env.update({'RZ_HEAVY_LOCK': str(tmp / 'heavy.lock'), 'SS_HEAVY_STATE_DIR': str(tmp / 'heavy-state'),
                    'SS_HEAVY_RAM_MIN_GB': '0', 'SS_HEAVY_PRESSURE_MAX': '4', 'SS_HEAVY_NIGHT_HOURS': 'off', 'SS_HEAVY_RAMP_S': '0'})
        # 1. --auto-fix --dry-run phải chạy sạch, không traceback
        r1 = subprocess.run([sys.executable, str(SCRIPTS / 'plan_lint.py'), str(ep), '--auto-fix', '--dry-run'],
                            cwd=REPO, capture_output=True, text=True, timeout=timeout, env=env)
        out1 = (r1.stdout or '') + (r1.stderr or '')
        if r1.returncode != 0 or 'Traceback' in out1:
            return 1, f'dry-run failed (rc={r1.returncode}): {out1[-300:]}'
        # 2. --auto-fix đầy đủ (đi qua cả vòng _rows và cuối main() từng crash #117) phải KHÔNG crash Traceback/AttributeError
        r2 = subprocess.run([sys.executable, str(SCRIPTS / 'plan_lint.py'), str(ep), '--auto-fix'],
                            cwd=REPO, capture_output=True, text=True, timeout=timeout, env=env)
        out2 = (r2.stdout or '') + (r2.stderr or '')
        if 'Traceback' in out2 or 'AttributeError' in out2:
            return 1, f'auto-fix crashed (#117 regression): {out2[-300:]}'
        return 0, 'smoke-test plan_lint --auto-fix --dry-run & full ĐẠT (0 Traceback, chống #117)'
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('only', nargs='*')
    ap.add_argument('--timeout', type=int, default=900)
    a = ap.parse_args()
    files = sorted(HERE.glob('test_*.py'))
    if a.only:
        files = [f for f in files if any(s in f.name for s in a.only)]
    logd = Path(tempfile.gettempdir()) / 'rz-tests'
    logd.mkdir(exist_ok=True)
    bad = []
    t_all = time.time()
    for f in files:
        t0 = time.time()
        tmp = Path(tempfile.mkdtemp(prefix=f'rz-run-{f.stem}-'))
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'TMPDIR': str(tmp), 'RZ_TEST_NO_REAL_DRIVE': '1'}
        # v1.7.2: slot việc nặng của test tách khỏi máy thật (không giữ heavy.lock thật, không chờ tập đang chạy / RAM / giờ đêm)
        env.update({'RZ_HEAVY_LOCK': str(tmp / 'heavy.lock'), 'SS_HEAVY_STATE_DIR': str(tmp / 'heavy-state'),
                    'SS_HEAVY_RAM_MIN_GB': '0', 'SS_HEAVY_PRESSURE_MAX': '4', 'SS_HEAVY_NIGHT_HOURS': 'off', 'SS_HEAVY_RAMP_S': '0'})
        # Các bộ test hồi quy lõi DE cũ kiểm giá trị mặc định DE (config.defaults.yaml);
        # test_profile_en_e001 và test_v4 (kiểm doctor --strict của repo hiện tại) chạy với profile thật của repo
        if f.name not in ('test_profile_en_e001.py', 'test_v4.py') and (REPO / 'studio-profile.yaml').exists() and not os.environ.get('RZ_PROFILE'):
            env['RZ_PROFILE'] = '/dev/null'
        try:
            p = subprocess.run([sys.executable, str(f)], cwd=REPO, capture_output=True, text=True, timeout=a.timeout, env=env)
            rc, out = p.returncode, (p.stdout or '') + (p.stderr or '')
        except subprocess.TimeoutExpired as e:
            rc, out = 124, f'quá {a.timeout} s\n{e.stdout or ""}'
        (logd / f'{f.stem}.log').write_text(out if isinstance(out, str) else out.decode('utf-8', 'replace'))
        last = [l for l in str(out).strip().splitlines() if l.strip()][-1:] or ['']
        print(f"{'ĐẠT ' if rc == 0 else 'TRƯỢT'} {time.time() - t0:5.0f}s {f.name}: {last[0][:140]}", flush=True)
        if rc != 0:
            bad.append(f.name)
            print(f'      thư mục thử giữ lại: {tmp}')
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    total = len(files)
    if not a.only or any(s in 'smoke_plan_lint' for s in a.only):
        total += 1
        t0 = time.time()
        rc, out = smoke_test_plan_lint_autofix(timeout=min(a.timeout, 120))
        (logd / 'smoke_plan_lint.log').write_text(out, encoding='utf-8')
        print(f"{'ĐẠT ' if rc == 0 else 'TRƯỢT'} {time.time() - t0:5.0f}s smoke_plan_lint: {out[:140]}", flush=True)
        if rc != 0:
            bad.append('smoke_plan_lint')
    print(f'\n{total - len(bad)}/{total} file ĐẠT trong {time.time() - t_all:.0f}s; log ở {logd}')
    if bad:
        print('TRƯỢT: ' + ', '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
