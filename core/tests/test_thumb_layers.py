"""Luật thumbnail ghép layer AI (Sếp duyệt 2026-12-08; title-thumbnail-rules v5.7 mục 3.6): thumb_layers.py (lint nguồn gốc layer,
mặt người AI, tham chiếu chủ thể AI, hình mờ, gradient, tương phản vùng chữ, plan vidIQ), ngưỡng vidIQ theo phương án
(sigs.vidiq_min: PA1 ≥ 80, PA2 ≥ 70), trần 2 lượt QC (status.py vidiq --vong3), thumb-offer (plan + báo cáo layer + --khac2).

  .venv/bin/python core/tests/test_thumb_layers.py [<thư mục thử>]

Chạy trên tập giả trong thư mục thử (ảnh tự vẽ, không gọi 9router hay vidIQ), không đụng episodes/ thật.
"""
import argparse
import copy
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-thumblayers-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import rz  # noqa: E402
import sigs  # noqa: E402
import status  # noqa: E402
import thumb_layers as TL  # noqa: E402

FONTS = REPO / 'cache' / 'fonts'
shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'docs').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
if FONTS.exists():  # font OFL tải một lần ở repo; thư mục thử dùng lại, không tải mạng
    shutil.copytree(FONTS, root / 'cache' / 'fonts')
ns = argparse.Namespace
OK = []


def ok(msg):
    OK.append(msg)
    print('ĐẠT', len(OK), msg)


def expect_exit(f, *a, contains=''):
    try:
        f(*a)
    except SystemExit as e:
        assert contains in str(e), (contains, str(e))
        print('  chặn đúng:', str(e)[:150])
        return
    raise AssertionError('không chặn: ' + contains)


def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    for d in ('goi-dang/thumb', 'goi-dang/thumb-nhap', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '5', 'skin': 'raumzeugen'})
    (ep / 'log.md').write_text('')
    (ep / 'facts.md').write_text('| F01 | Starfish Prime 09/07/1962 |\n| F22 | vành đai bức xạ nhân tạo |\n', encoding='utf-8')
    return ep


def assets(d: Path):
    """Ảnh tự vẽ: nền tối có chân trời (giả layer AI), chủ thể PNG nền trong mép mềm, ảnh hình mờ, nền sáng (để thử trượt)."""
    d.mkdir(parents=True, exist_ok=True)
    yy, xx = np.mgrid[0:720, 0:1280]
    bg = np.zeros((720, 1280, 3), np.uint8)
    bg[..., 0] = (20 + 60 * (xx / 1280)).astype(np.uint8)
    bg[..., 2] = (30 + 30 * (yy / 720)).astype(np.uint8)
    Image.fromarray(bg).save(d / 'bg.png')
    Image.new('RGB', (1280, 720), (235, 235, 230)).save(d / 'bg_bright.png')
    Image.new('RGB', (1280, 720), (90, 92, 104)).save(d / 'bg_mid.png')
    sub = Image.new('RGBA', (400, 400), (0, 0, 0, 0))
    m = Image.new('L', (400, 400), 0)
    ImageDraw.Draw(m).ellipse([30, 30, 370, 370], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2))
    body = Image.new('RGB', (400, 400), (200, 205, 215))
    ImageDraw.Draw(body).rectangle([120, 120, 280, 200], fill=(40, 60, 120))
    sub = body.copy()
    sub.putalpha(m)
    sub.save(d / 'subject.png')
    Image.new('RGB', (400, 400), (200, 205, 215)).save(d / 'subject_flat.png')  # không nền trong
    gh = Image.new('RGB', (640, 360), (10, 12, 20))
    ImageDraw.Draw(gh).ellipse([380, 120, 520, 260], fill=(255, 240, 220))
    gh.save(d / 'ghost.jpg')


BASE = {
    'out': 'PA1-test.jpg',
    'scene_note': 'cảnh có thật: vệ tinh thật trên nền Trái Đất đêm (F22)',
    'layers': [
        {'id': 'bg', 'role': 'bg', 'file': 'bg.png', 'origin': 'ai', 'model': 'cx/gpt-image-2.6-sunburst', 'prompt': 'night earth',
         'depicts': 'generic', 'people': 'none'},
        {'id': 'ghost', 'role': 'ghost', 'file': 'ghost.jpg', 'origin': 'real', 'source': 'F01 AEC', 'license': 'PD', 'blur': 24,
         'opacity': 0.15, 'box': [0.0, 0.0, 0.55, 1.0]},
        {'id': 'subj', 'role': 'subject', 'file': 'subject.png', 'origin': 'real_cutout', 'source': 'T02 NASA', 'license': 'PD',
         'center': [0.75, 0.5], 'height': 0.7, 'people': 'none'},
        {'id': 'glow', 'role': 'atmo', 'origin': 'code', 'glow': {'center': [0.75, 0.5], 'radius': 0.3, 'color': '#ff5a4f', 'opacity': 0.3}},
    ],
    'scrim': {'solid': 0.30, 'fade': 0.30, 'alpha': 238},
    'lines': [{'text': 'ATOMBOMBE', 'size': 140, 'color': 'white'}, {'text': 'IM ALL', 'size': 140, 'color': 'white'},
              {'text': '400 KM HOCH', 'size': 110, 'color': 'ice'}],
    'text_x': 50, 'text_y': 100,
}


def spec(d: Path, name: str, mut=None, episode=None) -> Path:
    s = copy.deepcopy(BASE)
    s['out'] = name + '.jpg'
    if episode:
        s['episode'] = episode
    if mut:
        mut(s)
    p = d / f'{name}.json'
    p.write_text(json.dumps(s, ensure_ascii=False), encoding='utf-8')
    return p


def layer(s, lid):
    return next(l for l in s['layers'] if l['id'] == lid)


# ---- 1. ngưỡng vidIQ theo phương án, mốc áp dụng
e5, e6 = mk('E005'), mk('E006')
assert sigs.vidiq_min(e6, 'PA1-x.jpg') == 80 and sigs.vidiq_min(e6, 'PA2-x-vidiq72-vi-y.jpg') == 70
assert sigs.vidiq_min(e6, 'P2-x.jpg') == 80 and sigs.vidiq_min(e6, 'B.jpg') == 80        # tên không PA<n>: như PA1
assert sigs.vidiq_min(e5, 'PA2-x.jpg') == 80 and not sigs.thumb_layers_on(e5)              # E001-E005: luật cũ
TL.main.__globals__['sys'].argv = ['thumb_layers.py', 'optin', str(e5), '--reason', 'CTR thấp 1,9 % sau 48 giờ, MrBeast duyệt 2026-12-08']
TL.main()
assert sigs.thumb_layers_on(e5) and sigs.vidiq_min(e5, 'PA2-x.jpg') == 70 and 'CTR thấp' in (e5 / 'log.md').read_text()
ok('ngưỡng vidIQ: từ E006 PA1 ≥ 80, PA2 ≥ 70; E001-E005 ≥ 80, tập CTR thấp optin thì theo luật mới')

# ---- 2. cổng vidIQ theo phương án + trần 2 lượt QC
for n, c in (('PA1-a.jpg', '#203040'), ('PA2-b.jpg', '#402030')):
    Image.new('RGB', (1280, 720), c).save(e6 / 'goi-dang/thumb' / n)
status.cmd_vidiq(ns(episode=str(e6), pending=False, reason='', score=85, thumb='PA1-a.jpg', vong3=''))
status.cmd_vidiq(ns(episode=str(e6), pending=False, reason='', score=72, thumb='PA2-b.jpg', vong3=''))
assert sigs.state(e6, 'thumbnail-vidiq')[0], rz.gates(e6)[-1]
status.cmd_vidiq(ns(episode=str(e6), pending=False, reason='', score=66, thumb='PA2-b.jpg', vong3=''))   # lượt 2 của PA2: 66 < 70
assert not sigs.state(e6, 'thumbnail-vidiq')[0]
expect_exit(status.cmd_vidiq, ns(episode=str(e6), pending=False, reason='', score=75, thumb='PA2-b.jpg', vong3=''), contains='tối đa 2')
status.cmd_vidiq(ns(episode=str(e6), pending=False, reason='', score=75, thumb='PA2-b.jpg', vong3='MrBeast duyệt 2026-12-08: thử lượt 3'))
assert sigs.state(e6, 'thumbnail-vidiq')[0] and 'vượt trần 2' in (e6 / 'log.md').read_text()
th = {p.name for p in rz.thumbs(e6)}
assert th == {'PA1-a-vidiq85.jpg', 'PA2-b-vidiq75.jpg'}, th
e5b = mk('E004')
Image.new('RGB', (1280, 720), '#203040').save(e5b / 'goi-dang/thumb' / 'PA2-b.jpg')
status.cmd_vidiq(ns(episode=str(e5b), pending=False, reason='', score=72, thumb='PA2-b.jpg', vong3=''))
assert not sigs.state(e5b, 'thumbnail-vidiq')[0]                                             # E004: 72 < 80 vẫn trượt
for _ in range(2):
    status.cmd_vidiq(ns(episode=str(e5b), pending=False, reason='', score=70, thumb='PA2-b.jpg', vong3=''))   # E004: không trần lượt
ok('status.py vidiq: PA2 72 ĐẠT từ E006, 66 trượt; lượt 3 cùng phương án bị chặn trừ --vong3; E004 giữ ngưỡng 80, không trần lượt')

# ---- 3. dựng + kiểm: bản đúng luật ĐẠT, ghi báo cáo nguồn gốc layer
d = SCR / 'spec'
assets(d)
r = TL.render(spec(d, 'good'))
assert r['ok'], r['errors']
assert (d / 'good-check.jpg').exists() and (d / 'good-layers.json').exists()
rep = json.loads((d / 'good-layers.json').read_text())
assert {l['id']: l['origin'] for l in rep['layers']} == {'bg': 'ai', 'ghost': 'real', 'subj': 'real_cutout', 'glow': 'code'}
assert rep['layers'][0]['model'] == 'cx/gpt-image-2.6-sunburst' and rep['sha'] == rz.file_sha(d / 'good.jpg', 16)
assert min(t['contrast_p95'] for t in rep['metrics']['text']) >= 4.5
ok(f"render ĐẠT: ảnh + tờ kiểm + báo cáo origin từng layer; tương phản chữ thấp nhất {min(t['contrast_p95'] for t in rep['metrics']['text'])}")


def bad(name, mut, want):
    r = TL.render(spec(d, name, mut))
    assert not r['ok'] and any(want in e for e in r['errors']), (name, r['errors'])
    print('  bắt đúng:', next(e for e in r['errors'] if want in e)[:150])


# điều kiện 2: mặt người AI
bad('face', lambda s: layer(s, 'bg').update(people='face'), 'cấm mặt người thật do AI vẽ')
# điều kiện 1: chủ thể AI thiếu tham chiếu / soi đúng chi tiết / lý do không dùng ảnh thật
bad('aisubj', lambda s: layer(s, 'subj').update(origin='ai', model='m', prompt='p', depicts='generic'), 'phải có ảnh/bản vẽ tham chiếu')
bad('aisubj2', lambda s: layer(s, 'subj').update(origin='ai', model='m', prompt='p', depicts='generic', refs=['ghost.jpg']), 'review_ok')
bad('aisubj3', lambda s: layer(s, 'subj').update(origin='ai', model='m', prompt='p', depicts='generic', refs=['ghost.jpg'], review_ok='GPT ĐẠT'),
    'real_search')
r = TL.render(spec(d, 'aisubj_ok', lambda s: layer(s, 'subj').update(
    origin='ai', model='m', prompt='p', depicts='generic', refs=['ghost.jpg'], review_ok='GPT 6.2 sol ĐẠT đúng tàu',
    real_search='NASA Images: chỉ có ảnh 240 px')))
assert r['ok'], r['errors']
# khai origin cho layer AI
bad('noorigin', lambda s: layer(s, 'bg').pop('model'), 'thiếu prompt/model')
bad('badorigin', lambda s: layer(s, 'bg').update(origin='stock'), 'origin "stock"')
bad('nolicense', lambda s: layer(s, 'subj').pop('license'), 'thiếu source/license')
# điều kiện 3: không vẽ cảnh chưa từng xảy ra
bad('nonote', lambda s: s.pop('scene_note'), 'scene_note')
bad('evnofacts', lambda s: layer(s, 'bg').update(depicts='event'), 'depicts event cần facts')
ok('lint chặn: mặt người AI, chủ thể AI thiếu tham chiếu / soi đúng chi tiết / lý do, layer AI thiếu model, origin lạ, ảnh thật thiếu giấy phép, '
   'thiếu scene_note, layer dựng sự kiện thiếu facts')

# chủ thể không phải PNG nền trong
bad('flat', lambda s: layer(s, 'subj').update(file='subject_flat.png'), 'PNG nền trong')
# hình mờ: nhoè yếu, quá đậm
bad('ghostsharp', lambda s: layer(s, 'ghost').update(blur=4), 'nhoè 4')
bad('ghostdark', lambda s: layer(s, 'ghost').update(opacity=0.6), 'độ đậm hình mờ 0.6')
bad('noghost', lambda s: s['layers'].pop(1), 'cần đúng 1 hình mờ')
# gradient chia cứng 2 nửa
bad('hardsplit', lambda s: s.update(scrim={'solid': 0.45, 'fade': 0.02, 'alpha': 255}), 'chuyển 0.02')
r = TL.render(spec(d, 'seam', lambda s: (layer(s, 'bg').update(file='bg_mid.png'), s.update(scrim={'solid': 0.45, 'fade': 0.02, 'alpha': 255}))))
assert any('bước nhảy độ sáng' in e for e in r['errors']), r['errors']
r = TL.render(spec(d, 'seam_ok', lambda s: layer(s, 'bg').update(file='bg_mid.png')))
assert not any('bước nhảy' in e for e in r['errors']), r['errors']
# điều kiện 4: tương phản vùng chữ (nền sáng dưới chữ, lớp tối mỏng)
bad('bright', lambda s: (layer(s, 'bg').update(file='bg_bright.png'), s.update(scrim={'solid': 0.3, 'fade': 0.3, 'alpha': 40})), 'tương phản')
# chữ: > 6 từ, nhãn, góc dưới phải
bad('words', lambda s: s['lines'].append({'text': 'NOCH VIEL MEHR', 'size': 90}), 'tối đa 6')
bad('label', lambda s: s.update(label='8. JULI 1962'), 'không ô nhãn')
bad('corner', lambda s: s.update(lines=[{'text': 'ATOMBOMBE', 'size': 150}], text_x=900, text_y=600), 'góc dưới phải')
ok('kiểm hình: chủ thể không nền trong, hình mờ nhoè yếu/quá đậm/thiếu, gradient chia cứng (lint + đo bước nhảy), tương phản chữ thấp, '
   '> 6 từ, ô nhãn, chữ lấn góc dưới phải')

# ---- 4. phiếu plan từ video viral (vidIQ, cùng ngách, tiếng Đức, ≥ 100.000 view, video dài)
good_plan = {'nguon': 'vidiq', 'nguyen_ly': ['ghép 3 lớp'], 'tu_mau': {'PA1': 'x', 'PA2': 'y'},
             'mau': [{'id': f'v{i}', 'views': 150000 + i, 'lang': 'de', 'duration_s': 1500, 'bo_cuc': 'chủ thể phải', 'mau_sac': 'cam/tối'}
                     for i in range(3)]}
pp = SCR / 'plan.yaml'
rz.save_yaml(pp, good_plan)
assert TL.plan_problems(e6, pp) == []
for mut, want in ((lambda p: p['mau'].pop(), 'cần ≥ 3'),
                  (lambda p: p['mau'][0].update(lang='ru'), 'cần ≥ 3'),
                  (lambda p: p['mau'][0].update(views=82000), 'cần ≥ 3'),
                  (lambda p: p['mau'][0].update(short=True), 'cần ≥ 3'),
                  (lambda p: p['mau'][0].update(bo_cuc=''), 'cần ≥ 3'),
                  (lambda p: p.update(nguon='google'), 'nguon'),
                  (lambda p: p.pop('tu_mau'), 'tu_mau')):
    p = copy.deepcopy(good_plan)
    mut(p)
    rz.save_yaml(pp, p)
    pr = TL.plan_problems(e6, pp)
    assert any(want in x for x in pr), (want, pr)
p = copy.deepcopy(good_plan)
p['mau'].append({'id': 'ru1', 'views': 134000, 'lang': 'ru', 'bo_cuc': 'x', 'mau_sac': 'y'})  # mẫu thừa không hợp lệ: không chặn
rz.save_yaml(pp, p)
assert TL.plan_problems(e6, pp) == []
pp.write_text('credit: 169 lúc kiểm (dưới 150: báo)\n', encoding='utf-8')
assert 'không đọc được' in TL.plan_problems(e6, pp)[0]
ok('plan: ≥ 3 mẫu vidIQ tiếng Đức, video dài, ≥ 100.000 view, có bố cục/màu; thiếu nguyên lý / tu_mau / nguồn sai thì chặn; YAML hỏng báo rõ')

# ---- 5. thumb-offer từ E006: cần plan + báo cáo layer khớp mã băm; PA2 70-79 cần --khac2
e7 = mk('E008')
sd = e7 / 'goi-dang' / 'thumb-nhap'
assets(sd)
for n in ('PA1-hawaii', 'PA2-orbit'):
    r = TL.render(spec(sd, n, episode='E008'))
    assert not r['ok'] and any('plan' in e for e in r['errors'])   # từ E006 render đòi plan
plan7 = copy.deepcopy(good_plan)   # E008 ≥ pack_v58.thumb_from: plan cần cam_xuc + 5 thumbnail đối thủ (R2b, R11)
rz.save_yaml(e7 / 'goi-dang' / 'thumb-plan.yaml', plan7)
r = TL.render(spec(sd, 'PA1-hawaii', episode='E008'))
assert not r['ok'] and any('cam_xuc' in e for e in r['errors']) and any('R11' in e for e in r['errors']), r['errors']
(e7 / 'goi-dang' / 'doi-thu').mkdir()
for i in range(5):
    Image.new('RGB', (1280, 720), (40 * i, 60, 120)).save(e7 / 'goi-dang' / 'doi-thu' / f'r{i}.jpg')
plan7.update(cam_xuc={'PA1': 'ky_thu', 'PA2': 'to_mo'}, doi_thu=[{'id': f'r{i}', 'file': f'doi-thu/r{i}.jpg'} for i in range(5)])
rz.save_yaml(e7 / 'goi-dang' / 'thumb-plan.yaml', plan7)
for n, mut in (('PA1-hawaii', None), ('PA2-orbit', lambda s: layer(s, 'subj').update(center=[0.7, 0.45], height=0.6))):
    r = TL.render(spec(sd, n, mut, episode='E008'))
    assert r['ok'], r['errors']
    shutil.copy(sd / f'{n}.jpg', e7 / 'goi-dang/thumb' / f'{n}.jpg')
probs = TL.offer_problems(e7, rz.thumbs(e7))
assert probs == [], probs
Image.new('RGB', (1280, 720), '#111111').save(e7 / 'goi-dang/thumb' / 'PA2-orbit.jpg')   # đổi ảnh sau khi dựng: báo cáo không khớp
assert any('không có báo cáo ghép layer' in x for x in TL.offer_problems(e7, rz.thumbs(e7)))
shutil.copy(sd / 'PA2-orbit.jpg', e7 / 'goi-dang/thumb' / 'PA2-orbit.jpg')
# đủ cổng (giả Carbon, GPT) rồi chấm vidIQ: PA1 88, PA2 74
out = e7 / 'qa' / 'thumb_carbon.md'
out.write_text('ĐẠT 88\n')
(e7 / 'qa/gemini_runs.jsonl').write_text(json.dumps({'out': f'x/{e7.name}/qa/thumb_carbon.md'}) + '\n')
rz.gate_log(e7, 'thumbnail', 'ĐẠT', rz.CFG['models']['carbon'], out=out, score=88, in_sha=sigs.current(e7, 'thumbnail'))
with (e7 / 'qa/thumb_check.md').open('a') as f:
    for p in rz.thumbs(e7):
        f.write(f'| {p.stem}.png@{rz.file_sha(p, 10)} | ĐẠT |\n')
status.cmd_vidiq(ns(episode=str(e7), pending=False, reason='', score=88, thumb='PA1-hawaii.jpg', vong3=''))
status.cmd_vidiq(ns(episode=str(e7), pending=False, reason='', score=74, thumb='PA2-orbit.jpg', vong3=''))
assert sigs.thumbs_done(e7)[0], sigs.thumbs_done(e7)
assert TL.offer_problems(e7, rz.thumbs(e7)) == []   # đổi tên theo điểm vẫn khớp báo cáo (so mã băm)
kw = dict(episode=str(e7), p1='PA1-hawaii.jpg', p2='PA2-orbit.jpg', why1='khuyên', why2='nhìn từ quỹ đạo',
          text1='ATOMBOMBE IM ALL (bom nguyên tử trong vũ trụ)', text2='400 KM HOCH (cao 400 km)', nguon1='T01 PD', nguon2='T02 PD',
          bien1='A', bien2='C', vi1='', vi2='')
sigs.pack_rotation = lambda ep, bocuc=None: []   # xoay vòng đóng gói thử riêng ở test_regress_audit2
expect_exit(status.cmd_thumb_offer, ns(**kw, khac2=''), contains='PA2 vidIQ 74 < 80')
expect_exit(status.cmd_thumb_offer, ns(**kw, khac2='màu chữ đỏ'), contains='khác hướng rõ')
status.cmd_thumb_offer(ns(**kw, khac2='chủ thể: Trái Đất từ quỹ đạo thay vì bầu trời Hawaii nhìn từ mặt đất'))
tc = sigs.thumb_choice(e7)
assert tc['offer']['2']['khac_huong'].startswith('chủ thể:') and tc['offer']['2']['vidiq'] == 74
(e7 / 'goi-dang' / 'thumb-plan.yaml').unlink()
(e7 / 'qa' / 'thumb_choice.json').unlink()
expect_exit(status.cmd_thumb_offer, ns(**kw, khac2='chủ thể: x'), contains='thiếu thumb-plan.yaml')
rz.save_yaml(e7 / 'goi-dang' / 'thumb-plan.yaml', plan7)
assert (sd / 'PA1-hawaii-devices.jpg').exists() and Image.open(sd / 'PA1-hawaii-devices.jpg').size[0] == 1300
assert TL.plan_problems(e5) and not any('cam_xuc' in x for x in TL.plan_problems(e6, pp))   # E006 không áp v5.8
p7 = copy.deepcopy(plan7)
p7['cam_xuc']['PA1'] = 'chet_choc'
rz.save_yaml(SCR / 'p7.yaml', p7)
assert any('R2a' in x for x in TL.plan_problems(e7, SCR / 'p7.yaml'))
def two_subj(s):
    s['layers'].append(dict(layer(s, 'subj'), id='subj2', center=[0.6, 0.5]))
for mut, want in ((two_subj, 'R3'),
                  (lambda s: layer(s, 'subj').update(people='face', origin='real_cutout'), 'R4'),
                  (lambda s: s.update(lines=[{'text': '3 TAGE', 'size': 140}, {'text': '400 KM', 'size': 120}]), 'R5')):
    E, _ = TL.lint(json.loads(spec(sd, 'v58', mut, episode='E008').read_text()), sd, e7)
    assert any(want in e for e in E), (want, E)
E, Wn = TL.lint(json.loads(spec(sd, 'v58', lambda s: s.update(lines=[{'text': 'TÖDLICHE FALLE IM ALL', 'size': 120},
                                                                       {'text': 'OHNE LUFT', 'size': 120}]), episode='E008').read_text()), sd, e7)
assert any('R1' in w for w in Wn) and any('R2a' in w for w in Wn), Wn
E, _ = TL.lint(json.loads(spec(sd, 'v58', two_subj, episode='E006').read_text()), sd, e6)
assert not any(e.startswith('R3') for e in E)
ok('luật v5.8 từ E007: plan cam_xuc (cấm sốc/chết chóc) + 5 thumbnail đối thủ, tờ devices 168/360/1280 px; một chủ thể (R3), '
   'mặt người cần face_note (R4), ≤ 1 con số (R5), cảnh báo > 4 từ (R1) và chữ chết chóc (R2a); E006 không áp')
ok('thumb-offer từ E006: chặn khi thiếu plan hoặc báo cáo layer không khớp ảnh; PA2 74 cần --khac2 "<chủ thể|bố cục|cảm xúc>: …", ghi vào phiếu')

print(f'\nTỔNG: {len(OK)} mục ĐẠT')
shutil.rmtree(SCR, ignore_errors=True)
