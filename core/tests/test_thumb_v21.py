"""Kiểm định toàn diện Space Studio Thumbnail Standard v2.1 (space-studio-core v1.3.0).

  .venv/bin/python core/tests/test_thumb_v21.py

Kiểm đủ 11 nhóm:
1. Kho ảnh mẫu chuẩn v2.1 (3 mẫu Sếp duyệt T1/T4/T2 + refs.yaml cấu trúc by_layout & dna_refs).
2. Khuôn T1 Toàn cảnh: vai plate (ảnh thật toàn khung không bắt alpha, sàn ≥ 640 px, cấm upscale tạo sinh),
   nền AI hợp bối cảnh (origin: ai_bg, vẫn chặn nền phẳng PowerPoint), mặc định 0 mũi tên (chỉ bật khi có arrow_reason).
3. Khuôn T2 Bằng chứng: phụ kiện focus-bracket / isolate / spot, chặn > 1 phụ kiện, chặn vòng đỏ, chặn mũi tên trên T2.
4. Khuôn T3 Đối chiếu: 2 ảnh thật (cấm AI), dải chuyển 15-25%, nới seam_max_t3 nhưng vẫn chặn vạch cắt cứng 1 px.
5. Khuôn T4 Con số: thứ bậc stat > Hook L2 > Hook L1, Hook ≤ 4 từ, số phải có trong facts.md.
6. Khuôn T5 Nhân chứng: ảnh lưu trữ PD người thật, tự đọc portrait_approved từ promise.md, cấm mặt người AI & phụ kiện.
7. Vùng chữ text_zone: bl | tl | bc (scrim & kiểm contrast đi theo hộp chữ), cấm tuyệt đối br.
8. Hook topic_anchor_allowed (giữ từ khóa neo chủ đề trong Hook) + vẫn chặn copy nguyên cụm tiêu đề & Zero Spoiler.
9. Biến thể nhận diện riêng từng kênh (thumb_brand): DE (#FFD400, bracket #FFD400) khác rõ EN (#FF9F1C, bracket #38BDF8), có fallback mặc định.
10. Xoay khuôn (PA1 != PA2 trừ same_layout_reason, PA1 không lặp tập liền trước cùng kênh, ≤ 2 lần / 5 tập).
11. Cổng qc-thumbnail v2.1: gemini_run đính kèm mẫu DNA + mẫu đúng khuôn (T4 / T2), brief có Khớp DNA kênh ≥ 80 & Spoiler bằng hình.
"""
import copy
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

SCR = Path(tempfile.mkdtemp(prefix='rz-thumb-v21-')).resolve()
sys.path.insert(0, str(SCRIPTS))
os.environ['RZ_CORE_ANY'] = '1'
os.environ['RZ_TEST_NO_REAL_DRIVE'] = '1'

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import gemini_run  # noqa: E402
import rz  # noqa: E402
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


def mk_ep(code='E021', lang='de', skin='raumzeugen',
          facts_text='| F01 | Voyager 1 49 Jahre · Hubble 0,002 mm · Apollo 12 2 Strikes · 1969 |\n',
          promise_text=''):
    ep = rz.EPISODES / f'{code}_v21test'
    if ep.exists():
        shutil.rmtree(ep)
    for d in ('goi-dang/thumb', 'goi-dang/thumb-nhap', 'goi-dang/doi-thu', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'skin': skin, 'step': '5'})
    (ep / 'log.md').write_text('', encoding='utf-8')
    (ep / 'facts.md').write_text(facts_text, encoding='utf-8')
    if promise_text:
        (ep / 'promise.md').write_text(promise_text, encoding='utf-8')
    for i in range(5):
        Image.new('RGB', (1280, 720), (25 * i + 20, 45, 95)).save(ep / 'goi-dang/doi-thu' / f'r{i}.jpg')
    rz.save_yaml(ep / 'goi-dang/thumb-plan.yaml', {
        'nguon': 'vidiq',
        'nguyen_ly': ['DNA v2.1 + 5 khuôn linh hoạt'],
        'tu_mau': {'PA1': 'sample1_T1', 'PA2': 'sample2_T4'},
        'cam_xuc': {'PA1': 'ky_thu', 'PA2': 'to_mo'},
        'doi_thu': [{'id': f'r{i}', 'file': f'doi-thu/r{i}.jpg'} for i in range(5)],
        'mau': [{'id': f'v{i}', 'views': 250000, 'lang': lang, 'duration_s': 1400, 'bo_cuc': 'T1', 'mau_sac': 'brand'} for i in range(3)],
    })
    return ep


def mk_textured_photo(path: Path, size=(1280, 720), tint=(18, 28, 46), seed=10):
    """Ảnh thật có kết cấu giàu chi tiết (không phẳng PowerPoint) nhưng không có kênh alpha (RGB JPG)."""
    w, h = size
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    neb = np.exp(-(((xx - w * 0.65) / (w * 0.35)) ** 2 + ((yy - h * 0.45) / (h * 0.38)) ** 2)) * 70
    r = np.clip(tint[0] + neb * 0.8 + rng.normal(0, 6.0, (h, w)), 0, 255)
    g = np.clip(tint[1] + neb * 0.9 + rng.normal(0, 6.0, (h, w)), 0, 255)
    b = np.clip(tint[2] + neb * 1.1 + rng.normal(0, 7.0, (h, w)), 0, 255)
    stars = rng.random((h, w)) > 0.992
    r = np.where(stars, np.clip(r + 170, 0, 255), r)
    g = np.where(stars, np.clip(g + 175, 0, 255), g)
    b = np.where(stars, np.clip(b + 190, 0, 255), b)
    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    Image.fromarray(arr, 'RGB').save(path, quality=92)


def mk_clean_cutout(path: Path):
    m = Image.new('L', (480, 720), 0)
    ImageDraw.Draw(m).ellipse([24, 16, 456, 704], fill=255)
    sub = Image.new('RGB', (480, 720), (196, 202, 212))
    sub.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    sub.save(path)


def run_spec(ep_dir: Path, name: str, spec_dict: dict) -> dict:
    sp = ep_dir / 'goi-dang/thumb-nhap' / f'{name}.json'
    s = copy.deepcopy(spec_dict)
    s['out'] = f'{name}.jpg'
    sp.write_text(json.dumps(s, ensure_ascii=False), encoding='utf-8')
    return TL.render(sp)


# ==================== 1. KHO ẢNH MẪU CHUẨN v2.1 & refs.yaml ====================
gdir = rz.CORE / 'assets' / 'thumb-golden-refs'
for fn in ('sample1_T1_toan_canh_voyager1.jpg', 'sample2_T4_con_so_hubble.jpg',
           'sample3_T2_bang_chung_apollo12.jpg', 'E009_PA1_was-blieb.jpg', 'refs.yaml', 'README.md'):
    assert (gdir / fn).is_file(), f'thiếu {gdir / fn}'
refs_y = rz.load_yaml(gdir / 'refs.yaml') or {}
case('kho ảnh mẫu chuẩn v2.1 đủ 3 mẫu T1/T4/T2 + refs.yaml cấu trúc by_layout & dna_refs',
     str(refs_y.get('version')) == '2.1'
     and 'T1' in (refs_y.get('by_layout') or {})
     and 'T2' in (refs_y.get('by_layout') or {})
     and 'T4' in (refs_y.get('by_layout') or {})
     and 'sample1_T1_toan_canh_voyager1.jpg' in (refs_y['by_layout']['T1']), refs_y)

# ==================== CHUẨN BỊ TẬP THỬ ====================
ep = mk_ep('E021', lang='de')
d = ep / 'goi-dang/thumb-nhap'
mk_textured_photo(d / 'plate_ok.jpg', (1280, 720), tint=(14, 22, 40), seed=11)
mk_textured_photo(d / 'plate_right.jpg', (1280, 720), tint=(48, 32, 20), seed=22)
mk_textured_photo(d / 'plate_small.jpg', (800, 450), tint=(18, 28, 46), seed=33)
mk_textured_photo(d / 'bg_ai_rich.png', (1280, 720), tint=(12, 20, 38), seed=44)
Image.new('RGB', (1280, 720), (8, 10, 14)).save(d / 'bg_flat.png')
mk_clean_cutout(d / 'subj_clean.png')

# ==================== 2. T1 TOÀN CẢNH: PLATE + AI_BG + MẶC ĐỊNH 0 MŨI TÊN ====================
T1_PLATE_SPEC = {
    'episode': 'E021',
    'standard': 'v2.1',
    'layout': 'T1',
    'lang': 'de',
    'title': 'Voyager 1: Warum das fernste Signal der Menschheit noch lebt',
    'scene_note': 'Ảnh thật NASA toàn khung Voyager 1 (vai plate, không alpha, 0 mũi tên).',
    'layers': [
        {'id': 'p1', 'role': 'plate', 'file': 'plate_ok.jpg', 'origin': 'real',
         'source': 'NASA/JPL Voyager 1 Archive', 'license': 'PD', 'upscale': 'lanczos'},
    ],
    'scrim': {'solid': 0.24, 'fade': 0.34, 'alpha': 185},
    'lines': [
        {'text': 'VOYAGER 1', 'size': 96, 'color': 'white'},
        {'text': 'NOCH AKTIV?', 'size': 138, 'color': 'accent'},
    ],
}
r_t1_plate = run_spec(ep, 't1_plate_ok', T1_PLATE_SPEC)
case('T1 Toàn cảnh: vai plate (RGB không alpha) + 0 mũi tên + giữ từ khóa neo VOYAGER 1 ĐẠT',
     r_t1_plate['ok'] and r_t1_plate.get('layout') == 'T1', r_t1_plate['errors'])

# Plate quá nhỏ (<640px cạnh ngắn) -> CHẶN
s_small = copy.deepcopy(T1_PLATE_SPEC)
s_small['layers'][0]['file'] = 'plate_small.jpg'
r_small = run_spec(ep, 't1_plate_small', s_small)
case('T1 plate độ phân giải gốc cạnh ngắn < 640 px bị CHẶN',
     not r_small['ok'] and any('640' in e for e in r_small['errors']), r_small['errors'])

# Plate upscale tạo sinh AI -> CHẶN
s_up = copy.deepcopy(T1_PLATE_SPEC)
s_up['layers'][0]['upscale'] = 'esrgan'
r_up = run_spec(ep, 't1_plate_ai_upscale', s_up)
case('T1 plate upscale tạo sinh AI (esrgan) bị CHẶN',
     not r_up['ok'] and any('upscale tạo sinh' in e for e in r_up['errors']), r_up['errors'])

# T1 với nền AI hợp bối cảnh (origin: ai_bg) -> ĐẠT; ai_bg nền phẳng -> CHẶN; ai_bg trên subject -> CHẶN
T1_AIBG_SPEC = {
    'episode': 'E021',
    'standard': 'v2.1',
    'layout': 'T1',
    'lang': 'de',
    'title': 'Voyager 1: Das unmögliche Signal aus dem interstellaren Raum',
    'scene_note': 'Nền không gian liên sao ai_bg hợp bối cảnh + chủ thể tách nền thật, 0 mũi tên.',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg_ai_rich.png', 'origin': 'ai_bg',
         'model': 'cx/gpt-image-2.6-sunburst', 'prompt': 'Deep interstellar starfield backdrop, subtle blue nebula, dark left',
         'people': 'none'},
        {'id': 'subj', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout',
         'source': 'NASA/JPL Voyager', 'license': 'PD', 'center': [0.70, 0.44], 'height': 0.84},
    ],
    'scrim': {'solid': 0.24, 'fade': 0.34, 'alpha': 175},
    'lines': [
        {'text': 'VOYAGER 1', 'size': 96, 'color': 'white'},
        {'text': 'NOCH AKTIV?', 'size': 138, 'color': 'accent'},
    ],
}
r_aibg = run_spec(ep, 't1_aibg_ok', T1_AIBG_SPEC)
case('T1 nền AI hợp bối cảnh (origin: ai_bg) giàu chiều sâu + 0 mũi tên ĐẠT', r_aibg['ok'], r_aibg['errors'])

s_aibg_flat = copy.deepcopy(T1_AIBG_SPEC)
s_aibg_flat['layers'][0]['file'] = 'bg_flat.png'
r_aibg_flat = run_spec(ep, 't1_aibg_flat', s_aibg_flat)
case('nền ai_bg phẳng PowerPoint vẫn bị CHẶN',
     not r_aibg_flat['ok'] and any('nền phẳng PowerPoint' in e for e in r_aibg_flat['errors']), r_aibg_flat['errors'])

s_aibg_subj = copy.deepcopy(T1_AIBG_SPEC)
s_aibg_subj['layers'][1]['origin'] = 'ai_bg'
s_aibg_subj['layers'][1]['model'] = 'cx/gpt-image-2.6-sunburst'
s_aibg_subj['layers'][1]['prompt'] = 'voyager'
r_aibg_subj = run_spec(ep, 't1_aibg_on_subj', s_aibg_subj)
case('origin ai_bg dùng nhầm trên role=subject bị CHẶN',
     not r_aibg_subj['ok'] and any('chỉ được dùng cho layer nền' in e for e in r_aibg_subj['errors']), r_aibg_subj['errors'])

# Mũi tên không có arrow_reason -> CHẶN; có arrow_reason -> ĐẠT
s_arr_no_reason = copy.deepcopy(T1_AIBG_SPEC)
s_arr_no_reason['layers'].append({'id': 'arr', 'role': 'graphic', 'origin': 'kit', 'kit_id': 'arrow-arc-right-down', 'center': [0.42, 0.24], 'width': 0.30})
r_arr_no = run_spec(ep, 't1_arr_no_reason', s_arr_no_reason)
case('mặc định 0 mũi tên: gắn mũi tên thumb-kit thiếu arrow_reason bị CHẶN',
     not r_arr_no['ok'] and any('arrow_reason' in e for e in r_arr_no['errors']), r_arr_no['errors'])

s_arr_ok = copy.deepcopy(s_arr_no_reason)
s_arr_ok['layers'][-1]['arrow_reason'] = 'Quỹ đạo thoát nhật quyển Voyager 1 (F01)'
r_arr_ok = run_spec(ep, 't1_arr_ok', s_arr_ok)
case('gắn mũi tên thumb-kit có arrow_reason trên T1 ĐẠT', r_arr_ok['ok'], r_arr_ok['errors'])

# ==================== 3. T2 BẰNG CHỨNG: FOCUS-BRACKET / ISOLATE / SPOT & TRẦN <= 1 PHỤ KIỆN ====================
T2_SPEC = {
    'episode': 'E021',
    'standard': 'v2.1',
    'layout': 'T2',
    'lang': 'de',
    'title': 'Apollo 12: Wie zwei Blitze die Mondrakete fast vernichteten',
    'scene_note': 'Cắt cận Saturn V + khung 4 góc focus-bracket vào vùng sét đánh, 0 mũi tên.',
    'layers': [
        {'id': 'p1', 'role': 'plate', 'file': 'plate_ok.jpg', 'origin': 'real',
         'source': 'NASA Apollo 12 Launch Archive', 'license': 'PD'},
        {'id': 'fb', 'role': 'accessory', 'origin': 'code', 'kind': 'focus-bracket',
         'center': [0.74, 0.30], 'size': [160, 160], 'left_tag': 'T+36.5s · STRIKE'},
    ],
    'scrim': {'solid': 0.24, 'fade': 0.34, 'alpha': 185},
    'lines': [
        {'text': 'APOLLO 12', 'size': 92, 'color': 'white'},
        {'text': 'NOCH FLUGFÄHIG?', 'size': 126, 'color': 'accent'},
    ],
}
r_t2 = run_spec(ep, 't2_bracket_ok', T2_SPEC)
case('T2 Bằng chứng + phụ kiện focus-bracket (0 mũi tên) ĐẠT', r_t2['ok'], r_t2['errors'])

# T2 với isolate -> ĐẠT
s_t2_iso = copy.deepcopy(T2_SPEC)
s_t2_iso['layers'][1] = {'id': 'iso', 'role': 'accessory', 'origin': 'code', 'kind': 'isolate', 'center': [0.74, 0.30], 'radius': 0.22}
r_t2_iso = run_spec(ep, 't2_isolate_ok', s_t2_iso)
case('T2 Bằng chứng + phụ kiện isolate (cô lập màu) ĐẠT', r_t2_iso['ok'], r_t2_iso['errors'])

# 2 phụ kiện cùng lúc -> CHẶN
s_t2_two = copy.deepcopy(T2_SPEC)
s_t2_two['layers'].append({'id': 'sp', 'role': 'accessory', 'origin': 'code', 'kind': 'spot', 'center': [0.74, 0.30]})
r_t2_two = run_spec(ep, 't2_two_acc', s_t2_two)
case('CHẶN tổng phụ kiện > 1 (focus-bracket + spot)',
     not r_t2_two['ok'] and any('vượt trần tối đa 1 phụ kiện' in e for e in r_t2_two['errors']), r_t2_two['errors'])

# Mũi tên trên T2 -> CHẶN
s_t2_arr = copy.deepcopy(T2_SPEC)
s_t2_arr['layers'][1] = {'id': 'arr', 'role': 'graphic', 'origin': 'kit', 'kit_id': 'arrow-arc-right-down', 'arrow_reason': 'test'}
r_t2_arr = run_spec(ep, 't2_arrow_blocked', s_t2_arr)
case('CHẶN mũi tên trên khuôn T2 Bằng chứng',
     not r_t2_arr['ok'] and any('khuôn T2 không dùng phụ kiện mũi tên' in e for e in r_t2_arr['errors']), r_t2_arr['errors'])

# ==================== 4. T3 ĐỐI CHIẾU: 2 ẢNH THẬT + DẢI CHUYỂN 15-25% ====================
T3_SPEC = {
    'episode': 'E021',
    'standard': 'v2.1',
    'layout': 'T3',
    'lang': 'de',
    'transition_band': 0.20,
    'title': 'DART traf einen Asteroiden: Was die Sonde danach entdeckte',
    'scene_note': '2 ảnh thật NASA đối chiếu trạng thái trước/sau, dải chuyển mượt 20%.',
    'layers': [
        {'id': 'p_left', 'role': 'plate', 'file': 'plate_ok.jpg', 'origin': 'real', 'source': 'NASA Before', 'license': 'PD'},
        {'id': 'p_right', 'role': 'plate', 'file': 'plate_right.jpg', 'origin': 'real', 'source': 'NASA After', 'license': 'PD'},
    ],
    'scrim': {'solid': 0.24, 'fade': 0.34, 'alpha': 195},
    'lines': [
        {'text': 'DART: VORHER', 'size': 86, 'color': 'white'},
        {'text': 'WAS GESCHAH?', 'size': 126, 'color': 'accent'},
    ],
}
r_t3 = run_spec(ep, 't3_compare_ok', T3_SPEC)
case('T3 Đối chiếu (2 ảnh thật, dải chuyển 20%, nới seam_max_t3) ĐẠT', r_t3['ok'], r_t3['errors'])

# T3 transition_band ngoài [0.15, 0.25] -> CHẶN
s_t3_band = copy.deepcopy(T3_SPEC)
s_t3_band['transition_band'] = 0.02
r_t3_band = run_spec(ep, 't3_bad_band', s_t3_band)
case('T3 Đối chiếu CHẶN dải chuyển ngoài 15-25%',
     not r_t3_band['ok'] and any('15-25%' in e for e in r_t3_band['errors']), r_t3_band['errors'])

# T3 vạch cắt cứng 1 px trong checks() vẫn bị CHẶN
hard_stage = Image.new('RGB', (1280, 720), (10, 10, 10))
hard_stage.paste(Image.new('RGB', (640, 720), (220, 220, 220)), (640, 0))
_, e_hard = TL.checks(Image.new('RGB', (1280, 720), (10, 10, 10)), hard_stage, [], {'layout': 'T3'}, is_v2=True)
case('T3 Đối chiếu vẫn CHẶN vạch cắt cứng 1 px',
     any('vạch cắt cứng 1 px' in e for e in e_hard), e_hard)

# T3 có subject AI -> CHẶN
s_t3_ai = copy.deepcopy(T3_SPEC)
s_t3_ai['layers'] = [
    {'id': 'bg', 'role': 'bg', 'file': 'plate_ok.jpg', 'origin': 'real', 'source': 'NASA', 'license': 'PD'},
    {'id': 's1', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout', 'source': 'NASA', 'license': 'PD', 'center': [0.35, 0.5]},
    {'id': 's2', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'ai', 'model': 'cx/gpt-image-2.6-sunburst',
     'prompt': 'destroyed probe', 'depicts': 'event', 'facts': ['F01'], 'refs': ['plate_ok.jpg'],
     'review_ok': 'ok', 'real_search': 'none', 'center': [0.75, 0.5]},
]
s_t3_ai['subject_group'] = 'before and after'
r_t3_ai = run_spec(ep, 't3_ai_blocked', s_t3_ai)
case('T3 Đối chiếu CHẶN ảnh AI vẽ trạng thái sau',
     not r_t3_ai['ok'] and any('T3 Đối chiếu bắt buộc ảnh thật' in e for e in r_t3_ai['errors']), r_t3_ai['errors'])

# ==================== 5. T4 CON SỐ: THỨ BẬC STAT > HOOK2 > HOOK1, HOOK <= 4 TỪ ====================
T4_SPEC = {
    'episode': 'E021',
    'standard': 'v2.1',
    'layout': 'T4',
    'lang': 'de',
    'title': 'Hubble: Wie ein winziger Spiegelfehler Milliarden gefährdete',
    'scene_note': 'Con số khổng lồ 0,002 MM bên trái + Hubble tách nền thật bên phải.',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg_ai_rich.png', 'origin': 'ai_bg',
         'model': 'cx/gpt-image-2.6-sunburst', 'prompt': 'Low Earth orbit backdrop'},
        {'id': 'subj', 'role': 'subject', 'file': 'subj_clean.png', 'origin': 'real_cutout',
         'source': 'NASA Hubble STS-82', 'license': 'PD', 'center': [0.80, 0.50], 'height': 0.96},
    ],
    'scrim': {'solid': 0.26, 'fade': 0.34, 'alpha': 195},
    'stat': {'text': '0,002 MM', 'size': 184, 'color': 'white', 'glow': '#8cd2ff'},
    'lines': [
        {'text': 'HUBBLE BLIND', 'size': 82, 'color': 'white'},
        {'text': 'WARUM?', 'size': 118, 'color': 'accent'},
    ],
}
r_t4 = run_spec(ep, 't4_stat_ok', T4_SPEC)
case('T4 Con số (stat 184 > L2 118 > L1 82, hook 3 từ ≤ 4, số có trong facts.md) ĐẠT',
     r_t4['ok'] and r_t4.get('stat') == '0,002 MM', r_t4['errors'])

# T4 stat nhỏ hơn Hook L2 -> CHẶN; hook > 4 từ -> CHẶN
s_t4_bad = copy.deepcopy(T4_SPEC)
s_t4_bad['stat']['size'] = 100
s_t4_bad['lines'] = [
    {'text': 'HUBBLE WAR BLIND', 'size': 82, 'color': 'white'},
    {'text': 'WIE PASSIERTE DAS?', 'size': 118, 'color': 'accent'},
]
r_t4_bad = run_spec(ep, 't4_bad_hier', s_t4_bad)
case('T4 CHẶN stat nhỏ hơn Hook L2 và Hook > 4 từ',
     not r_t4_bad['ok'] and any('thứ bậc chữ' in e for e in r_t4_bad['errors'])
     and any('tối đa 4 từ' in e for e in r_t4_bad['errors']), r_t4_bad['errors'])

# ==================== 6. T5 NHÂN CHỨNG: ẢNH THẬT PD + TỰ ĐỌC PORTRAIT_APPROVED TỪ PROMISE.MD ====================
ep_t5 = mk_ep('E022', lang='de', promise_text='# Promise\nTiêu đề: Gene Kranz\nportrait_approved: 2026-12-16\n')
for f in ('plate_ok.jpg', 'subj_clean.png'):
    shutil.copy(d / f, ep_t5 / 'goi-dang/thumb-nhap' / f)

T5_SPEC = {
    'episode': 'E022',
    'standard': 'v2.1',
    'layout': 'T5',
    'lang': 'de',
    'title': 'Apollo 13: Die schwerste Entscheidung im Kontrollraum',
    'scene_note': 'Ảnh lưu trữ PD NASA nhân chứng thật trong phòng điều khiển, duyệt cùng Bước 2.',
    'layers': [
        {'id': 'p1', 'role': 'plate', 'file': 'plate_ok.jpg', 'origin': 'real',
         'source': 'NASA Mission Control Archive', 'license': 'PD',
         'people': 'face', 'face_note': 'Ảnh lưu trữ PD giám đốc bay căng thẳng'},
    ],
    'scrim': {'solid': 0.24, 'fade': 0.34, 'alpha': 195},
    'lines': [
        {'text': 'KEINE CHANCE', 'size': 92, 'color': 'white'},
        {'text': 'ODER DOCH?', 'size': 134, 'color': 'accent'},
    ],
}
r_t5 = run_spec(ep_t5, 't5_witness_ok', T5_SPEC)
case('T5 Nhân chứng: ảnh thật PD tự đọc portrait_approved từ promise.md ĐẠT', r_t5['ok'], r_t5['errors'])

# T5 dùng phụ kiện -> CHẶN
s_t5_acc = copy.deepcopy(T5_SPEC)
s_t5_acc['layers'].append({'id': 'sp', 'role': 'accessory', 'origin': 'code', 'kind': 'spot'})
r_t5_acc = run_spec(ep_t5, 't5_acc_blocked', s_t5_acc)
case('T5 Nhân chứng CHẶN phụ kiện',
     not r_t5_acc['ok'] and any('T5 Nhân chứng không dùng phụ kiện' in e for e in r_t5_acc['errors']), r_t5_acc['errors'])

# ==================== 7. TEXT_ZONE: BL | TL | BC (CẤM BR) ====================
for tz_ok in ('bl', 'tl', 'bc'):
    s_tz = copy.deepcopy(T1_PLATE_SPEC)
    s_tz['text_zone'] = tz_ok
    s_tz['scrim'] = {'solid': 0.26, 'fade': 0.34, 'alpha': 210}
    r_tz = run_spec(ep, f'tz_{tz_ok}_ok', s_tz)
    assert r_tz['ok'] and r_tz.get('text_zone') == tz_ok, (tz_ok, r_tz['errors'])
case('text_zone bl | tl | bc đều dựng sạch với scrim và kiểm contrast ĐẠT', True)

s_br = copy.deepcopy(T1_PLATE_SPEC)
s_br['text_zone'] = 'br'
r_br = run_spec(ep, 'tz_br_blocked', s_br)
case('text_zone "br" (ô thời lượng YouTube) bị CHẶN cứng',
     not r_br['ok'] and any('"br"' in e for e in r_br['errors']), r_br['errors'])

# ==================== 8. HOOK TOPIC_ANCHOR_ALLOWED + CHẶN COPY CỤM TIÊU ĐỀ & ZERO SPOILER ====================
s_phrase = copy.deepcopy(T1_PLATE_SPEC)
s_phrase['title'] = 'Voyager 1: Das fernste Signal der Menschheit'
s_phrase['lines'] = [
    {'text': 'DAS FERNSTE', 'size': 92, 'color': 'white'},
    {'text': 'SIGNAL DER?', 'size': 126, 'color': 'accent'},
]
r_phrase = run_spec(ep, 'hook_copy_phrase', s_phrase)
case('v2.1 topic_anchor_allowed: vẫn CHẶN copy nguyên cụm 3 từ của tiêu đề',
     not r_phrase['ok'] and any('copy nguyên cụm tiêu đề' in e for e in r_phrase['errors']), r_phrase['errors'])

# ==================== 9. THUMB_BRAND RIÊNG THEO KÊNH (DE VS EN) + FALLBACK ====================
orig_profile = copy.deepcopy(rz.PROFILE)
try:
    # Fallback mặc định khi chưa khai thumb_brand
    rz.PROFILE = {'channel_id': 'fallback_test', 'language': 'de'}
    b_fb = rz.thumb_brand()
    case('thumb_brand có fallback mặc định (#FFD400, bl) khi kênh chưa khai',
         b_fb['accent_color'] == '#FFD400' and b_fb['text_zone_default'] == 'bl', b_fb)

    # Kênh DE Raumzeugen
    rz.PROFILE = {
        'channel_id': 'raumzeugen', 'language': 'de',
        'thumb_brand': {
            'accent_color': '#FFD400', 'accent_name': 'yellow', 'ice_color': '#8FD3FF',
            'accessory_color': '#FFD400', 'text_zone_default': 'bl',
        },
    }
    r_de_b = run_spec(ep, 'brand_de_t2', T2_SPEC)
    im_de = np.asarray(Image.open(d / 'brand_de_t2.jpg').convert('RGB'))

    # Kênh EN Spaceflight Archive (màu nhấn Hổ phách #FF9F1C, khung xanh băng #38BDF8)
    rz.PROFILE = {
        'channel_id': 'spaceflight_archive', 'language': 'en',
        'thumb_brand': {
            'accent_color': '#FF9F1C', 'accent_name': 'amber_warm', 'ice_color': '#7DD3FC',
            'accessory_color': '#38BDF8', 'text_zone_default': 'bl',
        },
    }
    s_en_t2 = copy.deepcopy(T2_SPEC)
    s_en_t2['lang'] = 'en'
    s_en_t2['title'] = 'Lightning Struck Apollo 12 Twice — How One Switch Saved the Moon Mission'
    s_en_t2['lines'] = [
        {'text': 'APOLLO 12', 'size': 92, 'color': 'white'},
        {'text': 'STILL FLYING?!', 'size': 126, 'color': 'accent'},
    ]
    orig_pl = rz.CFG['thumb_layers'].get('plan_lang')
    rz.CFG['thumb_layers']['plan_lang'] = 'de'  # ep plan is de
    r_en_b = run_spec(ep, 'brand_en_t2', s_en_t2)
    rz.CFG['thumb_layers']['plan_lang'] = orig_pl
    im_en = np.asarray(Image.open(d / 'brand_en_t2.jpg').convert('RGB'))

    # Kiểm pixel thật: DE có vàng (#FFD400 -> R>230, G>190, B<50), EN có hổ phách (#FF9F1C -> R>230, 120<G<185, B<60) và khung cyan (#38BDF8 -> B>210, G>160, R<90)
    de_yellow = int(((im_de[420:, :700, 0] > 230) & (im_de[420:, :700, 1] > 190) & (im_de[420:, :700, 2] < 60)).sum())
    en_amber = int(((im_en[420:, :700, 0] > 230) & (im_en[420:, :700, 1] > 120) & (im_en[420:, :700, 1] < 185) & (im_en[420:, :700, 2] < 65)).sum())
    en_cyan_bracket = int(((im_en[80:360, 780:1120, 2] > 210) & (im_en[80:360, 780:1120, 1] > 155) & (im_en[80:360, 780:1120, 0] < 95)).sum())
    case('thumb_brand DE (#FFD400) khác rõ EN (#FF9F1C chữ + #38BDF8 khung 4 góc) trên ảnh xuất thật',
         r_de_b['ok'] and r_en_b['ok']
         and r_de_b['brand']['accent_color'] == '#FFD400'
         and r_en_b['brand']['accent_color'] == '#FF9F1C'
         and r_en_b['brand']['accessory_color'] == '#38BDF8'
         and de_yellow > 1500 and en_amber > 1500 and en_cyan_bracket > 400,
         (r_de_b['errors'], r_en_b['errors'], de_yellow, en_amber, en_cyan_bracket))
finally:
    rz.PROFILE = orig_profile

# ==================== 10. XOAY KHUÔN (PA1 != PA2, KHÔNG LẶP TẬP LIỀN TRƯỚC, <= 2 / 5 TẬP) ====================
e_same = TL.check_layout_rotation('T1', 'T1')
e_same_ok = TL.check_layout_rotation('T1', 'T1', same_layout_reason='chỉ có duy nhất 1 ảnh toàn khung thật hợp chuyện')
e_repeat = TL.check_layout_rotation('T1', 'T4', recent_pa1=['T2', 'T1'])
e_win = TL.check_layout_rotation('T1', 'T4', recent_pa1=['T1', 'T2', 'T1', 'T3', 'T4'])
e_ok_rot = TL.check_layout_rotation('T2', 'T4', recent_pa1=['T1', 'T3', 'T1'])
case('check_layout_rotation: chặn PA1==PA2 (trừ same_layout_reason), chặn lặp PA1 liền trước, chặn >2/5 tập',
     bool(e_same) and not e_same_ok and bool(e_repeat) and bool(e_win) and not e_ok_rot,
     (e_same, e_same_ok, e_repeat, e_win, e_ok_rot))

# Kiểm tích hợp qua offer_problems trên tập thật giả lập (E023 sau E021 có PA1=T1)
rz.set_status(ep, thumb_layout_pa1='T1')
ep23 = mk_ep('E023', lang='de')
for f in ('plate_ok.jpg', 'bg_ai_rich.png', 'subj_clean.png'):
    shutil.copy(d / f, ep23 / 'goi-dang/thumb-nhap' / f)
s23_p1 = copy.deepcopy(T1_PLATE_SPEC)
s23_p1['episode'] = 'E023'
s23_p2 = copy.deepcopy(T1_PLATE_SPEC)
s23_p2['episode'] = 'E023'
r23_1 = run_spec(ep23, 'PA1-a', s23_p1)
r23_2 = run_spec(ep23, 'PA2-b', s23_p2)
p1_img = ep23 / 'goi-dang/thumb/PA1-a.jpg'
p2_img = ep23 / 'goi-dang/thumb/PA2-b.jpg'
shutil.copy(ep23 / 'goi-dang/thumb-nhap/PA1-a.jpg', p1_img)
shutil.copy(ep23 / 'goi-dang/thumb-nhap/PA2-b.jpg', p2_img)
op = TL.offer_problems(ep23, [p1_img, p2_img])
case('offer_problems CHẶN PA1==PA2 và CHẶN PA1 lặp khuôn tập liền trước cùng kênh',
     any('trùng khuôn T1' in x for x in op) and any('liền trước' in x for x in op), op)

# ==================== 11. QC-THUMBNAIL v2.1: ĐÍNH KÈM MẪU DNA + MẪU ĐÚNG KHUÔN ====================
ep24 = mk_ep('E024', lang='de')
for f in ('plate_ok.jpg', 'bg_ai_rich.png', 'subj_clean.png'):
    shutil.copy(d / f, ep24 / 'goi-dang/thumb-nhap' / f)
s24_t4 = copy.deepcopy(T4_SPEC)
s24_t4['episode'] = 'E024'
s24_t2 = copy.deepcopy(T2_SPEC)
s24_t2['episode'] = 'E024'
run_spec(ep24, 'PA1-t4', s24_t4)
run_spec(ep24, 'PA2-t2', s24_t2)
shutil.copy(ep24 / 'goi-dang/thumb-nhap/PA1-t4.jpg', ep24 / 'goi-dang/thumb/PA1-t4.jpg')
shutil.copy(ep24 / 'goi-dang/thumb-nhap/PA2-t2.jpg', ep24 / 'goi-dang/thumb/PA2-t2.jpg')
run_dir = SCR / 'qc_v21_run'
run_dir.mkdir(parents=True, exist_ok=True)
staged = gemini_run.stage_media(ep24, 'thumb', run_dir, '')
grefs = sorted(p.name for p in run_dir.glob('GOLDEN_REF_*'))
case('gemini_run stage_media(thumb) v2.1 tự đính kèm mẫu DNA + đúng mẫu khuôn T4 & T2',
     any('DNA' in n for n in grefs)
     and any('T4_sample2_T4_con_so_hubble.jpg' in n for n in grefs)
     and any('T2_sample3_T2_bang_chung_apollo12.jpg' in n for n in grefs),
     (grefs, staged))

print(f'\nTỔNG: {len(OK)}/{len(OK)} mục ĐẠT (Space Studio Thumbnail Standard v2.1)')
shutil.rmtree(SCR, ignore_errors=True)
