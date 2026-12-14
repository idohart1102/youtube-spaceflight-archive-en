"""Nghiệm thu trường nguồn `origin` của images.yaml (sổ lỗi 80). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_image_origin.py

Ca: (1) rz.image_origin: thiếu origin → coi như AI + cảnh báo; real_cutout/nasa3d đủ nguồn + giấy phép → không AI; khai thật mà
có dấu hiệu AI (prompt, photoreal, 9router) → vẫn AI; ai thiếu tool → cảnh báo; `source: <loại>` là tên khác; mục deleted bỏ qua.
(2) meta_check.image_checks: tập toàn ảnh thật không bị ép ghi ảnh KI; câu KI về giọng hay câu phủ định không tính là khai ảnh KI;
có ảnh AI (khai hoặc thiếu origin) mà thiếu câu → lỗi; mô tả khai ảnh KI sai → cảnh báo; ảnh CC cắt nền đòi
„Creative Commons“ + „bearbeitet“, CC0/PD không đòi; trường credit phải có trong mô tả.
(3) rz.images_yaml_sha: file chưa có origin = file_sha; chèn origin/tool (dòng {...} và mục nhiều dòng) không đổi mã băm;
sigs._f cổng plan-lint giữ mã. (4) images_origin.py: đề xuất đúng cho mẫu kiểu E005, --apply chèn đúng, giữ chú thích.
"""
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import images_origin as io_  # noqa: E402
import meta_check as mc  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402

BAD = []


def check(name, cond, detail=''):
    print(('ĐẠT  ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))
    if not cond:
        BAD.append(name)


# 1. phân loại từng mục
real = {'file': 'media/img/a.png', 'src': 'I08', 'license': 'Public Domain (NASA)', 'origin': 'real_cutout'}
o, p = rz.image_origin('a', real)
check('1a real_cutout đủ nguồn/giấy phép → real_cutout, không vấn đề', o == 'real_cutout' and not p, (o, p))
o, p = rz.image_origin('b', {k: v for k, v in real.items() if k != 'origin'})
check('1b thiếu origin → coi như AI + cảnh báo', o == 'ai' and p and 'thiếu trường origin' in p[0], (o, p))
o, p = rz.image_origin('c', {**real, 'origin': 'foto'})
check('1c giá trị lạ → coi như AI + cảnh báo', o == 'ai' and p, (o, p))
for extra in ({'prompt': 'clay model'}, {'kind': 'photoreal'}, {'note': 'gemacht mit 9router'}):
    o, p = rz.image_origin('d', {**real, **extra})
    check(f'1d khai real_cutout mà có dấu hiệu AI {list(extra)} → AI', o == 'ai' and p, (o, p))
o, p = rz.image_origin('e', {'prompt': 'x', 'origin': 'ai'})
check('1e ai thiếu tool → cảnh báo', o == 'ai' and p and 'tool' in p[0], (o, p))
o, p = rz.image_origin('f', {'prompt': 'x', 'origin': 'ai', 'tool': '9router/cx/gpt-image'})
check('1f ai có tool → không vấn đề', o == 'ai' and not p, (o, p))
o, p = rz.image_origin('g', {'file': 'x.png', 'source': 'nasa3d', 'license': 'NASA 3D Resources (gemeinfrei)', 'url': 'u'})
check('1g `source: nasa3d` là tên khác của origin', o == 'nasa3d' and not p, (o, p))
o, p = rz.image_origin('h', {'origin': 'real_cutout', 'src': 'I01'})
check('1h real_cutout thiếu license → cảnh báo nhưng vẫn là ảnh thật', o == 'real_cutout' and p, (o, p))

SCR = Path(tempfile.mkdtemp(prefix='rz-origin-'))


def ep_with(name, yaml_text):
    ep = SCR / name
    ep.mkdir(parents=True, exist_ok=True)
    (ep / 'images.yaml').write_text(yaml_text, encoding='utf-8')
    return ep


REAL_ONLY = ('cut-a: {file: media/img/cut-a.png, kind: sabaan, method: b, src: I08, license: "Public Domain (NASA)", '
             'origin: real_cutout}\n'
             'cut-b: {file: media/img/cut-b.png, kind: sabaan, method: b, src: I07, license: "CC0", origin: real_cutout}\n'
             'gone: {prompt: x, rejected: unscharf, deleted: "2026-12-06"}\n')
ep = ep_with('E905_real', REAL_ONLY)
check('1i mục deleted không tính là ảnh AI', rz.ai_images(ep) == [], rz.ai_images(ep))

# 2. meta_check
VOICE = 'Die Erzählstimme in diesem Video ist mit KI synthetisch erzeugt. Archivaufnahmen stammen von der NASA.'
E, W = mc.image_checks(ep, VOICE)
check('2a toàn ảnh thật: không ép câu ảnh KI, câu KI về giọng không tính', not E and not W, (E, W))
E, W = mc.image_checks(ep, VOICE + ' KI-generierte Bilder wurden nicht verwendet.')
check('2b câu phủ định „KI-generierte Bilder … nicht“ không tính là khai ảnh KI', not E and not W, (E, W))
E, W = mc.image_checks(ep, VOICE + ' Einige Illustrationen wurden mit KI erstellt.')
check('2c mô tả khai ảnh KI mà không có ảnh AI → cảnh báo', not E and any('sai' in w or 'đúng sự thật' in w for w in W), (E, W))
ep2 = ep_with('E906_missing', 'cut-a: {file: media/img/cut-a.png, src: I08, license: "PD"}\n')
E, W = mc.image_checks(ep2, VOICE)
check('2d thiếu origin → coi như AI: thiếu câu ảnh KI là lỗi + cảnh báo khai origin', E and any('origin' in w for w in W), (E, W))
ep3 = ep_with('E907_ai', 'ai01: {prompt: "x", kind: illustration, origin: ai, tool: 9router/cx/gpt-image}\n')
E1 = ('Die Erzählstimme in diesem Video ist synthetisch erzeugt. Ein Modell des Raumschiffs und eine Grafik der freien '
      'Rückkehrbahn wurden mit KI erstellt und sind keine historischen Aufnahmen.')
E, W = mc.image_checks(ep3, E1)
check('2e có ảnh AI + câu kiểu E001 („mit KI erstellt und sind keine …“) → ĐẠT', not E, (E, W))
E, W = mc.image_checks(ep3, VOICE)
check('2f có ảnh AI, chỉ có câu KI về giọng → lỗi', bool(E), (E, W))
ep4 = ep_with('E908_cc', 'cut-c: {file: c.png, src: I09, license: "CC BY 4.0 (Max Muster, Wikimedia Commons)", '
                         'origin: real_cutout, credit: Max Muster}\n')
E, W = mc.image_checks(ep4, VOICE)
check('2g ảnh CC cắt nền thiếu „Creative Commons“, „bearbeitet“, tên tác giả → 3 lỗi', len(E) == 3, E)
E, W = mc.image_checks(ep4, VOICE + ' Foto: Max Muster, Creative Commons Namensnennung 4.0 International (CC BY 4.0), bearbeitet.')
check('2h ghi công đủ → ĐẠT', not E, E)

# 3. mã băm
SAMPLE = ('# chú thích giữ nguyên\n'
          'cut-garman: {file: media/img/cut-garman.png, kind: illustration, method: b, src: I08, license: "Public Domain (NASA)", '
          'note: "tách chủ thể, xám"}\n'
          'sab-x: {file: media/img/sab-x.png, kind: sabaan, method: d, src: I40, license: "NASA 3D Resources"}\n'
          'ai01:\n  kind: illustration\n  prompt: "white clay model"\n  refs: [media/ref/a.jpg]\n'
          'raetsel: {file: media/img/r.png, kind: sabaan}\n')
ep5 = ep_with('E909_fill', SAMPLE)
(ep5 / 'footage.yaml').write_text('I08: {file: media/ref/i08.jpg, kind: image, license: PD}\n', encoding='utf-8')
y = ep5 / 'images.yaml'
check('3a file chưa có origin: images_yaml_sha = file_sha', rz.images_yaml_sha(y) == rz.file_sha(y))
sig0 = sigs._f(ep5, 'footage.yaml', 'images.yaml')

# 4. images_origin.py
imgs = rz.load_yaml(y)
foot = rz.load_yaml(ep5 / 'footage.yaml')
sug = {k: io_.suggest(k, v, foot) for k, v in imgs.items()}
check('4a đề xuất: method b + src footage + license → real_cutout', sug['cut-garman'] == ('real_cutout', ''), sug)
check('4b đề xuất: method d → nasa3d', sug['sab-x'] == ('nasa3d', ''), sug)
check('4c đề xuất: có prompt → ai + tool 9router/<model config>',
      sug['ai01'][0] == 'ai' and sug['ai01'][1] == f"9router/{rz.CFG['models']['image']}", sug)
check('4d không rõ → không đề xuất', sug['raetsel'] == ('', ''), sug)
text = y.read_text(encoding='utf-8')
for k in ('cut-garman', 'sab-x', 'ai01'):
    text = io_.insert(text, k, [('origin', sug[k][0]), ('tool', sug[k][1])])
y.write_text(text, encoding='utf-8')
got = rz.load_yaml(y)
check('4e chèn đúng (dòng {...} và mục nhiều dòng), giữ chú thích',
      got['cut-garman']['origin'] == 'real_cutout' and got['sab-x']['origin'] == 'nasa3d'
      and got['ai01']['origin'] == 'ai' and got['ai01']['tool'].startswith('9router/') and text.startswith('# chú thích'), got)
check('3b chèn origin/tool không đổi images_yaml_sha / sigs._f (cổng plan-lint, prep-assets giữ ĐẠT)',
      sigs._f(ep5, 'footage.yaml', 'images.yaml') == sig0)
check('3c sửa trường khác vẫn đổi mã băm', (y.write_text(text.replace('xám', 'grau'), encoding='utf-8') or True)
      and sigs._f(ep5, 'footage.yaml', 'images.yaml') != sig0)
try:
    io_.insert(text, 'khong-co', [('origin', 'ai')])
    check('4f mục không có → dừng', False)
except SystemExit:
    check('4f mục không có → dừng', True)

# 5. sigs.asset_missing chỉ áp cho ảnh AI
import hashlib  # noqa: E402
with tempfile.TemporaryDirectory() as d5:
    e5 = Path(d5)
    (e5 / 'media' / 'img').mkdir(parents=True)
    (e5 / 'qa').mkdir()
    for n in ('cut-a', 'ai-b'):
        (e5 / 'media' / 'img' / f'{n}.png').write_bytes(n.encode())
    (e5 / 'images.yaml').write_text(
        "cut-a: {file: media/img/cut-a.png, src: I08, license: Public Domain (NASA), origin: real_cutout}\n"
        "ai-b: {file: media/img/ai-b.png, prompt: x, origin: ai, tool: 9router/m}\n", encoding='utf-8')
    check('5a chưa soi: chỉ ảnh AI thiếu, ảnh thật cắt nền không', sigs.asset_missing(e5) == ['ai-b'], sigs.asset_missing(e5))
    hb = rz.file_sha(e5 / 'media' / 'img' / 'ai-b.png', 10)
    ha = rz.file_sha(e5 / 'media' / 'img' / 'cut-a.png', 10)
    (e5 / 'qa' / 'asset_check.md').write_text(
        f'| cut-a.png@{ha} | LOẠI | dễ nhầm ảnh tư liệu |\n| ai-b.png@{hb} | ĐẠT | ok |\n', encoding='utf-8')
    check('5b ảnh AI ĐẠT, kết quả LOẠI cũ của ảnh thật bị bỏ qua → hết thiếu', sigs.asset_missing(e5) == [], sigs.asset_missing(e5))
    (e5 / 'qa' / 'asset_check.md').write_text(f'| cut-a.png@{ha} | LOẠI | x |\n| ai-b.png@{hb} | LOẠI | x |\n', encoding='utf-8')
    check('5c ảnh AI bị LOẠI vẫn chặn', sigs.asset_missing(e5) == ['ai-b'], sigs.asset_missing(e5))

print(f'\n{"TRƯỢT " + str(len(BAD)) if BAD else "ĐẠT hết"}')
sys.exit(1 if BAD else 0)
