"""Bước 4c (máy, 0 token Claude): chuẩn bị thư mục public cho Remotion từ build/cuts.json và build/episode.json.

  .venv/bin/python core/scripts/prep_assets.py E001 [--jobs 4]
- Cắt từng clip đúng độ dài cảnh: bỏ viền đen/xám (dò một lần mỗi nguồn trên khung trải đều quanh `crop_at` và ở chính đoạn cảnh;
  pillarbox/letterbox mọi cỡ khung, sổ lỗi 76, 82; crop tay trong footage.yaml thắng dò máy), phóng kín 1920x1080,
  30 fps, không tiếng, H.264 crf 16. Cache theo (nguồn, mốc vào, độ dài, crop, tốc độ): cảnh không đổi thì không cắt lại.
- Chép ảnh tĩnh (footage.yaml) và ảnh AI (media/img/<id>.png) vào build/public/img/.
- Luật sa bàn (Sếp chốt 2026-12-06): kiểm mép cắt mọi PNG lớp/vật sa bàn, minh họa (check_cutout.py → qa/cutout.json); chặn từ E005.
- Nối tắt font của bộ mẫu vào build/public/fonts.
- Báo khung đen và đoạn đứng hình trong clip (blackdetect, freezedetect) vào qa/asset_flags.md cho người soi hình.
- Bộ máy bản 5: soi 0,6 giây đầu và cuối mỗi clip (checks.edges): khung gần trắng, nhảy sáng (mối nối, cháy phim), khung đen,
  out nét so với giữa clip. Ghi qa/asset_edges.json và phần "Hai đầu clip" của qa/asset_flags.md kèm số giây nên dời điểm vào.
  --fix-edges: tự dời "in" của các cảnh đó trong edl.json (ghi log.md), rồi phải chạy lại timeline.py, plan_lint.py, prep_assets.py.
- Ghi cổng prep-assets vào qa/gates.jsonl (ĐẠT/KHÔNG ĐẠT) theo băm edl.json + build/ (sigs.current): contact_sheet.py và
  gpt_review.py sheet chỉ chạy khi plan-lint và prep-assets ĐẠT đúng bản hiện tại (sổ lỗi 79).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import rz


def _probe(src: Path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,sample_aspect_ratio',
                        '-of', 'csv=p=0', str(src)], capture_output=True, text=True).stdout.strip().split(',')
    try:
        w, h = int(r[0]), int(r[1])
        sar = [int(x) for x in r[2].split(':')] if len(r) > 2 and ':' in r[2] and r[2] != '0:1' else [1, 1]
        return w, h, w * sar[0] / (h * sar[1])
    except (ValueError, IndexError, ZeroDivisionError):
        return 0, 0, 0.0


FULL = 'iw:ih:0:0'
BAR_MAX = 0.30   # dải viền tối đa mỗi phía (4:3 trong 16:9 là 12,5%/phía; 4:3 trong 2,39 là 22%)
BAR_LUMA = 90    # màu dải tối đa (luma 0-255): đen và xám đậm (phim JSC, viền mã hóa không đen tuyệt đối)
BAR_TOL = 24     # một điểm ảnh "giống màu dải" khi lệch ≤ tol so với màu dải của chính khung đó; tol theo nhiễu của dải
BAR_TOL_MIN = 4  # (3σ + 2, trong khoảng 4..24): dải sạch chặt, dải nhiễu nén / xám có hạt thì nới
BAR_FILL = 0.90  # một cột/hàng là dải khi ≥ 90% điểm ảnh giống màu dải (logo nhỏ, chữ đài, nhiễu không làm hỏng)
THIN = 0.03      # mép ≤ 3% mỗi phía: viền quét phim, được cắt cả khi một phía / cả hai chiều
STABLE = 0.6     # mép ổn định: ≥ 60% khung có nội dung chạm đúng mép (± 1%) ở mọi khung mẫu
EDGE_PAD = 2      # cắt thêm 2 px vào trong ở mép có dải
N_SRC, N_SPAN = 12, 8  # số khung mẫu trải đều cả nguồn / trải đều đoạn cảnh


def _frames(src: Path, times, w: int, h: int):
    """Khung xám (luma) nguyên cỡ lưu trữ tại các mốc; khung lỗi thì bỏ."""
    import numpy as np  # noqa: PLC0415
    out = []
    for t in times:
        b = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{max(0.0, t):.3f}', '-i', str(src), '-frames:v', '1',
                            '-vf', 'format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(b) >= w * h:
            out.append(np.frombuffer(b[:w * h], np.uint8).reshape(h, w).astype(np.int16))
    return out


def _bar_width(lines, n_max: int) -> int:
    """Số cột/hàng liên tiếp từ mép là dải trong một khung. `lines` [n, độ dài] tính từ mép vào. Màu dải = trung vị 2 hàng sát mép;
    độ lệch cho phép theo nhiễu của chính dải (độ lệch chuẩn bền, MAD): dải sạch thì chặt (hình tối sát màu dải không lọt),
    dải nhiễu nén thì nới, trong khoảng BAR_TOL_MIN..BAR_TOL."""
    import numpy as np  # noqa: PLC0415
    edge = lines[:2]
    ref = int(np.median(edge))
    if ref > BAR_LUMA:
        return 0
    sigma = 1.4826 * float(np.median(np.abs(edge - ref)))
    tol = min(BAR_TOL, max(BAR_TOL_MIN, 3 * sigma + 2))
    frac = (np.abs(lines[:n_max + 1] - ref) <= tol).mean(axis=1)
    bad = np.nonzero(frac < BAR_FILL)[0]
    return int(bad[0]) if len(bad) else n_max + 1


def _side(frames, edge: str, n: int):
    """Bề rộng dải ở một mép qua mọi khung mẫu: (bề rộng chắc chắn, ổn định?). Khung gần như cả khung là dải (khung đen, mờ dần)
    không cho thông tin, bỏ. Bề rộng chắc chắn = nhỏ nhất qua các khung có thông tin (khung có nội dung chạm mép quyết định);
    ổn định khi đa số khung có thông tin có nội dung chạm đúng mép đó: cảnh tối (vũ trụ đen, vật thể chạy) thì mép nhảy theo
    vật thể, không ổn định."""
    cap = int(n * 0.45)
    ws = []
    for g in frames:
        L = {'l': g.T, 'r': g.T[::-1], 't': g, 'b': g[::-1]}[edge]
        k = _bar_width(L, cap)
        if k <= cap:
            ws.append(k)
    if len(ws) < 3:
        return 0, False, len(ws)
    m = min(ws)
    tol = max(2, int(0.01 * n))
    return m, sum(1 for k in ws if k <= m + tol) >= STABLE * len(ws), len(ws)


def _bars(frames, w: int, h: int):
    """Khung hình thật (x0, y0, x1, y1) theo dải đều hai phía; None khi không có dải chắc chắn."""
    sides = {e: _side(frames, e, w if e in 'lr' else h) for e in 'lrtb'}
    dim = {'l': w, 'r': w, 't': h, 'b': h}
    # mép dưới 0,5% (tối thiểu 3 px) bỏ qua: cột tối lẻ của mã hóa, không phải viền
    cut = {e: (k if stable and k >= max(3, 0.005 * dim[e]) else 0) for e, (k, stable, _) in sides.items()}
    big = {e for e in cut if cut[e] > THIN * dim[e]}
    if big & {'l', 'r'} and big & {'t', 'b'}:
        return None  # dải lớn cả hai chiều: vật thể đứng giữa nền tối, không phải viền đóng khung
    if any(cut[e] > BAR_MAX * dim[e] for e in cut):
        return None  # dải quá rộng: cảnh tối, không phải viền
    for a, b, n in (('l', 'r', w), ('t', 'b', h)):
        if (a in big or b in big) and abs(cut[a] - cut[b]) > 0.02 * n + 4:
            # dải lớn phải đều hai phía (pillarbox/letterbox); lệch thì chỉ giữ mép mỏng
            for e in (a, b):
                if e in big:
                    cut[e] = 0
    if not any(cut.values()):
        return None
    cut = {e: (k + EDGE_PAD if k else 0) for e, k in cut.items()}  # mép mềm của phim analog / mã hóa 4:2:0 không lọt vào hình
    x0, x1 = cut['l'], w - cut['r']
    y0, y1 = cut['t'], h - cut['b']
    x0, y0 = x0 + (x0 % 2), y0 + (y0 % 2)       # chẵn, làm tròn vào trong
    x1, y1 = x1 - ((x1 - x0) % 2), y1 - ((y1 - y0) % 2)
    return x0, y0, x1, y1


def cropdetect(src: Path, at: float, span=None) -> str:
    """Dò viền đóng khung (pillarbox/letterbox) mọi cỡ khung (sổ lỗi 33, 35, 76, 82). Crop tay trong footage.yaml (crop, no_crop)
    luôn được ưu tiên ở main(), hàm này chỉ chạy khi không khai tay.
    Bản cũ dùng cropdetect của ffmpeg ngưỡng 60 ở 3 mẫu: phim tối (F05 của E004, hình 4:3 trong khung 854x480, độ sáng giữa ~20)
    bị ngưỡng ăn vào nội dung nên khung dò hụt cả hai chiều, luật "không cả hai" trả FULL ở cả 24 đoạn, lọt 2 dải đen.
    Nay đọc thẳng điểm ảnh: N khung trải đều (cả nguồn quanh `at`, hoặc trải đều đoạn cảnh `span`), mỗi mép đo số cột/hàng
    liên tiếp ≥ 90% điểm ảnh giống màu dải của chính khung đó (± 12, màu dải ≤ 90 nên nhận cả dải xám đậm; logo/nhiễu nhỏ không
    làm hỏng), lấy bề rộng nhỏ nhất qua các khung có nội dung và chỉ nhận khi mép ổn định (đa số khung có nội dung chạm đúng mép).
    Dải lớn (> 3%) phải đều hai phía và chỉ một chiều; mép mỏng ≤ 3% (viền quét phim) được cắt riêng. Không giả định cỡ hay tỷ lệ
    khung. Cảnh tối thật (vũ trụ đen có vật thể chạy, vật thể đứng giữa nền đen) không thỏa: không cắt."""
    w, h, _ = _probe(src)
    if not w or not h:
        return FULL
    if span:
        a, b = float(span[0]), float(span[1])
        times = [a + (b - a) * (i + 0.5) / N_SPAN for i in range(N_SPAN)]
    else:
        d = rz.duration(src) or 0.0
        times = [float(at)] + [d * (0.04 + 0.92 * i / (N_SRC - 1)) for i in range(N_SRC)]
    r = _bars(_frames(src, times, w, h), w, h)
    if not r:
        return FULL
    x0, y0, x1, y1 = r
    return f'{x1 - x0}:{y1 - y0}:{x0}:{y0}'


def source_crop(f: dict, src: Path, at: float) -> str:
    """Khung cắt của nguồn: khai tay trong footage.yaml (no_crop, crop) luôn thắng dò máy."""
    if f.get('no_crop'):
        return FULL
    return f.get('crop') or cropdetect(src, float(at))


def tighter(a: str, b: str) -> str:
    """Chọn khung cắt chặt hơn (diện tích nhỏ hơn) giữa dò ở mốc nguồn và dò ở chính đoạn cảnh (rà "khuôn mẫu" 2026-12-06, Fable
    5.2 SỬA N1: E002 còn dải đen 20-50 px ở mép vì phim cũ đổi khung giữa cuộn, dò một lần mỗi nguồn không đủ)."""
    def area(c):
        m = re.match(r'(\d+):(\d+):', c)
        return int(m.group(1)) * int(m.group(2)) if m else 10 ** 12
    return a if area(a) <= area(b) else b


def inset(crop: str, k: float = 0.01) -> str:
    """Cắt thêm k mỗi mép quanh khung dò được: mép mềm của viền đen phim cũ không lọt vào hình (N1)."""
    m = re.match(r'(\d+):(\d+):(\d+):(\d+)$', crop)
    if not m:
        return crop
    w, h, x, y = map(int, m.groups())
    dx, dy = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    return f'{w - 2 * dx}:{h - 2 * dy}:{x + dx}:{y + dy}'


def still_crop_box(src: Path, f: dict | None = None) -> tuple[int, int, int, int] | None:
    """V9 (v5.4, mở rộng chuẩn #82 cho ảnh tĩnh still): phát hiện dải đen đều 4:3 (pillarbox / letterbox, biên đen đều ≤ 30%
    để không cắt nhầm nền vũ trụ đen). Khai tay no_crop / crop trong footage.yaml luôn thắng dò máy.
    Trả (x0, y0, x1, y1) cần cắt, hoặc None nếu không cắt."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    f = f or {}
    if f.get('no_crop'):
        return None
    if f.get('crop'):
        m = re.fullmatch(r'(\d+):(\d+):(\d+):(\d+)', str(f['crop']).strip())
        if m:
            cw, ch, cx, cy = map(int, m.groups())
            return (cx, cy, cx + cw, cy + ch)
        return None
    try:
        with Image.open(src) as im:
            w, h = im.size
            if w < 64 or h < 64:
                return None
            # ảnh PNG nền trong (cutout/đồ họa): không cắt viền đen
            if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info:
                a = np.asarray(im.convert('RGBA').getchannel('A'))
                if a.min() < 250:
                    return None
            g = np.asarray(im.convert('L'), dtype=np.int16)
    except OSError:
        return None

    cap_w, cap_h = int(w * 0.45), int(h * 0.45)
    raw = {
        'l': _bar_width(g.T, cap_w),
        'r': _bar_width(g.T[::-1], cap_w),
        't': _bar_width(g, cap_h),
        'b': _bar_width(g[::-1], cap_h),
    }
    dim = {'l': w, 'r': w, 't': h, 'b': h}
    # nếu toàn ảnh là nền tối/đen (1 chiều vượt cap) thì không cắt
    if any(raw[e] > int(dim[e] * 0.45) for e in raw):
        return None
    cut = {e: (k if k >= max(3, int(0.005 * dim[e])) else 0) for e, k in raw.items()}
    big = {e for e in cut if cut[e] > THIN * dim[e]}
    if not big:
        return None  # ảnh tĩnh chỉ tự cắt khi có dải đen đóng khung thật (> 3%), tránh xén ảnh thường
    if (big & {'l', 'r'}) and (big & {'t', 'b'}):
        return None  # tối cả hai chiều: vật thể đứng giữa nền vũ trụ đen, không cắt
    if any(cut[e] > BAR_MAX * dim[e] for e in cut):
        return None  # biên > 30%: cảnh tối / không gian đen, không cắt
    # dải lớn phải đều hai phía (pillarbox trái-phải hoặc letterbox trên-dưới)
    kept = {'l': 0, 'r': 0, 't': 0, 'b': 0}
    for a, b, n in (('l', 'r', w), ('t', 'b', h)):
        if a in big and b in big and abs(cut[a] - cut[b]) <= 0.02 * n + 4:
            kept[a], kept[b] = cut[a], cut[b]
    if not any(kept.values()):
        return None
    kept = {e: (k + EDGE_PAD if k else 0) for e, k in kept.items()}
    x0, x1 = kept['l'], w - kept['r']
    y0, y1 = kept['t'], h - kept['b']
    x0, y0 = x0 + (x0 % 2), y0 + (y0 % 2)
    x1, y1 = x1 - ((x1 - x0) % 2), y1 - ((y1 - y0) % 2)
    if x1 - x0 < 32 or y1 - y0 < 32:
        return None
    return (x0, y0, x1, y1)


def prep_still(src: Path, dst: Path, f: dict | None = None) -> str | None:
    """Chuẩn bị ảnh tĩnh vào build/public/img/: tự cắt viền đen 4:3 nếu phát hiện (V9 v5.4), ngược lại chép nguyên."""
    box = still_crop_box(src, f)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if box is None:
        shutil.copy2(src, dst)
        return None
    from PIL import Image  # noqa: PLC0415
    with Image.open(src) as im:
        cropped = im.crop(box)
        fmt = im.format
        if dst.suffix.lower() in ('.jpg', '.jpeg') or fmt == 'JPEG':
            cropped.convert('RGB').save(dst, format='JPEG', quality=95)
        else:
            cropped.save(dst)
    x0, y0, x1, y1 = box
    return f'{x1 - x0}:{y1 - y0}:{x0}:{y0}'


def flags(clip: Path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', str(clip), '-vf', 'blackdetect=d=0.25:pix_th=0.08,freezedetect=n=0.003:d=1.5',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    out = []
    for m in re.finditer(r'black_start:([\d.]+) black_end:([\d.]+)', r):
        out.append(f'khung đen {float(m.group(1)):.1f}-{float(m.group(2)):.1f} s')
    for m in re.finditer(r'freeze_start: ([\d.]+)', r):
        out.append(f'đứng hình từ {float(m.group(1)):.1f} s')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--fix-edges', action='store_true', help='dời điểm vào các clip có khung hỏng ở hai đầu (sửa edl.json)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    import sigs  # noqa: PLC0415
    # sổ lỗi 79: ghi cổng prep-assets theo đúng bản (edl.json + build/); contact_sheet và gpt_review sheet đòi cổng này ĐẠT
    with rz.heavy_slot('prep-assets', rz.code_of(ep)):  # v1.7.2: cắt clip ffmpeg song song là việc nặng toàn máy
        try:
            run(a, ep)
        except SystemExit as e:
            if e.code not in (0, None):
                rz.gate_log(ep, 'prep-assets', 'KHÔNG ĐẠT', 'prep_assets.py', note=str(e.code)[:300],
                            in_sha=sigs.current(ep, 'prep-assets'))
            raise
        rz.gate_log(ep, 'prep-assets', 'ĐẠT', 'prep_assets.py', in_sha=sigs.current(ep, 'prep-assets'))


def run(a, ep):
    import sigs  # noqa: PLC0415
    ok, why = sigs.state(ep, 'plan-lint')
    if not ok:
        raise SystemExit(f'lớp chặn 1 (plan_lint.py) chưa ĐẠT ở bản hiện tại: {why}')
    b = ep / 'build'
    pub = b / 'public'
    for d in ('clips', 'img'):
        (pub / d).mkdir(parents=True, exist_ok=True)
    fonts = pub / 'fonts'
    if not fonts.exists():
        os.symlink(rz.CORE / 'remotion' / 'public' / 'fonts', fonts)
    import render  # noqa: PLC0415
    render.link_brand(ep)  # logo kênh (core/remotion/public/brand)
    foot = rz.load_yaml(ep / 'footage.yaml')
    cuts = rz.load_json(b / 'cuts.json', [])
    crops_p = b / 'crops.json'
    crops = rz.load_json(crops_p, {})
    # sổ lỗi 76, 82: kết quả "không cắt" lưu bởi bộ dò cũ phải dò lại một lần bằng bộ dò hiện tại; kết quả có cắt giữ nguyên
    # (băm render của cảnh đã dựng không đổi)
    rechk = set(crops.get('_rechecked_v82') or [])

    def need(k, manual=False):
        if k not in crops:
            rechk.add(k)
            return True
        if crops[k] == FULL and not manual and k not in rechk:
            rechk.add(k)
            return True
        return False

    for c in cuts:
        f = foot[c['src']]
        src = ep / f['file']
        if not src.exists():
            raise SystemExit(f"thiếu file nguồn {src} ({c['src']})")
        key = f"{c['src']}@{f.get('crop_at')}"
        manual = bool(f.get('no_crop') or f.get('crop'))
        if need(key, manual) or (manual and crops[key] != source_crop(f, src, 0)):  # khai tay đổi thì theo khai tay
            at = f.get('crop_at') if f.get('crop_at') is not None else max(0.0, rz.duration(src) / 2)
            crops[key] = source_crop(f, src, at)
        # dò thêm ở chính đoạn cảnh (N1); khai crop tay hoặc no_crop thì giữ như khai
        if not manual:
            ck = f"{c['src']}@cut{float(c['in']):.2f}"
            if need(ck):
                here = cropdetect(src, sum(rz.src_span(c)) / 2, span=rz.src_span(c))  # giữa khoảng nguồn in..in+dur×speed
                base = crops[key]
                both = tighter(base, here) if 'iw' not in here else base
                crops[ck] = inset(both) if 'iw' not in both else both
    crops['_rechecked_v82'] = sorted(rechk)
    crops.pop('_rechecked_v76', None)
    rz.save_json(crops_p, crops)

    def cut(c):
        f = foot[c['src']]
        src = ep / f['file']
        manual = f.get('no_crop') or f.get('crop')  # khai tay thắng cả bản dò theo đoạn cảnh đã lưu trước đó
        crop = (None if manual else crops.get(f"{c['src']}@cut{float(c['in']):.2f}")) or crops[f"{c['src']}@{f.get('crop_at')}"]
        h = rz.sha(str(src), src.stat().st_size, c['in'], c['dur'], crop, c.get('speed', 1.0))
        out = pub / 'clips' / f"{c['id']}.mp4"
        meta = pub / 'clips' / f"{c['id']}.json"
        if out.exists() and rz.load_json(meta, {}).get('hash') == h:
            return c['id'], None
        sp = float(c.get('speed', 1.0))
        # setpts=PTS-STARTPTS: nguồn MPEG-PS có start_time khác 0 (F09 của E002: 0,168 s) làm '-t' đầu ra cắt hụt clip
        vf = (f'setpts=PTS-STARTPTS,crop={crop},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,'
              f'{"setpts=PTS/" + str(sp) + "," if sp != 1.0 else ""}fps=30,format=yuv420p')
        need = c['dur'] * sp + 0.2
        rz.ff('-ss', c['in'], '-t', f'{need:.3f}', '-i', src, '-an', '-vf', vf, '-t', f"{c['dur'] + 0.1:.3f}",
              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, out)
        got = rz.duration(out)
        if got + 0.05 < c['dur']:
            return c['id'], f"clip chỉ dài {got:.2f} s, cần {c['dur']:.2f} s (nguồn hết sớm? kiểm mốc vào)"
        rz.save_json(meta, {'hash': h, 'spec': {k: c.get(k) for k in ('src', 'in', 'dur', 'speed')}})
        return c['id'], None

    with ThreadPoolExecutor(a.jobs) as ex:
        res = list(ex.map(cut, cuts))
    errs = [f'{i}: {e}' for i, e in res if e]

    epi = rz.load_json(b / 'episode.json')
    imgs = rz.load_yaml(ep / 'images.yaml')
    need_img = set()
    for s in epi['scenes']:
        if s.get('src', '').startswith('img/'):
            need_img.add(s['src'])
        for it in (s.get('sabaan') or {}).get('items', []):
            need_img.add(it['src'])
        for ly in (s.get('illus') or {}).get('layers', []) + (s.get('illus') or {}).get('under', []):  # lớp ảnh của cảnh minh họa (cách b/c; under = lớp nền dưới SVG)
            need_img.add(ly['src'])
    for rel in sorted(need_img):
        name = Path(rel).stem
        is_foot_still = False
        if name in imgs:
            src = ep / 'media' / 'img' / f'{name}.png'
        elif name in foot:
            src = ep / foot[name]['file']
            is_foot_still = True
        else:
            errs.append(f'{rel}: không rõ nguồn ảnh')
            continue
        if not src.exists():
            errs.append(f'{rel}: thiếu file {src.relative_to(ep)}')
            continue
        dst = pub / rel
        if is_foot_still:
            f_cfg = foot.get(name) or {}
            st_stat = src.stat()
            still_meta = dst.with_suffix('.json')
            still_h = rz.sha(str(src), st_stat.st_size, int(st_stat.st_mtime_ns),
                             bool(f_cfg.get('no_crop', False)), str(f_cfg.get('crop') or ''))
            old_h = (rz.load_json(still_meta, {}) or {}).get('hash')
            if not dst.exists() or dst.stat().st_mtime < st_stat.st_mtime or old_h != still_h:
                cr = prep_still(src, dst, f_cfg)
                rz.save_json(still_meta, {'hash': still_h, 'no_crop': bool(f_cfg.get('no_crop', False)), 'crop': f_cfg.get('crop')})
                if cr:
                    print(f'  tự cắt viền đen ảnh tĩnh {name} (V9): {cr}')
        elif not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            shutil.copy2(src, dst)

    # LUẬT DỰNG SA BÀN (Sếp chốt 2026-12-06): kiểm mép cắt mọi PNG lớp/vật sa bàn, minh họa (check_cutout.py, qa/cutout.json).
    # Chặn từ sabaan_assets.from (E005); tập trước chỉ cảnh báo. F6 v5.2 (E008+): tự --soften nếu còn viền/răng cưa.
    import check_cutout  # noqa: PLC0415
    cut = check_cutout.check_episode(ep, soften=rz.v52(ep))
    if rz.v52(ep):  # F6 v5.2: cảnh báo nếu asset AI đã vượt trần lượt
        import gen_images  # noqa: PLC0415
        lim = gen_images.asset_retry_limit()
        for aid, n in gen_images.asset_attempts(ep).items():
            if n > lim:
                print(f'CẢNH BÁO F6: asset AI {aid} đã tạo {n}/{lim} lượt (vượt trần; đổi phương án theo B.5)')
    if cut['errors']:
        if check_cutout.blocking(ep):
            errs += [f'mép cắt PNG: {e}' for e in cut['errors']]
        else:
            print('CẢNH BÁO mép cắt PNG (luật sa bàn; chặn từ E005):\n  ' + '\n  '.join(cut['errors']))
    for w in cut['warnings']:
        print(f'  mép cắt PNG: {w}')

    flag_rows = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for c, fl in zip(cuts, ex.map(lambda c: flags(pub / 'clips' / f"{c['id']}.mp4"), cuts)):
            if fl:
                flag_rows.append(f"| {c['id']} | {c['src']} {c['in']:.1f}s | {'; '.join(fl)} |")
    import checks  # noqa: PLC0415
    edge_cache = rz.load_json(b / 'edges.json', {})

    def edge(c):
        meta = rz.load_json(pub / 'clips' / f"{c['id']}.json", {})
        h = meta.get('hash')
        if h and h in edge_cache:
            return edge_cache[h]
        r = checks.edges(pub / 'clips' / f"{c['id']}.mp4")
        if h:
            edge_cache[h] = r
        return r
    with ThreadPoolExecutor(a.jobs) as ex:
        edge_res = dict(zip([c['id'] for c in cuts], ex.map(edge, cuts)))
    rz.save_json(b / 'edges.json', edge_cache)
    bad_edges = {k: v for k, v in edge_res.items() if v}
    rz.save_json(ep / 'qa' / 'asset_edges.json', bad_edges)
    edge_rows = [f"| {k} | {e['end']} | {e['kind']} ở {e['t']} s | dời điểm vào {e['shift']:+.2f} s |" for k, v in bad_edges.items() for e in v]
    (ep / 'qa').mkdir(exist_ok=True)
    (ep / 'qa' / 'asset_flags.md').write_text('# Máy lọc clip (khung đen, đứng hình)\n\n| Cảnh | Nguồn | Cờ |\n|---|---|---|\n'
                                              + '\n'.join(flag_rows) + '\n\n## Hai đầu clip (bộ máy bản 5)\n'
                                              '| Cảnh | Đầu | Lỗi | Cách sửa |\n|---|---|---|---|\n' + '\n'.join(edge_rows) + '\n', encoding='utf-8')
    print(f'{len(cuts)} clip, {len(need_img)} ảnh; {len(flag_rows)} clip có cờ, {len(bad_edges)} clip hỏng ở hai đầu (qa/asset_flags.md)')
    if bad_edges and a.fix_edges:
        edl = rz.load_json(ep / 'edl.json')
        done = []
        for sc in edl['scenes']:
            v = bad_edges.get(sc['id'])
            if not v or sc.get('kind') != 'clip':
                continue
            heads = [e['shift'] for e in v if e['end'] == 'đầu']
            tails = [e['shift'] for e in v if e['end'] == 'cuối']
            shift = max(heads) if heads else min(tails)
            # shift đo trên clip đã cắt (giây dòng thời gian); đổi sang giây nguồn: × speed (khớp in..in+dur×speed)
            new_in = round(max(0.0, float(sc['in']) + shift * rz.clip_speed(sc)), 2)
            if new_in != float(sc['in']):
                done.append(f"{sc['id']} {sc['in']}→{new_in}")
                sc['in'] = new_in
        if done:
            rz.save_json(ep / 'edl.json', edl)
            rz.log(ep, f"prep_assets --fix-edges: dời điểm vào {len(done)} clip có khung hỏng ở hai đầu ({'; '.join(done)})")
            raise SystemExit(f"đã dời điểm vào {len(done)} clip trong edl.json: chạy lại timeline.py, plan_lint.py, prep_assets.py")
    elif bad_edges:
        print('  → xem qa/asset_flags.md mục "Hai đầu clip"; sửa tay hoặc chạy lại với --fix-edges')
    if errs:
        raise SystemExit('LỖI:\n- ' + '\n- '.join(errs))
    import prune  # noqa: PLC0415  luật cứng 13: dọn clip của cảnh đã bỏ cuối bước chuẩn bị dựng
    prune.auto(ep, 'dung-tap')


if __name__ == '__main__':
    main()
