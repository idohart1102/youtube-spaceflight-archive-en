"""Hồi quy audit trước E006 (2026-12-07): tái hiện lỗi cũ trong sổ lỗi chưa có test riêng, và luật Sếp chốt mà máy kiểm nhưng chưa
có test. Mỗi ca ghi số sổ lỗi (Lnn) hoặc mã luật (Rxx, xem research/audit-truoc-e006.md mục 3). Không gọi model, không mạng ngoài
máy (máy chủ HTTP thử chạy ở 127.0.0.1), không đụng episodes/ thật.

  .venv/bin/python core/tests/test_regress_audit.py [<thư mục thử>]
"""
import http.server
import inspect
import os
import re
import shutil
import sys
import tempfile
import threading
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-regress-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def src(mod):
    return (REPO / 'core' / 'scripts' / f'{mod}.py').read_text(encoding='utf-8')


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
(root / 'docs').mkdir()
rz.ROOT = root
rz.EPISODES = root / 'episodes'


def mk(code, **st):
    ep = rz.EPISODES / f'{code}_thu'
    for d in ('qa', 'voice', 'build', 'goi-dang/thumb'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': code, 'skin': 'raumzeugen', **st})
    (ep / 'log.md').write_text('', encoding='utf-8')
    return ep


# ---------- L9: Whisper tách số "321 .000" ----------
import voice  # noqa: E402
toks = voice.merge_nums([('321', '321', None), ('000', '.000', None), ('km', 'km', None)])
check('L9 voice.merge_nums gộp "321" + ".000" thành một số', [t[0] for t in toks] == ['321000', 'km'], str(toks))

# ---------- L10: phụ đề lấy chữ gốc kịch bản, chỉ dùng mốc Whisper ----------
import timeline  # noqa: E402
al = timeline.align_script('Apollo 13. Dann kam der Knall.', [{'w': 'Apollo', 's': 0, 'e': .4}, {'w': 'dreizehn', 's': .4, 'e': .9},
                                                             {'w': 'dann', 's': 1.0, 'e': 1.2}, {'w': 'kam', 's': 1.2, 'e': 1.4},
                                                             {'w': 'der', 's': 1.4, 'e': 1.5}, {'w': 'knall', 's': 1.5, 'e': 1.9}])
check('L10 timeline.align_script giữ chữ gốc "13." (không lấy chữ Whisper), có mốc cho mọi chữ',
      [w['w'] for w in al] == ['Apollo', '13.', 'Dann', 'kam', 'der', 'Knall.'] and all(w['e'] >= w['s'] for w in al), str(al))

# ---------- L17, L25, L18, L19: sổ cổng ----------
ep = mk('E950')
rz.gate_log(ep, 'plan-lint', 'ĐẠT', 'plan_lint.py', in_sha='aaa')
check('L17 cổng ĐẠT ở bản aaa thì không ĐẠT khi bản hiện tại là bbb', rz.gate_ok(ep, 'plan-lint', 'aaa') and not rz.gate_ok(ep, 'plan-lint', 'bbb'))
rz.gate_log(ep, 'meta', 'ĐẠT', 'opus', in_sha='m1')
check('L25 người không phải người chấm tự ghi ĐẠT (by=opus cho cổng meta) bị bỏ qua', not rz.gate_ok(ep, 'meta', 'm1'))
import status  # noqa: E402


class Ov:
    episode = 'E950'
    gate = 'chapter:ch01'
    reason = 'thử ngoại lệ cổng Neon High bởi Opus'
    by = 'opus'


try:
    status.cmd_override(Ov)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('L18 Opus không ghi được ngoại lệ cho cổng Neon High (chapter)', 'Neon High' in msg, msg)
rz.set_status(ep, can_sep=True, can_sep_reason='thử')
try:
    rz.guard(ep)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('L19 rz.guard dừng script khi can_sep', 'can_sep' in msg, msg)
rz.set_status(ep, can_sep=False)

# ---------- L28: thumbnail JPG và PNG, bỏ tờ kiểm ----------
for n in ('A.jpg', 'B.png', 'A-check.jpg', 'note.txt'):
    (ep / 'goi-dang' / 'thumb' / n).write_bytes(b'x')
check('L28 rz.thumbs nhận JPG/PNG, bỏ *-check và file khác', [p.name for p in rz.thumbs(ep)] == ['A.jpg', 'B.png'])

# ---------- L29, L36b, luật cứng 14 (R14): chữ nguồn/credit trên hình ----------
import plan_lint  # noqa: E402
bad_txt = ['QUELLEN: NASA', 'Foto: NASA', 'NASA', 'Public Domain', 'CC BY-SA 4.0', 'AS11-40-5903', 'Courtesy NASA']
good_txt = ['Mission Control, Houston · 1969', 'NASA-Pressekonferenz, 1968']
check('L29/L36b/R14 plan_lint.credit_problem bắt mọi dạng credit/nguồn trên hình',
      all(plan_lint.credit_problem(t) for t in bad_txt), str([t for t in bad_txt if not plan_lint.credit_problem(t)]))
check('R14b chú thích kiểu phim tài liệu có tên tổ chức giữa câu không bị bắt nhầm',
      not any(plan_lint.credit_problem(t) for t in good_txt), str([t for t in good_txt if plan_lint.credit_problem(t)]))

# ---------- R-KAP: thẻ chương không "Kapitel"/số chương ----------
check('R-KAP CH_NUM bắt "Kapitel 3", "3. Der Alarm", "Teil II"; không bắt tên chương thường',
      all(plan_lint.CH_NUM.search(t) for t in ('Kapitel 3: Alarm', '3. Der Alarm', 'Teil II', 'KAPITEL: Alarm'))
      and not any(plan_lint.CH_NUM.search(t) for t in ('Zwölfhundertzwei', 'Im Meer der Ruhe', '1202 Alarm')))

# ---------- R-PACE: nhịp hình (Sếp chốt 2026-12-06) ----------


def sc(i, a, b, kind='clip'):
    return {'id': i, 'start': a, 'end': b, 'kind': kind}


def pace(scenes, plan=None):
    E, W = [], []
    plan_lint.pace_checks({'scenes': scenes}, plan or {}, 999, E, W)
    return E, W


E, _ = pace([sc('a', 0, 6.5), sc('b', 6.5, 12)])
check('R-PACE1 chuyển cảnh đầu ở giây 6,5: ĐẠT', not E, str(E))
E, _ = pace([sc('a', 0, 4.0), sc('b', 4.0, 12)])
check('R-PACE2 chuyển cảnh đầu ở giây 4: LỖI (phải trong giây 5-8)', any('chuyển cảnh đầu' in e for e in E), str(E))
E, _ = pace([sc('a', 0, 6), sc('b', 6, 6.8), sc('c', 6.8, 12)])
check('R-PACE3 cảnh 0,8 s: LỖI (cấm cảnh dưới 1 s)', any('dưới 1 s' in e for e in E), str(E))
runs = [sc('a', 0, 6)] + [sc(f'r{k}', 6 + k * 1.5, 7.5 + k * 1.5) for k in range(4)] + [sc('z', 12, 20)]
E, _ = pace(runs)
check('R-PACE4 4 cảnh dưới 2 s liền nhau: LỖI', any('4 cảnh dưới 2 s' in e for e in E), str(E))
E, W = pace(runs, {f'r{k}': {'id': f'r{k}', 'montage_ok': 'dựng nhanh đếm ngược'} for k in range(4)})
check('R-PACE5 cùng chuỗi có montage_ok cho mọi cảnh: chỉ cảnh báo', not E and any('montage_ok' in w for w in W), str(E))
E, _ = pace(runs[:4] + [sc('z', 10.5, 20)])
check('R-PACE6 3 cảnh dưới 2 s liền nhau: ĐẠT (tối đa 3)', not E, str(E))

# ---------- R-DEPTH: sa bàn có chiều sâu 6-15 s trước 2:00 ----------
E = []
plan_lint.depth_check({'x': {'depth': True}}, [sc('x', 30, 40, 'sabaan')], E)
check('R-DEPTH1 sa bàn có chiều sâu 10 s ở 0:30: ĐẠT', not E, str(E))
E = []
plan_lint.depth_check({'x': {'depth': True}}, [sc('x', 125, 135, 'sabaan')], E)
check('R-DEPTH2 sa bàn bắt đầu 2:05: LỖI', bool(E))
E = []
plan_lint.depth_check({'x': {'depth': False}}, [sc('x', 30, 40, 'illus')], E)
check('R-DEPTH3 minh họa phẳng (không chiều sâu) trước 2:00: LỖI', bool(E))

# ---------- R-LOGO: logo R 80%, hiện liên tục từ giây đầu tới cuối ----------
import logo  # noqa: E402
skins = (REPO / 'core' / 'remotion' / 'src' / 'skins.ts').read_text(encoding='utf-8')
m = re.search(r"logo:\s*\{[^}]*src:\s*'brand/raumzeugen-r[^']*'[^}]*opacity:\s*([0-9.]+)", skins)
check('R-LOGO1 bộ áo raumzeugen: logo R 3 màu, đậm 0,80, góc phải trên (right/top)',
      bool(m) and float(m.group(1)) == 0.8 and 'right: 52' in m.group(0) and 'top: 44' in m.group(0), m.group(0) if m else 'không thấy ô logo')
ep6 = mk('E960')
rz.save_json(ep6 / 'edl.json', {'scenes': []})
logo._region_lum = lambda ep, s: 0.0  # không đọc media
lp = logo.plan(ep6, {'duration': 1234.5, 'scenes': [sc('a', 0, 1234.5)]})
check('R-LOGO2 logo.plan: từ 0 tới hết video, không ẩn đoạn nào', lp and lp['start'] == 0 and lp['end'] == 1234.5 and lp['hide'] == [], str(lp))
check('R-LOGO3 tập E001 không logo; tắt được bằng status.yaml logo: false',
      not logo.on(mk('E001')) and not logo.on(mk('E961', logo=False)) and logo.on(ep6))

# ---------- L31, L32, L36, L51: lỗi công cụ đã sửa không được quay lại ----------
allpy = {p.name: p.read_text(encoding='utf-8') for p in (REPO / 'core' / 'scripts').glob('*.py')}
check('L31 không script nào dùng bộ lọc drawtext (ffmpeg máy thiếu freetype)',
      not [n for n, t in allpy.items() if re.search(r"drawtext=", t)], str([n for n, t in allpy.items() if 'drawtext=' in t]))
mx = src('mix_audio')
check('L36 mix_audio: không lặp vô hạn (-stream_loop -1), lệnh ghi wav có -t và -fs',
      "'-stream_loop', '-1'" not in mx and "'-stream_loop', -1" not in mx and "'-fs'" in mx and "'-t'" in mx)
rd = src('render')
check('L51 render.py: lượt .sync.mp4 cắt đuôi tiếng dư (-shortest)', bool(re.search(r"sync\.mp4.*\n.*\n.*\n.*-shortest", rd)) or
      all(x in rd for x in ('.sync.mp4', "'-shortest', tmp")))

# L32 + audit: tải có User-Agent, thử lại khi 429, file .part không nằm lại
import footage  # noqa: E402
hits = {'n': 0, 'ua': ''}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        hits['n'] += 1
        hits['ua'] = self.headers.get('User-Agent', '')
        if hits['n'] == 1:
            self.send_response(429)
            self.send_header('Retry-After', '0')
            self.end_headers()
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'JPEGDATA')

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = SCR / 'dl.jpg'
footage.fetch(f'http://127.0.0.1:{srv.server_port}/x.jpg', out, wait=0)
check('L32 footage.fetch gửi User-Agent riêng (Wikimedia 403 với urllib mặc định)', 'Raumzeugen' in hits['ua'], hits['ua'])
check('audit-429 footage.fetch thử lại sau 429 và ghi đủ file, không để .part', out.read_bytes() == b'JPEGDATA' and hits['n'] == 2
      and not out.with_name(out.name + '.part').exists(), str(hits))
srv.shutdown()

# ---------- L14: mỗi nguồn phải có url (trang hồ sơ) ----------
fa = src('footage')
check('L14 footage.py add bắt buộc --url và giấy phép rõ', "add_argument('--url', required=True)" in fa and 'thiếu giấy phép rõ ràng' in fa)

# ---------- L30: dòng sổ kho có nhóm độ dài ----------
(root / 'docs' / 'kho.md').write_text('| Mã | Đề | Góc | Bộ áo | Nhóm độ dài | Thời lượng | Ngày xong | Trạng thái | Link Drive | Ghi chú |\n'
                                      '|---|---|---|---|---|---|---|---|---|---|\n', encoding='utf-8')
import new_episode  # noqa: E402
new_episode.kho_add('E970', 'Thử', 'góc', 'raumzeugen', '22-26')
check('L30 new_episode.kho_add ghi cột Nhóm độ dài', '| E970 | Thử | góc | raumzeugen | 22-26 |' in (root / 'docs' / 'kho.md').read_text())

# ---------- L40: sao lưu giọng trước --redo ----------
ep4 = mk('E971')
(ep4 / 'voice' / 'ch01_1.mp3').write_bytes(b'old')
(ep4 / 'voice' / 'ch01_1.words.json').write_text('{}')
d = voice.backup_before_redo(ep4, ep4 / 'voice', {'ch01_1'})
check('L40 voice.backup_before_redo chép bản giọng cũ trước khi ghi đè, ghi log.md',
      d and (d / 'ch01_1.mp3').read_bytes() == b'old' and 'sổ lỗi 40' in (ep4 / 'log.md').read_text())
check('L40b voice.py gọi backup_before_redo trước khi tạo lại đoạn --redo', 'backup_before_redo(ep' in src('voice').split('def main')[1])

# ---------- L49: màn đen vùng màn hình kết không gửi soi ----------
import contact_sheet  # noqa: E402
epi = {'endscreen': {'start': 100.0}, 'scenes': [sc('k', 90, 99.4, 'black'), sc('t', 99.2, 118, 'black'), sc('c', 80, 90)]}
check('L49 contact_sheet.tail_black: chỉ màn đen chạm vùng màn hình kết (kể cả bắt đầu sớm 0,8 s)',
      contact_sheet.tail_black(epi) == {'t'}, str(contact_sheet.tail_black(epi)))

# ---------- L88: dòng facts một nguồn vào danh sách soi kỹ ----------
import facts_xcheck  # noqa: E402
ep8 = mk('E972')
(ep8 / 'facts.md').write_text('| Mã | Dữ kiện | Nguồn |\n|---|---|---|\n| F01 | Một nguồn | [ALSJ] |\n| F02 | Hai nguồn | [ALSJ]; [EY] |\n',
                              encoding='utf-8')
ss = facts_xcheck.single_source(ep8)
check('L88 facts_xcheck.single_source: dòng chỉ một mã nguồn bị liệt kê, dòng hai nguồn thì không', set(ss) == {'F01'}, str(ss))

# ---------- R-THUMB: chữ trên thumbnail ≤ 6 từ (v5.2), máy chặn ở thumb-offer ----------
import sigs  # noqa: E402
check('R-THUMB1 sigs.thumb_words bỏ phần nghĩa tiếng Việt và dấu "/"',
      sigs.thumb_words('SKYLAB 4 / 90 MIN. / OHNE FUNK (Skylab 4 / 90 phút / không liên lạc)') == 6
      and sigs.thumb_words('1202 ALARM (báo động 1202)') == 2)


class TO:
    episode = 'E962'
    p1 = 'PA1.jpg'
    p2 = 'PA2.jpg'
    why1 = why2 = nguon1 = nguon2 = vi1 = vi2 = ''
    text1 = 'EINS ZWEI DREI VIER FÜNF SECHS SIEBEN (bảy chữ)'
    text2 = '1202 ALARM (báo động 1202)'


mk('E962')
try:
    status.cmd_thumb_offer(TO)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('R-THUMB2 status.py thumb-offer từ chối chữ thumbnail 7 từ', 'quá 6 từ' in msg, msg)
TO.text1 = ''
TO.vi1 = 'bay chu'
try:
    status.cmd_thumb_offer(TO)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('R-THUMB3 từ E006 thumb-offer đòi --text1/--text2 (để kiểm số từ)', 'thiếu --text1/--text2' in msg, msg)

# ---------- R-FILE: tên file video trong kho = tiêu đề; R-DICH, A6 trước rclone ----------
import deliver  # noqa: E402
ep9 = mk('E973')
(ep9 / 'goi-dang' / 'metadata.md').write_text('| 1 | Apollo 11: Der Alarm, der fast alles stoppte? | 87 |\n', encoding='utf-8')
check('R-FILE deliver.title_of: tên file = tiêu đề chính, ":" thành " –", bỏ ký tự cấm',
      deliver.title_of(ep9) == 'Apollo 11 – Der Alarm, der fast alles stoppte', deliver.title_of(ep9))
body = inspect.getsource(deliver.deliver)
i_dich, i_met, i_rcl = body.find('ban_dich.problems'), body.find("'steps'"), body.find("'rclone', 'copyto'")
check('R-DICH/A6 deliver: kiểm bản dịch tiếng Việt và số đo tập TRƯỚC khi đẩy lên Drive', 0 < i_dich < i_rcl and 0 < i_met < i_rcl)

# ---------- luật cứng 8 / audit: so kịch bản với tập ở worktree/nhánh khác ----------
import script_check  # noqa: E402
other = SCR / 'wt2'
(other / 'episodes' / 'E004_x').mkdir(parents=True)
(other / 'episodes' / 'E004_x' / 'script.de.md').write_text('---\n[KAPITEL: A]\nDer Alarm war kein Defekt und der Rechner hat alles richtig gemacht.\n',
                                                            encoding='utf-8')
(other / 'episodes' / 'E990_thu').mkdir(parents=True)
(other / 'episodes' / 'E990_thu' / 'script.de.md').write_text('---\nx\n', encoding='utf-8')
o = script_check.other_scripts(mk('E974'), roots=[root, other], refs=False)
check('L8/audit script_check.other_scripts đọc tập ở worktree khác (E004), bỏ tập thử E9xx', 'E004' in o and 'E990' not in o, str(sorted(o)))
sim = script_check.similarity(mk('E975'), ['Der Alarm war kein Defekt und der Rechner hat alles richtig gemacht.'], others=o)
check('L8/audit câu dài trùng nguyên văn tập ở worktree khác bị bắt', sim and sim[0][0] == 'E004' and sim[0][2], str(sim))

# ---------- audit: xoay vòng khuôn tiêu đề / biến thể thumbnail (E004 + E005 cùng K3 lọt vì kiểm là tùy chọn) ----------
REG = """| Mã tập | Bộ áo | Khuôn | Bố cục | Có dấu \\| | Tiêu đề | Ngày đăng |
|---|---|---|---|---|---|---|
| E003 | raumzeugen | ngoài bảng (Sếp duyệt) | A hoặc B (dự kiến) | không | x |  |
| E004 | raumzeugen | K3 | C (C2c và P2c cùng giao kho) | không | x |  |
| E005 | raumzeugen | K3 | A | không | x |  |
| E006 | raumzeugen | K3 | B | không | x |  |
| E007 | raumzeugen | K4 | A/C | không | x |  |
| E008 | kanal2 | K4 | A | không | x |  |
"""
rows = sigs._pack_rows(REG)
check('ROT0 sigs._pack_rows đọc khuôn, biến thể (bỏ phần ngoặc), bộ áo',
      rows['E004']['bocuc'] == {'C'} and rows['E007']['bocuc'] == {'A', 'C'} and rows['E003']['khuon'].startswith('NGOÀI BẢNG'), str(rows))
e6, e7, e8 = mk('E006'), mk('E007'), mk('E008', skin='kanal2')
r6 = sigs.pack_rotation(e6, rows=rows)
check('ROT1 E006 dùng K3 sau E004/E005 K3: LỖI khuôn', any('khuôn K3' in e for e in r6), str(r6))
check('ROT2 E006 biến thể B sau E005 A: không lỗi biến thể', not any('biến thể' in e for e in r6), str(r6))
r7 = sigs.pack_rotation(e7, rows=rows)
check('ROT3 E007 K4 không lỗi khuôn; nhưng phương án biến thể A/C: không trùng B của E006', not r7, str(r7))
r7b = sigs.pack_rotation(e7, bocuc={'B', 'C'}, rows=rows)
check('ROT4 thumb-offer --bien B/C sau E006 B: LỖI biến thể', any('biến thể' in e for e in r7b), str(r7b))
rows_ex = sigs._pack_rows(REG.replace('| E007 | raumzeugen | K4 | A/C |', '| E007 | raumzeugen | K4 | B / C (ngoại lệ MrBeast: sản xuất song song E006) |'))
w_ex = []
check('ROT4b sổ đóng gói ghi (ngoại lệ ...) ở cột Bố cục cho qua trùng biến thể tập sản xuất song song kèm cảnh báo',
      not sigs.pack_rotation(e7, rows=rows_ex, warns=w_ex) and any('ngoại lệ' in x for x in w_ex), f'{w_ex}')
check('ROT5 bộ áo khác tính riêng (E008 kanal2 K4 không đụng E007 raumzeugen K4)', not sigs.pack_rotation(e8, rows=rows))
r9 = sigs.pack_rotation(mk('E009'), rows=rows)
check('ROT6 tập chưa ghi sổ đóng gói: LỖI (phải ghi trước qc-promise)', any('chưa có dòng' in e for e in r9), str(r9))
check('ROT7 tập trước E006 không kiểm (E005 giữ nguyên)', sigs.pack_rotation(mk('E005'), rows=rows) == [])
# MrBeast quyết 2026-12-08 (audit mục 6.6): xoay vòng theo thứ tự chốt tiêu đề (cột ngày chốt), thiếu ngày thì theo mã tập + cảnh báo
REG2 = """| Mã tập | Bộ áo | Khuôn | Bố cục | Có dấu \\| | Tiêu đề | Ngày chốt tiêu đề | Ngày đăng | CTR 48 giờ |
|---|---|---|---|---|---|---|---|---|
| E004 | raumzeugen | K1 | C | không | x | 2026-12-06 |  |  |
| E005 | raumzeugen | K2 | A | không | x | 2026-12-06 |  |  |
| E006 | raumzeugen | K5 | B | không | x | 2026-12-10 |  |  |
| E007 | raumzeugen | K6 | A | không | x | 2026-12-09 |  |  |
| E008 | raumzeugen | K7 | C | không | x | 2026-12-11 | 2026-12-20 |  |
| E009 | raumzeugen | K8 | B | không | x |  |  |  |
"""
rows2 = sigs._pack_rows(REG2)
check('ROT9 sổ đọc theo tên cột: ngày chốt, ngày đăng không lẫn cột',
      rows2['E006']['chot'] == '2026-12-10' and rows2['E009']['chot'] == '' and rows2['E008']['posted'] and not rows2['E007']['posted'], str(rows2))
o6 = [r['code'] for r in sigs.pack_order(rows2, 'E006', 'raumzeugen', [])]
o7 = [r['code'] for r in sigs.pack_order(rows2, 'E007', 'raumzeugen', [])]
check('ROT10 E007 chốt tiêu đề trước E006 → E006 so với E007 (tập ngay trước), E007 không so với E006',
      o6 == ['E004', 'E005', 'E007'] and o7 == ['E004', 'E005'], f'{o6} {o7}')
w = []
r6b = sigs.pack_rotation(mk('E006'), bocuc={'A'}, rows=rows2, warns=w)
check('ROT11 biến thể A của E006 trùng E007 (chốt trước) bị chặn; đủ ngày thì không cảnh báo', any('E007' in e for e in r6b) and not w, f'{r6b} {w}')
w9 = []
sigs.pack_rotation(mk('E009'), rows=rows2, warns=w9)
check('ROT12 thiếu ngày chốt: so theo mã tập + cảnh báo', w9 and 'E009' in w9[0], str(w9))
gr = src('gemini_run')
check('ROT8 gemini_run qc-promise và status signoff/thumb-offer gọi pack_rotation',
      "gate == 'promise'" in gr and 'pack_rotation(ep)' in gr and src('status').count('pack_rotation(') >= 2)

# ---------- POST: sửa sau giao kho (E005 LM-3) — tách bản cuối lại thành cache cảnh ----------
import subprocess  # noqa: E402
import render  # noqa: E402
epP = mk('E976')
FPSr = render.FPS
specs = [('s001', 1.0), ('s002', 0.7), ('s003', 1.3)]
chunks, f = [], 0
for sid, d in specs:
    n = round(d * FPSr)
    out = epP / 'build' / 'chunks' / f'{sid}__final_h{sid}.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    rz.ff('-f', 'lavfi', '-i', f'testsrc2=size=320x180:rate={FPSr}', '-frames:v', n, '-c:v', 'libx264', '-g', 15, '-bf', 2,
          '-pix_fmt', 'yuv420p', '-video_track_timescale', 15360, out)
    chunks.append({'id': sid, 'ch': 'ch01' if sid != 's003' else 'ch02', 'from': f, 'to': f + n - 1, 'out': str(out)})
    f += n
wav = epP / 'build' / 'master.wav'
rz.ff('-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000', '-t', f / FPSr + 0.05, wav)
final = epP / 'render' / 'final.mp4'
render.concat(chunks, wav, final, 0, f / FPSr)
rz.save_json(epP / 'qa' / 'final_chunks.json', {'fps': FPSr, 'final_sha': rz.file_sha(final, 16),
             'chunks': [{k: c[k] for k in ('id', 'ch', 'from', 'to')} | {'name': Path(c['out']).name} for c in chunks]})


def phash(p):  # md5 từng khung đã giải mã (gói đầu của bản ghép có thêm tham số luồng, nên so hình chứ không so byte gói)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-map', '0:v', '-f', 'framemd5', '-'], capture_output=True, text=True)
    return [l.rsplit(',', 1)[-1].strip() for l in r.stdout.splitlines() if l and not l.startswith('#')]


orig = {c['id']: phash(c['out']) for c in chunks}
for c in chunks:
    Path(c['out']).unlink()
chunks[2] = dict(chunks[2], out=str(Path(chunks[2]['out']).with_name('s003__final_hNEW.mp4')))  # cảnh s003 đã đổi băm (chương sửa)
done, skip = render.restore_chunks(epP, chunks)
check('POST1 render.restore_chunks: cảnh còn đúng băm được tách lại từ final.mp4, cảnh đổi băm để render',
      done == ['s001', 's002'] and skip == ['s003'], f'{done} {skip}')
check('POST2 đoạn tách lại cho đúng từng khung hình như đoạn cảnh gốc (tách -c copy, không mã hóa lại; bản cuối lệch đầu hình 0,067 s)',
      all(phash(chunks[i]['out']) == orig[sid] for i, sid in ((0, 's001'), (1, 's002'))))
check('POST3 render.py --final ghi qa/final_chunks.json (git giữ cùng nhánh tập, để sửa sau giao kho)', "ep / 'qa' / 'final_chunks.json'" in src('render')
      and "'name': Path(c['out']).name" in src('render'))
epQ = mk('E977')
(epQ / 'render').mkdir()
shutil.copy2(final, epQ / 'render' / 'final.mp4')
try:
    render.restore_chunks(epQ, chunks)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('POST4 tập giao trước audit (không có final_chunks.json): đòi --assume-unchanged, không tự đoán', 'assume-unchanged' in msg, msg)
# --assume-unchanged bị từ chối khi đã upgrade-core sau bản cuối ĐẠT (Fable 5.2 vòng 1)
import json  # noqa: E402
with open(epQ / 'qa' / 'gates.jsonl', 'w', encoding='utf-8') as fh:
    fh.write(json.dumps({'ts': '2026-12-07T10:00:00', 'gate': 'final', 'round': 1, 'verdict': 'ĐẠT', 'by': 'gemini-4-neon-high', 'in_sha': 'x'}) + '\n')
(epQ / 'qa' / 'upgrade_core.jsonl').write_text(json.dumps({'ts': '2026-12-07T11:00:00', 'kind': 'chan', 'from': 'a', 'to': 'b'}) + '\n', encoding='utf-8')
try:
    render.restore_chunks(epQ, chunks, assume={'ch01'})
    msg = ''
except SystemExit as e:
    msg = str(e)
check('POST4b --assume-unchanged bị từ chối khi đã upgrade-core sau bản cuối ĐẠT', 'upgrade-core' in msg, msg)

# ---------- POST: sửa đúng một câu giọng, giữ độ dài đoạn ----------
epV = mk('E978')
(epV / 'script.de.md').write_text('---\n[KAPITEL: Eins]\nDer Alarm kam sofort. Dann sprach Houston lange. Alles war gut.\n', encoding='utf-8')
vd = epV / 'voice'
rz.ff('-f', 'lavfi', '-i', 'sine=frequency=300:sample_rate=44100', '-ac', 2, '-t', 6.0, '-c:a', 'libmp3lame', '-b:a', '128k', vd / 'ch01_1.mp3')
old_txt = rz.tts_text('Der Alarm kam sofort. Dann sprach Houston lange. Alles war gut.', rz.load_lexicon())
W = [('Der', .1, .4), ('Alarm', .4, .9), ('kam', .9, 1.2), ('sofort.', 1.2, 1.8), ('Dann', 2.3, 2.6), ('sprach', 2.6, 3.0),
     ('Houston', 3.0, 3.5), ('lange.', 3.5, 4.0), ('Alles', 4.6, 4.9), ('war', 4.9, 5.1), ('gut.', 5.1, 5.6)]
rz.save_json(vd / 'ch01_1.json', {'hash': 'cu', 'text': old_txt, 'original': old_txt})
rz.save_json(vd / 'ch01_1.words.json', {'text': old_txt, 'words': [{'w': w, 's': a, 'e': b} for w, a, b in W]})
pl = voice.sentence_plan(old_txt, old_txt.replace('lange.', 'kurz.'), rz.load_json(vd / 'ch01_1.words.json')['words'], 6.0)
check('POST5 voice.sentence_plan: đúng câu 2, khoảng thay từ cuối "sofort." tới đầu "Alles"',
      pl['k'] == 1 and pl['a'] == 1.8 and pl['b'] == 4.6, str(pl))
t, p0 = voice.fit_sentence(3.0, 2.9, 0.5, 0.6)
check('POST6 voice.fit_sentence: câu dài hơn chỗ trống ≤ 6 % thì nói nhanh vừa đủ, giữ lặng mỗi bên ≥ 0,12 s',
      1.0 < t <= voice.TEMPO_MAX and abs(p0 - voice.PAD_MIN) < 1e-6, f'{t} {p0}')
try:
    voice.fit_sentence(2.0, 3.0, 0.3, 0.3)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('POST7 câu mới quá dài (cần nhanh > 6 %): dừng, không ghép', 'tối đa' in msg, msg)
try:
    voice.sentence_plan(old_txt, old_txt.replace('kam sofort', 'kam spät').replace('war gut', 'war schlecht'), W and
                        rz.load_json(vd / 'ch01_1.words.json')['words'], 6.0)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('POST8 đổi 2 câu trong đoạn: dừng, chỉ cho --redo cả đoạn', 'cần đúng 1' in msg, msg)
(epV / 'script.de.md').write_text('---\n[KAPITEL: Eins]\nDer Alarm kam sofort. Dann sprach Houston kurz. Alles war gut.\n', encoding='utf-8')
calls = []


def fake_tts(text, out, v):  # không gọi TTS thật (không tốn credit)
    calls.append(text)
    rz.ff('-f', 'lavfi', '-i', 'sine=frequency=500:sample_rate=44100', '-af', 'adelay=300,apad=pad_dur=0.3', '-t', 2.0,
          '-c:a', 'libmp3lame', out)  # câu 1,4 s kèm 0,3 s lặng hai đầu (máy phải cắt lặng)


def fake_align(files, vdir):
    for fp in files:
        rz.save_json(fp.with_name(fp.stem + '.words.json'), {'text': '', 'words': [{'w': 'x', 's': 0, 'e': 1}]})


voice.tts, voice.align = fake_tts, fake_align
voice.redo_sentence(epV, 'ch01_1')
meta = rz.load_json(vd / 'ch01_1.json')
check('POST9 voice --redo-sentence: TTS đúng một câu mới, độ dài đoạn giữ nguyên (±0,06 s), ghi sentence_redo, sao lưu bản cũ, căn lại',
      calls == [rz.tts_text('Dann sprach Houston kurz.', rz.load_lexicon())] and abs(rz.duration(vd / 'ch01_1.mp3') - 6.0) < 0.06 and meta.get('sentence_redo', {}).get('k') == 1
      and 'kurz' in meta['text'] and list((epV / 'build' / 'voice_before_redo').glob('*/ch01_1.mp3'))
      and (vd / 'ch01_1.words.json').exists() and 'thay câu 2' in (epV / 'log.md').read_text(), f'{calls} {meta}')
check('POST10 voice --check-only không kéo step lùi về 4a khi tập đã đi xa hơn (trong kho)', 'keep_step' in src('voice'))
check('POST11 voice.sentences không cắt sau ngày/viết tắt, vẫn cắt sau năm cuối câu (Fable 5.2 vòng 1)',
      voice.sentences('Am 20. Juli 1969 landet Eagle. Das ist z. B. ca. 7 Minuten. Zwanzigster Juli 1969. Die Fähre sinkt.')
      == ['Am 20. Juli 1969 landet Eagle.', 'Das ist z. B. ca. 7 Minuten.', 'Zwanzigster Juli 1969.', 'Die Fähre sinkt.']
      and voice.sentences('Die 3. Stufe zündete. Ca. 15 Tonnen. Ende 1969. Neu.') == ['Die 3. Stufe zündete.', 'Ca. 15 Tonnen.', 'Ende 1969.', 'Neu.'])
# câu đầu đoạn (a = 0): khe thay bắt đầu ở 0 s
rz.ff('-f', 'lavfi', '-i', 'sine=frequency=300:sample_rate=44100', '-ac', 2, '-t', 6.0, '-c:a', 'libmp3lame', '-b:a', '128k', vd / 'ch01_1.mp3')
rz.save_json(vd / 'ch01_1.json', {'hash': 'cu', 'text': old_txt, 'original': old_txt})
rz.save_json(vd / 'ch01_1.words.json', {'text': old_txt, 'words': [{'w': w, 's': a, 'e': b} for w, a, b in W]})
(epV / 'script.de.md').write_text('---\n[KAPITEL: Eins]\nDer Alarm kam spät. Dann sprach Houston lange. Alles war gut.\n', encoding='utf-8')
calls.clear()
try:
    voice.redo_sentence(epV, 'ch01_1')
    msg = ''
except SystemExit as e:
    msg = str(e)
meta = rz.load_json(vd / 'ch01_1.json')
check('POST12 --redo-sentence câu đầu đoạn: ghép được, độ dài giữ nguyên (±0,06 s)',
      not msg and len(calls) == 1 and abs(rz.duration(vd / 'ch01_1.mp3') - 6.0) < 0.06 and (meta.get('sentence_redo') or {}).get('k') == 0, f'{msg} {calls} {meta}')

# ---------- ERR: sổ lỗi trùng số giữa nhánh (E005 dòng 88) ----------
import errlog  # noqa: E402
import ledger_main  # noqa: E402
H = '| # | Ngày | Gặp ở | Lỗi | Chốt chặn | Trạng thái |\n|---|---|---|---|---|---|\n'
MAIN = H + '| 87 | d | E005 prune | x | y | mở |\n| 88 | d | E005 facts F22 (bản nguồn) | x | y | mở |\n'
EPB = H + '| 87 | d | E005 prune | x | y | đóng |\n| 88 | d | E005 sửa sau giao kho (cache) | x | y | mở |\n'
cl = errlog.clashes({'origin/main': MAIN, 'ep/E005-x': EPB})
check('ERR1 errlog.clashes bắt số 88 dùng cho 2 lỗi ở main và nhánh tập (dòng 87 đổi trạng thái không tính là trùng)',
      [c[0] for c in cl] == ['88'], str(cl))
out, ren = ledger_main.merge_errlog(EPB, MAIN, 'E005', taken={88})
check('ERR2 ledger_main.merge_errlog đánh số lại dòng của tập sang số trống (89), giữ dòng 88 của main',
      '| 89 | d | E005 sửa sau giao kho (cache)' in out and '| 88 | d | E005 facts F22' in out and ren and ren[0].startswith('88 → 89'), out)
out2, ren2 = ledger_main.merge_errlog(EPB, out, 'E005', taken={88, 89})
check('ERR3 chạy lại ledger_main không thêm trùng (lỗi đã có trên main ở số 89)', out2 == out and not ren2)
check('ERR4 sau khi main có 89, errlog.clashes coi số 88 của nhánh là đã giải', not errlog.clashes({'origin/main': out, 'ep/E005-x': EPB}))
check('ERR5 errlog.next_num tính cả số các nhánh đang giữ', errlog.next_num({'origin/main': MAIN, 'ep/E006': H + '| 95 | d | E006 a | x | y | mở |\n'}) == 96)
check('ERR6 doctor.py --strict chặn khi sổ lỗi trùng số', 'errlog.clashes' in src('doctor') and 'or ec' in src('doctor'))
# Fable 5.2 vòng 1: khóa = cột 3 + cột 4 (nhiều lỗi cùng "Gặp ở")
M7 = H + '| 89 | d | E005 sửa | cache | y | đóng |\n| 90 | d | E006 dựng | lỗi A | y | mở |\n'
E7 = H + '| 90 | d | E007 dựng | lỗi B | y | mở |\n| 91 | d | E007 dựng | lỗi C | y | mở |\n'
check('ERR7 nhánh có 90, 91 cùng "Gặp ở" khác lỗi: số 90 trùng với main vẫn bị bắt', [c[0] for c in errlog.clashes({'origin/main': M7, 'ep/E007': E7})] == ['90'])
W1, W2 = H + '| 90 | d | E008 dựng | lỗi X | y | mở |\n', H + '| 90 | d | E008 dựng | lỗi Y | y | mở |\n'
check('ERR8 hai worktree cùng số 90, cùng "Gặp ở", khác lỗi: bị bắt', [c[0] for c in errlog.clashes({'worktree a': W1, 'worktree b': W2})] == ['90'])
EP6 = H + '| 90 | d | E006 dựng ch02 | lỗi P | y | mở |\n| 91 | d | E006 dựng ch02 | lỗi Q | y | mở |\n| 92 | d | E005 sửa | khác | y | mở |\n'
out9, _ = ledger_main.merge_errlog(EP6, H + '| 89 | d | E005 sửa | cache | y | đóng |\n', 'E006', taken={90, 91, 92})
check('ERR9 ledger_main: hai lỗi cùng "Gặp ở" và lỗi cùng "Gặp ở" với dòng main đều lên main (không mất dòng)',
      all(x in out9 for x in ('| 90 | d | E006 dựng ch02 | lỗi P', '| 91 | d | E006 dựng ch02 | lỗi Q', '| 92 | d | E005 sửa | khác')), out9)

# ---------- thêm: dòng sổ lỗi máy chặn nhưng chưa có test (audit trước E006) ----------
import gemini_run  # noqa: E402
epF = mk('E979')
(epF / 'render').mkdir()
(epF / 'render' / 'final.mp4').write_bytes(b'ban-moi')
(epF / 'qa' / 'review').mkdir(parents=True)
rz.save_json(epF / 'qa' / 'review' / 'parts.json', {'final_sha': 'ban-cu'})
try:
    gemini_run.stage_media(epF, 'final', SCR / 'run', None)
    msg = ''
except SystemExit as e:
    msg = str(e)
check('L26 qc-final từ chối 3 đoạn 480p cắt từ bản cuối cũ (parts.json lệch final.mp4)', 'không khớp' in msg, msg)
pl_src = src('plan_lint')
import plan_lint as _PL  # noqa: E402
def _ot(code, o, foot=None):
    E_, W_ = [], []
    _PL.oton_checks(Path(f'{code}_x'), {'o1': o}, foot or {}, E_, W_)
    return E_, W_
_e6, _ = _ot('E006', {'src': 'F1', 'sub': 'Go.'})
_e5, _w5 = _ot('E005', {'src': 'F1', 'sub': 'Go.'})
check('L1 plan_lint.oton_checks: tiếng gốc chưa speaker_checked là LỖI từ E006, cảnh báo ở E005',
      any('speaker_checked' in e for e in _e6) and not _e5 and any('speaker_checked' in w for w in _w5), f'{_e6} {_e5} {_w5}')
vsrc = src('voice').split('def main')[1]
check('L21 voice.py không tạo giọng khi cổng kịch bản chưa ĐẠT ở bản hiện tại; render.py đòi plan-lint ĐẠT',
      "sigs.state(ep, 'script')" in vsrc and 'chưa được tạo giọng' in vsrc and "sigs.state(ep, 'plan-lint')" in src('render'))
check('L27 render.concat: không edit list (khuyến nghị YouTube) và bù khung đầu bằng adelay cho tiếng',
      "'-use_editlist', 0" in src('render') and 'adelay=' in src('render'))
check('L46 voice.py chặn tạo giọng cả tập khi còn tên lạ chưa nghe đạt (từ audition_from)',
      'names.pending(ep)' in vsrc and 'còn {len(left)} tên chưa nghe đạt' in vsrc and voice.audition_required(mk('E006')))

# ---------- doctor: nhắc script không có file; thư mục thử sót; hook 8-12 ứng viên ----------
import doctor  # noqa: E402
(root / 'core' / 'scripts').mkdir(parents=True, exist_ok=True)
(root / 'core' / 'scripts' / 'timeline.py').write_text('# x\n')
(root / 'AGENTS.md').write_text('chạy timeline.py rồi build_episode.py\n')
_core = rz.CORE
rz.CORE = root / 'core'
sr = doctor.script_refs()
rz.CORE = _core
check('DOC1 doctor.script_refs bắt tên script không có file (render.py từng nhắc build_episode.py), không bắt script có thật',
      len(sr) == 1 and 'build_episode.py' in sr[0], str(sr))
check('DOC2 doctor --strict chặn cả nhắc script không có file và tên dùng mà không định nghĩa',
      re.search(r'if a\.strict and \([^)]*\bsr\b[^)]*\bun\b[^)]*\)', src('doctor')) is not None)
check('HOOK gpt_review hook: từ v4.from (DE: E006) đúng 8-12 ứng viên (luật mục 2.9; trước máy cho 3-14)',
      '(8, 12) if v4_from <= rz.ep_num(ep) < 900' in src('gpt_review') or '(8, 12) if 6 <= rz.ep_num(ep) < 900' in src('gpt_review'))

# ---------- canh giữ mã chặn (dòng sổ lỗi cơ học trước chưa có test; kiểm mã chặn còn nằm đúng chỗ) ----------
pa, mxs, cs = src('prep_assets'), src('mix_audio'), src('contact_sheet')
check('L2 prep_assets lọc khung đen + đứng hình (blackdetect, freezedetect) vào qa/asset_flags.md',
      'blackdetect=' in pa and 'freezedetect=' in pa and 'asset_flags.md' in pa)
check('L3/L4 mix_audio: nhạc dưới giọng theo music_under_voice_db, không quá -12 dB; nhạc chỉ nâng khi giọng nghỉ',
      float(rz.CFG['audio']['music_under_voice_db']) <= -12 and 'speaking' in mxs and "music_gap_boost_db" in mxs)
_sc = [{'id': 's1', 'start': 0.0, 'end': 11.0, 'kind': 'clip'}, {'id': 's2', 'start': 11.0, 'end': 30.0, 'kind': 'clip'}]
_epi = {'scenes': _sc, 'cards': [], 'otons': [], 'quotes': [], 'chapters': [{'id': 'ch01', 'title': 'Abstieg', 'start': 9.5, 'titleDur': 3.2}],
        'duration': 40.0, 'endscreen': {'start': 30.0}}
_E12, _W12, _E12b, _W12b = [], [], [], []
_PL.card_checks(_epi, {'sources_start': 30.0, 'segs': {}}, 10.0, _E12, _W12, strict=True)
_PL.card_checks(_epi, {'sources_start': 30.0, 'segs': {}}, 10.0, _E12b, _W12b, strict=False)
check('L12 plan_lint.card_checks: tên chương vắt qua điểm cắt là LỖI từ E006 (strict), cảnh báo ở tập cũ',
      any('vắt qua điểm cắt' in e for e in _E12) and any('vắt qua điểm cắt' in w for w in _W12b) and not any('vắt qua' in e for e in _E12b))
check('L20 render.py từ chối clip trên đĩa cũ hơn kế hoạch cắt (cuts.json spec)', 'clip trên đĩa cũ hơn kế hoạch' in src('render'))
check('L23 render.py: cổng ảnh ghép theo từng cảnh (sheet_gate), không trượt cả lượt', 'def sheet_gate(ep, ids)' in src('render'))
check('L24/L28 chunk băm theo mốc tương đối của cảnh (rel(s, f0)), sửa một từ không render lại phía sau',
      'rz.sha(rel(s, f0), rel(over, f0)' in src('render'))
check('L54 logo chỉ vào băm tên file cache, không vào chữ ký cổng chương (sig)',
      "h = rz.sha(sig, code_full, logo_local(lg, a, b, f0)) if lg else sig" in src('render'))
# L56 (hành vi, Fable 5.2 vòng 1): ảnh ghép vẽ chú thích / thẻ thông tin / thanh chương như bản render
epC = mk('E979')
rz.save_json(epC / 'build' / 'episode.json', {'chapters': [{'id': 'ch01', 'num': 1, 'title': 'X', 'start': 0.0, 'bar': {'left': '20:05 UTC', 'right': '20:17 UTC'}, 'end': 30.0}]})
def _ink(im, box):
    return sum(1 for x in range(box[0], box[2]) for y in range(box[1], box[3]) if sum(im.getpixel((x, y))) > 200)
TW_, TH_ = contact_sheet.TW, contact_sheet.TH
plain = contact_sheet.grab(epC, {'id': 's1', 'kind': 'black', 'start': 40.0, 'end': 44.0}, 3)[0]
capd = contact_sheet.grab(epC, {'id': 's1', 'kind': 'black', 'start': 40.0, 'end': 44.0, 'caption': 'Kontrollraum Houston'}, 3)[0]
icd = contact_sheet.grab(epC, {'id': 's1', 'kind': 'black', 'start': 40.0, 'end': 44.0, 'infocard': {'type': 'craft', 'text': 'Eagle · 15 Tonnen', 'start': 40.0, 'dur': 3.5}}, 3)[0]
bard = contact_sheet.grab(epC, {'id': 's1', 'ch': 'ch01', 'kind': 'black', 'start': 5.0, 'end': 9.0}, 3)[0]
low = (0, TH_ - 26, TW_ // 2, TH_ - 8)
check('L56 ảnh ghép vẽ chú thích và thẻ thông tin góc dưới trái, thanh chương mép dưới (như bản render)',
      _ink(plain, low) == 0 and _ink(capd, low) > 20 and _ink(icd, low) > 20 and _ink(bard, (0, TH_ - 6, TW_, TH_)) > 20,
      f'{_ink(plain, low)} {_ink(capd, low)} {_ink(icd, low)} {_ink(bard, (0, TH_ - 6, TW_, TH_))}')

check('R-AI nhãn trên hình: "Symbolbild", "KI-Illustration", "NASA-Visualisierung" bị bắt (nhãn giải thích loại hình); "Houston, 1969" thì không',
      all(plan_lint.TYPE_WORD.search(t) for t in ('Symbolbild', 'KI-Illustration', 'NASA-Visualisierung'))
      and not plan_lint.TYPE_WORD.search('Mission Control, Houston · 1969'))
_eo, _ = _ot('E006', {'src': 'F1', 'sub': ' ', 'speaker_checked': True})
_ed, _ = _ot('E006', {'src': 'F1', 'sub': 'x', 'speaker_checked': True}, {'F1': {'death_audio': True}})
check('R-OTON plan_lint.oton_checks: tiếng gốc thiếu phụ đề tiếng Đức là LỖI; băng tử nạn là LỖI',
      any('thiếu phụ đề' in e for e in _eo) and any('tử nạn' in e for e in _ed), f'{_eo} {_ed}')
check('R-AI2 script_check bắt câu báo giọng/ảnh AI trong lời đọc (DISCLOSE_VOICE, DISCLOSE_AI)', 'DISCLOSE_AI' in src('script_check')
      and re.search(script_check.DISCLOSE_AI, 'Dieses Bild ist eine KI-Illustration'))

# ---------- tập thử E9xx chỉ là tập thử ----------
check('audit rz.probe: E990 có probe: true là tập thử; E005 ghi nhầm probe: true vẫn không',
      rz.probe(mk('E990', probe=True)) and not rz.probe(mk('E005', probe=True)) and not rz.probe(mk('E991')))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
if not BAD and len(sys.argv) < 2:  # thư mục thử tự tạo: ĐẠT thì dọn (audit trước E006: test để lại ~4 GB thư mục tạm)
    shutil.rmtree(SCR, ignore_errors=True)
sys.exit(1 if BAD else 0)
