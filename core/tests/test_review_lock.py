"""Sổ lỗi 77 (E003): bước dọn tự động (prune.auto ở cuối prep_assets/render/voice/footage, deliver) không được xóa bản sao
media trong qa/runs khi một lượt chấm (gemini_run, gpt_review, coverage --review) đang chạy.

  .venv/bin/python core/tests/test_review_lock.py [<thư mục thử>]

Ca: (1) không có lượt chấm: prune dọn bản sao qa/runs như cũ; (2) lượt chấm đang chạy (khóa giữ trong tiến trình khác):
prune.auto bỏ qua qa/runs, in cảnh báo, không lỗi, vẫn dọn mục khác (clip-bo); (3) tiến trình chấm chết (kill -9): khóa tự hết,
lần dọn sau xóa được; (4) lượt chấm bắt đầu giữa lúc lập danh sách và lúc xóa: apply() vẫn giữ qa/runs; (5) review_lock gỡ
khóa khi xong và khi lỗi; (6) deliver purge giữ qa/runs khi có lượt chấm sống; (7) gemini_run bọc lượt chấm trong review_lock.
"""
import contextlib, io, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-lock-'))).resolve()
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


def mk(code):
    ep = rz.EPISODES / f'{code}_test'
    run = ep / 'qa' / 'runs' / 'qc-chapter_k2_20261206-120000'
    run.mkdir(parents=True)
    (run / 'video.mp4').write_bytes(b'v' * 100)
    (run / 'audio.mp3').write_bytes(b'a' * 100)
    (run / 'attempt1.log').write_text('rc=0')
    (ep / 'build' / 'public' / 'clips').mkdir(parents=True)
    (ep / 'build' / 'public' / 'clips' / 'S99.mp4').write_bytes(b'c')  # clip của cảnh đã bỏ
    rz.save_json(ep / 'build' / 'episode.json', {'scenes': []})
    rz.save_yaml(ep / 'status.yaml', {'step': '4e', 'skin': 'raumzeugen'})
    (ep / 'log.md').write_text('')
    return ep, run


HOLDER = """
import sys, time
sys.path.insert(0, sys.argv[1])
import rz
from pathlib import Path
with rz.review_lock(Path(sys.argv[2]), 'qc-chapter_k2'):
    print('giu', flush=True)
    time.sleep(120)
"""


def hold(ep):
    p = subprocess.Popen([sys.executable, '-c', HOLDER, str(REPO / 'core' / 'scripts'), str(ep)], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == 'giu'
    return p


def auto(ep):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        prune.auto(ep, 'dung-tap')
    return buf.getvalue()


# (1) không có lượt chấm: dọn như cũ
ep, run = mk('E991')
out = auto(ep)
check('1 không có lượt chấm: bản sao qa/runs được dọn', not (run / 'video.mp4').exists() and not (run / 'audio.mp3').exists(), out)
check('1 file chữ trong qa/runs giữ nguyên', (run / 'attempt1.log').exists())
check('1 log.md ghi trước khi xóa', 'ban-sao-cham' in (ep / 'log.md').read_text())

# (2) lượt chấm đang chạy ở tiến trình khác
ep, run = mk('E992')
p = hold(ep)
try:
    live = rz.active_reviews(ep)
    check('2 active_reviews thấy lượt chấm sống', len(live) == 1 and live[0].get('who') == 'qc-chapter_k2', str(live))
    out = auto(ep)
    check('2 prune.auto giữ video.mp4/audio.mp3 của lượt đang chấm',
          (run / 'video.mp4').exists() and (run / 'audio.mp3').exists(), out)
    check('2 in cảnh báo, không lỗi', 'CẢNH BÁO' in out and 'bỏ qua:' not in out, out)
    items, notes = prune.candidates(ep)
    check('2 ghi chú cảnh báo lượt chấm đang chạy', any('lượt chấm đang chạy' in n for n in notes), str(notes))
    check('2 mục khác vẫn dọn (clip cảnh đã bỏ)', not (ep / 'build' / 'public' / 'clips' / 'S99.mp4').exists(), out)
finally:
    p.send_signal(signal.SIGKILL)
    p.wait()

# (3) tiến trình chấm chết: khóa tự hết
check('3 khóa tự hết khi tiến trình chết', rz.active_reviews(ep) == [])
check('3 file khóa mồ côi đã dọn', not list(ep.joinpath(*rz.REVIEW_LOCK_DIR).glob('*.lock')))
auto(ep)
check('3 lần dọn sau xóa được bản sao', not (run / 'video.mp4').exists())

# (4) lượt chấm bắt đầu sau khi lập danh sách
ep, run = mk('E993')
items, _ = prune.candidates(ep)
check('4 danh sách lập lúc chưa có lượt chấm có bản sao', any(k == 'ban-sao-cham' for k, _, _ in items))
p = hold(ep)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        prune.apply(ep, items)
    check('4 apply() vẫn giữ qa/runs khi lượt chấm vừa bắt đầu', (run / 'video.mp4').exists() and (run / 'audio.mp3').exists())
finally:
    p.send_signal(signal.SIGKILL)
    p.wait()

# (5) review_lock gỡ khóa khi xong và khi lỗi; None (không tập) không làm gì
ep, run = mk('E994')
with rz.review_lock(ep, 'gpt_review_sheet'):
    check('5 trong lượt: thấy khóa (cùng tiến trình)', len(rz.active_reviews(ep)) == 1)
check('5 xong lượt: hết khóa', rz.active_reviews(ep) == [] and not list(ep.joinpath(*rz.REVIEW_LOCK_DIR).glob('*')))
try:
    with rz.review_lock(ep, 'qc-final'):
        raise RuntimeError('x')
except RuntimeError:
    pass
check('5 lỗi giữa lượt: hết khóa', rz.active_reviews(ep) == [])
with rz.review_lock(None, 'x'):
    pass
check('5 không có tập: không đặt khóa', True)

# (6) deliver --purge-due giữ qa/runs khi có lượt chấm sống (Drive giả: đã có video)
import deliver  # noqa: E402
deliver.lsjson = lambda link: {'E995.mp4': 1}


def purge(ep):
    rz.set_status(ep, purge_at='2000-01-01T00:00', drive_link='x', purged='')
    old = sys.argv
    sys.argv = ['deliver.py', '--purge-due']
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            deliver.main()
    except SystemExit:
        pass
    finally:
        sys.argv = old
    return buf.getvalue()


ep, run = mk('E995')
p = hold(ep)
try:
    out = purge(ep)
    check('6 purge giữ bản sao qa/runs khi đang chấm', (run / 'video.mp4').exists() and 'CẢNH BÁO' in out, out)
    check('6 purge vẫn xóa media khác (build/)', not (ep / 'build').exists(), out)
finally:
    p.send_signal(signal.SIGKILL)
    p.wait()
out = purge(ep)
check('6 đối chứng: hết lượt chấm thì purge xóa bản sao', not (run / 'video.mp4').exists(), out)

# (7) gemini_run và gpt_review, coverage bọc lượt chấm trong khóa
src = (REPO / 'core/scripts/gemini_run.py').read_text(encoding='utf-8')
i, j = src.index('rz.review_lock(ep'), src.index('run.mkdir(parents=True)')
k = src.index('results.append((rc, out, secs, ok))')
check('7 gemini_run đặt khóa trước khi chép media và giữ suốt lượt chấm', i < j < k
      and src[src.rindex('\n', 0, k) + 1:k].startswith('            '))
check('7 gpt_review đặt khóa', 'rz.review_lock(ep' in (REPO / 'core/scripts/gpt_review.py').read_text(encoding='utf-8'))
check('7 coverage --review đặt khóa', 'rz.review_lock(ep' in (REPO / 'core/scripts/coverage.py').read_text(encoding='utf-8'))

print(f'\n{len(OK)} ĐẠT, {len(BAD)} TRƯỢT')
sys.exit(1 if BAD else 0)
