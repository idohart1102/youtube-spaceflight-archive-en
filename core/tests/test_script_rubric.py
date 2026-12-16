"""Bảng chấm kịch bản từ E010 (Sếp duyệt 2026-12-11): mốc áp, bảng gửi người chấm, tổng điểm, parser kết luận, bản đồ rủi ro vào gói sửa.

  .venv/bin/python core/tests/test_script_rubric.py
"""
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
import gemini_run  # noqa: E402
import pack  # noqa: E402
import rz  # noqa: E402

OK = []


def ok(m):
    OK.append(m)
    print('ĐẠT', len(OK), m)


assert not rz.script_rubric10(Path('E009_x')) and rz.script_rubric10(Path('E010_x'))
ok('mốc áp E010')

spec = gemini_run.ROLES['qc-script'][2][:1]
assert spec == ['docs/qc-checklist.md#Kịch bản']
new = gemini_run.inline(None, gemini_run.script_specs(Path('E010_x'), spec))
old = gemini_run.inline(None, gemini_run.script_specs(Path('E009_x'), spec))
pts = lambda t: [int(x) for x in re.findall(r'^\|[^|\n]+\|\s*(\d+)\s*\|', t, re.M)]  # noqa: E731
assert pts(new) == [15, 15, 15, 25, 20, 10] and sum(pts(new)) == 100, pts(new)
assert 'LỖI NẶNG' in new and '3 CTA' in new and 'CTA Standard v6.0' in new and '100% Native Spoken Documentary' in new and 'khai báo AI' in new and 'Bảng cũ' not in new
assert pts(old) == [20, 15, 20, 10, 20, 10, 5] and 'Hook 30 giây' not in old, pts(old)
ok('người chấm nhận đúng bảng: E010 6 mục = 100, E009 bảng cũ 7 mục = 100')

brief = (rz.CORE / 'templates' / 'briefs' / 'qc-script-e010.md').read_text(encoding='utf-8')
law = (REPO / 'docs' / 'review-brief.md').read_text(encoding='utf-8')
assert all('Bản đồ rủi ro tụt retention theo phút' in t for t in (brief, law))
ok('phiếu qc-script đòi bản đồ rủi ro retention')

for v in ('ĐẠT', 'KHÔNG ĐẠT', 'SỬA'):
    assert gemini_run.VERDICT.findall(f'KẾT LUẬN: {v}; ĐIỂM: 88; LỖI NẶNG: 0') == [(v, '88', '0')]
ok('dòng kết luận đọc được (SỬA tính như không ĐẠT)')

with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'qc-script_v1.md'
    p.write_text('| a | nặng | x | y |\n\n## Bản đồ rủi ro tụt retention theo phút\n| 7-9 | ch03 | cao | số liệu dài | cắt câu 2 |\n\n'
                 'KẾT LUẬN: KHÔNG ĐẠT; ĐIỂM: 70; LỖI NẶNG: 1\n', encoding='utf-8')
    m = pack.retention_map(p)
    assert 'cắt câu 2' in m and 'KẾT LUẬN' not in m and '| a |' not in m, m
ok('gói sua-kich-ban nhận bản đồ rủi ro')
print(f'\nTỔNG: {len(OK)} mục ĐẠT')
