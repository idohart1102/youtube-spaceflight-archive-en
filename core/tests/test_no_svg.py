"""Nghiệm thu luật cứng "TUYỆT ĐỐI KHÔNG DÙNG SVG TRONG VIDEO" (Sếp chốt 2026-12-13, áp từ E011+; không sửa E010).

  .venv/bin/python core/tests/test_no_svg.py

Kiểm:
1. config.yaml: sabaan_assets.no_svg_from = 11.
2. plan_lint.sabaan_asset_checks & auto_fix_edl:
   - Chặn cảnh illus kiểu E010 s201 (chỉ có lớp nền under / role="bg", 0 lớp chủ thể PNG, vẽ hình tròn SVG).
   - Không tính under hay role="bg" là lớp chủ thể PNG (cả E010 và E011+).
   - Từ E011+: báo lỗi cứng E cho mọi cảnh illus có method="a", có phần tử SVG (items/shapes/elements/paths/circles/lines/rects/svg),
     hoặc không có ≥ 1 lớp PNG chủ thể (bất kể có depth hay không).
   - Cảnh illus E011+ hợp lệ (method="c"/"b", có lớp PNG chủ thể + under + callouts/brackets, không items SVG) ĐẠT sạch.
   - auto_fix_edl trên E011+ không gán illus.method="a" khi thiếu lớp PNG chủ thể.
3. gpt_review: no_svg(ep) phân mốc E011+, NO_SVG_SEVERE/V53_SHEET_SEVERITY nâng lỗi SVG/hình tròn/hộp phẳng lên major,
   is_sheet_blocking chặn mọi báo cáo SVG/hình tròn phẳng/hộp phẳng (kể cả khi model gắn minor).
4. pack.py: ke-hoach-chuong, minh-hoa, sua-noi-dung E011+ đính kèm luật CẤM SVG & thứ tự #1 3D 9router → #2 ảnh thật NASA/ESA xóa nền.
5. gen_images.mark_asset_fallback: options chuyển sang ảnh thật PD/CC/Wikimedia / ảnh thật xóa nền, không gợi ý rơi về SVG.
6. core/remotion/src/: 0 kết quả "<svg" (không phân biệt hoa thường) trong toàn bộ code render video; Callout.tsx giữ [optin:file].
7. Đồng bộ tài liệu, brief QC và skills.
"""
import os
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'

import gen_images  # noqa: E402
import gpt_review  # noqa: E402
import pack  # noqa: E402
import plan_lint  # noqa: E402
import render  # noqa: E402
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT   ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


# 1. config.yaml
sa = rz.CFG.get('sabaan_assets') or {}
check('1 config sabaan_assets.no_svg_from = 11', int(sa.get('no_svg_from', 0)) == 11, sa)

# 2. plan_lint.sabaan_asset_checks
# 2a. Tái hiện lỗi s201 E010 trên E011: chỉ có lớp nền under (bg) + 2 hình tròn SVG trong items, 0 lớp PNG chủ thể
E, W = [], []
s201 = {
    'id': 's201', 'kind': 'illus', 'start': 120.0, 'end': 130.0,
    'illus': {
        'method': 'a',
        'under': [{'src': 'img/starfield.png', 'x': 0.5, 'y': 0.5, 'w': 1.0}],
        'layers': [],
        'items': [
            {'tag': 'circle', 'x': 600, 'y': 500, 'r': 90, 'fill': '#3a86ff'},
            {'tag': 'circle', 'x': 1280, 'y': 500, 'r': 45, 'fill': '#a0a0a0'},
        ],
    },
}
plan_lint.sabaan_asset_checks(Path('E011_test'), [s201], {'s201': {}}, E, W)
check('2a E011 s201 (under bg + circle SVG + method=a, 0 chủ thể PNG) → báo đủ 3 lỗi cứng E',
      len(E) == 3
      and any("method='a'" in x for x in E)
      and any('phần tử vẽ SVG' in x and 'items(2)' in x for x in E)
      and any('không có lớp PNG chủ thể' in x and 'under' in x for x in E)
      and not W, (E, W))

# 2b. Lớp role="bg" nằm trong layers (kiểu edl.json thô) KHÔNG được tính là chủ thể PNG
E, W = [], []
s_bg_only = {
    'id': 's202', 'kind': 'illus', 'start': 130.0, 'end': 138.0,
    'illus': {'method': 'c', 'layers': [{'img': 'bg_space', 'role': 'bg', 'x': 0.5, 'y': 0.5, 'w': 1.0}]},
}
plan_lint.sabaan_asset_checks(Path('E011_test'), [s_bg_only], {'s202': {}}, E, W)
check('2b E011 chỉ có layers[role="bg"] → vẫn chặn thiếu lớp PNG chủ thể',
      len(E) == 1 and 'không có lớp PNG chủ thể' in E[0], E)

# 2c. Các khóa phần tử SVG khác (shapes/paths/circles/lines/rects/elements/svg) cũng bị chặn
for key in ('shapes', 'elements', 'paths', 'circles', 'lines', 'rects', 'svg'):
    E, W = [], []
    sc = {
        'id': f's_{key}', 'kind': 'illus', 'start': 10.0, 'end': 18.0,
        'illus': {'method': 'c', 'layers': [{'src': 'img/probe.png', 'x': 0.5, 'y': 0.5, 'w': 0.3}], key: [{'d': 'M0,0 L10,10'}]},
    }
    plan_lint.sabaan_asset_checks(Path('E011_test'), [sc], {sc['id']: {}}, E, W)
    check(f'2c E011 illus.{key} có phần tử SVG → chặn lỗi cứng E',
          len(E) == 1 and 'phần tử vẽ SVG' in E[0] and key in E[0], E)

# 2d. Cảnh illus E011+ hợp lệ (method="c" hoặc "b", ≥ 1 lớp PNG chủ thể + under + callouts/brackets, 0 SVG) → ĐẠT sạch
E, W = [], []
s_ok = {
    'id': 's203', 'kind': 'illus', 'start': 140.0, 'end': 150.0,
    'illus': {
        'method': 'c',
        'under': [{'src': 'img/bg_space.png', 'x': 0.5, 'y': 0.5, 'w': 1.0}],
        'layers': [
            {'src': 'img/earth_3d.png', 'x': 0.35, 'y': 0.45, 'w': 0.25},
            {'src': 'img/mercury_3d.png', 'x': 0.68, 'y': 0.45, 'w': 0.16},
        ],
        'items': [],
        'callouts': [{'ax': 670, 'ay': 486, 'ex': 570, 'ey': 386, 'lx': 470, 'text': 'ERDE'}],
        'brackets': [{'x': 1150, 'y': 360, 'w': 260, 'h': 260}],
    },
}
plan_lint.sabaan_asset_checks(Path('E011_test'), [s_ok], {'s203': {'depth': True}}, E, W)
check('2d E011 cảnh illus chuẩn PNG 3D + under + callouts/brackets → ĐẠT sạch (0 lỗi, 0 cảnh báo)', not E and not W, (E, W))

# 2e. Tập cũ E010: không đụng cảnh depth=False method=a; nhưng cảnh depth=True chỉ có under (0 chủ thể PNG) vẫn bị chặn
E, W = [], []
plan_lint.sabaan_asset_checks(
    Path('E010_legacy'),
    [
        {'id': 'l1', 'kind': 'illus', 'illus': {'method': 'a', 'layers': []}},
        {'id': 'l2', 'kind': 'illus', 'illus': {'method': 'b', 'under': [{'src': 'img/bg.png'}], 'layers': []}},
    ],
    {'l1': {}, 'l2': {'depth': True}}, E, W,
)
check('2e E010 giữ tương thích tập cũ (l1 depth=False không báo), nhưng l2 depth=True chỉ có under bị chặn',
      len(E) == 1 and 'l2' in E[0] and not any('l1' in x for x in E + W), (E, W))

# 2f. auto_fix_edl trên E011+: không tự gán illus.method="a" khi thiếu lớp PNG chủ thể
with tempfile.TemporaryDirectory(prefix='rz-nosvg-fix-') as td:
    ep11 = Path(td) / 'E011_autofix'
    ep11.mkdir()
    plan_in = {
        'scenes': [
            {'id': 's001', 'at': 0.0, 'kind': 'clip', 'src': 'F01', 'in': 0.0},
            {'id': 's002', 'at': 5.6, 'kind': 'illus', 'illus': {'layers': [{'img': 'bg', 'role': 'bg', 'x': 0.5, 'y': 0.5, 'w': 1.0}]}},
        ]
    }
    epi_in = {
        'cards59': True, 'duration': 20.0, 'endscreen': {'start': 15.0}, 'chapters': [], 'cards': [], 'otons': [],
        'scenes': [
            {'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 5.6, 'kind': 'clip'},
            {'id': 's002', 'ch': 'ch01', 'start': 5.6, 'end': 15.0, 'kind': 'illus', 'illus': {'layers': [], 'under': [{'src': 'img/bg.png'}]}},
        ],
    }
    tl_in = {'sources_start': 15.0, 'chapters': [{'id': 'ch01', 'start': 0.0, 'title': 'A'}], 'segs': {}, 'otons': {}, 'scenes_ctx': []}
    fixed, applied, skipped = plan_lint.auto_fix_edl(ep11, plan_in, epi_in, tl_in, {}, {})
    s2 = [x for x in fixed['scenes'] if x['id'] == 's002'][0]
    check('2f E011 auto_fix_edl không gán illus.method="a" khi chỉ có lớp bg',
          s2['illus'].get('method') != 'a' and any('cấm gán illus.method="a"' in x for x in skipped), (s2, skipped))

# 3. gpt_review: no_svg, NO_SVG_SEVERE, is_sheet_blocking
check('3a gpt_review.no_svg: E010=False, E011=True, None=True',
      not gpt_review.no_svg(Path('E010_old')) and gpt_review.no_svg(Path('E011_new')) and gpt_review.no_svg(None))
check('3b gpt_review.NO_SVG_SEVERE & V53_SHEET_SEVERITY nâng lỗi SVG lên severity="major"',
      'severity="major"' in gpt_review.NO_SVG_SEVERE and 'CẤM SVG' in gpt_review.NO_SVG_SEVERE
      and 'SVG' in gpt_review.V53_SHEET_SEVERITY)
check('3c gpt_review.is_sheet_blocking chặn mọi lỗi SVG / hình tròn phẳng / hình hộp phẳng (kể cả khi severity=minor)',
      gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'major', 'issue': 'vẽ 2 hình tròn phẳng thay Trái Đất và Sao Thủy'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'cảnh dùng đồ họa SVG phẳng thay tàu thật'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'hình tròn phẳng thay hành tinh'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'hình hộp phẳng đại diện vệ tinh'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'lộ đồ họa máy'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'góc hơi tối nhẹ'}) is False)

# 4. pack.py: hướng dẫn CẤM SVG vào ke-hoach-chuong, minh-hoa, sua-noi-dung từ E011+
g11 = pack.no_svg_guidance(Path('E011_new'))
g10 = pack.no_svg_guidance(Path('E010_old'))
check('4a pack.no_svg_guidance: E010 rỗng, E011 đủ luật CẤM SVG + ưu tiên #1 3D 9router + #2 NASA/ESA + cấm fallback SVG',
      g10 == ''
      and all(k in g11 for k in ('CẤM SVG', 'illus.method: "a"', '3D Technical Studio Model', 'asset_library', 'NASA/ESA', 'PD/CC/Wikimedia')),
      g11[:200])
with tempfile.TemporaryDirectory(prefix='rz-nosvg-pack-') as td:
    ep11 = Path(td) / 'E011_pack'
    ep11.mkdir()
    (ep11 / 'script.de.md').write_text('## ch01: Start\n\nDie Sonde startet in den Weltraum.\n', encoding='utf-8')
    (ep11 / 'edl.json').write_text('{"scenes": []}', encoding='utf-8')
    for sess in ('ke-hoach-chuong', 'minh-hoa', 'sua-noi-dung'):
        a = type('A', (), {'session': sess, 'chapter': 'ch01', 'add': []})()
        parts = pack.build(ep11, a)
        hit = [p for p in parts if 'CẤM SVG' in p['label'] and '3D Technical Studio Model' in p['text']]
        check(f'4b pack.build({sess}) trên E011 đính kèm khối luật CẤM SVG', bool(hit))

# 5. gen_images.mark_asset_fallback: cấm rơi về SVG / đồ họa tối giản
with tempfile.TemporaryDirectory(prefix='rz-nosvg-fb-') as td:
    ep11 = Path(td) / 'E011_fb'
    (ep11 / 'qa').mkdir(parents=True)
    (ep11 / 'log.md').write_text('', encoding='utf-8')
    rz.save_yaml(ep11 / 'images.yaml', {'a1': {'kind': 'sabaan', 'origin': 'ai', 'prompt': 'probe'}})
    rec = gen_images.mark_asset_fallback(ep11, 'a1', 2, 'trượt 2/2')
    opts = ' | '.join(rec.get('options') or [])
    check('5 gen_images.mark_asset_fallback: options chuyển sang ảnh thật PD/CC/Wikimedia & NASA/ESA xóa nền, không SVG/đồ họa tối giản',
          'PD/CC/Wikimedia' in opts and 'NASA/ESA' in opts and 'SVG' not in opts and 'đồ họa tối giản' not in opts, opts)

# 6. core/remotion/src/: 0 thẻ <svg trong toàn bộ code render video
svg_hits = []
rem_src = REPO / 'core' / 'remotion' / 'src'
for f in sorted(rem_src.rglob('*')):
    if not f.is_file():
        continue
    for idx, line in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        if re.search(r'<svg\b|<svg', line, re.I):
            svg_hits.append(f'{f.relative_to(REPO)}:{idx}: {line.strip()}')
check('6a grep "<svg" core/remotion/src/ = 0 kết quả', not svg_hits, svg_hits)
callout_src = (rem_src / 'components' / 'Callout.tsx').read_text(encoding='utf-8')
check('6b Callout.tsx giữ [optin:file] (không đổi code_sha tập cũ) và thuần HTML/CSS',
      render.strip_optin('Callout.tsx', callout_src.encode('utf-8')) == b'' and '<path' not in callout_src and '<circle' not in callout_src)

# 7. Đồng bộ tài liệu, brief QC & skills (giải docs/* qua rz.doc_path cho cả repo DE lẫn repo dùng core/rules/)
for rel in (
    'AGENTS.md',
    'docs/visual-policy.md',
    'docs/review-brief.md',
    'docs/craft-playbook.md',
    'docs/decisions.md',
    'core/templates/briefs/qc-chapter.md',
    'core/templates/briefs/qc-final.md',
    '.agents/skills/dung-tap/SKILL.md',
    '.agents/skills/tu-lieu/SKILL.md',
    '.agents/skills/qc-tap/SKILL.md',
):
    p = rz.doc_path(rel) if rel.startswith('docs/') else (REPO / rel)
    if not p.exists():
        continue
    txt = p.read_text(encoding='utf-8')
    check(f'7 đồng bộ {rel}', 'SVG' in txt and ('E011' in txt or 'CẤM SVG' in txt or '0% SVG' in txt))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {", ".join(BAD)}' if BAD else ''))
sys.exit(1 if BAD else 0)
