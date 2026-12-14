"""Hàng đợi việc nặng chung cho cả máy (luồng v4, V12): render, Whisper, nén nguồn, chụp minh họa.

  .venv/bin/python core/scripts/heavy.py run --what render --ep E003 -- .venv/bin/python core/scripts/render.py E003 --chapter ch01
  .venv/bin/python core/scripts/heavy.py run --what nen-nguon -- ffmpeg -i in.mp4 -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4
  .venv/bin/python core/scripts/heavy.py status          # ai đang giữ hàng đợi, máy còn bao nhiêu RAM/ổ

- Một khóa chung cho MỌI worktree trên máy: ~/.raumzeugen/heavy.lock (đổi bằng biến RZ_HEAVY_LOCK). Chỉ một việc nặng chạy một lúc:
  hai render, hoặc render cùng Whisper, làm máy 16 GB swap và Remotion bị ngắt vì thiếu RAM.
- Trước khi chạy, chờ tới khi máy đủ RAM trống, swap chưa quá ngưỡng và ổ còn chỗ (core/config.yaml v4.heavy). Chờ quá
  heavy.wait_max_min phút thì vẫn chạy và in cảnh báo (không treo tập vô hạn).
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
    sub.add_parser('status')
    a = ap.parse_args()
    if a.cmd == 'status':
        h = rz.heavy_holder()
        print('khóa:', str(rz.heavy_lock_path()))
        print('hàng đợi nặng:', json.dumps(h, ensure_ascii=False) if h else 'trống')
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
