"""Sổ lỗi 87 (E005): prune.py khớp ảnh trong media/img theo tiền tố (glob '<mã>*'), nên dọn ai-bankett hay sab-papier-notiz
thì bắt nhầm ai-bankett-stil, ai-simraum-stil, sab-papier-notiz-weich đang dùng.

  .venv/bin/python core/tests/test_prune_exact.py [<thư mục thử>]

Ca: (1) mục bị loại chỉ xóa file đúng stem, không đụng anh em có hậu tố -stil/-weich/-weich2 đang dùng; (2) mục -stil bị
loại thì không kéo theo bản gốc; (3) mã có gạch nối trong edl.json được tính là đang dùng (used_ids); (4) file của mục bị loại
nhưng còn được edl.json (trường bất kỳ) hay mục chưa loại trong images.yaml tham chiếu thì không xóa, có ghi chú; (5) apply()
kiểm lại tham chiếu ngay trước khi xóa; (6) apply thật: chỉ xóa đúng file, ghi log.md và deleted:.
"""
import os, shutil, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-prune87-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz, prune  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'

ep = rz.EPISODES / 'E099_test'
img = ep / 'media' / 'img'
img.mkdir(parents=True)
NAMES = ['ai-bankett', 'ai-bankett-stil', 'ai-simraum', 'ai-simraum-stil', 'sab-papier', 'sab-papier-notiz',
         'sab-papier-notiz-weich', 'sab-papier-notiz-weich2', 'sab-mocr', 'sab-mocr-stil', 'ai-ekg', 'ai-tonband']
for n in NAMES:
    (img / f'{n}.png').write_bytes(b'x' * 10)
REJ = 'thay bằng bản khác ĐẠT'
imgs = {
    'ai-bankett': {'file': 'media/img/ai-bankett.png', 'rejected': REJ},          # loại; anh em -stil đang dùng
    'ai-bankett-stil': {'file': 'media/img/ai-bankett-stil.png'},
    'ai-simraum': {'rejected': REJ},                                               # loại, không có ô file
    'ai-simraum-stil': {'file': 'media/img/ai-simraum-stil.png'},
    'sab-papier': {'file': 'media/img/sab-papier.png'},
    'sab-papier-notiz': {'file': 'media/img/sab-papier-notiz.png', 'rejected': REJ},
    'sab-papier-notiz-weich': {'file': 'media/img/sab-papier-notiz-weich.png'},
    'sab-papier-notiz-weich2': {'file': 'media/img/sab-papier-notiz-weich2.png'},
    'sab-mocr': {'file': 'media/img/sab-mocr.png'},
    'sab-mocr-stil': {'file': 'media/img/sab-mocr-stil.png', 'rejected': REJ},     # -stil loại, bản gốc phải còn
    'ai-ekg': {'file': 'media/img/ai-ekg.png', 'rejected': REJ},                   # loại nhưng edl còn trỏ tới file
    'ai-tonband': {'file': 'media/img/ai-tonband.png', 'rejected': REJ},           # loại nhưng mục khác còn refs
    'ai-collage': {'refs': ['media/img/ai-tonband.png']},
}
rz.save_yaml(ep / 'images.yaml', imgs)
rz.save_yaml(ep / 'footage.yaml', {})
rz.save_json(ep / 'edl.json', {'scenes': [
    {'id': 's001', 'img': 'ai-bankett-stil'},
    {'id': 's002', 'img': 'ai-simraum-stil'},
    {'id': 's003', 'img': 'sab-papier-notiz-weich'},
    {'id': 's004', 'layers': [{'img': 'sab-papier-notiz-weich2'}, {'asset': 'media/img/ai-ekg.png'}]},
    {'id': 's005', 'img': 'sab-mocr'},
    {'id': 's006', 'img': 'sab-papier'},
]})
rz.save_yaml(ep / 'status.yaml', {'step': '4e', 'skin': 'raumzeugen'})
(ep / 'log.md').write_text('')

used = prune.used_ids(ep)
check('3 used_ids nhận mã có gạch nối', {'ai-bankett-stil', 'sab-papier-notiz-weich', 'sab-papier-notiz-weich2'} <= used, sorted(used))

items, notes = prune.candidates(ep)
got = sorted(p.name for k, p, _ in items if k == 'anh-ai-loai')
want = ['ai-bankett.png', 'ai-simraum.png', 'sab-mocr-stil.png', 'sab-papier-notiz.png']
check('1-2 chỉ xóa đúng stem bị loại', got == want, got)
LIVE = ['ai-bankett-stil', 'ai-simraum-stil', 'sab-papier-notiz-weich', 'sab-papier-notiz-weich2', 'sab-mocr', 'sab-papier']
check('1 anh em -stil/-weich không vào danh sách', not ({f'{n}.png' for n in LIVE} & set(got)))
check('4 file còn được edl tham chiếu (trường bất kỳ) không xóa',
      'ai-ekg.png' not in got and any('ai-ekg' in n and 'KHÔNG xóa' in n for n in notes), notes)
check('4 file còn trong refs của mục chưa loại không xóa',
      'ai-tonband.png' not in got and any('ai-tonband' in n and 'KHÔNG xóa' in n for n in notes), notes)

# 5. edl đổi sau lúc lập danh sách: apply() phải chặn
edl = rz.load_json(ep / 'edl.json')
edl['scenes'].append({'id': 's007', 'img': 'ai-bankett'})
rz.save_json(ep / 'edl.json', edl)
prune.apply(ep, items)
check('5 apply kiểm lại tham chiếu trước khi xóa', (img / 'ai-bankett.png').exists() and not (img / 'ai-simraum.png').exists())
edl['scenes'].pop()
rz.save_json(ep / 'edl.json', edl)
rz.save_yaml(ep / 'images.yaml', imgs)

# 6. apply thật
for n in NAMES:
    (img / f'{n}.png').write_bytes(b'x' * 10)
(ep / 'log.md').write_text('')
items, notes = prune.candidates(ep)
prune.apply(ep, items)
left = sorted(p.stem for p in img.glob('*.png'))
check('6 sau apply anh em đang dùng còn nguyên', all((img / f'{n}.png').exists() for n in LIVE + ['ai-ekg', 'ai-tonband']), left)
check('6 file bị loại đã xóa', not any((img / f'{n}.png').exists() for n in ['ai-bankett', 'ai-simraum', 'sab-papier-notiz', 'sab-mocr-stil']), left)
y = rz.load_yaml(ep / 'images.yaml')
check('6 ghi deleted: đúng mục', all(y[k].get('deleted') for k in ['ai-bankett', 'ai-simraum', 'sab-papier-notiz', 'sab-mocr-stil'])
      and not any(y[k].get('deleted') for k in ['ai-bankett-stil', 'sab-papier-notiz-weich', 'ai-ekg', 'ai-tonband']))
log = (ep / 'log.md').read_text()
check('6 log.md ghi đúng file', 'ai-bankett.png' in log and 'ai-bankett-stil.png' not in log and 'sab-papier-notiz-weich' not in log)

print(f'\n{len(OK)} ĐẠT, {len(BAD)} TRƯỢT')
sys.exit(1 if BAD else 0)
