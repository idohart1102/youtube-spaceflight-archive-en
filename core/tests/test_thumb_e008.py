"""Chuẩn bố cục thumbnail E008 (Sếp chốt 2026-12-11; title-thumbnail-rules mục 3.8; áp từ E009): thumb_layers.py (layer graphic,
hook 2 dòng IN HOA trắng/vàng viền đen góc dưới-trái, hình mờ không bắt buộc, chủ thể phải), câu dặn GPT, brief Carbon,
check_title.py --e008, xoay vòng A/B/C bỏ từ E009.

  .venv/bin/python core/tests/test_thumb_e008.py

Chạy trên tập giả trong thư mục tạm (ảnh tự vẽ, không gọi 9router, GPT hay vidIQ), không đụng episodes/ thật.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = Path(tempfile.mkdtemp(prefix='rz-thumbe008-')).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import gpt_review  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402
import thumb_layers as TL  # noqa: E402

FONTS = REPO / 'cache' / 'fonts'
REAL_ROOT = rz.ROOT
root = SCR / 'root'
(root / 'docs').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
if FONTS.exists():
    shutil.copytree(FONTS, root / 'cache' / 'fonts')
OK = []


def case(name, cond, detail=''):
    assert cond, f'{name}: {detail}'
    OK.append(name)
    print('ĐẠT', len(OK), name)


def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    for d in ('goi-dang/thumb-nhap', 'goi-dang/doi-thu', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'skin': 'raumzeugen'})
    (ep / 'log.md').write_text('')
    (ep / 'facts.md').write_text('| F01 | Hubble 1990 |\n', encoding='utf-8')
    for i in range(5):
        Image.new('RGB', (1280, 720), (40 * i, 60, 120)).save(ep / 'goi-dang/doi-thu' / f'r{i}.jpg')
    rz.save_yaml(ep / 'goi-dang/thumb-plan.yaml', {
        'nguon': 'vidiq', 'nguyen_ly': ['hai vùng'], 'tu_mau': {'PA1': 'x', 'PA2': 'y'}, 'cam_xuc': {'PA1': 'to_mo', 'PA2': 'ky_thu'},
        'doi_thu': [{'id': f'r{i}', 'file': f'doi-thu/r{i}.jpg'} for i in range(5)],
        'mau': [{'id': f'v{i}', 'views': 200000, 'lang': 'de', 'duration_s': 1500, 'bo_cuc': 'x', 'mau_sac': 'y'} for i in range(3)]})
    return ep


def assets(d: Path):
    Image.new('RGB', (1280, 720), (18, 20, 34)).save(d / 'bg.png')
    m = Image.new('L', (480, 720), 0)
    ImageDraw.Draw(m).ellipse([6, 6, 473, 713], fill=255)
    sub = Image.new('RGB', (480, 720), (205, 208, 215))
    sub.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    sub.save(d / 'subject.png')
    g = Image.new('RGBA', (1280, 720), (0, 0, 0, 0))
    dr = ImageDraw.Draw(g)
    dr.ellipse([90, 120, 250, 280], fill=(60, 120, 220, 255))
    dr.line([(260, 180), (420, 110), (600, 230)], fill=(255, 255, 255, 255), width=26, joint='curve')
    dr.polygon([(570, 260), (660, 280), (630, 190)], fill=(255, 255, 255, 255))
    g.save(d / 'graphic.png')
    Image.new('RGB', (1280, 720), (18, 20, 34)).save(d / 'opaque.png')


BASE = {
    'episode': 'E009', 'scene_note': 'đồ họa ghép rõ ràng: ảnh thật + mũi tên vẽ code',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg.png', 'origin': 'real', 'source': 'F01 NASA', 'license': 'PD'},
        {'id': 'subj', 'role': 'subject', 'file': 'subject.png', 'origin': 'real_cutout', 'source': 'T02 NASA', 'license': 'PD',
         'center': [0.80, 0.5], 'height': 1.02},
        {'id': 'graphic', 'role': 'graphic', 'file': 'graphic.png', 'origin': 'code', 'labels': ['HUBBLE', '1990']},
    ],
    'scrim': {'solid': 0.2, 'fade': 0.3, 'alpha': 60},
    'lines': [{'text': 'WARUM SCHENKTEN', 'size': 100, 'color': 'white'},
              {'segments': [{'text': 'SPIONE', 'color': 'yellow'}, {'text': ' DAS?', 'color': 'white'}], 'size': 150}],
    'text_x': 40, 'text_y': 424, 'line_gap': 4,
}


def spec(d: Path, name: str, mut=None) -> Path:
    s = copy.deepcopy(BASE)
    s['out'] = name + '.jpg'
    if mut:
        mut(s)
    p = d / f'{name}.json'
    p.write_text(json.dumps(s, ensure_ascii=False), encoding='utf-8')
    return p


def layer(s, lid):
    return next(l for l in s['layers'] if l['id'] == lid)


e9 = mk('E009')
d = e9 / 'goi-dang/thumb-nhap'
assets(d)
case('mốc áp dụng: E009 theo chuẩn E008, E008 giữ nguyên', TL.e008_on(e9) and not TL.e008_on(Path('E008_x')))

r = TL.render(spec(d, 'good'))
case('bản đúng chuẩn (không hình mờ, chữ vàng viền đen, đồ họa + mũi tên) ĐẠT', r['ok'], r['errors'])
case('không có cảnh báo hình học chủ thể', not any('chủ thể' in w for w in r['warnings']), r['warnings'])
img = Image.open(d / 'good.jpg').convert('RGB')
px = list(img.crop((0, 430, 800, 720)).getdata())
n_yellow = sum(1 for p in px if p[0] > 235 and 190 < p[1] < 235 and p[2] < 70)
n_black = sum(1 for p in px if max(p) < 8)
n_arrow = sum(1 for p in img.crop((250, 90, 680, 300)).getdata() if min(p) > 235)
case('hook vàng rực + viền đen hiện góc dưới-trái, mũi tên trắng hiện bên trái-trên',
     n_yellow > 3000 and n_black > 2000 and n_arrow > 3000, (n_yellow, n_black, n_arrow))
case('báo cáo ghi chữ ghép từ các đoạn và nhãn đồ họa', r['lines'] == ['WARUM SCHENKTEN', 'SPIONE DAS?']
     and any(l.get('labels') == ['HUBBLE', '1990'] for l in r['layers']), r['lines'])


def bad(name, mut, want):
    s = spec(d, name, mut)
    r = TL.render(s)
    case(f'chặn: {want}', not r['ok'] and any(want in x for x in r['errors']), r['errors'])


bad('onecolor', lambda s: s['lines'][1].update(segments=[{'text': 'SPIONE DAS?', 'color': 'ice'}]), 'màu vàng rực')
bad('top_yellow', lambda s: s['lines'][0].update(color='yellow'), 'dòng 1 màu trắng')
bad('lower', lambda s: s['lines'][0].update(text='Warum schenkten'), 'IN HOA')
bad('oneline', lambda s: s['lines'].pop(0), 'đúng 2 dòng')
bad('small2', lambda s: s['lines'][1].update(size=90), 'to hơn dòng 1')
bad('quote', lambda s: s.update(quote=True), 'nghiêng')
bad('nograph', lambda s: s['layers'].pop(2), 'thiếu layer "graphic"')
bad('opaque', lambda s: layer(s, 'graphic').update(file='opaque.png'), 'nền trong')
bad('leftsubj', lambda s: layer(s, 'subj').update(center=[0.3, 0.5]), 'bên PHẢI')
bad('number', lambda s: layer(s, 'graphic').update(labels=['1957']), 'không có trong facts.md')
bad('texttop', lambda s: s.update(text_y=60), 'DƯỚI-TRÁI')
bad('textright', lambda s: s.update(text_x=500), 'DƯỚI-TRÁI')
r = TL.render(spec(d, 'smallsubj', lambda s: layer(s, 'subj').update(height=0.6, center=[0.8, 0.5])))
case('chủ thể nhỏ / không tràn mép chỉ cảnh báo', r['ok'] and any('35-40%' in w for w in r['warnings'])
     and any('tràn sát mép' in w for w in r['warnings']), (r['errors'], r['warnings']))

# ---- tập trước E009 không đổi: chữ vàng/hình mờ theo luật cũ
mk('E008')
E, _ = TL.lint(json.loads(spec(d, 'old', lambda s: s.update(episode='E008')).read_text()), d, rz.episode_dir('E008'))
case('E008 vẫn đòi hình mờ, không đòi hook 2 dòng IN HOA', any('hình mờ' in x for x in E) and not any(x.startswith('E008') for x in E), E)

# ---- người chấm: GPT và Carbon nhận chuẩn mới
rz.ROOT = REAL_ROOT
p9 = gpt_review.asset_prompt(Path('E009_x'), {'kind': 'thumbnail'}, True, 'LUẬT')
p8 = gpt_review.asset_prompt(Path('E008_x'), {'kind': 'thumbnail'}, True, 'LUẬT')
case('GPT E009: câu dặn chuẩn mới đứng cả trước và sau LUẬT; E008 không đổi',
     p9.count(gpt_review.THUMB_E008) == 2 and p9.rfind(gpt_review.THUMB_E008) > p9.find('LUẬT:') and gpt_review.THUMB_E008 not in p8)
case('câu dặn không lọt vào lượt soi ảnh AI',
     gpt_review.THUMB_E008 not in gpt_review.asset_prompt(Path('E009_x'), {'kind': 'illustration'}, False, 'L'))
rules = gpt_review.rules()
case('tờ soi hình GPT: luật 40 px / dải đáy không áp thumbnail, trỏ mục 3.8', '3.8' in rules and 'không áp cho thumbnail' in rules)
doc = rz.doc_path('docs/title-thumbnail-rules.md').read_text(encoding='utf-8')
brief = (REAL_ROOT / 'core/templates/briefs/qc-thumbnail.md').read_text(encoding='utf-8')
bo_p = REAL_ROOT / 'docs/bo-ao.md'
bo_ok = ('3.8' in bo_p.read_text(encoding='utf-8')) if bo_p.exists() else True
case('luật, brief Carbon, bộ áo đều ghi chuẩn 3.8 và cho chữ vàng', '### 3.8' in doc and '#FFD400' in doc and '3.8' in brief
     and bo_ok and '45-55% khung; chữ tối đa 4 từ' not in brief)

# ---- check_title.py --e008
CT = REAL_ROOT / '.agents/skills/dong-goi/scripts/check_title.py'
title = 'Nancy Grace Roman: Warum ein Geheimdienst sein Teleskop verschenkte'


def ct(thumb, *flags):
    return subprocess.run([sys.executable, str(CT), title, '--anchor', 'Roman', '--thumb', thumb, '--topic', 'Teleskop', *flags],
                          capture_output=True, text=True)


case('check_title --e008: hook câu hỏi không có từ khóa, trùng 1 chữ "Warum" chỉ cảnh báo',
     ct('WARUM SCHENKTEN SPIONE DAS?', '--e008').returncode == 0 and ct('WARUM SCHENKTEN SPIONE DAS?').returncode == 1)
case('check_title --e008: lặp nguyên cụm 3 từ của tiêu đề vẫn LỖI',
     ct('EIN GEHEIMDIENST SEIN TELESKOP', '--e008').returncode == 1)

# ---- xoay vòng biến thể A/B/C
rows = {'E008': {'skin': 'raumzeugen', 'khuon': 'K1', 'bocuc': {'A'}, 'dau': False, 'chot': '2026-12-01'},
        'E009': {'skin': 'raumzeugen', 'khuon': 'K2', 'bocuc': {'A'}, 'dau': False, 'chot': '2026-12-02'}}
case('từ E009 không chặn trùng biến thể A/B/C (khuôn tiêu đề vẫn xoay)',
     not sigs.pack_rotation(Path('E009_x'), khuon='K2', rows=rows, warns=[])
     and any('khuôn' in x for x in sigs.pack_rotation(Path('E009_x'), khuon='K1', rows=rows, warns=[])))

print(f'\nTỔNG: {len(OK)} mục ĐẠT')
shutil.rmtree(SCR, ignore_errors=True)
