"""Hàng đợi việc nặng chung cho cả máy (luồng v4, V12): render, Whisper, nén nguồn, chụp minh họa.

  .venv/bin/python core/scripts/heavy.py run --what render --ep E003 -- .venv/bin/python core/scripts/render.py E003 --chapter ch01
  .venv/bin/python core/scripts/heavy.py run --what nen-nguon -- ffmpeg -i in.mp4 -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4
  .venv/bin/python core/scripts/heavy.py status          # ai đang giữ hàng đợi, máy còn bao nhiêu RAM/ổ

- v1.7.2 (Sếp duyệt 2026-12-19, sau sự cố hết RAM 06:54): semaphore TOÀN MÁY tối đa 2 slot (gộp mọi tập, DE + EN), chỉ mở
  thêm khi RAM trống ≥ 2 GB và áp lực bộ nhớ macOS bình thường, đêm 22–7 chỉ 1 tập nặng. Slot 0 là khóa cũ
  ~/.raumzeugen/heavy.lock (đổi bằng RZ_HEAVY_LOCK), slot khác ở ~/.local/state/space-studio/heavy/. Chờ quá hạn thì thoát mã 76,
  KHÔNG chạy cố. Cấu hình và biến SS_HEAVY_*: xem scripts/heavy_slots.py.
- Tập trên core_ver cũ (E003-E005) dùng được bằng cách gọi file này từ bản main làm vỏ bọc lệnh: không cần upgrade-core.
  Từ E006 render.py và voice.py tự lấy khóa (rz.heavy_slot); lệnh lồng nhau không lấy khóa hai lần (biến RZ_HEAVY_HELD).
"""
import argparse
import json
import os
import subprocess
import sys

import rz


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('run')
    p.add_argument('--what', default='viec-nang')
    p.add_argument('--ep', default='')
    p.add_argument('argv', nargs=argparse.REMAINDER)
    ps = sub.add_parser('status')
    ps.add_argument('--json', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'status':
        import heavy_slots  # noqa: PLC0415
        snap = heavy_slots.snapshot(heavy_slots.settings((rz.CFG.get('v4') or {}).get('heavy') or {}))
        if a.json:
            print(json.dumps(snap, ensure_ascii=False, indent=1))
            return
        print(heavy_slots.format_status(snap))
        pwhy = rz.primary_channel_busy()
        if pwhy:
            print('priority yield:', pwhy)
        print('máy:', json.dumps(rz.machine_state(), ensure_ascii=False))
        return
    argv = a.argv[1:] if a.argv[:1] == ['--'] else a.argv
    if not argv:
        sys.exit('thiếu lệnh sau --')
    with rz.heavy_slot(a.what, a.ep):
        r = subprocess.run(argv, env={**os.environ, 'RZ_HEAVY_HELD': '1'})
    sys.exit(r.returncode)


if __name__ == '__main__':
    main()
