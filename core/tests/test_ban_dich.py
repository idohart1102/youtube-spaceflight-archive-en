"""Bản dịch tiếng Việt trong kho (Sếp chốt 2026-12-07): khung đủ chữ tiếng Đức, thiếu / dòng trống / lệch bản gốc là chưa đủ kho.
Chạy lại mỗi lần sửa ban_dich.py."""
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ban_dich  # noqa: E402

ep = Path(tempfile.mkdtemp()) / 'E990_thu'
(ep / 'goi-dang').mkdir(parents=True)
(ep / 'qa').mkdir()
(ep / 'goi-dang/metadata.md').write_text('| 1 | Titel: Eins |\n\n## Beschreibung\n```\nText.\n```\n\n## Tags\n```\na, b\n```\n', encoding='utf-8')
(ep / 'goi-dang/chapters.txt').write_text('0:00 Prolog\n1:00 Zwei\n', encoding='utf-8')
(ep / 'script.de.md').write_text('---\nErster Satz.\n\n[O-TON o01]\n\n[KAPITEL: Zwei]\nZweiter Satz.\n', encoding='utf-8')
(ep / 'oton.yaml').write_text('o01: {sub: Hallo, who: Crew}\n', encoding='utf-8')
(ep / 'edl.json').write_text(json.dumps({'cards': [{'text': 'Karte'}], 'scenes': [{'caption': 'Bild, 1969'}]}), encoding='utf-8')
(ep / 'qa/thumb_choice.json').write_text(json.dumps({'offer': {'1': {'chu_tren_anh': '„EINS“ (một)'}}}), encoding='utf-8')
p = ep / ban_dich.REL

assert 'thiếu' in ban_dich.problems(ep)[0]
p.write_text(ban_dich.render(ep), encoding='utf-8')
txt = p.read_text(encoding='utf-8')
for want in ('Titel: Eins', 'EINS', 'Text.', 'a, b', 'Erster Satz.', '[Tiếng gốc, phụ đề] Hallo (Crew)', '### 1:00 · Zwei', 'Karte', 'Bild, 1969'):
    assert want in txt, want
assert any('trống' in x for x in ban_dich.problems(ep))
p.write_text(re.sub(r'  - VI:$', '  - VI: dịch', txt, flags=re.M), encoding='utf-8')
assert ban_dich.problems(ep) == [], ban_dich.problems(ep)
(ep / 'script.de.md').write_text('---\nErster Satz.\n\n[O-TON o01]\n\n[KAPITEL: Zwei]\nNeuer Satz.\n', encoding='utf-8')
assert any('khác bản hiện tại' in x for x in ban_dich.problems(ep))
new = ban_dich.render(ep, p.read_text(encoding='utf-8'))
assert 'Erster Satz.\n  - VI: dịch' in new and 'Neuer Satz.\n  - VI:\n' in new
print('ĐẠT: bản dịch tiếng Việt')
