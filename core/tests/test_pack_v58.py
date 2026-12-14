"""Luật v5.8 (Sếp duyệt 2026-12-08, title-thumbnail-rules mục 2.1 điểm 14, 3.7; sổ tay A.12): cảnh báo máy của check_title.py
(R1 chữ > 4 từ, R2a chữ chết chóc, R5 > 1 con số, R8 nhãn thảm họa) và mốc áp + lời chào cuối của script_check.py.

  .venv/bin/python core/tests/test_pack_v58.py
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
import script_check  # noqa: E402

CT = REPO / '.agents' / 'skills' / 'dong-goi' / 'scripts' / 'check_title.py'
OK = []


def ok(m):
    OK.append(m)
    print('ĐẠT', len(OK), m)


def run(title, anchor, thumb, topic):
    r = subprocess.run([sys.executable, str(CT), title, '--anchor', anchor, '--thumb', thumb, '--topic', topic],
                       capture_output=True, text=True)
    return r.returncode, r.stdout


rc, out = run('An der ISS ertrank ein Astronaut beinahe – in 1,5 Litern Wasser', 'ISS', 'WASSER IM HELM', 'Wasser')
assert rc == 0 and 'R1' not in out and 'R2a' not in out and 'R8' not in out and 'R5' not in out, out
ok('tiêu đề E007 + chữ 3 từ: không cảnh báo v5.8')
rc, out = run('Die Katastrophe von Apollo 13: Drei Männer gegen die Zeit', 'Apollo 13', 'TÖDLICH APOLLO 3 TAGE 87 STUNDEN', 'Apollo')
assert all(k in out for k in ('R1', 'R2a', 'R5', 'R8')), out
assert rc == 0 or 'LỖI' in out
ok('nhãn thảm họa (R8), chữ 6 từ (R1), TÖDLICH (R2a), 2 con số (R5): cảnh báo')
rc, out = run('Apollo 13: Drei Männer und ein Filter aus Pappe im Mondschiff', 'Apollo 13', 'EIN FILTER AUS PAPPE IM MONDSCHIFF APOLLO', 'Apollo')
assert rc == 1 and 'tối đa 6' in out
ok('trần 6 từ vẫn là LỖI')
assert not script_check.v58(Path('E007_x')) and script_check.v58(Path('E008_x'))
assert re.search(script_check.FAREWELL, 'Danke fürs Zuschauen und bis zum nächsten Mal', re.I)
assert not re.search(script_check.FAREWELL, 'Was danach mit Skylab geschah, ist eine eigene Geschichte', re.I)
ok('script_check A.12 áp từ E008; lời chào cuối bị bắt, câu cầu nối không bị bắt')
print(f'\nTỔNG: {len(OK)} mục ĐẠT')
