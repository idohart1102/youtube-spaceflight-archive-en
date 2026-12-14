"""Kiểm máy trước người chấm (bộ máy bản 5, mục 2.6): mặt người bị khung Ken Burns cắt, trùng hình giữa các bản sao của cùng
một cuộn phim, khung cháy/mờ/đen ở hai đầu clip. Không gọi trực tiếp; plan_lint.py và prep_assets.py dùng.

- Mặt người: Vision của macOS qua core/tools/faces.swift (dịch một lần vào cache/bin/faces). Kết quả cache theo mã băm ảnh.
- Trùng bản sao: dHash 256 bit, 2 khung/giây của đoạn cắt (17x16 xám), cache trong media/.dhash.json của tập. Nguồn camera cố
  định (vùng tĩnh ≥ 30% khung: khung cửa sổ LM, viền đen) băm và so trên vùng động (static_mask, cache theo nguồn).
  Hai cảnh từ HAI NGUỒN KHÁC NHAU trùng khi ít nhất 3 khung liền và ≥ 60% phần chồng nhau khớp (lệch ≤ 28/256 bit) với CÙNG một
  độ lệch thời gian. Khung gần như phẳng (tối, đen, trời trống) không tính, tránh báo nhầm.
- Hai đầu clip: 0,6 giây đầu và cuối của clip đã cắt: khung gần trắng, nhảy sáng đột ngột (mối nối phim, cháy phim), khung đen,
  hoặc độ nét kém hẳn phần giữa clip (out nét lúc máy quay đang lấy nét).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import rz

BIN = rz.ROOT / 'cache' / 'bin' / 'faces'
SRC = rz.CORE / 'tools' / 'faces.swift'


# ---------- mặt người ----------
def _faces_bin():
    if not BIN.exists() or BIN.stat().st_mtime < SRC.stat().st_mtime:
        BIN.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(['swiftc', '-O', str(SRC), '-o', str(BIN)], capture_output=True, text=True)
        if r.returncode:
            return None
    return BIN


def faces(ep: Path, paths: list[Path]) -> dict[str, dict]:
    """{đường dẫn: {w, h, faces: [[x, y, w, h]]}} (0..1, gốc trên-trái). Cache media/.faces.json theo mã băm ảnh."""
    cache_p = ep / 'media' / '.faces.json'
    cache = rz.load_json(cache_p, {}) if cache_p.parent.exists() else {}
    out, need = {}, []
    for p in paths:
        k = rz.file_sha(p)
        if k in cache:
            out[str(p)] = cache[k]
        else:
            need.append(p)
    if need:
        b = _faces_bin()
        if b is None:
            return out
        r = subprocess.run([str(b), *map(str, need)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if 'error' in d:
                continue
            p = Path(d['file'])
            rec = {'w': d['w'], 'h': d['h'], 'faces': d['faces']}
            cache[rz.file_sha(p)] = rec
            out[str(p)] = rec
        if cache_p.parent.exists():
            rz.save_json(cache_p, cache)
    return out


MOTION = {'in': (1.14, 0.0), 'out': (1.14, 0.0), 'left': (1.1, 3.0), 'right': (1.1, 3.0), 'none': (1.04, 0.0)}


def visible_box(w, h, motion='in', anchor=None):
    """Khung luôn thấy được của ảnh (toạ độ 0..1 của ẢNH) suốt cảnh still: ảnh phủ kín 1920x1080 (object-fit cover, vị trí theo
    anchor, mặc định giữa), rồi phóng s và trượt ±x% quanh tâm (core/remotion/src/components/Scenes.tsx kenBurns)."""
    s, xs = MOTION.get(motion or 'in', MOTION['in'])
    c = max(1920 / w, 1080 / h)
    dw, dh = w * c, h * c
    ax, ay = (anchor or {}).get('x', 0.5), (anchor or {}).get('y', 0.5)
    ox, oy = (1920 - dw) * ax, (1080 - dh) * ay  # góc trên-trái của ảnh trong khung
    hw, hh = 960 / s - xs / 100 * 1920, 540 / s  # nửa khung thấy được (trừ phần trượt ngang ở cả hai phía)
    ex0, ex1, ey0, ey1 = 960 - hw, 960 + hw, 540 - hh, 540 + hh
    return ((ex0 - ox) / dw, (ey0 - oy) / dh, (ex1 - ox) / dw, (ey1 - oy) / dh)


def _outside(box, vb):
    """Tỉ lệ diện tích hộp nằm ngoài khung thấy được (chỉ tính phần nằm trong ảnh)."""
    x0, y0, x1, y1 = max(box[0], 0), max(box[1], 0), min(box[2], 1), min(box[3], 1)
    a = max(0, x1 - x0) * max(0, y1 - y0)
    if a <= 0:
        return 0.0
    ix = max(0, min(x1, vb[2]) - max(x0, vb[0])) * max(0, min(y1, vb[3]) - max(y0, vb[1]))
    return 1 - ix / a


def cut_faces(rec, motion='in', anchor=None, tol=0.15):
    """(số mặt bị cắt nặng, số đầu bị xén đỉnh, anchor gợi ý hoặc None).
    Nặng: hơn 15% hộp mặt (nới lên 10%) nằm ngoài khung thấy được. Nhẹ: hơn 15% hộp đầu (nới lên 45%, hai bên 15%) nằm ngoài."""
    if not rec or not rec.get('faces'):
        return 0, 0, None
    face = lambda f: (f[0], f[1] - 0.10 * f[3], f[0] + f[2], f[1] + f[3])  # noqa: E731
    head = lambda f: (f[0] - 0.15 * f[2], f[1] - 0.45 * f[3], f[0] + 1.15 * f[2], f[1] + f[3])  # noqa: E731

    def count(vb, shape):
        return sum(1 for f in rec['faces'] if _outside(shape(f), vb) > tol)
    vb = visible_box(rec['w'], rec['h'], motion, anchor)
    hard = count(vb, face)
    soft = count(vb, head) - hard
    if not hard and soft <= 0:
        return 0, 0, None
    best = None  # anchor gần giữa nhất: ưu tiên giữ trọn đầu, không được thì giữ trọn mặt
    for shape in (head, face):
        for ay in [i / 20 for i in range(21)]:
            for ax in [i / 20 for i in range(21)]:
                if count(visible_box(rec['w'], rec['h'], motion, {'x': ax, 'y': ay}), shape) == 0:
                    d = abs(ax - 0.5) + abs(ay - 0.5)
                    if best is None or d < best[0]:
                        best = (d, {'x': ax, 'y': ay})
        if best:
            break
    return hard, max(soft, 0), (best[1] if best else None)


# ---------- trùng bản sao ----------
# Mặt nạ vùng tĩnh (camera gắn cố định: E005 F01/F03 phim 16 mm qua cửa sổ LM, F04 máy quay trên LM lúc đi bộ). Khung LM và viền đen
# đứng yên chiếm phần lớn hình nên mọi đoạn băm gần như giống nhau. Chỉ xét lại cặp cùng nguồn mà phép so cả khung báo trùng:
# - mặt nạ của từng cảnh: MASK_SAMPLES khung (64x36 xám) trong cửa sổ ±MASK_PAD giây quanh khoảng nguồn (cut_dyn: cửa sổ vắt qua
#   điểm cắt thì thử một phía, rồi chính khoảng của cảnh); điểm ảnh lệch trung
#   vị > MASK_DIFF ở quá MASK_STATIC_SHARE số khung là động (máy cố định thì khung LM, viền đen tĩnh; mặt đất, người đi là động);
# - mặt nạ của cặp: gộp vùng động của hai cảnh; vùng tĩnh ≥ MASK_MIN_STATIC khung thì băm lại hai cảnh trên khung bao vùng động
#   (cắt rồi phóng lên 17x16, nên vùng động nhỏ dưới 15% khung vẫn đủ điểm) và chỉ so bit có cả hai ô thuộc vùng động. Ngưỡng giữ nguyên.
# Cảnh nào không ra mặt nạ (cửa sổ lẫn cú máy khác, vùng tĩnh nhỏ, gần toàn tĩnh) thì cặp giữ kết quả so cả khung (vẫn báo trùng).
# Nguồn bình thường không có cặp bị báo nên không tốn thêm gì; khóa cache cũ (v2|...) giữ nguyên.
MASK_W, MASK_H = 64, 36
MASK_SAMPLES = 24
MASK_PAD = 10.0
MASK_DIFF = 12
MASK_STATIC_SHARE = 0.15
MASK_MIN_STATIC = 0.30
MASK_MIN_BITS = 32


def mask_from_dyn(dyn: list[bool]) -> dict | None:
    """Mặt nạ từ bản đồ điểm động 64x36; None khi vùng tĩnh nhỏ (< MASK_MIN_STATIC), gần toàn tĩnh, hay còn quá ít bit so."""
    n = MASK_W * MASK_H
    static = 1 - sum(dyn) / n
    if static < MASK_MIN_STATIC or static > 0.98:
        return None
    xs = sorted(i % MASK_W for i in range(n) if dyn[i])
    ys = sorted(i // MASK_W for i in range(n) if dyn[i])
    q = len(xs) // 100  # bỏ 1% điểm lẻ ở rìa
    x0, x1, y0, y1 = xs[q], xs[-1 - q] + 1, ys[q], ys[-1 - q] + 1
    cw, ch = x1 - x0, y1 - y0
    cells = [[1 if dyn[min(MASK_H - 1, y0 + int((r + 0.5) * ch / 16)) * MASK_W + min(MASK_W - 1, x0 + int((c + 0.5) * cw / 17))] else 0
              for c in range(17)] for r in range(16)]
    bits = 0
    for r in range(16):
        for c in range(16):
            bits = (bits << 1) | (cells[r][c] & cells[r][c + 1])
    if bin(bits).count('1') < MASK_MIN_BITS:
        return None
    return {'static': round(static, 3), 'crop': [x0 / MASK_W, y0 / MASK_H, cw / MASK_W, ch / MASK_H], 'cells': cells, 'bits': bits}


def dyn_map(src: Path, t0: float, t1: float) -> str | None:
    """Bản đồ điểm động 64x36 ('0'/'1') của cửa sổ [t0, t1] trong nguồn, hoặc None khi lấy được quá ít khung."""
    t0 = max(0.0, t0)
    n = MASK_W * MASK_H
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', str(src), '-vf',
                        f'fps={MASK_SAMPLES / max(t1 - t0, 1.0):.4f},scale={MASK_W}:{MASK_H}:flags=area,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True)
    frames = [r.stdout[k * n:(k + 1) * n] for k in range(len(r.stdout) // n)]
    frames = [f for f in frames if sum(f) / n >= 10]  # bỏ khung đen (đuôi phim, mối nối)
    if len(frames) < 8:
        return None
    out = []
    for i in range(n):
        col = sorted(f[i] for f in frames)
        med = col[len(col) // 2]
        out.append('1' if sum(1 for v in col if abs(v - med) > MASK_DIFF) > MASK_STATIC_SHARE * len(frames) else '0')
    return ''.join(out)


def cut_dyn(src: Path, t0: float, t1: float) -> str | None:
    """Bản đồ điểm động của một cảnh: thử cửa sổ ±MASK_PAD, chỉ phía sau, chỉ phía trước, rồi chính khoảng nguồn (cửa sổ vắt qua
    điểm cắt sang cú máy khác thì gần như toàn động, bị bỏ); lấy cửa sổ đầu tiên có vùng tĩnh hợp lệ."""
    for w0, w1 in ((t0 - MASK_PAD, t1 + MASK_PAD), (t0, t1 + MASK_PAD), (t0 - MASK_PAD, t1), (t0, max(t1, t0 + 2))):
        d = dyn_map(src, w0, w1)
        if d and MASK_MIN_STATIC <= 1 - d.count('1') / len(d) <= 0.98:
            return d
    return None


def _dhash_frames(src: Path, t0: float, dur: float, mask: dict | None = None) -> list[int | None]:
    """dHash 256 bit (17x16 xám) 2 khung/giây; khung gần phẳng trả None. Có mặt nạ: cắt khung bao vùng động trước khi băm, độ phẳng
    chỉ tính trên ô động."""
    pre = ''
    if mask:
        x, y, w, h = mask['crop']
        pre = f'crop=iw*{w:.4f}:ih*{h:.4f}:iw*{x:.4f}:ih*{y:.4f},'
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{t0:.3f}', '-t', f'{max(dur, 1.0):.3f}', '-i', str(src),
                        '-vf', f'fps=2,{pre}scale=17:16:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    b, n = r.stdout, 17 * 16
    keep = [i for i in range(n) if not mask or mask['cells'][i // 17][i % 17]]
    out = []
    for k in range(len(b) // n):
        px = b[k * n:(k + 1) * n]
        vals = [px[i] for i in keep]
        mean = sum(vals) / len(vals)
        if sum((p - mean) ** 2 for p in vals) / len(vals) < 150:
            out.append(None)
            continue
        h = 0
        for row in range(16):
            for col in range(16):
                h = (h << 1) | (px[row * 17 + col] < px[row * 17 + col + 1])
        out.append(h)
    return out


class Hashes(dict):
    """id cảnh -> dHash từng khung trên cả khung (như cũ). `.pairs`: {cảnh a, cảnh b} -> (dHash a, dHash b, bit hợp lệ) trên vùng
    động chung, cho cặp cùng nguồn camera cố định (static_pairs)."""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.pairs = {}


def static_pairs(out: Hashes, cuts: list[dict], files: dict, cache: dict) -> None:
    """Điền out.pairs cho mọi cặp cùng nguồn mà phép so cả khung báo trùng và cả hai cảnh ra được mặt nạ vùng tĩnh chung."""
    by = {c['id']: c for c in cuts}
    for a, b, _ in copies(cuts, dict(out), same_src=True):
        if by[a]['src'] != by[b]['src']:
            continue
        src, size = files[by[a]['src']]
        dm = []
        for c in (by[a], by[b]):
            t0, t1 = rz.src_span(c)
            k = f"dyn2|{c['src']}|{size}|{t0:.2f}|{t1 - t0:.2f}"
            if k not in cache:
                cache[k] = cut_dyn(src, t0, t1)
            dm.append(cache[k])
        if not all(dm):
            continue
        m = mask_from_dyn([x == '1' or y == '1' for x, y in zip(*dm)])
        if not m:
            continue
        tag = rz.sha(m['crop'], m['bits'], n=10)
        hs = []
        for c in (by[a], by[b]):
            t0, t1 = rz.src_span(c)
            k = f"m1|{c['src']}|{size}|{t0:.2f}|{t1 - t0:.2f}|{tag}"
            if k not in cache:
                cache[k] = _dhash_frames(src, t0, t1 - t0, m)
            hs.append(cache[k])
        out.pairs[frozenset((a, b))] = {a: hs[0], b: hs[1], 'bits': m['bits']}


def dhashes(ep: Path, cuts: list[dict], foot: dict) -> Hashes:
    cache_p = ep / 'media' / '.dhash.json'
    cache = rz.load_json(cache_p, {}) if cache_p.parent.exists() else {}
    out = Hashes()
    files = {}
    for c in cuts:
        f = foot.get(c['src']) or {}
        src = ep / f.get('file', '')
        if not src.is_file():
            continue
        size = src.stat().st_size
        files[c['src']] = (src, size)
        t0, t1 = rz.src_span(c)  # khoảng nguồn in..in+dur×speed (khớp prep_assets); speed 1 giữ khóa cache cũ
        k = f"v2|{c['src']}|{size}|{t0:.2f}|{t1 - t0:.2f}"
        if k not in cache:
            cache[k] = _dhash_frames(src, t0, t1 - t0)
        out[c['id']] = cache[k]
    static_pairs(out, [c for c in cuts if c['id'] in out], files, cache)
    if cache_p.parent.exists():
        rz.save_json(cache_p, cache)
    return out


def _dist(x: int, y: int, bits: int | None) -> float:
    """Số bit lệch quy về thang 256; có `bits` thì chỉ đếm bit thuộc vùng động."""
    if bits is None:
        return bin(x ^ y).count('1')
    return bin((x ^ y) & bits).count('1') * 256 / bin(bits).count('1')


def look_alike(ha, hb, thr: int = 32) -> bool:
    """Hai cảnh trông giống nhau: trung vị khoảng cách dHash từ mỗi khung của a tới khung gần nhất của b ≤ thr (config v3.same_shot_dhash; không cần cùng độ
    lệch thời gian như copies). Chạy thử E990: hai mảnh cùng cú máy đứng yên 20; các mảnh phim hạ cánh qua cửa sổ ≥ 53."""
    xa = [x for x in (ha or []) if x is not None]
    xb = [x for x in (hb or []) if x is not None]
    if len(xa) < 2 or not xb:
        return False
    ds = sorted(min(_dist(x, y, None) for y in xb) for x in xa)
    return ds[len(ds) // 2] <= thr


def copies(cuts: list[dict], hashes: dict[str, list], thr: int = 28, share: float = 0.6, same_src: bool = False) -> list[tuple[str, str, float]]:
    """(cảnh a, cảnh b, tỉ lệ khung trùng) cho cặp cảnh từ hai nguồn khác nhau mà một chuỗi khung liền nhau khớp nhau với
    CÙNG một độ lệch thời gian (bản sao thật của cùng cuộn phim), không chỉ vài khung giống nhau rời rạc. Hai cảnh cùng nguồn đều
    có mặt nạ vùng tĩnh chung (camera cố định, static_pairs) thì so trên vùng động, ngưỡng giữ nguyên."""
    hits = []
    by = {c['id']: c for c in cuts}
    order = {c['id']: k for k, c in enumerate(cuts)}
    ids = [i for i in hashes if sum(x is not None for x in hashes[i]) >= 3]
    for k, a in enumerate(ids):
        for b in ids[k + 1:]:
            if by[a]['src'] == by[b]['src']:
                if not same_src:
                    continue
                # luồng v3: cùng nguồn khác mốc (phim gốc tự lặp cú máy; E002 vòng khói F01 3 lần). Chồng mốc đã có luật riêng.
                a0, a1 = rz.src_span(by[a])
                b0, b1 = rz.src_span(by[b])
                if a0 < b1 and b0 < a1:
                    continue
                # hai cảnh liền nhau trên dòng thời gian, nối tiếp cùng một cú máy trong nguồn: là cắt nối, không phải lặp
                if order.get(b, -9) - order.get(a, -9) in (1, -1) and (0 <= b0 - a1 < 2.5 or 0 <= a0 - b1 < 2.5):
                    continue
            ha, hb, bits = hashes[a], hashes[b], None
            pm = getattr(hashes, 'pairs', {}).get(frozenset((a, b)))
            if pm:  # cùng nguồn camera cố định: so trên vùng động chung của hai cảnh (static_pairs)
                ha, hb, bits = pm[a], pm[b], pm['bits']
            same = by[a]['src'] == by[b]['src']
            t, need = (18, 0.75) if same else (thr, share)  # cùng nguồn: ngưỡng chặt hơn (hoạt hình cùng nền khác nội dung)
            best = 0.0
            for off in range(-len(hb) + 1, len(ha)):
                pairs = [(ha[i], hb[i - off]) for i in range(max(0, off), min(len(ha), len(hb) + off))]
                pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
                if len(pairs) < 3:
                    continue
                m = sum(1 for x, y in pairs if _dist(x, y, bits) <= t)
                best = max(best, m / len(pairs) if m >= 3 else 0)
            if best >= need:
                hits.append((a, b, best))
    return hits


# ---------- hai đầu clip ----------
def _stats(clip: Path, ss: float, t: float) -> list[dict]:
    r = subprocess.run(['ffmpeg', '-nostdin', '-ss', f'{max(ss, 0):.3f}', '-t', f'{t:.3f}', '-i', str(clip), '-vf',
                        'scale=480:-2,signalstats,blurdetect=block_width=16:block_height=16,metadata=print:file=-',
                        '-f', 'null', '-'], capture_output=True, text=True)
    fr, cur = [], {}
    for line in r.stdout.splitlines():
        m = re.match(r'frame:\d+\s+pts:\d+\s+pts_time:([\d.]+)', line)
        if m:
            if cur:
                fr.append(cur)
            cur = {'t': ss + float(m.group(1))}
            continue
        m = re.match(r'lavfi\.(signalstats\.YAVG|blur)=([\d.]+)', line)
        if m:
            cur['y' if 'YAVG' in m.group(1) else 'b'] = float(m.group(2))
    if cur:
        fr.append(cur)
    return fr


def edges(clip: Path, edge: float = 0.6) -> list[dict]:
    """Lỗi ở hai đầu clip: [{'end': 'đầu'|'cuối', 'kind', 't', 'shift'}]. shift = số giây nên dời điểm vào (+ ở đầu, - ở cuối).
    Chỉ đọc 0,6 giây đầu, 0,6 giây cuối và 1 giây giữa (mốc độ nét), ở 480p cho nhanh."""
    dur = rz.duration(clip)
    if dur < 2 * edge + 0.5:
        return []
    head, tail, mid = _stats(clip, 0, edge), _stats(clip, dur - edge, edge), _stats(clip, dur / 2 - 0.5, 1.0)
    if not head or not tail or not mid:
        return []
    bl = sorted(f.get('b', 0) for f in mid)[len(mid) // 2]
    out = []
    for end, seg in (('đầu', head), ('cuối', tail)):
        bad_t, kind = None, ''
        for k, f in enumerate(seg):
            y = f.get('y', 128)
            prev = seg[k - 1].get('y', y) if k else y
            why = ('khung gần trắng (cháy phim/mối nối)' if y >= 225 else 'nhảy sáng đột ngột (mối nối phim)' if abs(y - prev) >= 70
                   else 'khung đen' if y <= 12 else 'mờ hẳn so với phần giữa clip (out nét)'
                   if bl > 0 and f.get('b', 0) > max(1.8 * bl, bl + 4) else '')
            if why:
                bad_t, kind = f['t'], why
                if end == 'cuối':
                    break
        if bad_t is not None:
            shift = round(bad_t + 0.1, 2) if end == 'đầu' else -round(dur - bad_t + 0.1, 2)
            out.append({'end': end, 'kind': kind, 't': round(bad_t, 2), 'shift': shift})
    return out


# ---------- tiếng gốc có thật sự nghe thấy lời không (A2, 2026-12-07) ----------
def _words(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-zäöüß0-9']+", t.lower().replace('’', "'")) if len(w) > 1 or w.isdigit()]


def oton_heard(ep: Path, oton: dict, foot: dict, min_share: float = 0.4) -> list[str]:
    """Lỗi cho tiếng gốc mà Whisper (tại máy) không nghe ra lời gốc đã kiểm. Câu gốc lấy trong ngoặc „…“ của `speaker_checked`
    (bản ghi ALSJ/NASA); tiếng nguồn theo `lang` của footage.yaml (mặc định en). Phiếu chương lượt đầu E005 ch07: o05 „Sixty
    seconds“ và o07 „Contact light“ chỉ còn tiếng rè + bíp Quindar vì mốc in lệch, ảnh ghép và máy cũ không bắt được (chỉ Neon
    High nghe ra). Kết quả giữ theo (file, in, dur, câu) ở media/.oton_heard.json; không có Whisper/file thì bỏ qua, không chặn."""
    import tempfile  # noqa: PLC0415
    cache_p = ep / 'media' / '.oton_heard.json'
    cache = rz.load_json(cache_p, {}) if cache_p.parent.exists() else {}
    py = rz.HUB / rz.CFG['paths']['whisper_python']
    out, dirty = [], False
    for k, o in (oton or {}).items():
        q = re.findall(r'„([^“]+)“', str(o.get('speaker_checked') or ''))
        f = foot.get(o.get('src')) or {}
        src = ep / f.get('file', '_')
        if not q or not src.is_file() or o.get('in') is None or not o.get('dur'):
            continue
        want = _words(' '.join(q))
        if len(want) < 2:
            continue
        key = rz.sha(src.stat().st_size, round(float(o['in']), 2), round(float(o['dur']), 2), want, n=16)
        heard = cache.get(key)
        if heard is None:
            if not py.exists():
                return out
            with tempfile.TemporaryDirectory() as td:
                wav = Path(td) / f'{k}.wav'
                subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f"{float(o['in']):.3f}", '-t',
                                f"{float(o['dur']):.3f}", '-i', str(src), '-vn', '-ac', '1', '-ar', '16000', str(wav)])
                env = {**os.environ, 'RZ_WHISPER_LANG': str(f.get('lang') or 'en'), 'HF_HUB_OFFLINE': '1'}
                subprocess.run([str(py), '-I', str(rz.CORE / 'scripts' / 'whisper_words.py'), rz.CFG['paths']['whisper_model'], td,
                                str(wav)], capture_output=True, text=True, env=env, timeout=300)
                wj = Path(td) / f'{k}.words.json'
                heard = json.loads(wj.read_text(encoding='utf-8')).get('text', '') if wj.exists() else ''
            cache[key] = heard
            dirty = True
        got = set(_words(heard))
        share = sum(1 for w in want if w in got) / len(want)
        if share < min_share:
            out.append(f'{k}: tiếng gốc ở {o["src"]} {float(o["in"]):.1f}+{float(o["dur"]):.1f} s không nghe ra lời đã kiểm '
                       f'(„{" ".join(q)[:60]}“; Whisper nghe: „{heard[:60]}“, khớp {share:.0%}): dời mốc in/dur theo bản ghi')
    if dirty and cache_p.parent.exists():
        rz.save_json(cache_p, cache)
    return out


def _midword_hits(words: list[dict], cut_in: float, cut_out: float, p0: float, margin: float = 0.05) -> list[tuple[str, str, float, float]]:
    """Tìm từ bị cắt giữa tại mốc đầu (cut_in) hoặc mốc cuối (cut_out). Trả [(đầu|cuối, từ, w_start_abs, w_end_abs)]."""
    rel_in, rel_out = cut_in - p0, cut_out - p0
    hits = []
    for w in words or []:
        ws, we = float(w.get('s', 0)), float(w.get('e', 0))
        if we - ws <= 2 * margin:
            continue
        if ws + margin < rel_in < we - margin:
            hits.append(('đầu', str(w.get('w') or '').strip(), p0 + ws, p0 + we))
        if ws + margin < rel_out < we - margin:
            hits.append(('cuối', str(w.get('w') or '').strip(), p0 + ws, p0 + we))
    return hits


def oton_cut_midword(ep: Path, oton: dict, foot: dict, margin: float = 0.05) -> list[str]:
    """F4 v5.2 (E008+): kiểm điểm cắt tiếng gốc không cắt giữa từ bằng mốc từng từ của Whisper (lỗi E007 cắt cụt 'Terminate').
    Chạy Whisper trên cửa sổ nới ±0,5 s quanh [in, in+dur], cache ở media/.oton_cut.json (hoặc dùng `words` đã gắn sẵn nếu có).
    Không có Whisper hoặc file nguồn thì bỏ qua, không chặn."""
    import tempfile  # noqa: PLC0415
    cache_p = ep / 'media' / '.oton_cut.json'
    cache = rz.load_json(cache_p, {}) if cache_p.parent.exists() else {}
    py = rz.HUB / rz.CFG['paths']['whisper_python']
    out, dirty = [], False
    pad = 0.5
    for k, o in (oton or {}).items():
        if o.get('in') is None or not o.get('dur'):
            continue
        cut_in, dur = float(o['in']), float(o['dur'])
        cut_out = cut_in + dur
        p0 = max(0.0, cut_in - pad)
        if isinstance(o.get('words'), list):
            words = o['words']
            w_p0 = float(o.get('words_offset', p0))
        else:
            f = foot.get(o.get('src')) or {}
            src = ep / f.get('file', '_')
            if not src.is_file():
                continue
            key = rz.sha(src.stat().st_size, round(cut_in, 2), round(dur, 2), 'cut', n=16)
            rec = cache.get(key)
            if rec is None:
                if not py.exists():
                    continue
                span = (cut_out + pad) - p0
                with tempfile.TemporaryDirectory() as td:
                    wav = Path(td) / f'{k}.wav'
                    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{p0:.3f}', '-t',
                                    f'{span:.3f}', '-i', str(src), '-vn', '-ac', '1', '-ar', '16000', str(wav)])
                    env = {**os.environ, 'RZ_WHISPER_LANG': str(f.get('lang') or 'en'), 'HF_HUB_OFFLINE': '1'}
                    subprocess.run([str(py), '-I', str(rz.CORE / 'scripts' / 'whisper_words.py'), rz.CFG['paths']['whisper_model'], td,
                                    str(wav)], capture_output=True, text=True, env=env, timeout=300)
                    wj = Path(td) / f'{k}.words.json'
                    words = json.loads(wj.read_text(encoding='utf-8')).get('words', []) if wj.exists() else []
                rec = {'p0': p0, 'words': words}
                cache[key] = rec
                dirty = True
            words = rec.get('words') or []
            w_p0 = float(rec.get('p0', p0))
        for side, word, ws, we in _midword_hits(words, cut_in, cut_out, w_p0, margin=margin):
            at = cut_in if side == 'đầu' else cut_out
            out.append(f'{k}: điểm cắt {side} ({at:.2f} s) cắt giữa từ "{word}" (Whisper {ws:.2f}–{we:.2f} s, F4 v5.2): '
                       f'dời mốc {"in" if side == "đầu" else "dur"} ra ngoài từ')
    if dirty and cache_p.parent.exists():
        rz.save_json(cache_p, cache)
    return out
