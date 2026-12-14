"""Nghiệm thu luật thumbnail v5.4 (Sếp chốt 2026-12-06, thay v5.0): đúng 2 phương án (thumb-offer), KHÔNG chờ Sếp chọn:
trình đủ 2 phương án đạt cổng (điểm vidIQ trong tên, GPT ĐẠT) là giao kho cả 2 (tên v5.3) và dọn nháp bị loại; Sếp có ghi
pick thì vẫn tôn trọng (chỉ giao bản chọn, dọn bản không chọn). Chạy lại mỗi lần sửa status.py/deliver.py/prune.py/sigs.py.

  .venv/bin/python core/tests/test_thumb_choice.py [<thư mục thử>]

Chạy trên tập giả E901-E904 trong thư mục thử: không đụng episodes/, docs/kho.md thật hay Drive (rclone ghi ra thư mục cục bộ).
"""
import argparse, json, os, shutil, sys, tempfile, datetime as dt
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-thumb-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz, sigs, status, deliver, prune
import thumb_layers  # noqa: E402
thumb_layers.offer_problems = lambda ep, imgs: []  # luật ghép layer v5.7 (plan + báo cáo -layers.json) thử riêng ở test_thumb_layers.py
from PIL import Image

shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'; (root / 'docs').mkdir(parents=True)
kho = (REPO / 'docs/kho.md').read_text(encoding='utf-8')
hdr = next(l for l in kho.splitlines() if l.startswith('| Mã |'))
ncol = len(hdr.strip('|').split('|'))
rows = ''.join(f'| {c} |' + ' |' * (ncol - 1) + '\n' for c in ('E901', 'E902', 'E905', 'E906'))
(root / 'docs/kho.md').write_text(hdr + '\n|' + '---|' * ncol + '\n' + rows, encoding='utf-8')
if (REPO / 'docs/bo-ao.md').exists():
    shutil.copy(REPO / 'docs/bo-ao.md', root / 'docs/bo-ao.md')
rz.ROOT = root; rz.EPISODES = root / 'episodes'
deliver.D = dict(deliver.D, remote=':local', kho=str(SCR / 'drive' / 'kho'), published=str(SCR / 'drive' / 'dadang'))
deliver.ban_dich.problems = lambda ep, path=None: []  # cổng bản dịch thử riêng ở test_ban_dich.py
deliver.sau_dang_problems = lambda ep: []  # gói sau đăng (luật v5.8) thử riêng ở test_sau_dang.py
shutil.rmtree(SCR / 'drive', ignore_errors=True)
status.missing = lambda ep: []   # cổng khác của tập giả: coi như đủ (thử riêng phần thumbnail)

def img(p, color):
    p.parent.mkdir(parents=True, exist_ok=True); Image.new('RGB', (1280, 720), color).save(p)

def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    for d in ('goi-dang/thumb', 'goi-dang/thumb-nhap', 'research/thumb-mau', 'render', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '5', 'skin': 'raumzeugen', 'duration_s': 1400, 'metrics': {'steps': {'thu': {'phut': 1}}}})
    img(ep / 'goi-dang/thumb/P1.png', '#203040'); img(ep / 'goi-dang/thumb/P2.png', '#402030')
    img(ep / 'goi-dang/thumb/P2-check.png', '#999999')
    img(ep / 'goi-dang/thumb-nhap/D1.png', '#111111'); img(ep / 'goi-dang/thumb-nhap/D2.png', '#222222')
    rz.save_yaml(ep / 'goi-dang/thumb-nhap/nhap.yaml', {'D1.png': {'nguon': 'F07 NASA', 'rejected': 'trượt bước 5 dòng 1'},
                                                       'D2.png': {'nguon': 'F08 NASA'}})
    img(ep / 'research/thumb-mau/abcDEF12345.jpg', '#555555')
    (ep / 'render/final.mp4').write_bytes(b'video')
    (ep / 'goi-dang/metadata.md').write_text('| # | Titel |\n|---|---|\n| 1 | Testtitel: Ein Versuch |\n', encoding='utf-8')
    (ep / 'goi-dang/ban-dich-vi.md').write_text('- DE: x\n  - VI: y\n', encoding='utf-8')
    (ep / 'goi-dang/sau-dang.md').write_text('## Angepinnter Kommentar\nx\n', encoding='utf-8')
    for f in ('de.srt', 'chapters.txt'):
        (ep / 'goi-dang' / f).write_text('x\n', encoding='utf-8')
    img(ep / 'goi-dang/preview.png', '#000000')
    (ep / 'footage.yaml').write_text('{}\n'); (ep / 'log.md').write_text('')
    (ep / 'qa/dieu9.md').write_text('\n'.join(f'| {i} | x | Có |' for i in range(1, 12)) + '\n', encoding='utf-8')
    return ep

def gates_pass(ep, vidiq=True):
    out = ep / 'qa/thumb_carbon.md'; out.write_text('ĐẠT 88\n')
    (ep / 'qa/gemini_runs.jsonl').write_text(json.dumps({'out': f'x/{ep.name}/qa/thumb_carbon.md'}) + '\n')
    rz.gate_log(ep, 'thumbnail', 'ĐẠT', rz.CFG['models']['carbon'], out=out, score=88, in_sha=sigs.current(ep, 'thumbnail'))
    with (ep / 'qa/thumb_check.md').open('a') as f:
        for p in rz.thumbs(ep):
            f.write(f'| {p.stem}.png@{rz.file_sha(p, 10)} | ĐẠT |\n')
    if not vidiq:
        status.cmd_vidiq(argparse.Namespace(episode=str(ep), pending=True, reason='hết credit vidIQ, đã báo MrBeast',
                                            approval='MrBeast duyệt 2026-12-06: hết credit vidIQ', score=None, thumb=None))
        return
    for n, sc in (('P1.png', 87), ('P2.png', 82)):
        status.cmd_vidiq(argparse.Namespace(episode=str(ep), pending=False, reason='', score=sc, thumb=n))

def ns(**k): return argparse.Namespace(**k)
def expect_exit(f, *a, contains=''):
    try:
        f(*a)
    except SystemExit as e:
        assert contains in str(e), (contains, str(e)); print('  chặn đúng:', str(e)[:130]); return
    raise AssertionError('không chặn')
OK = []
def ok(msg): OK.append(msg); print('ĐẠT', len(OK), msg)

offer = lambda ep, p1='P1.png', p2='P2.png': status.cmd_thumb_offer(ns(episode=str(ep), p1=p1, p2=p2, why1='điểm cao nhất, bước 5 đạt',
    why2='chủ thể người thay vật thể', text1='1.450 KM (1.450 km)', text2='ALLEIN (một mình)', nguon1='F07 NASA PD', nguon2='F09 NASA PD'))

# ---- A: tập E901, Sếp chọn SAU khi chốt + giao kho
ep = mk('E901')
assert sigs.thumb_choice_on(ep) and not sigs.thumb_choice_on(Path('E001_x'))
ok('thumb_choice_on: E901 có, E001 không')
img(ep / 'goi-dang/thumb/P3.png', '#000000')
expect_exit(offer, ep, contains='đúng 2 phương án'); (ep / 'goi-dang/thumb/P3.png').unlink()
ok('thumb-offer chặn khi thumb/ có 3 file')
expect_exit(offer, ep, contains='qua đủ cổng'); ok('thumb-offer chặn khi chưa qua cổng')
legacy_sig = sigs.thumbs_sig(ep)
gates_pass(ep)
assert sigs.thumbs_done(ep)[0], sigs.thumbs_done(ep)
items, notes = prune.candidates(ep)
assert not [i for i in items if i[0].startswith('thumb')] and any('thumb-offer' in n for n in notes), (items, notes)
ok('prune: đủ cổng nhưng chưa thumb-offer → chưa xóa nháp, ảnh mẫu')
offer(ep)
assert sigs.thumbs_sig(ep) == legacy_sig, 'sig cặp phải trùng công thức cũ'
tc = sigs.thumb_choice(ep); assert tc['offer']['1']['vidiq'] == 87 and tc['pick'] is None
assert (ep / 'goi-dang/thumb-chon.md').exists() and (ep / 'goi-dang/thumb-chon.jpg').exists()
assert 'Sếp chọn khi đăng' in (ep / 'goi-dang/thumb-chon.md').read_text()
assert sigs.thumb_offer_ready(ep)[0], sigs.thumb_offer_ready(ep)
ok('thumb-offer: ghi thumb_choice.json, thumb-chon.md + ảnh ghép, điểm vidIQ, sig giữ nguyên, thumb_offer_ready ĐẠT')
items, notes = prune.candidates(ep)
kinds = sorted((k, p.name) for k, p, _ in items); print('  prune sẽ xóa:', kinds)
assert kinds == [('thumb-nhap', 'D1.png'), ('thumb-nhap', 'abcDEF12345.jpg')], kinds
prune.apply(ep, items)
lg = (ep / 'log.md').read_text()
assert '[thumb-nhap] goi-dang/thumb-nhap/D1.png' in lg and 'F07 NASA' in lg and 'trượt bước 5 dòng 1' in lg
assert rz.load_yaml(ep / 'goi-dang/thumb-nhap/nhap.yaml')['D1.png']['deleted'] and (ep / 'goi-dang/thumb-nhap/D2.png').exists()
for f in ('P1-vidiq87-vi-1-450-km.png', 'P2-vidiq82-vi-mot-minh.png', 'P2-vidiq82-vi-mot-minh-check.png'):
    assert (ep / 'goi-dang/thumb' / f).exists(), f
ok('prune khi đã offer, Sếp chưa chọn: xóa nháp bị loại + ảnh mẫu (log trước), giữ cả 2 phương án và nháp chưa loại')
status.cmd_signoff(ns(episode=str(ep)))
so = rz.load_json(ep / 'qa/signoff.json'); assert so['thumb_choice'] is None and set(so['thumbs']) == {'P1-vidiq87-vi-1-450-km.png', 'P2-vidiq82-vi-mot-minh.png'}
ok('signoff khi chưa chọn: thumb_choice = null, khóa cả cặp')
deliver.deliver(ns(episode=str(ep), dry_run=False))
up = sorted(p.name for p in (SCR / 'drive/kho').rglob('*thumb*') if p.is_file())
# tên trên kho đánh số PA theo thứ tự đã trình (chạy thử E990, sigs.pa_name): P1 → PA1, P2 → PA2
assert up == ['E901_thumb_PA1-vidiq87-vi-1-450-km.png', 'E901_thumb_PA2-vidiq82-vi-mot-minh.png'], up
st = rz.status(ep); assert st.get('thumb_delivered') and not st.get('thumb_hold_vidiq')
kn = (root / 'docs/kho.md').read_text()
assert 'Sếp chọn khi đăng' in kn and 'CHỜ SẾP CHỌN' not in kn, kn
ok('deliver khi Sếp chưa chọn: giao cả 2 phương án tên v5.3, sổ kho ghi "Sếp chọn khi đăng"')
expect_exit(deliver.deliver_thumb, ns(episode=str(ep), dry_run=False), contains='đã giao'); ok('deliver.py thumb: không giao lại')
rz.set_status(ep, purge_at=(dt.datetime.now() - dt.timedelta(hours=1)).isoformat(timespec='minutes'))
deliver.purge(ns(dry_run=False))
assert not (ep / 'goi-dang/thumb/P1-vidiq87-vi-1-450-km.png').exists() and not (ep / 'render/final.mp4').exists()
ok('purge 12 giờ: thumbnail đã giao nên xóa cả goi-dang/thumb/')
deliver.published(ns(episode=str(ep), channel='Raumzeugen', date='2026-12-20', video_id='abcdefghijk', dry_run=True))
ok('published được ngay, không cần Sếp chọn')
expect_exit(status.cmd_thumb_choice, ns(episode=str(ep), pick='2', note='ngắn'), contains='--note'); ok('thumb-choice cần --note')
status.cmd_thumb_choice(ns(episode=str(ep), pick='2', note='Sếp chọn khi đăng E901, 2026-12-20 09:00'))
assert rz.load_json(ep / 'qa/signoff.json')['thumb_choice'] == ['P2-vidiq82-vi-mot-minh.png']
assert 'Sếp chọn' in (ep / 'goi-dang/thumb-phieu.md').read_text() and 'Sếp chọn phương án 2' in (ep / 'log.md').read_text()
assert not [i for i in prune.candidates(ep)[0] if i[0].startswith('thumb')]
_kn = deliver.kho_note(ep, 'E901.mp4', '', None)
assert '(PA2-vidiq82-vi-mot-minh.png)' in _kn, _kn  # Fable vòng 3: sổ kho in tên PA như trên kho, không in tên nháp ở máy
ok('sổ kho ghi bản Sếp chọn theo tên PA trên kho')
ok('thumb-choice sau khi giao + purge (không bắt buộc): vẫn ghi được, prune không còn gì để xóa')

# ---- B: tập E902, Sếp chọn TRƯỚC khi chốt, prune trước khi chốt
ep = mk('E902'); gates_pass(ep); offer(ep)
status.cmd_thumb_choice(ns(episode=str(ep), pick='1', note='Sếp chọn trên item E902, 2026-12-07 10:00'))
items = prune.candidates(ep)[0]; kinds = sorted((k, p.name) for k, p, _ in items); print('  prune sẽ xóa:', kinds)
assert kinds == [('thumb-khong-chon', 'P2-vidiq82-vi-mot-minh-check.png'), ('thumb-khong-chon', 'P2-vidiq82-vi-mot-minh.png'), ('thumb-nhap', 'D1.png'), ('thumb-nhap', 'abcDEF12345.jpg')], kinds
prune.apply(ep, items)
assert (ep / 'goi-dang/thumb-nhap/D2.png').exists() and rz.load_yaml(ep / 'goi-dang/thumb-nhap/nhap.yaml')['D1.png']['deleted']
assert not (ep / 'goi-dang/thumb/P2-vidiq82-vi-mot-minh.png').exists() and not (ep / 'goi-dang/thumb/P2-check.png').exists()
status.cmd_signoff(ns(episode=str(ep)))
assert rz.load_json(ep / 'qa/signoff.json')['thumb_choice'] == ['P1-vidiq87-vi-1-450-km.png']
deliver.deliver(ns(episode=str(ep), dry_run=False))
up = sorted(p.name for p in (SCR / 'drive/kho').rglob('E902_thumb*'))
assert up == ['E902_thumb_PA1-vidiq87-vi-1-450-km.png'] and rz.status(ep).get('thumb_delivered'), up
ok('Sếp chọn trước khi chốt: prune xóa P2 + tờ kiểm, signoff vẫn đủ cổng, deliver giao đúng P1')

# ---- C: sửa ảnh sau khi trình Sếp
ep = mk('E903'); gates_pass(ep); offer(ep)
img(ep / 'goi-dang/thumb/P1-vidiq87-vi-1-450-km.png', '#ffffff')
expect_exit(status.cmd_signoff, ns(episode=str(ep)), contains='')
expect_exit(status.cmd_thumb_choice, ns(episode=str(ep), pick='1', note='Sếp chọn trên item E903, 2026-12-07'), contains='khác cặp')
ok('sửa ảnh sau khi trình: signoff và thumb-choice bị chặn')
ep = mk('E904'); gates_pass(ep); offer(ep)
status.cmd_thumb_choice(ns(episode=str(ep), pick='both', note='Sếp chọn chạy Test & Compare cả 2, 2026-12-07'))
items, _ = prune.candidates(ep); assert not [i for i in items if i[0] == 'thumb-khong-chon']
ok('Sếp chọn cả 2 (Test & Compare): không xóa phương án nào')
# ---- D: tập đã chốt và vào kho theo luật cũ (vd E002 trước 2026-12-06): không bị chặn ngược
ep = mk('E905'); gates_pass(ep)
rz.save_json(ep / 'qa/signoff.json', {'thumbs': {p.name: rz.file_sha(p, 16) for p in rz.thumbs(ep)}})
rz.set_status(ep, drive_link=':local:' + str(SCR / 'drive/kho/E905'), step='trong-kho')
assert not sigs.thumb_choice_active(ep)
deliver.published(ns(episode=str(ep), channel='Raumzeugen', date='2026-12-20', video_id='abcdefghijk', dry_run=True))
kinds = sorted((k, p.name) for k, p, _ in prune.candidates(ep)[0])
assert ('thumb-nhap', 'D1.png') in kinds and not any(k == 'thumb-khong-chon' for k, _ in kinds), kinds
ok('tập đã chốt theo luật cũ: published không bị chặn, prune nháp như cũ')
# ---- E: trình 2 phương án với cờ chưa chấm vidIQ: chưa giao thumbnail, chưa dọn nháp; chấm xong thì dọn + giao cả 2
ep = mk('E906'); gates_pass(ep, vidiq=False); offer(ep)
assert not sigs.thumb_offer_ready(ep)[0] and 'vidIQ' in sigs.thumb_offer_ready(ep)[1]
items, notes = prune.candidates(ep)
assert not [i for i in items if i[0].startswith('thumb')] and any('vidIQ' in n for n in notes), (items, notes)
status.cmd_signoff(ns(episode=str(ep)))
deliver.deliver(ns(episode=str(ep), dry_run=False))
assert not list((SCR / 'drive/kho').rglob('E906_thumb*')) and rz.status(ep).get('thumb_hold_vidiq')
expect_exit(deliver.published, ns(episode=str(ep), channel='Raumzeugen', date='2026-12-20', video_id='abcdefghijk', dry_run=True), contains='vidIQ')
ok('chưa có điểm vidIQ: không dọn nháp, không giao thumbnail, published chặn')
for n, sc in (('P1.png', 90), ('P2.png', 84)):
    status.cmd_vidiq(argparse.Namespace(episode=str(ep), pending=False, reason='', score=sc, thumb=n))
assert sigs.thumb_offer_ready(ep)[0], sigs.thumb_offer_ready(ep)
items = prune.candidates(ep)[0]
assert sorted((k, p.name) for k, p, _ in items) == [('thumb-nhap', 'D1.png'), ('thumb-nhap', 'abcDEF12345.jpg')], items
deliver.deliver_thumb(ns(episode=str(ep), dry_run=False))
up = sorted(p.name for p in (SCR / 'drive/kho').rglob('E906_thumb*'))
assert up == ['E906_thumb_PA1-vidiq90-vi-1-450-km.png', 'E906_thumb_PA2-vidiq84-vi-mot-minh.png'], up
deliver.published(ns(episode=str(ep), channel='Raumzeugen', date='2026-12-20', video_id='abcdefghijk', dry_run=True))
ok('chấm vidIQ xong: điểm vào tên, prune dọn nháp, deliver.py thumb giao cả 2, published được')
print(f'\nTỔNG: {len(OK)} mục ĐẠT')
