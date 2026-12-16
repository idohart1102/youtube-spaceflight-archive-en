"""Kiểm định hồi quy toàn diện Bộ luật Thumbnail Chuẩn Toàn Hệ Thống v2.0 (Space Studio Thumbnail Standard v2.0).

  .venv/bin/python core/tests/test_thumb_standard_v2.py

Bắt buộc (Opus 5.5 yêu cầu trước khi gắn tag v1.1.0):
1. Kiểm kho ảnh mẫu chuẩn (core/assets/thumb-golden-refs/) & kho tài sản khóa (core/assets/thumb-kit/ + SHA256).
2. Kiểm hồi quy đúng 3 lỗi bản nháp vòng 1 E001 (nền đen phẳng PowerPoint, mũi tên khối thẳng ngoài thumb-kit,
   chữ Hook spoil "THE ANSWER: / ONE TINY SWITCH") + dán khung chữ nhật còn nền trời/phòng → MÁY TỰ CHẶN SẠCH.
3. Cho qua ĐẠT trên mẫu chuẩn E001 PA1 ("FUEL CELLS DEAD. / STILL FLYING?!") & E009 PA1 ("WAS BLIEB / DAVON ÜBRIG?")
   & E010 PA1 (clean 1-in-2 + accent=ice).
4. Kiểm đủ luật v2.0: danh sách đóng accent=ice, ngoại lệ chân dung portrait_approved, thứ bậc cỡ chữ & trần 4 khối & 1-in-2,
   Zero Spoiler đa ngôn ngữ + chống trùng tiêu đề, locale DE/EN/ES/JA, thang điểm vidIQ mới (≥80 / 70-79 / 65-69 / <65),
   cấm tự đổi Hook Sếp chốt, vidiq: SKIPPED (lý do), đính kèm 2 ảnh mẫu chuẩn ở qc-thumbnail, câu dặn GPT v2.0.
"""
import argparse
import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if HERE.parent.name == 'core':
    REPO = HERE.parents[1]
    SCRIPTS = REPO / 'core' / 'scripts'
else:
    REPO = HERE.parent
    SCRIPTS = REPO / 'scripts'

SCR = Path(tempfile.mkdtemp(prefix='rz-thumb-v2-')).resolve()
sys.path.insert(0, str(SCRIPTS))
os.environ['RZ_CORE_ANY'] = '1'
os.environ['RZ_TEST_NO_REAL_DRIVE'] = '1'

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import gemini_run  # noqa: E402
import gpt_review  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402
import status  # noqa: E402
import thumb_layers as TL  # noqa: E402

REAL_ROOT = rz.ROOT
FONTS_CANDS = [
    REPO / 'cache' / 'fonts',
    Path('/Users/admin/IDOHART UNIVERSE/projects/youtube/8b. Spaceflight Archive EN/cache/fonts'),
    Path('/Users/admin/IDOHART UNIVERSE/projects/youtube/8. niche Raumfahrt/cache/fonts'),
]
root = SCR / 'root'
(root / 'docs').mkdir(parents=True)
for fc in FONTS_CANDS:
    if fc.is_dir() and (fc / 'BarlowCondensed-ExtraBold.ttf').exists():
        shutil.copytree(fc, root / 'cache' / 'fonts')
        break

rz.ROOT = root
rz.EPISODES = root / 'episodes'
OK = []


def case(name, cond, detail=''):
    assert cond, f'TRƯỢT [{name}]: {detail}'
    OK.append(name)
    print(f'ĐẠT {len(OK):02d} {name}')


def mk_ep(code='E011', lang='de', facts_text='| F01 | DART 22.500 km/h · 2 strikes 52s · Apollo 12 · Merkur 430 °C |\n'):
    ep = rz.EPISODES / f'{code}_v2test'
    if ep.exists():
        shutil.rmtree(ep)
    for d in ('goi-dang/thumb', 'goi-dang/thumb-nhap', 'goi-dang/doi-thu', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'skin': 'raumzeugen', 'step': '5'})
    (ep / 'log.md').write_text('', encoding='utf-8')
    (ep / 'facts.md').write_text(facts_text, encoding='utf-8')
    for i in range(5):
        Image.new('RGB', (1280, 720), (30 * i + 20, 50, 110)).save(ep / 'goi-dang/doi-thu' / f'r{i}.jpg')
    rz.save_yaml(ep / 'goi-dang/thumb-plan.yaml', {
        'nguon': 'vidiq',
        'nguyen_ly': ['bố cục 2 vùng v2.0'],
        'tu_mau': {'PA1': 'E009_PA1', 'PA2': 'E009_PA2'},
        'cam_xuc': {'PA1': 'to_mo', 'PA2': 'ky_thu'},
        'doi_thu': [{'id': f'r{i}', 'file': f'doi-thu/r{i}.jpg'} for i in range(5)],
        'mau': [{'id': f'v{i}', 'views': 220000, 'lang': lang, 'duration_s': 1400, 'bo_cuc': '2-zone', 'mau_sac': 'yellow'} for i in range(3)],
    })
    return ep


def mk_starfield_bg(path: Path):
    """Nền vũ trụ có kết cấu sao + tinh vân dịu (độ lệch sáng chuẩn starfield, vẫn êm tối dưới chữ góc trái-dưới)."""
    rng = np.random.default_rng(42)
    yy, xx = np.mgrid[0:720, 0:1280]
    # Nebula gradient richer in upper-middle/right, calm dark in lower-left under text
    neb = np.exp(-(((xx - 720) / 480) ** 2 + ((yy - 260) / 280) ** 2)) * 55
    neb2 = np.exp(-(((xx - 340) / 360) ** 2 + ((yy - 160) / 200) ** 2)) * 38
    r = np.clip(10 + neb * 0.7 + neb2 * 0.5 + rng.normal(0, 4.0, (720, 1280)), 0, 255)
    g = np.clip(14 + neb * 0.6 + neb2 * 0.65 + rng.normal(0, 4.0, (720, 1280)), 0, 255)
    b = np.clip(28 + neb * 1.15 + neb2 * 1.1 + rng.normal(0, 5.0, (720, 1280)), 0, 255)
    # Crisp starfield points concentrated away from lower-left text box
    stars = rng.random((720, 1280)) > 0.994
    r = np.where(stars, np.clip(r + 170, 0, 255), r)
    g = np.where(stars, np.clip(g + 180, 0, 255), g)
    b = np.where(stars, np.clip(b + 200, 0, 255), b)
    # Darken lower-left corner gently so Hook text has high WCAG contrast and low bg_std
    ll_mask = np.clip(1.0 - np.exp(-(((xx - 260) / 320) ** 2 + ((yy - 580) / 180) ** 2)) * 0.72, 0.28, 1.0)
    arr = np.stack([r * ll_mask, g * ll_mask, b * ll_mask], axis=-1).astype(np.uint8)
    Image.fromarray(arr, 'RGB').save(path)


def mk_clean_cutout(path: Path):
    """Chủ thể tách nền sạch 100% (PNG RGBA, góc trong suốt, mép mềm, không halo)."""
    m = Image.new('L', (480, 720), 0)
    ImageDraw.Draw(m).ellipse([24, 16, 456, 704], fill=255)
    sub = Image.new('RGB', (480, 720), (196, 202, 212))
    sub.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    sub.save(path)


def mk_graphic_png(path: Path):
    """Lớp đồ họa nền trong 1280x720 (chỉ vật phụ + nhãn; mũi tên lấy từ thumb-kit)."""
    g = Image.new('RGBA', (1280, 720), (0, 0, 0, 0))
    dr = ImageDraw.Draw(g)
    dr.rounded_rectangle([70, 70, 230, 220], radius=16, fill=(130, 136, 145, 255))
    g.save(path)


def mk_smooth_gradient_bg(path: Path):
    """Nền gradient đen -> xám trơn kiểu PowerPoint (global std ~ 0.05 > 0.015 nhưng 0 kết cấu sao cục bộ)."""
    xx = np.linspace(12, 92, 1280, dtype=np.float64)[None, :]
    yy = np.linspace(10, 68, 720, dtype=np.float64)[:, None]
    g = np.clip(0.6 * xx + 0.4 * yy, 0, 255).astype(np.uint8)
    arr = np.stack([g, g, np.clip(g.astype(int) + 6, 0, 255).astype(np.uint8)], axis=-1)
    Image.fromarray(arr, 'RGB').save(path)


def mk_graphic_with_straight_arrow(path: Path):
    """Lớp đồ họa lách luật: tự vẽ sẵn mũi tên khối thẳng PowerPoint vào graphic.png."""
    g = Image.new('RGBA', (1280, 720), (0, 0, 0, 0))
    dr = ImageDraw.Draw(g)
    dr.rounded_rectangle([70, 70, 230, 220], radius=16, fill=(130, 136, 145, 255))
    dr.rectangle([250, 130, 560, 160], fill=(255, 255, 255, 255))
    dr.polygon([(560, 110), (630, 145), (560, 180)], fill=(255, 255, 255, 255))
    g.save(path)


def mk_rect_photo_subject(path: Path):
    """Mô phỏng lỗi dán ảnh khung chữ nhật còn nền trời/nền phòng (chủ thể không tách nền sạch)."""
    im = Image.new('RGBA', (480, 720), (80, 130, 195, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([160, 100, 320, 620], fill=(220, 220, 220, 255))
    # Even with tiny 2px feather on edge, all 4 corners/borders remain solid rectangular frame!
    im.save(path)


def mk_straight_arrow_png(path: Path):
    """Mũi tên khối thẳng kiểu PowerPoint ngoài thumb-kit."""
    im = Image.new('RGBA', (400, 100), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 35, 310, 65], fill=(255, 255, 255, 255))
    dr.polygon([(310, 15), (390, 50), (310, 85)], fill=(255, 255, 255, 255))
    im.save(path)


# ==================== 1. KHO ẢNH MẪU CHUẨN & THUMB-KIT ====================
gdir = rz.CORE / 'assets' / 'thumb-golden-refs'
for fn in ('E009_PA1_was-blieb.jpg', 'E009_PA2_was-hat-dart.jpg', 'E010_PA1_merkur-430-eis.jpg',
           'E001_EN_PA1_apollo12-fuel-cells-dead.jpg', 'README.md', 'refs.yaml'):
    assert (gdir / fn).is_file(), f'thiếu {gdir / fn}'
readme_txt = (gdir / 'README.md').read_text(encoding='utf-8')
case('kho ảnh mẫu chuẩn đủ 4 ảnh + README ghi điều được học / không được học',
     'Điều ĐƯỢC HỌC' in readme_txt and 'Điều KHÔNG ĐƯỢC HỌC' in readme_txt and 'accent=ice' in readme_txt)

kit = TL.load_thumb_kit()
arrows = kit.get('arrows') or {}
case('thumb-kit.yaml có đủ ≥ 5 mũi tên cong mượt khóa SHA256', len(arrows) >= 5, list(arrows))
for aid, ent in arrows.items():
    ok_a, why_a, fp_a = TL.verify_kit_arrow(aid)
    assert ok_a and fp_a and fp_a.is_file(), f'{aid}: {why_a}'
    im_a = Image.open(fp_a)
    assert 'A' in im_a.getbands() and hashlib.sha256(fp_a.read_bytes()).hexdigest() == ent['sha256'], aid
case('toàn bộ 5 mũi tên PNG trong thumb-kit là RGBA nền trong và khớp 100% SHA256', True)

# ==================== 2. CHUẨN BỊ TẬP THỬ v2.0 (E011 DE & E001 EN) ====================
ep_de = mk_ep('E011', lang='de')
d_de = ep_de / 'goi-dang/thumb-nhap'
mk_starfield_bg(d_de / 'bg_star.png')
Image.new('RGB', (1280, 720), (8, 10, 14)).save(d_de / 'bg_flat_black.png')
mk_smooth_gradient_bg(d_de / 'bg_smooth_grad.png')
mk_clean_cutout(d_de / 'subj_clean.png')
mk_rect_photo_subject(d_de / 'subj_rect.png')
mk_graphic_png(d_de / 'graphic.png')
mk_graphic_with_straight_arrow(d_de / 'graphic_straight_arrow.png')
mk_straight_arrow_png(d_de / 'straight_arrow.png')


def run_spec(ep_dir: Path, name: str, spec_dict: dict) -> dict:
    sp = ep_dir / 'goi-dang/thumb-nhap' / f'{name}.json'
    s = copy.deepcopy(spec_dict)
    s['out'] = f'{name}.jpg'
    sp.write_text(json.dumps(s, ensure_ascii=False), encoding='utf-8')
    return TL.render(sp)


# ==================== 3. CHO QUA ĐẠT TRÊN MẪU CHUẨN E009 PA1, E001 PA1 & E010 PA1 ====================
E009_PA1_SPEC = {
    'episode': 'E011',
    'standard': 'v2',
    'layout': 'T1',
    'lang': 'de',
    'title': 'NASA rammte einen Asteroiden – und Hera sah das Ergebnis',
    'scene_note': 'Nền Milky Way thật, tiểu hành tinh Dimorphos tách nền sạch bên phải, tàu DART + mũi tên cong thumb-kit + 22.500 KM/H bên trái-trên.',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg_star.png', 'origin': 'real', 'source': 'NASA/JPL Spitzer', 'license': 'PD'},
        {'id': 'subj', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout', 'source': 'NASA DART Dimorphos', 'license': 'PD',
         'center': [0.80, 0.50], 'height': 1.02},
        {'id': 'graphic', 'role': 'graphic', 'file': 'graphic.png', 'origin': 'code',
         'labels': ['DART', '22.500 KM/H'],
         'mission_label': 'DART', 'metric_label': '22.500 KM/H',
         'mission_label_size': 58, 'metric_size': 72},
        {'id': 'arrow', 'role': 'graphic', 'origin': 'kit', 'kit_id': 'arrow-arc-right-down',
         'arrow_reason': 'Quỹ đạo va chạm thật DART -> Dimorphos 22.500 km/h (F01)',
         'center': [0.42, 0.20], 'width': 0.34},
    ],
    'scrim': {'solid': 0.22, 'fade': 0.32, 'alpha': 80},
    'lines': [
        {'text': 'WAS BLIEB', 'size': 108, 'color': 'white'},
        {'text': 'DAVON ÜBRIG?', 'size': 152, 'color': 'yellow'},
    ],
    'text_x': 38, 'text_y': 420, 'line_gap': 6,
}

r_e009 = run_spec(ep_de, 'e009_pa1_pass', E009_PA1_SPEC)
im_e009_arr = np.asarray(Image.open(d_de / 'e009_pa1_pass.jpg').convert('RGB'))
n_kit_arrow_px = int((im_e009_arr[60:250, 300:770].min(axis=-1) > 235).sum())
case('mẫu chuẩn E009 PA1 ("WAS BLIEB / DAVON ÜBRIG?") QUA ĐẠT 100% và dán mũi tên khóa thumb-kit thật ra ảnh',
     r_e009['ok'] and n_kit_arrow_px > 2000, (r_e009['errors'], n_kit_arrow_px))

# Hồi quy LỖI NẶNG #1: lách guard mũi tên — vẽ sẵn mũi tên thẳng vào graphic.png kèm khai arrow_kit hợp lệ trên layer origin="code" -> BẮT BUỘC CHẶN!
s_bypass = copy.deepcopy(E009_PA1_SPEC)
s_bypass['layers'] = [l for l in s_bypass['layers'] if l['id'] != 'arrow']
s_bypass['layers'][2]['file'] = 'graphic_straight_arrow.png'
s_bypass['layers'][2]['arrow_kit'] = 'arrow-arc-right-down'
r_bypass = run_spec(ep_de, 'e009_arrow_bypass_blocked', s_bypass)
case('HỒI QUY LỖI NẶNG #1: CHẶN lách guard vẽ sẵn mũi tên thẳng vào graphic.png kèm arrow_kit hợp lệ trên layer non-kit',
     not r_bypass['ok'] and any('lách guard mũi tên' in e for e in r_bypass['errors'])
     and any('origin="kit"' in e for e in r_bypass['errors']), r_bypass['errors'])

# Hồi quy nền gradient đen->xám trơn PowerPoint (global std > 0.015 nhưng high-pass local texture gần 0) -> BẮT BUỘC CHẶN!
s_grad = copy.deepcopy(E009_PA1_SPEC)
s_grad['layers'][0]['file'] = 'bg_smooth_grad.png'
r_grad = run_spec(ep_de, 'e009_smooth_grad_blocked', s_grad)
case('HỒI QUY nền gradient đen->xám trơn PowerPoint: CHẶN bằng high-pass cục bộ 7x7',
     not r_grad['ok'] and any('gradient trơn PowerPoint' in e for e in r_grad['errors']), r_grad['errors'])

# Hồi quy kiểm max_words <= 6 ngay trong lint_v2
s_7w = copy.deepcopy(E009_PA1_SPEC)
s_7w['lines'] = [{'text': 'A B C D', 'size': 108, 'color': 'white'}, {'text': 'E F G?', 'size': 152, 'color': 'yellow'}]
r_7w = run_spec(ep_de, 'e009_max_words_blocked', s_7w)
case('lint_v2 kiểm trần max_words <= 6 (EN/DE/ES)',
     not r_7w['ok'] and any('tối đa 6 từ' in e for e in r_7w['errors']), r_7w['errors'])

# E001 EN PA1 ("FUEL CELLS DEAD. / STILL FLYING?!") — test with EN locale
ep_en = mk_ep('E012', lang='en')
d_en = ep_en / 'goi-dang/thumb-nhap'
shutil.copy(d_de / 'bg_star.png', d_en / 'bg_star.png')
shutil.copy(d_de / 'bg_flat_black.png', d_en / 'bg_flat_black.png')
shutil.copy(d_de / 'subj_clean.png', d_en / 'subj_clean.png')
shutil.copy(d_de / 'subj_rect.png', d_en / 'subj_rect.png')
shutil.copy(d_de / 'graphic.png', d_en / 'graphic.png')
shutil.copy(d_de / 'graphic_straight_arrow.png', d_en / 'graphic_straight_arrow.png')
shutil.copy(d_de / 'straight_arrow.png', d_en / 'straight_arrow.png')

orig_plan_lang = rz.CFG['thumb_layers'].get('plan_lang')
rz.CFG['thumb_layers']['plan_lang'] = 'en'
rz.CFG['pack_v58']['thumb_tone_warn'] = ['dead', 'death', 'killed', 'corpse', 'horror', 'shocking']

E001_PA1_SPEC = {
    'episode': 'E012',
    'standard': 'v2',
    'layout': 'T1',
    'lang': 'en',
    'title': 'Lightning Struck Apollo 12 Twice — How One Switch Saved the Moon Mission',
    'scene_note': 'NASA starfield bg, Saturn V clean cutout on right, Apollo Panel 3 SCE/AUX switch + curved thumb-kit arrow + 2 STRIKES · 52s.',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg_star.png', 'origin': 'real', 'source': 'NASA Hubble Starfield', 'license': 'PD'},
        {'id': 'subj', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout', 'source': 'NASA Saturn V AS-507', 'license': 'PD',
         'center': [0.80, 0.50], 'height': 1.04},
        {'id': 'graphic', 'role': 'graphic', 'file': 'graphic.png', 'origin': 'code',
         'labels': ['APOLLO 12', '2 STRIKES · 52s'],
         'mission_label': 'APOLLO 12', 'metric_label': '2 STRIKES · 52s',
         'mission_label_size': 56, 'metric_size': 70},
        {'id': 'arrow', 'role': 'graphic', 'origin': 'kit', 'kit_id': 'arrow-arc-right-down',
         'arrow_reason': 'Quan hệ nguyên nhân công tắc SCE/AUX khôi phục điện Saturn V (F01)',
         'center': [0.42, 0.18], 'width': 0.32},
    ],
    'scrim': {'solid': 0.22, 'fade': 0.32, 'alpha': 80},
    'lines': [
        {'text': 'FUEL CELLS DEAD.', 'size': 102, 'color': 'white'},
        {'text': 'STILL FLYING?!', 'size': 142, 'color': 'yellow'},
    ],
    'text_x': 38, 'text_y': 420, 'line_gap': 6,
}

r_e001 = run_spec(ep_en, 'e001_pa1_pass', E001_PA1_SPEC)
case('mẫu chuẩn E001 PA1 ("FUEL CELLS DEAD. / STILL FLYING?!") QUA ĐẠT 100% và không bị cảnh báo oan R2a "dead"',
     r_e001['ok'] and not any('R2a' in w for w in r_e001['warnings']), (r_e001['errors'], r_e001['warnings']))

# ==================== 4. BÀI KIỂM HỒI QUY BẮT BUỘC: 3 LỖI BẢN NHÁP VÒNG 1 E001 ====================
# 4a. Lỗi 1: nền đen phẳng PowerPoint
s_flat = copy.deepcopy(E001_PA1_SPEC)
s_flat['layers'][0]['file'] = 'bg_flat_black.png'
r_flat = run_spec(ep_en, 'e001_r1_flat_bg', s_flat)
case('HỒI QUY E001 lỗi 1: CHẶN nền đen phẳng PowerPoint',
     not r_flat['ok'] and any('nền phẳng PowerPoint' in e for e in r_flat['errors']), r_flat['errors'])

# 4b. Lỗi 2: mũi tên khối thẳng ngoài thumb-kit
s_arrow = copy.deepcopy(E001_PA1_SPEC)
s_arrow['layers'] = [l for l in s_arrow['layers'] if l['id'] != 'arrow']
s_arrow['layers'][2]['has_arrow'] = True
s_arrow['layers'][2]['arrow_style'] = 'straight'
s_arrow['layers'][2]['arrow_file'] = 'straight_arrow.png'
r_arrow = run_spec(ep_en, 'e001_r1_straight_arrow', s_arrow)
case('HỒI QUY E001 lỗi 2: CHẶN mũi tên khối thẳng ngoài thumb-kit',
     not r_arrow['ok'] and any('straight' in e for e in r_arrow['errors']) and any('thumb-kit' in e for e in r_arrow['errors']), r_arrow['errors'])

# 4c. Lỗi 3: chữ Hook spoil "THE ANSWER: / ONE TINY SWITCH"
s_spoil = copy.deepcopy(E001_PA1_SPEC)
s_spoil['lines'] = [
    {'text': 'THE ANSWER:', 'size': 102, 'color': 'white'},
    {'text': 'ONE TINY SWITCH', 'size': 142, 'color': 'yellow'},
]
r_spoil = run_spec(ep_en, 'e001_r1_spoiler', s_spoil)
case('HỒI QUY E001 lỗi 3: CHẶN chữ Hook spoil "THE ANSWER: / ONE TINY SWITCH"',
     not r_spoil['ok'] and any('Zero Spoiler' in e for e in r_spoil['errors']), r_spoil['errors'])

# 4d. Combo đủ cả 3 lỗi vòng 1 E001 + dán ảnh khung chữ nhật còn nền trời/phòng
s_combo = copy.deepcopy(E001_PA1_SPEC)
s_combo['layers'][0]['file'] = 'bg_flat_black.png'
s_combo['layers'][1]['file'] = 'subj_rect.png'
s_combo['layers'] = [l for l in s_combo['layers'] if l['id'] != 'arrow']
s_combo['layers'][2]['has_arrow'] = True
s_combo['layers'][2]['arrow_style'] = 'powerpoint'
s_combo['layers'][2].pop('arrow_kit', None)
s_combo['lines'] = [
    {'text': 'THE ANSWER:', 'size': 102, 'color': 'white'},
    {'text': 'ONE TINY SWITCH', 'size': 142, 'color': 'yellow'},
]
r_combo = run_spec(ep_en, 'e001_r1_combo', s_combo)
errs_combo = ' | '.join(r_combo['errors'])
case('HỒI QUY E001 COMBO: máy tự CHẶN SẠCH đồng thời nền phẳng + mũi tên ngoài thumb-kit + spoil + chủ thể khung chữ nhật',
     not r_combo['ok'] and 'nền phẳng PowerPoint' in errs_combo and 'thumb-kit' in errs_combo
     and 'Zero Spoiler' in errs_combo and ('khung chữ nhật' in errs_combo or 'nền trong' in errs_combo), r_combo['errors'])

# ==================== 5. CÁC LUẬT v2.0 BỔ SUNG ====================
rz.CFG['thumb_layers']['plan_lang'] = 'de'

# 5a. E010 PA1 clean 1-in-2 + accent=ice ĐẠT; dùng ice không có cờ / không phải chủ đề băng → CHẶN
s_e010 = {
    'episode': 'E011',
    'standard': 'v2',
    'layout': 'T1',
    'lang': 'de',
    'no_arrow': True,
    'accent': 'ice',
    'accent_reason': 'Băng nước đá tại cực Sao Thủy (Merkur Eis)',
    'title': 'BepiColombo: Warum der sonnennächste Planet ein Geheimnis birgt',
    'scene_note': 'Nền sao thật + Sao Thủy tách nền sạch bên phải + Hook nghịch lý 430 °C / Eis; áp luật 1 trong 2 bỏ đồ họa trái-trên.',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg_star.png', 'origin': 'real', 'source': 'NASA Starfield', 'license': 'PD'},
        {'id': 'subj', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout', 'source': 'NASA MESSENGER Mercury', 'license': 'PD',
         'center': [0.80, 0.50], 'height': 1.02},
    ],
    'scrim': {'solid': 0.22, 'fade': 0.32, 'alpha': 80},
    'lines': [
        {'text': 'MERKUR: 430 °C', 'size': 104, 'color': 'white'},
        {'text': 'TROTZDEM EIS?', 'size': 142, 'color': 'ice'},
    ],
    'text_x': 38, 'text_y': 420, 'line_gap': 6,
}
r_e010 = run_spec(ep_de, 'e010_ice_pass', s_e010)
case('E010 PA1 (no_arrow + accent=ice đúng chủ đề băng/cryo) ĐẠT', r_e010['ok'], r_e010['errors'])

s_bad_ice = copy.deepcopy(E009_PA1_SPEC)
s_bad_ice['lines'][1]['color'] = 'ice'
r_bad_ice = run_spec(ep_de, 'bad_ice', s_bad_ice)
case('CHẶN màu xanh băng (accent=ice) trên chủ đề không phải băng/cryo',
     not r_bad_ice['ok'] and any('accent=ice' in e for e in r_bad_ice['errors']), r_bad_ice['errors'])

# 5b. Ngoại lệ chân dung portrait_approved
s_face_no = copy.deepcopy(E009_PA1_SPEC)
s_face_no['layers'][1]['people'] = 'face'
s_face_no['layers'][1]['face_note'] = 'chân dung kỹ sư thật'
r_face_no = run_spec(ep_de, 'face_no_flag', s_face_no)
case('CHẶN ảnh chân dung người khi thiếu cờ portrait_approved',
     not r_face_no['ok'] and any('portrait_approved' in e for e in r_face_no['errors']), r_face_no['errors'])

s_face_ok = copy.deepcopy(s_face_no)
s_face_ok['layers'][1]['portrait_approved'] = '2026-12-14'
r_face_ok = run_spec(ep_de, 'face_ok_flag', s_face_ok)
case('CHO QUA ảnh chân dung người thật khi có portrait_approved: YYYY-MM-DD', r_face_ok['ok'], r_face_ok['errors'])

# 5c. Thứ bậc cỡ chữ, luật 1 trong 2, trần 4 khối, ≥ 2 mũi tên, clipart
s_hier = copy.deepcopy(E009_PA1_SPEC)
s_hier['layers'][2]['mission_label_size'] = 80  # > 60% of 108 (65)
r_hier = run_spec(ep_de, 'bad_hier', s_hier)
case('CHẶN thứ bậc chữ: nhãn sứ mệnh > 60% chiều cao Hook dòng 1',
     not r_hier['ok'] and any('60%' in e for e in r_hier['errors']), r_hier['errors'])

s_1in2 = copy.deepcopy(E009_PA1_SPEC)
s_1in2['lines'][0]['text'] = 'WAS HAT DART'
s_1in2['lines'][1]['text'] = 'AUSGELÖST?'
r_1in2 = run_spec(ep_de, 'bad_1in2', s_1in2)
case('CHẶN luật 1 trong 2: Hook đã có DART nhưng graphic vẫn để mission_label DART',
     not r_1in2['ok'] and any('1 trong 2' in e for e in r_1in2['errors']), r_1in2['errors'])

s_5blk = copy.deepcopy(E009_PA1_SPEC)
s_5blk['layers'][2]['blocks'] = ['aux', 'metric', 'extra_badge']  # 1 hook + 1 subj + 3 = 5 > 4
r_5blk = run_spec(ep_de, 'bad_5blk', s_5blk)
case('CHẶN vượt trần 4 khối trên toàn ảnh (5 > 4)',
     not r_5blk['ok'] and any('vượt trần tối đa 4 khối' in e for e in r_5blk['errors']), r_5blk['errors'])

s_2arr = copy.deepcopy(E009_PA1_SPEC)
s_2arr['layers'][2]['arrows_count'] = 2
s_2arr['layers'][2]['clipart'] = True
r_2arr = run_spec(ep_de, 'bad_2arr', s_2arr)
case('CHẶN ≥ 2 mũi tên và icon clipart rời rạc',
     not r_2arr['ok'] and any('2 mũi tên' in e for e in r_2arr['errors']) and any('clipart' in e for e in r_2arr['errors']), r_2arr['errors'])

# 5d. Chống trùng danh từ/động từ chính của tiêu đề & câu lệnh kỹ thuật khô
s_overlap = copy.deepcopy(E009_PA1_SPEC)
s_overlap['lines'] = [{'text': 'ASTEROIDEN', 'size': 108, 'color': 'white'}, {'text': 'ERGEBNIS?', 'size': 150, 'color': 'yellow'}]
r_overlap = run_spec(ep_de, 'bad_overlap', s_overlap)
case('CHẶN Hook trùng danh từ/động từ chính của tiêu đề',
     not r_overlap['ok'] and any('trùng danh từ/động từ chính' in e for e in r_overlap['errors']), r_overlap['errors'])

s_dry = copy.deepcopy(E001_PA1_SPEC)
rz.CFG['thumb_layers']['plan_lang'] = 'en'
s_dry['lines'] = [{'text': 'FLIGHT, TRY', 'size': 102, 'color': 'white'}, {'text': 'SCE TO AUX', 'size': 142, 'color': 'yellow'}]
r_dry = run_spec(ep_en, 'bad_dry_cmd', s_dry)
case('CHẶN câu lệnh kỹ thuật khô đứng trơ ("FLIGHT, TRY / SCE TO AUX")',
     not r_dry['ok'] and any('Curiosity Gap' in e for e in r_dry['errors']), r_dry['errors'])

# 5e. Đa ngôn ngữ: DE (dấu chấm 22.500, cấm gạch nối), EN (dấu phẩy 22,500), ES (¿¡), JA (≤12 ký tự, không ép IN HOA)
rz.CFG['thumb_layers']['plan_lang'] = 'de'
s_de_comma = copy.deepcopy(E009_PA1_SPEC)
s_de_comma['layers'][2]['labels'] = ['DART', '22,500 KM/H']
s_de_comma['lines'][0]['text'] = 'WELTRAUM-'
r_de_loc = run_spec(ep_de, 'bad_de_loc', s_de_comma)
case('DE locale: CHẶN dấu phẩy hàng nghìn (22,500) và ngắt từ bằng gạch nối',
     not r_de_loc['ok'] and any('dấu chấm' in e for e in r_de_loc['errors']) and any('gạch nối' in e for e in r_de_loc['errors']), r_de_loc['errors'])

rz.CFG['thumb_layers']['plan_lang'] = 'en'
s_en_dot = copy.deepcopy(E001_PA1_SPEC)
s_en_dot['layers'][2]['labels'] = ['APOLLO 12', '22.500 MPH']
r_en_loc = run_spec(ep_en, 'bad_en_loc', s_en_dot)
case('EN locale: CHẶN dấu chấm hàng nghìn (22.500)',
     not r_en_loc['ok'] and any('dấu phẩy' in e for e in r_en_loc['errors']), r_en_loc['errors'])

ep_es = mk_ep('E013', lang='es')
for f in ('bg_star.png', 'subj_clean.png', 'graphic.png'):
    shutil.copy(d_de / f, ep_es / 'goi-dang/thumb-nhap' / f)
rz.CFG['thumb_layers']['plan_lang'] = 'es'
s_es_bad = copy.deepcopy(E009_PA1_SPEC)
s_es_bad.update(episode='E013', lang='es', title='La nave de la NASA impactó un asteroide a gran velocidad')
s_es_bad['lines'] = [{'text': 'QUÉ QUEDÓ', 'size': 108, 'color': 'white'}, {'text': 'DEL IMPACTO?', 'size': 150, 'color': 'yellow'}]
r_es_bad = run_spec(ep_es, 'es_no_inv', s_es_bad)
case('ES locale: CHẶN thiếu dấu hỏi mở ngược ¿',
     not r_es_bad['ok'] and any('¿' in e for e in r_es_bad['errors']), r_es_bad['errors'])

s_es_ok = copy.deepcopy(s_es_bad)
s_es_ok['lines'] = [{'text': '¿QUÉ QUEDÓ', 'size': 108, 'color': 'white'}, {'text': 'TRAS EL GOLPE?', 'size': 142, 'color': 'yellow'}]
r_es_ok = run_spec(ep_es, 'es_ok', s_es_ok)
case('ES locale: ĐẠT khi giữ đủ ¿ và dấu chấm hàng nghìn 22.500', r_es_ok['ok'], r_es_ok['errors'])

ep_ja = mk_ep('E014', lang='ja')
for f in ('bg_star.png', 'subj_clean.png', 'graphic.png'):
    shutil.copy(d_de / f, ep_ja / 'goi-dang/thumb-nhap' / f)
rz.CFG['thumb_layers']['plan_lang'] = 'ja'
s_ja_ok = copy.deepcopy(E009_PA1_SPEC)
s_ja_ok.update(episode='E014', lang='ja', title='アポロ12号に落雷2回 — スイッチ一つが救った月面計画')
s_ja_ok['layers'][2]['labels'] = ['APOLLO 12', '22,500 KM/H']
s_ja_ok['layers'][2]['mission_label'] = 'APOLLO 12'
s_ja_ok['layers'][2]['metric_label'] = '22,500 KM/H'
s_ja_ok['lines'] = [{'text': '燃料電池が停止', 'size': 96, 'color': 'white'}, {'text': 'なぜ飛べた？', 'size': 128, 'color': 'yellow'}]
r_ja_ok = run_spec(ep_ja, 'ja_ok', s_ja_ok)
case('JA locale: ĐẠT (≤ 12 ký tự/dòng, không ép IN HOA, dấu phẩy 22,500)', r_ja_ok['ok'], r_ja_ok['errors'])

s_ja_long = copy.deepcopy(s_ja_ok)
s_ja_long['lines'][0]['text'] = '燃料電池が完全に停止した瞬間'  # 13 chars > 12
r_ja_long = run_spec(ep_ja, 'ja_long', s_ja_long)
case('JA locale: CHẶN dòng > 12 ký tự',
     not r_ja_long['ok'] and any('tối đa 12' in e for e in r_ja_long['errors']), r_ja_long['errors'])

# Zero Spoiler DE/ES/JA
for lc_t, hook_sp, ep_t in (
    ('de', ['DIE LÖSUNG:', 'EIN SCHALTER'], ep_de),
    ('es', ['LA RESPUESTA:', 'UN BOTÓN'], ep_es),
    ('ja', ['答えはこれ', 'スイッチ一つ'], ep_ja),
):
    rz.CFG['thumb_layers']['plan_lang'] = lc_t
    st = copy.deepcopy(E009_PA1_SPEC)
    st.update(episode=rz.code_of(ep_t), lang=lc_t, title='Unrelated space mission documentary title')
    st['layers'][2]['labels'] = ['DART']
    st['layers'][2]['metric_label'] = ''
    st['lines'] = [{'text': hook_sp[0], 'size': 100, 'color': 'white'}, {'text': hook_sp[1], 'size': 136, 'color': 'yellow'}]
    rt = run_spec(ep_t, f'spoil_{lc_t}', st)
    assert not rt['ok'] and any('Zero Spoiler' in e for e in rt['errors']), (lc_t, rt['errors'])
case('Zero Spoiler đa ngôn ngữ chặn sạch DE (LÖSUNG) · ES (RESPUESTA) · JA (答え)', True)

rz.CFG['thumb_layers']['plan_lang'] = orig_plan_lang

# ==================== 6. THANG ĐIỂM VIDIQ MỚI v2.0 + KHÓA HOOK + VIDIQ: SKIPPED ====================
assert sigs.vidiq_grade_v2(84) == (True, 'Tốt')
assert sigs.vidiq_grade_v2(72) == (True, 'Đạt')
assert sigs.vidiq_grade_v2(67, hook_approved=False, opt_rounds=0)[0] is False
assert sigs.vidiq_grade_v2(67, hook_approved=True, opt_rounds=0)[0] is False
assert sigs.vidiq_grade_v2(67, hook_approved=True, opt_rounds=1)[0] is True
assert sigs.vidiq_grade_v2(64, hook_approved=True, opt_rounds=2)[0] is False
case('vidiq_grade_v2: ≥80 Tốt, 70-79 Đạt, 65-69 chỉ ĐẠT khi Hook Sếp chốt + ≥1 vòng tối ưu, <65 Trượt', True)

ep_v = mk_ep('E015', lang='de')
rz.set_status(ep_v, approved_hook='WAS BLIEB / DAVON ÜBRIG?')
Image.new('RGB', (1280, 720), '#112233').save(ep_v / 'goi-dang/thumb/PA1-a.jpg')
Image.new('RGB', (1280, 720), '#223344').save(ep_v / 'goi-dang/thumb/PA2-b.jpg')
# Ghi layers.json khớp PA1 với Hook bị tự ý đổi → status.py vidiq phải CHẶN
pa1_sha = TL.sha(ep_v / 'goi-dang/thumb/PA1-a.jpg')
(ep_v / 'goi-dang/thumb/PA1-a-layers.json').write_text(json.dumps({
    'sha': pa1_sha, 'ok': True, 'lines': ['ANDERE ZEILE', 'GEÄNDERT?'],
}), encoding='utf-8')
blocked_hook = False
try:
    status.cmd_vidiq(argparse.Namespace(episode=str(ep_v), pending=False, reason='', score=85, thumb='PA1-a.jpg',
                                        vong3='', error='', balance=None, need=10, by='',
                                        hook_approved=False, opt_round=0, sep_hook_change=''))
except SystemExit as e:
    blocked_hook = 'CẤM TỰ ĐỔI HOOK' in str(e)
case('status.py vidiq CHẶN tự ý đổi Hook Sếp chốt trên PA1 để chạy điểm vidIQ', blocked_hook)

# Đổi lại layers.json khớp đúng Hook Sếp chốt
(ep_v / 'goi-dang/thumb/PA1-a-layers.json').write_text(json.dumps({
    'sha': pa1_sha, 'ok': True, 'lines': ['WAS BLIEB', 'DAVON ÜBRIG?'],
}), encoding='utf-8')
# Điểm 67 vòng đầu (opt_round=0) → CHƯA ĐẠT
status.cmd_vidiq(argparse.Namespace(episode=str(ep_v), pending=False, reason='', score=67, thumb='PA1-a.jpg',
                                    vong3='', error='', balance=None, need=10, by='',
                                    hook_approved=True, opt_round=0, sep_hook_change=''))
status.cmd_vidiq(argparse.Namespace(episode=str(ep_v), pending=False, reason='', score=72, thumb='PA2-b.jpg',
                                    vong3='', error='', balance=None, need=10, by='',
                                    hook_approved=False, opt_round=0, sep_hook_change=''))
assert not sigs.state(ep_v, 'thumbnail-vidiq')[0], '67 vòng 0 chưa tối ưu phải KHÔNG ĐẠT'
# Điểm 67 sau 1 vòng tối ưu hình với đúng Hook Sếp chốt → ĐẠT
status.cmd_vidiq(argparse.Namespace(episode=str(ep_v), pending=False, reason='', score=67, thumb='PA1-a.jpg',
                                    vong3='', error='', balance=None, need=10, by='',
                                    hook_approved=True, opt_round=1, sep_hook_change=''))
case('status.py vidiq v2.0: PA1 67 vòng 0 trượt, PA1 67 với Hook Sếp chốt + opt_round=1 ĐẠT',
     sigs.state(ep_v, 'thumbnail-vidiq')[0], rz.gates(ep_v)[-1])

# Bỏ qua vidIQ → (a) CHẶN --pending suông không bằng chứng; (b) ghi rõ vidiq: SKIPPED (lý do) khi có bằng chứng; (c) đổi ảnh làm mất hiệu lực SKIP cũ
ep_sk = mk_ep('E016', lang='de')
Image.new('RGB', (1280, 720), '#112233').save(ep_sk / 'goi-dang/thumb/PA1-x.jpg')
blocked_pending = False
try:
    status.cmd_vidiq(argparse.Namespace(episode=str(ep_sk), pending=True, reason='dưới sàn bảo vệ DE', score=None, thumb='',
                                        vong3='', error='', balance=None, need=10, by='', approval='',
                                        hook_approved=False, opt_round=0, sep_hook_change=''))
except SystemExit as e:
    blocked_pending = 'bằng chứng rõ ràng' in str(e)
case('HỒI QUY LỖI NẶNG #2a: --pending --reason suông không bằng chứng (--balance/--error/--approval) bị CHẶN', blocked_pending)

status.cmd_vidiq(argparse.Namespace(episode=str(ep_sk), pending=True, reason='dưới sàn bảo vệ DE', score=None, thumb='',
                                    vong3='', error='', balance=None, need=10, by='', approval='MrBeast duyệt 2026-12-14: giữ quỹ DE',
                                    hook_approved=False, opt_round=0, sep_hook_change=''))
st_sk = rz.status(ep_sk)
ok_sk, why_sk = sigs.vidiq_state(ep_sk)
case('khi bỏ qua vidIQ có bằng chứng (--approval) ghi rõ vidiq: SKIPPED (<lý do>) trên status.yaml, vidiq_thumb.md và vidiq_state',
     ok_sk and 'vidiq: SKIPPED (dưới sàn bảo vệ DE' in why_sk
     and str(st_sk.get('vidiq_status', '')).startswith('SKIPPED (dưới sàn bảo vệ DE')
     and 'vidiq: SKIPPED (dưới sàn bảo vệ DE' in (ep_sk / 'qa/vidiq_thumb.md').read_text(encoding='utf-8'))

# Hồi quy LỖI NẶNG #2b: đổi ảnh thumbnail sau khi SKIP -> thumb_hold_vidiq PHẢI mất hiệu lực ngay lập tức!
Image.new('RGB', (1280, 720), '#994422').save(ep_sk / 'goi-dang/thumb/PA1-x.jpg')
ok_sk_after, why_sk_after = sigs.vidiq_state(ep_sk)
case('HỒI QUY LỖI NẶNG #2b: đổi ảnh thumbnail sau khi SKIP làm thumb_hold_vidiq hết hiệu lực (thumbs_sha mismatch)',
     not ok_sk_after, (ok_sk_after, why_sk_after))

# ==================== 7. QC-THUMBNAIL GOLDEN REFS + GPT PROMPT v2.0 ====================
run_dir = SCR / 'qc_thumb_run'
run_dir.mkdir(parents=True, exist_ok=True)
staged = gemini_run.stage_media(ep_sk, 'thumb', run_dir, '')
grefs_staged = sorted(p.name for p in run_dir.glob('GOLDEN_REF_*'))
case('gemini_run stage_media(thumb) tự động đính kèm ảnh mẫu chuẩn GOLDEN_REF_* (DNA + khuôn)',
     len(grefs_staged) >= 2 and any('Khớp DNA kênh' in s for s in staged), (grefs_staged, staged))

rz.ROOT = REAL_ROOT
p_v2 = gpt_review.asset_prompt(Path('E011_x'), {'kind': 'thumbnail'}, True, 'LUẬT')
case('GPT prompt E011+ chứa THUMB_V2 + miễn đánh rớt oan FUEL CELLS DEAD',
     gpt_review.THUMB_V2 in p_v2 and 'FUEL CELLS DEAD' in p_v2 and 'thumb-kit' in p_v2)

qc_brief = (rz.CORE / 'templates/briefs/qc-thumbnail.md').read_text(encoding='utf-8')
case('brief qc-thumbnail.md có tiêu chí Khớp DNA kênh ≥ 80/100, Khuôn hợp chuyện, Phép thử 1 giây, Spoiler bằng hình và miễn trừ FUEL CELLS DEAD',
     '80/100' in qc_brief and 'Khớp DNA kênh' in qc_brief and 'Khuôn hợp chuyện' in qc_brief
     and 'Phép thử 1 giây' in qc_brief and 'Spoiler bằng hình' in qc_brief
     and 'Curiosity Gap' in qc_brief and 'FUEL CELLS DEAD' in qc_brief and 'GOLDEN_REF' in qc_brief)

print(f'\nTỔNG: {len(OK)}/{len(OK)} mục ĐẠT (Space Studio Thumbnail Standard v2.0)')
shutil.rmtree(SCR, ignore_errors=True)
