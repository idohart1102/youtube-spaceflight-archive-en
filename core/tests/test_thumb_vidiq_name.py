"""Tên file thumbnail mang điểm vidIQ và nghĩa tiếng Việt (Sếp chốt 2026-12-06): <tên gốc>-vidiq<điểm>-vi-<nghĩa không dấu>.jpg ở
máy, <mã>_thumb_<cùng tên> trên kho; thumbnail chưa có điểm vidIQ không vào kho. Chạy lại mỗi lần sửa sigs.py/status.py/deliver.py.

  .venv/bin/python core/tests/test_thumb_vidiq_name.py [<thư mục thử>]

Ca 1: chấm điểm → đổi tên ở máy (giữ ĐẠT các cổng), trình Sếp (thêm -vi-<nghĩa>), giao kho đúng tên E9xx_thumb_PA1-...-vidiq94-vi-....jpg.
Ca 2: cờ chưa chấm vidIQ → video vào kho, thumbnail bị giữ, deliver.py thumb chặn; chấm bù → đổi tên → giao đúng tên.
Chạy trên tập giả trong thư mục thử: không đụng episodes/, docs/kho.md thật hay Drive (rclone ghi ra thư mục cục bộ).
"""
import argparse, json, os, shutil, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-thumbname-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz, sigs, status, deliver  # noqa: E401
import thumb_layers  # noqa: E402
thumb_layers.offer_problems = lambda ep, imgs: []  # luật ghép layer v5.7 (plan + báo cáo -layers.json) thử riêng ở test_thumb_layers.py
from PIL import Image

shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'; (root / 'docs').mkdir(parents=True)
hdr = next(l for l in (REPO / 'docs/kho.md').read_text(encoding='utf-8').splitlines() if l.startswith('| Mã |'))
ncol = len(hdr.strip('|').split('|'))
(root / 'docs/kho.md').write_text(hdr + '\n|' + '---|' * ncol + '\n' + ''.join(f'| {c} |' + ' |' * (ncol - 1) + '\n' for c in ('E911', 'E912')),
                                  encoding='utf-8')
if (REPO / 'docs/bo-ao.md').exists():
    shutil.copy(REPO / 'docs/bo-ao.md', root / 'docs/bo-ao.md')
rz.ROOT = root; rz.EPISODES = root / 'episodes'
deliver.D = dict(deliver.D, remote=':local', kho=str(SCR / 'drive' / 'kho'))
deliver.ban_dich.problems = lambda ep, path=None: []  # cổng bản dịch thử riêng ở test_ban_dich.py
deliver.sau_dang_problems = lambda ep: []  # gói sau đăng (luật v5.8) thử riêng ở test_sau_dang.py
shutil.rmtree(SCR / 'drive', ignore_errors=True)
status.missing = lambda ep: []
ns = argparse.Namespace
OK = []


def ok(msg):
    OK.append(msg); print('ĐẠT', len(OK), msg)


def expect_exit(f, *a, contains=''):
    try:
        f(*a)
    except SystemExit as e:
        assert contains in str(e), (contains, str(e)); print('  chặn đúng:', str(e)[:140]); return
    raise AssertionError('không chặn')


def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    for d in ('goi-dang/thumb', 'render', 'qa'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '5', 'skin': 'raumzeugen', 'duration_s': 1400, 'metrics': {'steps': {'thu': {'phut': 1}}}})
    for n, c in (('PA1-atombombe-400km.jpg', '#203040'), ('PA2-atombombe-strahlung.jpg', '#402030'), ('PA1-atombombe-400km-check.jpg', '#999999')):
        Image.new('RGB', (1280, 720), c).save(ep / 'goi-dang/thumb' / n)
    (ep / 'render/final.mp4').write_bytes(b'video')
    (ep / 'goi-dang/metadata.md').write_text('| # | Titel |\n|---|---|\n| 1 | Testtitel: Ein Versuch |\n', encoding='utf-8')
    (ep / 'goi-dang/ban-dich-vi.md').write_text('- DE: x\n  - VI: y\n', encoding='utf-8')
    (ep / 'goi-dang/sau-dang.md').write_text('## Angepinnter Kommentar\nx\n', encoding='utf-8')
    for f in ('de.srt', 'chapters.txt'):
        (ep / 'goi-dang' / f).write_text('x\n', encoding='utf-8')
    Image.new('RGB', (64, 64)).save(ep / 'goi-dang/preview.png')
    (ep / 'footage.yaml').write_text('{}\n'); (ep / 'log.md').write_text('')
    (ep / 'qa/dieu9.md').write_text('\n'.join(f'| {i} | x | Có |' for i in range(1, 12)) + '\n', encoding='utf-8')
    out = ep / 'qa/thumb_carbon.md'; out.write_text('ĐẠT 88\n')
    (ep / 'qa/gemini_runs.jsonl').write_text(json.dumps({'out': f'x/{ep.name}/qa/thumb_carbon.md'}) + '\n')
    rz.gate_log(ep, 'thumbnail', 'ĐẠT', rz.CFG['models']['carbon'], out=out, score=88, in_sha=sigs.current(ep, 'thumbnail'))
    with (ep / 'qa/thumb_check.md').open('a') as f:
        for p in rz.thumbs(ep):
            f.write(f'| {p.stem}.png@{rz.file_sha(p, 10)} | ĐẠT |\n')
    return ep


def offer(ep):
    status.cmd_thumb_offer(ns(episode=str(ep), p1='PA1-atombombe-400km.jpg', p2='PA2-atombombe-strahlung.jpg', why1='khuyên', why2='khác hướng',
                              text1='ATOMBOMBE / 400 KM HOCH (bom nguyên tử / cao 400 km)',
                              text2='ATOMBOMBE / STRAHLUNG UM DIE ERDE (bom nguyên tử / bức xạ quanh Trái Đất)', nguon1='F02 USAF PD', nguon2='F11 NASA PD'))


def kho_thumbs(code):
    return sorted(p.name for p in (SCR / 'drive/kho').rglob(f'{code}_thumb*'))


# ---- hàm đặt tên
assert sigs.thumb_vidiq_name('PA1-atombombe-400km.jpg', 94) == 'PA1-atombombe-400km-vidiq94.jpg'
assert sigs.thumb_vidiq_name('PA1-atombombe-400km-vidiq80.jpg', 93.6) == 'PA1-atombombe-400km-vidiq94.jpg'   # chấm lại: thay điểm, làm tròn
assert sigs.thumb_vidiq_name('PA2-atombombe-strahlung.jpg', None) == 'PA2-atombombe-strahlung.jpg'           # chưa chấm: không chèn
assert sigs.kho_thumb_name('E002', 'PA1-atombombe-400km.jpg', 94) == 'E002_thumb_PA1-atombombe-400km-vidiq94.jpg'
assert sigs.thumb_base('PA1-x-vidiq94.jpg') == 'PA1-x.jpg' and sigs.thumb_tag_score('PA1-x-vidiq94.jpg') == 94
assert sigs.kho_thumb_name('E002', 'PA1-atombombe-400km.jpg', 94, sigs.vi_of_text('ATOMBOMBE / 400 KM HOCH (bom nguyên tử / cao 400 km)')) \
    == 'E002_thumb_PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km.jpg'
assert sigs.kho_thumb_name('E002', 'PA2-atombombe-strahlung-vidiq80.jpg', 81, 'bom nguyên tử / bức xạ quanh Trái Đất') \
    == 'E002_thumb_PA2-atombombe-strahlung-vidiq81-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg'
assert sigs.thumb_base('PA2-atombombe-strahlung-vidiq81-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg') == 'PA2-atombombe-strahlung.jpg'
assert sigs.thumb_vidiq_name('PA1-x.jpg', None, 'bom nguyên tử') == 'PA1-x-vi-bom-nguyen-tu.jpg'   # chưa chấm: chỉ phần nghĩa
ok('hàm đặt tên: -vidiq<điểm> (làm tròn, thay điểm cũ) rồi -vi-<nghĩa không dấu> trước .jpg; phần chưa có thì không chèn')

# chạy thử E990: nháp PA2c trình làm phương án 1 → trên kho phải là PA1 (số theo thứ tự đã trình, không theo tên nháp)
assert sigs.pa_name('PA2c-houston-go-vidiq85-vi-x.jpg', 1) == 'PA1-houston-go-vidiq85-vi-x.jpg'
assert sigs.pa_name('PA1d-houston-alarm.jpg', '2') == 'PA2-houston-alarm.jpg' and sigs.pa_name('B.jpg', 2) == 'PA2-B.jpg'
assert sigs.pa_name('PA1-atombombe-400km.jpg', 1) == 'PA1-atombombe-400km.jpg'
for _n, _w in (('panorama-erde.jpg', 'PA1-panorama-erde.jpg'), ('papier-1202.jpg', 'PA1-papier-1202.jpg'), ('pad39-start.jpg', 'PA1-pad39-start.jpg'),
               ('PAL-kamera.jpg', 'PA1-PAL-kamera.jpg'), ('P2-b.jpg', 'PA1-b.jpg')):  # Fable vòng 3: không nuốt từ đầu bắt đầu bằng pa/p<số>
    assert sigs.pa_name(_n, 1) == _w, (_n, sigs.pa_name(_n, 1))
ok('tên trên kho đánh số PA theo thứ tự đã trình (PA2c trình làm phương án 1 → PA1)')

# ---- Ca 1: có điểm → đổi tên ở máy, cổng giữ ĐẠT, giao kho đúng tên
ep = mk('E911')
sig0 = sigs.thumbs_sig(ep)
status.cmd_vidiq(ns(episode=str(ep), pending=False, reason='', score=94, thumb='PA1-atombombe-400km.jpg'))
status.cmd_vidiq(ns(episode=str(ep), pending=False, reason='', score=81, thumb='PA2-atombombe-strahlung.jpg'))
names = sorted(p.name for p in (ep / 'goi-dang/thumb').iterdir())
assert names == ['PA1-atombombe-400km-vidiq94-check.jpg', 'PA1-atombombe-400km-vidiq94.jpg', 'PA2-atombombe-strahlung-vidiq81.jpg'], names
assert sigs.thumbs_sig(ep) == sig0 and sigs.thumbs_done(ep)[0], sigs.thumbs_done(ep)
assert 'PA1-atombombe-400km.jpg → PA1-atombombe-400km-vidiq94.jpg' in (ep / 'log.md').read_text()
offer(ep)   # nhận tên gốc ở --p1/--p2
assert [o['file'] for o in sigs.thumb_choice(ep)['offer'].values()] == ['PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km.jpg', 'PA2-atombombe-strahlung-vidiq81-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg']
assert (ep / 'goi-dang/thumb/PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km-check.jpg').exists() and sigs.thumbs_done(ep)[0]
status.cmd_thumb_choice(ns(episode=str(ep), pick='both', note='Sếp chọn cả 2 trên item E911, 2026-12-06'))
status.cmd_signoff(ns(episode=str(ep)))
deliver.deliver(ns(episode=str(ep), dry_run=False))
got = kho_thumbs('E911')
assert got == ['E911_thumb_PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km.jpg', 'E911_thumb_PA2-atombombe-strahlung-vidiq81-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg'], got
ok(f'có điểm: đổi tên ở máy, cổng giữ ĐẠT, trình Sếp và giao kho đúng tên {got}')

# ---- Ca 2: chưa chấm (cờ thiếu credit) → thumbnail không vào kho; chấm bù → đổi tên → giao đúng tên
ep = mk('E912')
status.cmd_vidiq(ns(episode=str(ep), pending=True, reason='hết credit vidIQ, đã báo MrBeast',
                    approval='MrBeast duyệt 2026-12-06: hết credit vidIQ', score=None, thumb=''))
assert sorted(p.name for p in rz.thumbs(ep)) == ['PA1-atombombe-400km.jpg', 'PA2-atombombe-strahlung.jpg']   # chưa có điểm: không chèn
expect_exit(lambda: status.cmd_thumb_offer(ns(episode=str(ep), p1='PA1-atombombe-400km.jpg', p2='PA2-atombombe-strahlung.jpg', why1='a',
            why2='b', text1='ATOMBOMBE', text2='STRAHLUNG', nguon1='x', nguon2='y')), contains='thiếu nghĩa tiếng Việt')
offer(ep)
assert sorted(p.name for p in rz.thumbs(ep)) == ['PA1-atombombe-400km-vi-bom-nguyen-tu-cao-400-km.jpg', 'PA2-atombombe-strahlung-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg']   # chưa điểm: chỉ nghĩa
status.cmd_thumb_choice(ns(episode=str(ep), pick='1', note='Sếp chọn phương án 1 trên item E912, 2026-12-06'))
(ep / 'goi-dang/thumb/PA2-atombombe-strahlung-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg').unlink()
status.cmd_signoff(ns(episode=str(ep)))
deliver.deliver(ns(episode=str(ep), dry_run=False))
assert kho_thumbs('E912') == [] and not rz.status(ep).get('thumb_delivered') and rz.status(ep).get('thumb_hold_vidiq')
assert 'THUMBNAIL CHƯA VÀO KHO: chưa có điểm vidIQ' in (root / 'docs/kho.md').read_text()
expect_exit(deliver.deliver_thumb, ns(episode=str(ep), dry_run=False), contains='chưa có điểm vidIQ')
expect_exit(deliver.published, ns(episode=str(ep), channel='Raumzeugen', date='2026-12-20', dry_run=True), contains='chưa giao kho')
status.cmd_vidiq(ns(episode=str(ep), pending=False, reason='', score=86, thumb='PA1-atombombe-400km.jpg'))
assert [p.name for p in rz.thumbs(ep)] == ['PA1-atombombe-400km-vidiq86-vi-bom-nguyen-tu-cao-400-km.jpg']
assert list(rz.load_json(ep / 'qa/signoff.json')['thumbs']) == ['PA1-atombombe-400km-vidiq86-vi-bom-nguyen-tu-cao-400-km.jpg', 'PA2-atombombe-strahlung-vi-bom-nguyen-tu-buc-xa-quanh-trai-dat.jpg']
deliver.deliver_thumb(ns(episode=str(ep), dry_run=False))
assert kho_thumbs('E912') == ['E912_thumb_PA1-atombombe-400km-vidiq86-vi-bom-nguyen-tu-cao-400-km.jpg'], kho_thumbs('E912')
ok('chưa chấm: video vào kho, thumbnail bị giữ và deliver.py thumb chặn; chấm bù → đổi tên → giao E912_thumb_PA1-...-vidiq86-vi-....jpg; trình Sếp thiếu nghĩa tiếng Việt bị chặn')
print(f'\nTỔNG: {len(OK)} mục ĐẠT')
