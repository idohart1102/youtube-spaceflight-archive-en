"""Dò viền đen cả khi khung ≥ 1,7 (sổ lỗi 76; E003 sổ lỗi 73: phim 4:3 đóng trong khung 16:9 lọt 2 dải đen dọc).

  .venv/bin/python core/tests/test_crop_wide.py [<thư mục thử>]

Video tổng hợp bằng ffmpeg trong thư mục thử (không đụng episodes/ thật). Ca:
 (1) 4:3 đóng trong 16:9 (pillarbox 1920x1080, hình 1440 giữa) → cắt đúng 2 dải dọc; cả bản 1280x720 (SVS);
 (2) letterbox (hình 1920x800 giữa khung 1080) → cắt 2 dải ngang;
 (3) nền vũ trụ đen 16:9 có vật thể sáng chạy ngang (kiểu mô phỏng SVS) → KHÔNG cắt; vật thể đứng giữa nền đen → KHÔNG cắt;
 (4) 16:9 kín khung → không cắt; phim 4:3 thường (640x480) → hành vi cũ, không cắt nhầm;
 (5) crop tay / no_crop trong footage.yaml thắng dò máy (source_crop không gọi dò);
 (6) dò theo đoạn cảnh (span) cũng bắt pillarbox; (8) sổ lỗi 82: phim tối 4:3 trong 854x480 (F05 E004, thật + tổng hợp),
 640x480, 720x576, 1440x1080, dải xám đậm có nhiễu và logo, cảnh đêm không cắt; (7) main(): cache crops.json cũ lưu "không cắt" cho nguồn rộng được dò lại.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-cropwide-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import prep_assets as pa  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


SCR.mkdir(parents=True, exist_ok=True)


def mk(name, *args):
    p = SCR / f'{name}.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *args, '-t', '12', '-pix_fmt', 'yuv420p', '-r', '25', str(p)],
                   check=True)
    return p


def near(crop, w, h, x, y, tol=8):
    try:
        a = [int(v) for v in crop.split(':')]
    except ValueError:
        return False
    return all(abs(p - q) <= tol for p, q in zip(a, (w, h, x, y)))


pill = mk('pillar', '-f', 'lavfi', '-i', 'testsrc2=s=1440x1080:d=12', '-vf', 'pad=1920:1080:240:0:black')
pill7 = mk('pillar720', '-f', 'lavfi', '-i', 'testsrc2=s=960x720:d=12', '-vf', 'pad=1280:720:160:0:black')
lett = mk('letter', '-f', 'lavfi', '-i', 'testsrc2=s=1920x800:d=12', '-vf', 'pad=1920:1080:0:140:black')
space = mk('space', '-f', 'lavfi', '-i', 'color=c=black:s=1920x1080:d=12', '-f', 'lavfi', '-i', 'testsrc2=s=260x260:d=12',
           '-filter_complex', "[0][1]overlay=x='60+t*130':y='300+t*20'")
planet = mk('planet', '-f', 'lavfi', '-i', 'color=c=black:s=1920x1080:d=12', '-f', 'lavfi', '-i', 'testsrc2=s=500x500:d=12',
            '-filter_complex', '[0][1]overlay=x=710:y=290')
full = mk('full', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:d=12')
old43 = mk('old43', '-f', 'lavfi', '-i', 'testsrc2=s=640x480:d=12')

c = pa.cropdetect(pill, 6.0)
check('1 pillarbox 4:3 trong 1920x1080 → cắt 2 dải dọc (1440:1080:240:0)', near(c, 1440, 1080, 240, 0), c)
c = pa.cropdetect(pill7, 6.0)
check('1b pillarbox trong 1280x720 (bản SVS) → 960:720:160:0', near(c, 960, 720, 160, 0), c)
c = pa.cropdetect(lett, 6.0)
check('2 letterbox 1920x800 trong 1080 → 1920:800:0:140', near(c, 1920, 800, 0, 140), c)
c = pa.cropdetect(space, 6.0)
check('3 nền vũ trụ đen, vật thể chạy ngang → không cắt', c == pa.FULL, c)
c = pa.cropdetect(planet, 6.0)
check('3b vật thể đứng giữa nền đen (hụt cả hai chiều) → không cắt', c == pa.FULL, c)
c = pa.cropdetect(full, 6.0)
check('4 16:9 kín khung → không cắt (hoặc khung đủ)', c == pa.FULL or near(c, 1920, 1080, 0, 0), c)
c = pa.cropdetect(old43, 6.0)
check('4b phim 4:3 thường 640x480 → không cắt nhầm', c == pa.FULL or near(c, 640, 480, 0, 0), c)

# (8) sổ lỗi 82: mọi cỡ khung, phim tối, dải xám đậm có nhiễu + logo nhỏ; cảnh tối thật không bị cắt
DARK = 'eq=brightness=-0.32:contrast=0.7'   # hình tối kiểu phim JSC (độ sáng giữa thấp, ngưỡng 60 cũ ăn vào hình)
f05s = mk('f05syn', '-f', 'lavfi', '-i', 'testsrc2=s=640x480:d=12', '-vf', f'{DARK},pad=854:480:107:0:0x070707,setsar=1280/1281')
s640 = mk('lb640', '-f', 'lavfi', '-i', 'testsrc2=s=640x360:d=12', '-vf', 'pad=640:480:0:60:black')
s576 = mk('pb720', '-f', 'lavfi', '-i', 'testsrc2=s=540x576:d=12', '-vf', 'pad=720:576:90:0:black,setsar=16/11')
s1440 = mk('pb1440', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1080:d=12', '-vf', 'pad=1440:1080:180:0:black,setsar=4/3')
gray = mk('gray', '-f', 'lavfi', '-i', 'testsrc2=s=1440x1080:d=12', '-vf',
          'pad=1920:1080:240:0:0x303030,noise=alls=10:allf=t,drawbox=x=40:y=60:w=120:h=60:color=white:t=fill')
night = mk('night', '-f', 'lavfi', '-i', 'color=c=0x050505:s=854x480:d=12', '-f', 'lavfi', '-i', 'testsrc2=s=200x480:d=12',
           '-filter_complex', "[0][1]overlay=x='40+t*45':y=0,noise=alls=4:allf=t")
c = pa.cropdetect(f05s, 6.0)
check('8a phim tối 4:3 trong 854x480 (ca F05 tổng hợp) → 640:480:108:0 (±8)', near(c, 640, 480, 107, 0), c)
c = pa.cropdetect(s640, 6.0)
check('8b letterbox 16:9 trong 640x480 → 640:360:0:60', near(c, 640, 360, 0, 60), c)
c = pa.cropdetect(s576, 6.0)
check('8c pillarbox trong 720x576 (SAR 16:11) → 540:576:90:0', near(c, 540, 576, 90, 0), c)
c = pa.cropdetect(s1440, 6.0)
check('8d pillarbox trong 1440x1080 anamorphic → 1080:1080:180:0', near(c, 1080, 1080, 180, 0), c)
c = pa.cropdetect(gray, 6.0)
check('8e dải xám đậm 0x30 có nhiễu + logo nhỏ trong dải → 1440:1080:240:0', near(c, 1440, 1080, 240, 0), c)
c = pa.cropdetect(night, 6.0)
check('8f cảnh đêm 854x480, vật thể cao hết khung chạy ngang → không cắt', c == pa.FULL, c)
c = pa.cropdetect(f05s, 4.0, span=(3.0, 5.0))
check('8g dò theo đoạn cảnh ngắn (2 s) trên phim tối 854x480 → bắt pillarbox', near(c, 640, 480, 107, 0), c)
F05 = Path(os.environ.get('RZ_F05') or (REPO.parent / 'tuna' / 'episodes' / 'E004_skylab4-weihnachten' / 'media' / 'raw'
                                         / 'F05-B-Roll-Skylab-NASA-JSC.mp4'))
if F05.exists():  # file thật của E004 (chỉ đọc); máy không có thì bỏ qua
    c = pa.cropdetect(F05, rz.duration(F05) / 2)
    m = [int(v) for v in c.split(':')] if c != pa.FULL else [854, 480, 0, 0]
    check('8h F05 thật (E004, 854x480, hình x 104-750) → cắt 2 dải dọc, giữ đủ cao',
          100 <= m[2] <= 110 and 744 <= m[2] + m[0] <= 756 and m[1] == 480, c)
else:
    print('BỎ QUA 8h: không có F05 thật (đặt RZ_F05=<đường dẫn>)')

called = []
orig = pa.cropdetect
pa.cropdetect = lambda *a, **k: called.append(a) or '1:1:0:0'
r1 = pa.source_crop({'crop': '1400:1080:260:0'}, pill, 6.0)
r2 = pa.source_crop({'no_crop': True, 'crop': '1:1:0:0'}, pill, 6.0)
pa.cropdetect = orig
check('5 crop tay trong footage.yaml thắng dò máy, no_crop thắng tất cả; không gọi dò', r1 == '1400:1080:260:0' and r2 == pa.FULL
      and not called, f'{r1} {r2} {called}')

c = pa.cropdetect(pill, 4.0, span=(3.0, 8.0))
check('6 dò theo đoạn cảnh (span 3-8 s) cũng bắt pillarbox', near(c, 1440, 1080, 240, 0), c)

# (7) main() trên tập giả: crops.json cũ lưu "không cắt" cho nguồn rộng (bản core trước) → dò lại một lần, clip ra không còn dải đen
shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
rz.ROOT = root
rz.EPISODES = root / 'episodes'
ep = rz.EPISODES / 'E909_test'
for sub in ('media', 'qa', 'build/public/clips'):
    (ep / sub).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep / 'status.yaml', {'episode': 'E909', 'step': '4c'})
(ep / 'log.md').write_text('')
shutil.copy(pill, ep / 'media' / 'F01.mp4')
shutil.copy(pill, ep / 'media' / 'F02.mp4')
rz.save_yaml(ep / 'footage.yaml', {'F01': {'file': 'media/F01.mp4', 'year': 1993},
                                   'F02': {'file': 'media/F02.mp4', 'year': 1993, 'crop': '1300:1080:310:0'}})
rz.save_json(ep / 'build' / 'cuts.json', [{'id': 's001', 'src': 'F01', 'in': 3.0, 'dur': 3.0, 'speed': 1.0},
                                          {'id': 's002', 'src': 'F02', 'in': 3.0, 'dur': 3.0, 'speed': 1.0}])
rz.save_json(ep / 'build' / 'episode.json', {'scenes': [{'id': 's001', 'kind': 'clip', 'src': 'clips/s001.mp4', 'start': 0, 'end': 3},
                                                        {'id': 's002', 'kind': 'clip', 'src': 'clips/s002.mp4', 'start': 3, 'end': 6}]})
rz.save_json(ep / 'build' / 'crops.json', {'F01@None': 'iw:ih:0:0', 'F01@cut3.00': 'iw:ih:0:0',
                                           'F02@None': 'iw:ih:0:0', 'F02@cut3.00': 'iw:ih:0:0',
                                           '_rechecked_v76': ['F01@None', 'F01@cut3.00']})
import sigs  # noqa: E402
sigs.state = lambda ep, gate: (True, '')  # lớp chặn 1 coi như ĐẠT (không phải đối tượng thử)
argv = sys.argv
sys.argv = ['prep_assets.py', 'E909', '--jobs', '1']
try:
    pa.main()
except SystemExit as e:
    print('prep_assets thoát:', e)
sys.argv = argv
cr = rz.load_json(ep / 'build' / 'crops.json')
check('7 cache cũ "không cắt" của nguồn rộng được dò lại: F01 cắt pillarbox', near(cr.get('F01@None', ''), 1440, 1080, 240, 0), str(cr))
check('7b F02 khai crop tay: dùng đúng crop tay, không theo bản dò cũ theo đoạn', cr.get('F02@None') == '1300:1080:310:0', str(cr))
out = ep / 'build' / 'public' / 'clips' / 's001.mp4'
if out.exists():
    r = subprocess.run(['ffmpeg', '-nostdin', '-ss', '1', '-i', str(out), '-t', '1', '-vf', 'cropdetect=24:2:0', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    last = [l.split('crop=')[-1].strip() for l in r.splitlines() if 'crop=' in l][-1:]
    check('7c clip s001 ra kín 1920x1080, không còn dải đen dọc', bool(last) and near(last[0], 1920, 1080, 0, 0, tol=16), str(last))
else:
    check('7c clip s001 được cắt', False, 'không có file')
sys.argv = ['prep_assets.py', 'E909', '--jobs', '1']
calls = []
pa.cropdetect = lambda *a, **k: calls.append(a) or pa.FULL
try:
    pa.main()
except SystemExit:
    pass
pa.cropdetect = orig
sys.argv = argv
check('7d chạy lại: không dò lại (cache đã đánh dấu)', not calls, str(calls))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
