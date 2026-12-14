"""Gói sau đăng (luật v5.8, Sếp duyệt 2026-12-08; sổ tay C.5): từ E008 deliver.py đòi goi-dang/sau-dang.md có bình luận ghim
tiếng Đức + dịch Việt, gợi ý end screen, danh sách phát hợp lệ; E007 trở về trước không đòi.

  .venv/bin/python core/tests/test_sau_dang.py
"""
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import deliver  # noqa: E402

td = Path(tempfile.mkdtemp(prefix='rz-saudang-'))
OK = []


def ok(m):
    OK.append(m)
    print('ĐẠT', len(OK), m)


e7, e8 = td / 'E007_x', td / 'E008_x'
for e in (e7, e8):
    (e / 'goi-dang').mkdir(parents=True)
assert deliver.sau_dang_problems(e7) == []
assert 'thiếu goi-dang/sau-dang.md' in deliver.sau_dang_problems(e8)[0]
ok('E007 không đòi, E008 thiếu file thì chặn')
good = ('# Sau đăng\n\n## Angepinnter Kommentar\nHättet ihr den Funk abgeschaltet?\n\n## Bình luận ghim (dịch Việt)\n'
        'Các bạn có tắt radio không?\n\n## End screen\nE003 Hubble\n\n## Playlist\nBeinahe-Katastrophen im All\n')
(e8 / deliver.SAU_DANG).write_text(good, encoding='utf-8')
assert deliver.sau_dang_problems(e8) == [], deliver.sau_dang_problems(e8)
(e8 / deliver.SAU_DANG).write_text(good.replace('Beinahe-Katastrophen im All', 'Raumfahrt allgemein'), encoding='utf-8')
assert any('danh sách phát' in x for x in deliver.sau_dang_problems(e8))
(e8 / deliver.SAU_DANG).write_text(good.replace('E003 Hubble\n', ''), encoding='utf-8')
assert any('End screen' in x for x in deliver.sau_dang_problems(e8))
ok('đủ 4 mục thì ĐẠT; danh sách phát lạ hoặc mục trống thì chặn')
shutil.rmtree(td, ignore_errors=True)
print(f'\nTỔNG: {len(OK)} mục ĐẠT')
