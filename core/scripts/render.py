"""Render hình theo cảnh có cache, ghép chương để kiểm, ghép bản cuối từ cache (bộ máy bản 4, lớp chặn 3 và 4).

  .venv/bin/python core/scripts/render.py E001 --chapter ch03     # render cảnh của chương (thiếu/đổi) → qa/chapters/ch03.mp4 (720p, có tiếng)
  .venv/bin/python core/scripts/render.py E001 --chapters         # mọi chương
  .venv/bin/python core/scripts/render.py E001 --final            # ghép bản cuối từ cache + master.wav → render/final.mp4, kiểm chuẩn,
                                                                  # cắt 3 đoạn 480p cho Neon High (qa/review/part_N.mp4 + .mp3)
  .venv/bin/python core/scripts/render.py E001 --draft --chapter ch01   # nháp nửa độ phân giải, bỏ cổng ảnh ghép (chỉ để xem thử)
  thêm --force s012,s013 để render lại cảnh dù băm không đổi
  .venv/bin/python core/scripts/render.py E005 --restore-chunks   # SỬA SAU GIAO KHO: lấy lại cache cảnh từ render/final.mp4 (tải từ
                                                                  # Drive nếu máy đã dọn) cho mọi cảnh còn đúng băm, rồi chỉ render chương sửa

Sửa sau giao kho (sổ lỗi E005 "LM-3", audit trước E006): deliver.py xóa build/chunks lúc giao, nhưng bản cuối là các đoạn cảnh ghép
bằng -c copy (đầu mỗi cảnh là khung khóa), nên tách lại theo mốc khung là được đúng từng đoạn, không mã hóa lại, không tốn thêm ổ khi
chưa sửa. render --final ghi qa/final_chunks.json (id, khung, tên băm); --restore-chunks chỉ khôi phục cảnh có tên băm hiện tại
trùng tên lúc ghép bản cuối, kiểm số khung từng đoạn; cảnh đã đổi thì để render như thường.

- Mỗi cảnh = một đoạn mp4 không tiếng ở build/chunks/<id>__<mode>_<băm>.mp4. Băm gồm: dữ liệu cảnh, lớp phủ chồng lên
  cảnh (tên chương, thẻ, phụ đề tiếng gốc, lời trích, màn nguồn), băm file clip/ảnh, code core/remotion/src, bộ áo, thông số.
  Băm không đổi thì dùng lại: sửa một cảnh chỉ render lại cảnh đó, không bao giờ render lại cả tập.
- Cổng ảnh ghép (bản thật): cảnh phải có trong qa/sheet_ok.json với đúng h0 hiện tại, và có bản ghi GPT tương ứng trong
  qa/gpt_review.jsonl, hoặc có dòng ngoại lệ của Opus trong qa/asset_override.md.
- Âm thanh: build/audio/master.wav (mix_audio.py), trộn liền cả tập; chương lấy đúng lát cắt của bản này.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import rz

REM = rz.CORE / 'remotion'
FPS = rz.CFG['render']['fps']
AAC = 'aac'  # AAC-LC của ffmpeg đạt 384 kbps stereo theo khuyến nghị YouTube (aac_at của Apple bị trần 320 kbps)


LOGO_TAG = b'[logo]'
# Lớp chọn bật (luật sa bàn, MrBeast giao 2026-12-06): dòng mang dấu [optin] và file có dòng đầu mang [optin:file] chỉ vẽ khi dữ liệu
# của nó có mặt (episode.json `unify`, cảnh `unify`, `illus.under`). Chúng không vào băm bộ mẫu chung (code_sha), nên cảnh đã
# render/đã ĐẠT của tập không dùng lớp này giữ nguyên băm; cảnh dùng lớp này thì băm thêm optin_sha() (uses_optin).
# Luật viết: dòng [optin] khi thiếu dữ liệu phải không đổi một điểm ảnh nào (chỉ thêm phần tử null hoặc khai báo kiểu).
OPTIN_TAG = b'[optin]'
OPTIN_FILE = b'[optin:file]'


def _src_files():
    files = sorted(f for f in (REM / 'src').rglob('*') if f.is_file())
    return files + [REM / 'render_chunks.mjs'] + sorted((REM / 'public' / 'fonts').glob('*'))


def strip_optin(name: str, b: bytes) -> bytes:
    """Bỏ phần chọn bật khỏi nội dung một file bộ mẫu (dùng chung cho render.code_sha và sigs.code_sha_at)."""
    if not name.endswith(('.ts', '.tsx')):
        return b
    if OPTIN_FILE in b.split(b'\n', 1)[0]:
        return b''
    if OPTIN_TAG in b:
        b = b''.join(l for l in b.splitlines(keepends=True) if OPTIN_TAG not in l)
    return b


def _skin_logo_bytes(skin: str = '') -> list[bytes]:
    """Chỉ băm đúng file logo của bộ áo đang dùng (Profile Contract mục 11), đọc từ profile/brand/ trước rồi public/brand/."""
    import contact_sheet  # noqa: PLC0415
    sk = skin or rz.default_skin()
    cfg = contact_sheet.skin_logo(sk)
    if not cfg or not cfg.get('src'):
        return []
    rel = str(cfg['src'])
    sub = rel[len('brand/'):] if rel.startswith('brand/') else rel
    for cand in (rz.brand_dir() / sub, REM / 'public' / rel):
        if cand.is_file():
            return [cand.read_bytes()]
    return []


def code_sha(neutral=False, skin: str = ''):
    """Băm code bộ mẫu. neutral=True: bỏ lớp logo góc (components/LogoBug.tsx và mọi dòng mang dấu [logo]) và ảnh
    brand, để chữ ký cổng chương (sigs.chapter_sig) không đổi khi chỉ thêm/sửa lớp logo (sổ lỗi 54, MrBeast duyệt
    2026-12-06). Băm cache cảnh luôn dùng bản đủ, nhưng chỉ băm đúng logo của skin đang dùng. Cả hai bản bỏ [optin]."""
    files = _src_files()
    if not neutral:
        return rz.sha(*[strip_optin(f.name, f.read_bytes()) for f in files], *_skin_logo_bytes(skin))
    out = []
    for f in files:
        if f.name == 'LogoBug.tsx':
            continue
        b = strip_optin(f.name, f.read_bytes())
        if f.suffix in ('.ts', '.tsx') and LOGO_TAG in b:
            b = b''.join(l for l in b.splitlines(keepends=True) if LOGO_TAG not in l)
        out.append(b)
    return rz.sha(*out)


def optin_sha():
    """Băm riêng phần chọn bật (dòng [optin], file [optin:file]) của bộ mẫu."""
    out = []
    for f in _src_files():
        if f.suffix not in ('.ts', '.tsx'):
            continue
        b = f.read_bytes()
        if OPTIN_FILE in b.split(b'\n', 1)[0]:
            out.append(b)
        elif OPTIN_TAG in b:
            out.append(b''.join(l for l in b.splitlines(keepends=True) if OPTIN_TAG in l))
    return rz.sha(*out)


def uses_optin(epi: dict, s: dict) -> bool:
    """Cảnh có dùng lớp chọn bật: lớp phủ đồng bộ, lớp PNG nền dưới SVG, cards59, hoặc skin ngoài mặc định (skins.extra.ts)."""
    sk = epi.get('skin') or ''
    extra_skin = bool(sk and sk != 'raumzeugen')
    return bool(epi.get('cards59') or extra_skin or (epi.get('unify') and s.get('kind') in ('illus', 'sabaan'))
                or 'unify' in s or (s.get('illus') or {}).get('under'))


def link_brand(ep):
    """Nối tắt thư mục brand (profile/brand/ của kênh nếu có, ngược lại core/remotion/public/brand) vào build/public/brand."""
    p = ep / 'build' / 'public' / 'brand'
    target = rz.brand_dir()
    if p.is_symlink() and p.resolve() != target.resolve():
        p.unlink()
    if not p.exists() and not p.is_symlink():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.symlink_to(target)


def logo_local(lg, a, b, f0):
    """Phần kế hoạch logo ảnh hưởng tới cảnh [a, b) (kể cả 1 giây mờ vào/ra hai bên), quy về khung tương đối."""
    if not lg:
        return None
    w0, w1 = a - 1, b + 1
    pt = lambda x: round(x * FPS) - f0 if w0 <= x <= w1 else ('<' if x < w0 else '>')  # noqa: E731
    return [pt(lg['start']), pt(lg['end']), [[pt(x), pt(y)] for x, y in lg['hide'] if x <= w1 and y >= w0],
            [[pt(x), pt(y)] for x, y in lg.get('boost', []) if x <= w1 and y >= w0]]


def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


TIME_KEYS = {'start', 'end', 'at', 'from', 'to'}


def rel(x, f0):
    """Quy mọi mốc giây tuyệt đối về mốc tương đối với khung đầu của cảnh (băm cache không đổi khi cả cảnh chỉ dời
    thời gian, vd sửa một đoạn giọng ở đầu tập). Khung render ra giống hệt vì bộ mẫu chỉ dùng khoảng cách tới mốc."""
    if isinstance(x, dict):  # mốc → số khung nguyên tương đối (timeline.py đã đưa mọi mốc về lưới khung)
        return {k: (round(v * FPS) - f0 if k in TIME_KEYS and isinstance(v, (int, float)) else rel(v, f0)) for k, v in x.items()}
    if isinstance(x, list):
        return [rel(v, f0) for v in x]
    return x


def plan_chunks(ep, epi, mode, code=None):
    """code: mã băm bộ mẫu (neutral) thay cho bản hiện tại; chỉ sigs.chapter_carry dùng để tính lại chữ ký chương với mã cũ."""
    pub = ep / 'build' / 'public'
    code = code or code_sha(neutral=True)
    code_full = code_sha(skin=(epi or {}).get('skin') or rz.default_skin())
    optin = optin_sha()
    if not epi:  # build/episode.json thiếu (tập đã dọn media / chưa dựng): báo rõ thay vì AttributeError (A3, 2026-12-07)
        raise FileNotFoundError(f'{ep}/build/episode.json chưa có hoặc rỗng: chạy timeline.py trước (timeline ghi build/episode.json)')
    lg = epi.get('logo')
    opts = rz.CFG['render']['draft' if mode == 'draft' else 'final']
    out = []
    for s in epi['scenes']:
        f0, f1 = round(s['start'] * FPS), round(s['end'] * FPS) - 1
        a, b = s['start'], s['end']
        over = {
            'ch': [c for c in epi['chapters'] if overlaps(c['start'], c['start'] + c.get('titleDur', 3.2), a, b)],
            'cards': [c for c in epi['cards'] if overlaps(c['at'], c['at'] + c['dur'], a, b)],
            'otons': [o for o in epi['otons'] if overlaps(o['start'], o['start'] + o['dur'], a, b)],
            'quotes': [q for q in epi.get('quotes', []) if overlaps(q['start'], q['start'] + q['dur'], a, b)],
            'src': epi['sources'] if epi.get('sources') and overlaps(epi['sources']['start'], epi['sources']['start'] + epi['sources']['dur'], a, b) else None,
            'end': epi['endscreen']['start'] if b > epi['endscreen']['start'] else None,
        }
        bars = [c for c in epi['chapters'] if c.get('bar') and overlaps(c['start'], c.get('end', c['start']), a, b)]
        if bars:  # thanh dòng thời gian chương (từ E006): chỉ thêm khóa khi có, băm cảnh tập cũ không đổi
            over['bar'] = bars
        assets = [s.get('src')] + [i['src'] for i in (s.get('sabaan') or {}).get('items', [])] + [l['src'] for l in (s.get('illus') or {}).get('layers', [])] \
            + [l['src'] for l in (s.get('illus') or {}).get('under', [])]
        ash = [rz.load_json(pub / (x[:-4] + '.json'), {}).get('hash') if x.startswith('clips/') else rz.file_sha(pub / x)
               for x in assets if x]
        # sig: mọi thứ trừ lớp logo (chữ ký cổng chương); hash: thêm lớp logo (tên file cache)
        # lớp chọn bật (luật sa bàn): chỉ cảnh dùng lớp này băm thêm mã lớp + cấu hình phủ của tập; cảnh khác giữ băm cũ
        opt = [optin, epi.get('unify')] if uses_optin(epi, s) else []
        sig = rz.sha(rel(s, f0), rel(over, f0), ash, code, epi.get('skin'), epi.get('grain'), opts, f1 - f0, *opt)
        h = rz.sha(sig, code_full, logo_local(lg, a, b, f0)) if lg else sig
        out.append({'id': s['id'], 'ch': s['ch'], 'from': f0, 'to': f1, 'hash': h, 'sig': sig,
                    'out': str(ep / 'build' / 'chunks' / f"{s['id']}__{mode}_{h}.mp4")})
    return out, opts


def sheet_gate(ep, ids):
    """Cảnh chưa được GPT 6.2 sol duyệt ở ĐÚNG nội dung hiện tại (h0 tính lại từ episode.json và timeline.json hiện tại,
    không tin manifest cũ)."""
    import contact_sheet  # noqa: PLC0415
    ok = rz.load_json(ep / 'qa' / 'sheet_ok.json', {})
    epi = rz.load_json(ep / 'build' / 'episode.json')
    ctx = {c['id']: c for c in rz.load_json(ep / 'build' / 'timeline.json')['scenes_ctx']}
    man = {s['id']: {'h0': contact_sheet.scene_h0(ep, s, ctx[s['id']])} for s in epi['scenes']}
    gpt = ep / 'qa' / 'gpt_review.jsonl'
    pages_ok = set()
    if gpt.exists():
        for l in gpt.read_text(encoding='utf-8').splitlines():
            r = json.loads(l)
            if r.get('mode') == 'sheet':
                pages_ok.add(r.get('page_sha'))
    ov = (ep / 'qa' / 'asset_override.md').read_text(encoding='utf-8') if (ep / 'qa' / 'asset_override.md').exists() else ''
    miss = []
    tail_black = contact_sheet.tail_black(epi)  # sổ lỗi 49
    if rz.v3(ep):  # trần dòng ngoại lệ ảnh ghép mỗi tập (luồng v3, trần tạm; chốt sau nghiệm thu)
        n_ov = len(re.findall(r'^\|\s*s\w+\s*\|\s*[0-9a-f]{6,}\s*\|', ov, re.M))
        cap = rz.CFG['v3']['sheet_override_max']
        if n_ov > cap:
            raise SystemExit(f'qa/asset_override.md có {n_ov} dòng ngoại lệ ảnh ghép, quá trần {cap} mỗi tập (luồng v3): '
                             'cho GPT chấm lại cảnh đó thay vì ghi thêm ngoại lệ, hoặc hỏi MrBeast')
    for i in ids:
        if i in tail_black:
            continue
        cur = (man.get(i) or {}).get('h0')
        rec = ok.get(i) or {}
        overridden = re.search(rf'^\|\s*{i}\s*\|\s*{cur}\s*\|', ov, re.M) if cur else None
        if not cur or ((rec.get('h0') != cur or rec.get('page_sha') not in pages_ok) and not overridden):
            miss.append(i)
    return miss


def render_chunks(ep, todo, opts):
    if not todo:
        return
    conc = rz.render_concurrency()  # luồng v4: số luồng Remotion theo giờ, chỉ vào job, không vào opts đã băm (plan_chunks)
    job = {'comp': 'Episode', 'chunks': [{'id': c['id'], 'from': c['from'], 'to': c['to'], 'out': c['out']} for c in todo],
           'opts': {**opts, 'concurrency': conc} if conc else opts, 'publicDir': str(ep / 'build' / 'public'),
           'propsFile': str(ep / 'build' / 'episode.json')}
    (ep / 'build' / 'chunks').mkdir(parents=True, exist_ok=True)
    link_brand(ep)
    for attempt in range(3):
        pending = [c for c in job['chunks'] if not Path(c['out']).exists()]
        if not pending:
            return
        if attempt == 0:
            mark_final_stale(ep, [Path(c['out']).name for c in pending])
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
            json.dump({**job, 'chunks': pending}, f)
        with rz.heavy_slot('render', rz.code_of(ep)):  # luồng v4 (V12): hàng đợi việc nặng toàn máy
            r = subprocess.run(['node', 'render_chunks.mjs', f.name], cwd=REM)
        if r.returncode == 0:
            return
        print(f'render_chunks lỗi lần {attempt + 1}, chạy lại phần còn thiếu')
    sys.exit('render_chunks lỗi 3 lần')


def concat(chunks, audio, out, t0, t1, scale=None, crf=None):
    with tempfile.TemporaryDirectory() as td:
        lst = Path(td) / 'l.txt'
        # thời lượng từng đoạn theo số khung (không theo siêu dữ liệu file): đoạn tách lại từ bản cuối (--restore-chunks) có đoạn đầu
        # mang lệch 0,067 s và đuôi dài hơn 0,02 s; không ghi duration thì concat dịch mọi đoạn sau và -shortest cắt mất khung cuối
        lst.write_text(''.join(f"file '{c['out']}'\n" + (f"duration {(c['to'] - c['from'] + 1) / FPS:.6f}\n" if 'to' in c else '')
                               for c in chunks))
        vid = Path(td) / 'v.mp4'
        rz.ff('-f', 'concat', '-safe', 0, '-i', lst, '-c', 'copy', vid)
        out.parent.mkdir(parents=True, exist_ok=True)
        vss = t0 - chunks[0]['from'] / FPS  # mốc trong video ghép (âm thanh luôn tính mốc tuyệt đối của tập)
        if scale:
            rz.ff('-ss', f'{vss:.3f}', '-t', f'{t1 - t0:.3f}', '-i', vid, '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', audio,
                  '-map', '0:v', '-map', '1:a',
                  '-vf', f'scale=-2:{scale}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf or 26,
                  '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out)
        else:
            rz.ff('-i', vid, '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                  '-c:a', AAC, '-profile:a', 'aac_low', '-b:a', '384k', '-ar', 48000, '-ac', 2, '-movflags', '+faststart',
                  '-use_editlist', 0, '-video_track_timescale', '15360', '-shortest', out)
            # Không edit list (khuyến nghị YouTube) thì khung đầu của H.264 có B-frame hiện ở 2 khung (0,067 s) mà tiếng chạy từ 0,
            # và MP4 không ghi được thời điểm bắt đầu riêng cho tiếng. Chèn đúng khoảng lặng đó vào đầu tiếng (mã hóa lại phần
            # tiếng từ master) để nội dung tiếng khớp khung đầu. Phép thử 280 đoạn, 2026-12-05.
            x = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=start_time',
                                '-of', 'csv=p=0', str(out)], capture_output=True, text=True).stdout.strip().strip(',')
            v0 = float(x or 0)
            if v0 > 0.005:
                tmp = out.with_name(out.stem + '.sync.mp4')
                ms = round(v0 * 1000)
                rz.ff('-i', out, '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                      '-af', f'adelay={ms}:all=1', '-c:a', AAC, '-profile:a', 'aac_low', '-b:a', '384k', '-ar', 48000, '-ac', 2,
                      '-movflags', '+faststart', '-use_editlist', 0, '-video_track_timescale', '15360', '-shortest', tmp)  # sổ lỗi 51: cắt đuôi tiếng dư
                tmp.replace(out)


def render_check(p, dur):
    """Kiểm file cuối theo khuyến nghị tải lên của YouTube cho 1080p SDR (support.google.com/youtube/answer/1722171)."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,field_order,has_b_frames,color_space,'
                        'color_primaries,color_transfer,bit_rate,sample_rate,channels:format=duration,bit_rate',
                        '-of', 'json', str(p)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    v = next(s for s in d['streams'] if s.get('width'))
    a = next(s for s in d['streams'] if s.get('sample_rate'))
    bad = []
    want = {'codec_name': 'h264', 'profile': 'High', 'pix_fmt': 'yuv420p', 'field_order': 'progressive', 'r_frame_rate': '30/1',
            'color_space': 'bt709', 'color_primaries': 'bt709', 'color_transfer': 'bt709'}
    bad += [f'{k} {v.get(k)} (cần {w})' for k, w in want.items() if v.get(k) != w]
    if (v['width'], v['height']) != (1920, 1080):
        bad.append(f"khung {v['width']}x{v['height']}")
    if int(v.get('has_b_frames', 0)) != 2:
        bad.append(f"B-frame {v.get('has_b_frames')} (cần 2)")
    # Mức ĐẶT theo khuyến nghị (8 Mbps VBR) nằm ở config; mã hóa VBR chỉ dùng số bit nội dung cần (cảnh tĩnh, khung đen ít hơn).
    # Thực đo chỉ là lỗi khi thấp bất thường hoặc vượt trần maxRate.
    vb = int(v.get('bit_rate') or 0) / 1e6
    if vb < 2.5 or vb > 12.5:
        bad.append(f'bitrate hình thực đo {vb:.1f} Mbps bất thường (đặt 8 Mbps VBR, trần 12)')
    # đồng bộ: tiếng phải dài bằng (khung đầu của hình + độ dài hình), tức đã chèn đúng khoảng lặng bù độ trễ B-frame
    def _q(sel, key):
        o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', sel, '-show_entries', f'stream={key}', '-of', 'csv=p=0',
                            str(p)], capture_output=True, text=True).stdout.strip().strip(',')
        return float(o or 0)
    v0, vd, ad = _q('v', 'start_time'), _q('v', 'duration'), _q('a', 'duration')
    if abs((v0 + vd) - ad) > 0.04:
        bad.append(f'hình và tiếng lệch {abs((v0 + vd) - ad) * 1000:.0f} ms (khung đầu {v0:.3f} s)')
    if a.get('codec_name') != 'aac' or a.get('profile') != 'LC' or int(a['sample_rate']) != 48000 or int(a['channels']) != 2:
        bad.append('âm phải AAC-LC 48 kHz stereo')
    ab = int(a.get('bit_rate') or 0) / 1e3
    # mã hóa đặt 384 kbps đúng khuyến nghị; bộ AAC của ffmpeg chỉ dùng số bit nội dung cần (giọng nói, đoạn lặng: đo được
    # khoảng 245-320 kbps).
    if ab < 160:
        bad.append(f'bitrate âm thực đo {ab:.0f} kbps bất thường (đặt 384)')
    # duyệt các khối cấp đầu: moov phải đứng trước mdat; quét TOÀN BỘ moov tìm edit list (tập 25 phút moov khoảng 1 MB)
    import struct  # noqa: PLC0415
    order, moov = [], b''
    with p.open('rb') as fh:
        while True:
            hd = fh.read(8)
            if len(hd) < 8:
                break
            size, typ = struct.unpack('>I4s', hd)
            hdr = 8
            if size == 1:
                size, hdr = struct.unpack('>Q', fh.read(8))[0], 16
            order.append(typ)
            if typ == b'moov':
                moov = fh.read(size - hdr)
            else:
                fh.seek(size - hdr, 1)
            if size == 0:
                break
    if b'moov' not in order or (b'mdat' in order and order.index(b'mdat') < order.index(b'moov')):
        bad.append('moov không ở đầu file (cần fast start)')
    if b'elst' in moov:
        bad.append('có edit list (YouTube khuyên không dùng)')
    kf = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=key_frame', '-read_intervals', '%+6',
                         '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout.split()
    idx = [i for i, k in enumerate(kf) if k.strip(',') == '1']
    if len(idx) > 1 and max(b - a_ for a_, b in zip(idx, idx[1:])) > 15:
        bad.append('GOP dài hơn nửa giây (cần 15 khung ở 30 fps)')
    got = float(d['format']['duration'])
    if abs(got - dur) > 0.5:
        bad.append(f'độ dài {got:.1f} s, cần {dur:.1f} s')
    return bad, got


def frames_of(p: Path) -> int:
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets',
                        '-of', 'csv=p=0', str(p)], capture_output=True, text=True)
    return int((r.stdout.strip().strip(',') or '0'))


def packets(p: Path) -> list:
    """[(pts giây, khung khóa?)] của luồng hình theo thứ tự giải mã. Bản cuối ghép -c copy nên cảnh thứ k chiếm đúng các gói
    [from, to] (mỗi đoạn cảnh có đúng to-from+1 gói); pts thì trôi dần vì làm tròn thời lượng từng đoạn khi ghép, nên tách theo
    số thứ tự gói, không theo mốc giây."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0',
                        str(p)], capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        t, _, fl = line.partition(',')
        out.append((float(t) if t not in ('', 'N/A') else None, 'K' in fl))
    return out


def final_unchanged(ep, chunks, audio, out) -> str:
    """'' nếu phải ghép lại bản cuối; ngược lại lời báo giữ nguyên. Giữ render/final.mp4 khi nó đúng là bản đã kê trong
    qa/final_chunks.json và danh sách đoạn cảnh (tên băm, khung), âm thanh, core_ver đều như lúc kê. Chạy thử E990: khôi phục
    cache (--restore-chunks, -c copy) rồi ghép lại ra file khác vài byte dù không đổi hình nào, cổng final mất ĐẠT oan."""
    man = rz.load_json(ep / 'qa' / 'final_chunks.json', {})
    if not (man and out.exists() and man.get('audio_sha') and not man.get('stale') and man.get('final_sha') == rz.file_sha(out, 16)):
        return ''
    now = [{k: c[k] for k in ('id', 'ch', 'from', 'to')} | {'name': Path(c['out']).name} for c in chunks]
    if (man.get('chunks') != now or man.get('core_ver') != rz.status(ep).get('core_ver')
            or man['audio_sha'] != rz.file_sha(Path(audio), 16)):
        return ''
    return f'bản cuối không đổi so với qa/final_chunks.json ({man.get("ts")}): giữ {out.name}, không ghép lại (kết quả chấm còn hiệu lực)'


def parts_ok(ep, out) -> bool:
    """3 đoạn 480p cho qc-final còn đủ và đúng bản cuối hiện tại."""
    rd = ep / 'qa' / 'review'
    pj = rz.load_json(rd / 'parts.json', {})
    return bool(pj) and pj.get('final_sha') == rz.file_sha(out, 16) and all(
        (rd / f'part_{k}.{x}').exists() for k in (1, 2, 3) for x in ('mp4', 'mp3'))


def make_parts(ep, chunks, audio, out, duration, n=3):
    rd = ep / 'qa' / 'review'
    rd.mkdir(parents=True, exist_ok=True)
    (rd / 'parts.json').unlink(missing_ok=True)
    cuts = [round(duration * k / n, 2) for k in range(n + 1)]
    with rz.heavy_slot('review-parts', rz.code_of(ep)):  # v1.7.2: 3 đoạn 480p cho qc-final là ffmpeg dài
        for k in range(n):
            concat(chunks, audio, rd / f'part_{k + 1}.mp4', cuts[k], cuts[k + 1], scale=480, crf=28)
            rz.ff('-ss', cuts[k], '-to', cuts[k + 1], '-i', audio, '-c:a', 'libmp3lame', '-b:a', '128k', rd / f'part_{k + 1}.mp3')
    rz.save_json(rd / 'parts.json', {'final_sha': rz.file_sha(out, 16), 'cuts': cuts, 'ts': rz.now()})


def mark_final_stale(ep, names) -> bool:
    """Đoạn cảnh có trong bản cuối đã kê bị render lại (cùng tên băm, vd xóa file hỏng rồi --chapter): bản cuối không còn chắc
    khớp các đoạn trên máy, --final phải ghép lại (Fable vòng 3, audit trước E006)."""
    p = ep / 'qa' / 'final_chunks.json'
    man = rz.load_json(p, {})
    hit = sorted({c['name'] for c in man.get('chunks') or []} & set(names))
    if man and hit and not man.get('stale'):
        man['stale'] = {'ts': rz.now(), 'chunks': hit}
        rz.save_json(p, man)
    return bool(hit)


def restore_chunks(ep, chunks, assume: set | None = None) -> tuple[list, list]:
    """Tách render/final.mp4 lại thành build/chunks cho các cảnh còn đúng băm (so qa/final_chunks.json), một lượt bằng segment
    muxer của ffmpeg (-c copy, cắt ở đầu cảnh là khung khóa). assume: chương Opus xác nhận không đổi khi tập chưa có
    final_chunks.json (giao kho trước audit E006), dùng tên băm hiện tại. Trả (đã khôi phục, cần render)."""
    import shutil  # noqa: PLC0415
    final = ep / 'render' / 'final.mp4'
    st = rz.status(ep)
    if not final.exists() and st.get('drive_link') and st.get('drive_video'):
        final.parent.mkdir(parents=True, exist_ok=True)
        print(f"tải bản cuối từ kho: {st['drive_link']}/{st['drive_video']}")
        subprocess.run(['rclone', 'copyto', f"{st['drive_link']}/{st['drive_video']}", str(final)], check=True)
    if not final.exists():
        sys.exit('không có render/final.mp4 (và không tải được từ kho): không khôi phục được cache cảnh')
    # bản kê nằm ở qa/ (git giữ cùng nhánh tập, Fable 5.2 vòng 1: render/ bị gitignore, mất khi sửa ở worktree khác); render/ là bản cũ
    man = rz.load_json(ep / 'qa' / 'final_chunks.json', {}) or rz.load_json(final.with_name('final_chunks.json'), {})
    if man and man.get('final_sha') and man['final_sha'] != rz.file_sha(final, 16):
        sys.exit('render/final.mp4 không phải bản đã ghi trong final_chunks.json: không tách (mốc khung có thể lệch)')
    if not man and not assume:
        sys.exit('tập chưa có qa/final_chunks.json (giao kho trước audit E006): khai --assume-unchanged ch01,ch02,… cho các chương '
                 'chắc chắn không đổi kể từ bản cuối (Opus xác nhận, ghi log.md)')
    if not man:  # tin lời khai chỉ khi bộ mẫu không đổi kể từ bản cuối đã ĐẠT (đổi core thì băm hiện tại không còn là hình cũ)
        fin = [g['ts'] for g in rz.gates(ep) if g['gate'] in ('final', 'override:final') and g['verdict'] == 'ĐẠT']
        f_ = ep / 'qa' / 'upgrade_core.jsonl'  # status.py upgrade-core ghi mỗi lần nâng core (ts, from, to)
        ups = [u for u in (json.loads(x) for x in (f_.read_text(encoding='utf-8').splitlines() if f_.exists() else []) if x.strip())
               if fin and str(u.get('ts', ''))[:19] > fin[-1][:19]]
        if ups:
            sys.exit('đã upgrade-core sau bản cuối ĐẠT: không dùng --assume-unchanged (cảnh cũ mang hình bộ mẫu cũ dưới băm mới); '
                     'render lại các chương cần dùng')
    old = {c['id']: c for c in man.get('chunks') or []}

    def same(c):
        if not man:
            return c['ch'] in assume
        o = old.get(c['id'])
        return bool(o and o['name'] == Path(c['out']).name and o['from'] == c['from'] and o['to'] == c['to'])

    want = [c for c in chunks if same(c) and not Path(c['out']).exists()]
    skip = [c['id'] for c in chunks if not same(c) and not Path(c['out']).exists()]
    if not want:
        return [], skip
    free = shutil.disk_usage(ep).free
    if free < final.stat().st_size + 2 * 2 ** 30:
        sys.exit(f'ổ trống {free / 2 ** 30:.1f} GB, cần ≥ kích thước bản cuối + 2 GB để tách: dọn media đến hạn trước')
    tmpd = ep / 'build' / 'chunks' / '.restore'
    shutil.rmtree(tmpd, ignore_errors=True)
    tmpd.mkdir(parents=True)
    order = sorted(chunks, key=lambda c: c['from'])
    rz.ff('-i', final, '-map', '0:v:0', '-c:v', 'copy', '-an', '-f', 'segment',
          '-segment_frames', ','.join(str(c['from']) for c in order[1:]), '-reset_timestamps', 1,
          '-segment_format', 'mp4', '-segment_format_options', 'video_track_timescale=15360', tmpd / 'p%05d.mp4')
    parts = sorted(tmpd.glob('p*.mp4'))
    wid = {c['id'] for c in want}
    done, pos = [], 0
    for k, c in enumerate(order):
        n = c['to'] - c['from'] + 1
        got = frames_of(parts[k]) if k < len(parts) else -1
        ok = got == n and pos == c['from']  # mọi đoạn trước đã đúng số khung thì đoạn này bắt đầu đúng khung
        pos += max(got, 0)
        if c['id'] in wid:
            if ok:
                parts[k].replace(c['out'])
                done.append(c['id'])
            else:
                skip.append(c['id'])
    shutil.rmtree(tmpd, ignore_errors=True)
    rz.log(ep, f'render --restore-chunks: khôi phục {len(done)} cảnh từ final.mp4 (-c copy, không mã hóa lại); cần render {len(skip)}: '
               + ', '.join(skip[:30]))
    return done, skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--restore-chunks', action='store_true', help='sửa sau giao kho: tách final.mp4 lại thành cache cảnh')
    ap.add_argument('--assume-unchanged', default='', help='với --restore-chunks khi chưa có final_chunks.json: chương không đổi')
    ap.add_argument('--chapter', default='', help='một chương hoặc lô tối đa 4 chương cách dấu phẩy (vd ch01,ch02,ch03; v5.3)')
    ap.add_argument('--chapters', action='store_true')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--force', default='')
    ap.add_argument('--jobs', type=int, default=0, help='số luồng ghép chương song song (mặc định tự chọn 1-3 theo RAM, trần v53.parallel_chapters_max=4)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    import sigs  # noqa: PLC0415
    ok, why = sigs.state(ep, 'plan-lint')
    if not ok:
        sys.exit(f'lớp chặn 1 (plan_lint.py) chưa ĐẠT ở bản hiện tại: {why}')
    epi = rz.load_json(ep / 'build' / 'episode.json')
    audio = ep / 'build' / 'audio' / 'master.wav'
    if not audio.exists():
        sys.exit('chưa có build/audio/master.wav: chạy mix_audio.py')
    if rz.load_json(ep / 'build' / 'audio' / 'mix.json', {}).get('plan_sha') != rz.file_sha(ep / 'build' / 'audio_plan.json'):
        sys.exit('master.wav trộn từ kế hoạch âm thanh cũ (đã chạy lại timeline.py): chạy mix_audio.py trước khi render')
    mode = 'draft' if a.draft else 'final'
    chunks, opts = plan_chunks(ep, epi, mode)
    force = set(filter(None, a.force.split(',')))
    if a.restore_chunks:
        done, skip = restore_chunks(ep, chunks, set(filter(None, a.assume_unchanged.split(','))))
        chs = sorted({c['ch'] for c in chunks if c['id'] in skip})
        print(f"khôi phục {len(done)} cảnh; còn {len(skip)} cảnh phải render ({', '.join(chs) or 'không chương nào'}): "
              'render.py --chapter <chương> → frame_check → qc-chapter → render.py --final')
        return
    if a.final:
        sel = chunks
    elif a.chapters:
        sel = chunks
    elif a.chapter:
        req_chs = [c.strip() for c in a.chapter.split(',') if c.strip()]
        max_par = int((rz.CFG.get('v53') or {}).get('parallel_chapters_max', 4))
        if len(req_chs) > max_par:
            sys.exit(f'lô --chapter tối đa {max_par} chương cùng lúc để giữ an toàn heavy_slot/RAM (v5.3; đang truyền {len(req_chs)})')
        sel = [c for c in chunks if c['ch'] in set(req_chs)]
        if not sel:
            sys.exit(f'không có cảnh nào thuộc {a.chapter}')
    else:
        sys.exit('chọn --chapter chNN[,chMM,...], --chapters hoặc --final')
    if not a.draft:
        miss = sheet_gate(ep, [c['id'] for c in sel])
        if miss:
            sys.exit(f'cổng ảnh ghép: {len(miss)} cảnh chưa được GPT 6.2 sol duyệt ở bản hiện tại '
                     f'({", ".join(miss[:15])}{" …" if len(miss) > 15 else ""}). Chạy contact_sheet.py rồi gpt_review.py sheet.')
    cuts = {c['id']: {k: c.get(k) for k in ('src', 'in', 'dur', 'speed')} for c in rz.load_json(ep / 'build' / 'cuts.json', [])}
    stale = [i for i, spec in cuts.items() if i in {c['id'] for c in sel}
             and rz.load_json(ep / 'build' / 'public' / 'clips' / f'{i}.json', {}).get('spec') != spec]
    if stale:
        sys.exit(f'clip trên đĩa cũ hơn kế hoạch ({", ".join(stale[:10])}): chạy prep_assets.py rồi ảnh ghép')
    todo = [c for c in sel if c['id'] in force or not Path(c['out']).exists()]
    if a.final and todo:
        print(f'CẢNH BÁO: bản cuối còn {len(todo)} cảnh chưa có trong cache (chương chưa qua lớp chặn 3?)')
        sys.exit('bản cuối chỉ ghép từ các chương đã ĐẠT: render và kiểm chương trước (--chapter)')
    print(f'render {len(todo)}/{len(sel)} cảnh: {", ".join(c["id"] for c in todo) or "(không, dùng cache)"}')
    render_chunks(ep, todo, opts)
    for c in sel:  # dọn bản cũ của cùng cảnh
        for old in (ep / 'build' / 'chunks').glob(f"{c['id']}__{mode}_*.mp4"):
            if str(old) != c['out']:
                old.unlink()

    if a.final:
        for chid in sorted({c['ch'] for c in chunks}):
            ok, why = sigs.state(ep, f'chapter:{chid}')
            if not ok:
                sys.exit(f"chương {chid} chưa ĐẠT lớp chặn 3 ở bản hiện tại ({why}): gemini_run.py --role qc-chapter")
        out = ep / 'render' / 'final.mp4'
        kept = final_unchanged(ep, chunks, audio, out)
        if kept:
            print(kept)
            rd = ep / 'qa' / 'review'
            if not parts_ok(ep, out):  # Fable vòng 3: qa/review bị deliver.py dọn → qc-final chấm lại cần 3 đoạn 480p
                make_parts(ep, chunks, audio, out, epi['duration'])
                print(f'tạo lại 3 đoạn 480p ở {rd}')
            return
        with rz.heavy_slot('final-concat', rz.code_of(ep)):  # v1.7.2: ghép bản cuối là ffmpeg dài
            concat(chunks, audio, out, 0, epi['duration'])
        rz.save_json(ep / 'qa' / 'final_chunks.json', {'fps': FPS, 'final_sha': rz.file_sha(out, 16), 'ts': rz.now(),
                                                       'core_ver': rz.status(ep).get('core_ver'),
                                                       'audio_sha': rz.file_sha(Path(audio), 16),
                                                       'chunks': [{k: c[k] for k in ('id', 'ch', 'from', 'to')} | {'name': Path(c['out']).name}
                                                                  for c in chunks]})
        bad, got = render_check(out, epi['duration'])
        rz.gate_log(ep, 'render-check', 'ĐẠT' if not bad else 'KHÔNG ĐẠT', 'render.py', note='; '.join(bad) or f'{got:.1f} s',
                    in_sha=sigs.current(ep, 'render-check'))
        if bad:
            sys.exit('render_check: ' + '; '.join(bad))
        rd = ep / 'qa' / 'review'
        make_parts(ep, chunks, audio, out, epi['duration'])
        rz.set_status(ep, step='6-ban-cuoi')
        print(f'{out} ({got:.1f} s) + 3 đoạn 480p ở {rd}')
        return

    chs = sorted({c['ch'] for c in sel}) if (a.chapters or a.chapter) else []
    max_par = int((rz.CFG.get('v53') or {}).get('parallel_chapters_max', 4))
    def_par = int((rz.CFG.get('v53') or {}).get('parallel_chapters_default', 3))
    # ghép các chương song song tối đa 3-4 chương trong 1 heavy_slot (an toàn RAM/swap: tự hạ về 1 nếu máy đang thiếu RAM)
    jobs = min(len(chs), max_par, a.jobs if a.jobs > 0 else (def_par if len(chs) > 1 else 1))
    if jobs > 1 and rz.heavy_ready():
        jobs = 1

    def _concat_one(chid):
        cs = [c for c in chunks if c['ch'] == chid]
        t0, t1 = cs[0]['from'] / FPS, (cs[-1]['to'] + 1) / FPS
        out = ep / 'qa' / 'chapters' / (f'{chid}_draft.mp4' if a.draft else f'{chid}.mp4')  # nháp không bao giờ được chấm
        concat(cs, audio, out, t0, t1, scale=720, crf=24)
        if not a.draft:
            rz.save_json(out.with_suffix('.json'), {'sig': sigs.chapter_sig(ep, chid), 'ts': rz.now()})
        msg = f'{out} ({t1 - t0:.1f} s, {len(cs)} cảnh)'
        carry_msg = ''
        if not a.draft and chid in (rz.load_json(ep / sigs.CARRY_FILE, {}).get('auto_pending') or {}):  # A0: carry tự động sau nâng core
            ok, why = sigs.auto_carry_finish(ep, chid)
            carry_msg = f'  carry tự động {chid}: {"ĐẠT, không cần chấm lại" if ok else "không áp, chấm lại"} ({why})'
        return msg, carry_msg

    if jobs > 1:
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
        with rz.heavy_slot('concat-chapters', rz.code_of(ep)):
            with ThreadPoolExecutor(max_workers=jobs) as ex:
                for msg, cmsg in ex.map(_concat_one, chs):
                    print(msg)
                    if cmsg:
                        print(cmsg)
    else:
        for chid in chs:
            msg, cmsg = _concat_one(chid)
            print(msg)
            if cmsg:
                print(cmsg)
    rz.set_status(ep, step='4e-chuong')
    import prune  # noqa: PLC0415  luật cứng 13: dọn chunk cũ, clip bỏ, bản sao chấm cuối bước dựng
    prune.auto(ep, 'dung-tap')


if __name__ == '__main__':
    main()
