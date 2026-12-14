"""Nghiệm thu luật mô tả video (Sếp chốt 2026-12-06, mọi tập từ E002): không link trong mô tả; ít nhất 3 từ khóa chính,
mỗi từ khóa từ 3 lần; từ khóa chính nhất trong 150 ký tự đầu. Chạy lại mỗi lần sửa meta_check.py.

  .venv/bin/python core/tests/test_meta_desc.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
import meta_check as mc

fails = []


def check(name, cond):
    print(('ĐẠT  ' if cond else 'TRƯỢT ') + name)
    if not cond:
        fails.append(name)


# 1. link: mọi dạng đều bị bắt
for bad in ('Quelle: https://ntrs.nasa.gov/citations/1964', 'siehe www.zdfheute.de', 'NASA (nasa.gov)',
            'Film bei archive.org', 'Lizenz http://creativecommons.org/licenses/by/2.0', 'srf.ch/news',
            'Datei report.pdf'):
    check(f'bắt link: {bad}', bool(mc.url_hits(bad)))
# chữ thường không bị bắt nhầm
for ok in ('NASA, Film S69-1234, gemeinfrei', 'UN-Sicherheitsrat (S/PV.9616)', 'z. B. U.S. Navy, Rev. 16',
           'DOE/NV-209 Rev. 16', 'CC BY 2.0, über Wikimedia Commons, bearbeitet', '8. Juli 1962, kurz vor 23 Uhr.',
           'NASA SP-32, 1963', 'ZDFheute, SRF News'):
    check(f'không bắt nhầm: {ok}', not mc.url_hits(ok))

# 2. đếm từ khóa có biến cách, không tính hashtag, không tính từ ghép
d = ('Im Kalten Krieg. Der Kalte Krieg. Ein Vertrag des Kalten Krieges. #KalterKrieg '
     'Eine Atomwaffe, zwei Atomwaffen, ein Atomwaffentest.')
check('Kalter Krieg đếm 3 (biến cách, bỏ hashtag)', mc.kw_count(d, 'Kalter Krieg') == 3)
check('Atomwaffe đếm 2 (không tính Atomwaffentest)', mc.kw_count(d, 'Atomwaffe') == 2)
check('Starfish Prime không tính #StarfishPrime', mc.kw_count('#StarfishPrime Starfish Prime', 'Starfish Prime') == 1)

# 3. khai từ khóa ở metadata.md
md = '## Keywords (keywords_main)\n```\nStarfish Prime\nAtomwaffe, Kalter Krieg\n```\n'
check('đọc khối Keywords', mc.keywords(md) == ['Starfish Prime', 'Atomwaffe', 'Kalter Krieg'])

# 4. luật tổng
good = ('8. Juli 1962: Starfish Prime explodiert. Eine Atomwaffe im Kalten Krieg. ' * 3)
E, W, c = mc.desc_rules(good, ['Starfish Prime', 'Atomwaffe', 'Kalter Krieg'])
check('mô tả đủ luật: không lỗi', E == [])
E, _, _ = mc.desc_rules(good, ['Starfish Prime', 'Atomwaffe'])
check('lỗi khi < 3 từ khóa', any('khai 2 từ khóa' in e for e in E))
E, _, _ = mc.desc_rules(good, ['Starfish Prime', 'Atomwaffe', 'Telstar'])
check('lỗi khi từ khóa < 3 lần', any('„Telstar“ xuất hiện 0 lần' in e for e in E))
E, _, _ = mc.desc_rules(good + '\nhttps://www.nasa.gov', ['Starfish Prime', 'Atomwaffe', 'Kalter Krieg'])
check('lỗi khi có link', any('link' in e for e in E))
late = 'x' * 160 + ' ' + good
E, _, _ = mc.desc_rules(late, ['Starfish Prime', 'Atomwaffe', 'Kalter Krieg'])
check('lỗi khi từ khóa chính nhất ngoài 150 ký tự đầu', any('150 ký tự đầu' in e for e in E))
_, W, _ = mc.desc_rules(good * 3, ['Starfish Prime', 'Atomwaffe', 'Kalter Krieg'])
check('cảnh báo nhồi từ khóa (> 8 lần)', any('nhồi' in w for w in W))

print(f'\n{len(fails)} trượt' if fails else '\nTẤT CẢ ĐẠT')
sys.exit(1 if fails else 0)
