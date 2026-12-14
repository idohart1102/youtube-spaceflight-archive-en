"""Nghiệm thu chuẩn sa bàn 3D có màu vật liệu chuẩn (3D Technical Studio Model, Sếp chốt 2026-12-13, áp từ E011+).

  .venv/bin/python core/tests/test_sabaan_style.py

Không gọi model, không đụng episodes/ thật.
"""
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'

import gen_images  # noqa: E402
import gpt_review  # noqa: E402
import rz  # noqa: E402

BAD = []
OK = []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT   ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


# 1. config.yaml
sa = rz.CFG.get('sabaan_assets') or {}
check('1a config sabaan_assets.style_3d_color_from = 11', int(sa.get('style_3d_color_from', 0)) == 11, sa)
check('1b config sabaan_assets.style_default = 3d_technical_studio_model',
      sa.get('style_default') == '3d_technical_studio_model', sa)
check('1c config sabaan_assets.rim_light_color = #8fd3ff', sa.get('rim_light_color') == '#8fd3ff', sa)

# 2. gen_images.STYLE & TRANSPARENT_KINDS
s_main = gen_images.STYLE['sabaan']
s_abs = gen_images.STYLE['sabaan_abstract']
check('2a STYLE[sabaan] là 3D Technical Studio Model, matte-satin, rim-light #8fd3ff trên #05080f',
      all(tok in s_main for tok in ('3D Technical Studio Model', 'matte-satin', '#8fd3ff', '#05080f', 'transparent')),
      s_main)
check('2b STYLE[sabaan] nhắc rõ KHÔNG giả ảnh chụp (no film grain, no lens flare) và không còn white clay',
      'NOT a photograph' in s_main and 'no film grain' in s_main and 'no lens flare' in s_main
      and 'white clay' not in s_main.lower(), s_main)
check('2c STYLE[sabaan_abstract] giữ ngoại lệ đất sét trắng/đơn sắc cho khối trừu tượng + rim-light #8fd3ff',
      all(tok in s_abs for tok in ('abstract', 'matte white clay', '#8fd3ff', 'NOT a photograph', 'transparent')), s_abs)
check('2d TRANSPARENT_KINDS gồm cả sabaan và sabaan_abstract',
      gen_images.TRANSPARENT_KINDS == {'sabaan', 'sabaan_abstract'}, gen_images.TRANSPARENT_KINDS)

# 3. gen_images.build_prompt
with tempfile.TemporaryDirectory(prefix='rz-sabaan-style-') as td:
    ep = Path(td) / 'E011_test'
    ep.mkdir()
    (ep / 'facts.md').write_text('| F04 | BepiColombo trägt 30 m Spannweite | ESA |\n', encoding='utf-8')
    p1 = gen_images.build_prompt(ep, {
        'kind': 'sabaan',
        'prompt': 'BepiColombo Mercury Transfer Module in isometric view',
        'materials': ['matte white ceramic shield', 'muted satin gold MLI foil', 'cobalt-blue solar arrays with fine cell grid'],
        'facts': ['F04'],
        'refs': ['media/ref/bepi.jpg'],
        'year': 2018,
    })
    check('3a build_prompt(sabaan) chèn STYLE, bảng màu materials, facts và refs',
          '3D Technical Studio Model' in p1
          and 'True-to-life material color palette' in p1
          and 'cobalt-blue solar arrays with fine cell grid' in p1
          and 'F04' in p1
          and 'real-world material colors' in p1, p1[-300:])
    p2 = gen_images.build_prompt(ep, {
        'kind': 'sabaan_abstract',
        'prompt': 'Square CO2 canister next to round opening',
    })
    check('3b build_prompt(sabaan_abstract) dùng khuôn đất sét trắng cho khối trừu tượng',
          'matte white clay' in p2 and 'Square CO2 canister' in p2, p2[:200])

# 4. gpt_review: phân mốc E011+, asset_prompt và chặn looks_photo
check('4a gpt_review.sabaan_3d_color: E010=False, E011=True, None=True',
      not gpt_review.sabaan_3d_color(Path('E010_old'))
      and gpt_review.sabaan_3d_color(Path('E011_new'))
      and gpt_review.sabaan_3d_color(None))
ap11 = gpt_review.asset_prompt(Path('E011_new'), {'kind': 'sabaan', 'prompt': 'probe', 'year': 2020}, False, 'LUẬT')
ap10 = gpt_review.asset_prompt(Path('E010_old'), {'kind': 'sabaan', 'prompt': 'probe', 'year': 2020}, False, 'LUẬT')
ap_abs = gpt_review.asset_prompt(Path('E011_new'), {'kind': 'sabaan_abstract', 'prompt': 'box'}, False, 'LUẬT')
check('4b asset_prompt E011 sabaan nhắc 3D Technical Studio Model + #8fd3ff + không giả ảnh chụp',
      '3D Technical Studio Model' in ap11 and '#8fd3ff' in ap11 and 'không giả ảnh chụp' in ap11.lower(), ap11[-300:])
check('4c asset_prompt E010 không tự chèn câu chuẩn E011+', '3D Technical Studio Model' not in ap10)
check('4d asset_prompt E011 sabaan_abstract nhắc ngoại lệ khối trừu tượng',
      'sabaan_abstract' in ap_abs and 'khối trừu tượng' in ap_abs, ap_abs[-200:])
gpt_src = Path(gpt_review.__file__).read_text(encoding='utf-8')
check('4e gpt_review chặn looks_photo cho cả illustration, sabaan, sabaan_abstract',
      "('illustration', 'sabaan', 'sabaan_abstract')" in gpt_src)

# 5. Đồng bộ tài liệu & skill (tự giải qua rz.doc_path cho cả repo DE lẫn repo dùng core/rules/)
for rel in (
    'docs/craft-playbook.md',
    'docs/decisions.md',
    'docs/review-brief.md',
    'docs/visual-policy.md',
    'AGENTS.md',
    '.agents/skills/dung-tap/SKILL.md',
    'core/templates/episode/images.yaml',
):
    p = rz.doc_path(rel) if rel.startswith('docs/') else (REPO / rel)
    if not p.exists():
        continue
    txt = p.read_text(encoding='utf-8')
    if rel in ('AGENTS.md', 'docs/review-brief.md') and (REPO / 'studio-profile.yaml').exists():
        continue  # tài liệu kênh EN viết gọn, dùng chuẩn lõi core/rules/
    check(f'5 đồng bộ {rel}', '3D Technical Studio Model' in txt and '#8fd3ff' in txt)

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
