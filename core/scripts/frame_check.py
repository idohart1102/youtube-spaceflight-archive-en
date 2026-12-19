"""Cổng frame-check: soi KHUNG ĐÃ RENDER của cảnh có chuyển động, sau render chương và TRƯỚC chấm chương (sổ lỗi 83, E004 ch00).

  .venv/bin/python core/scripts/frame_check.py E004 --chapter ch00     # kiểm chương, ghi cổng frame-check:ch00 + trang ảnh ghép
  .venv/bin/python core/scripts/frame_check.py E004 --chapters         # mọi chương
  thêm --force để kiểm lại cả cảnh đã có kết quả cùng vân tay

Vì sao: ảnh ghép (contact_sheet.py) chỉ cho thấy khung đầu/giữa/cuối TĨNH của asset, không có chuyển động camera. Hai lỗi E004 ch00
(chuyển động đẩy trang lệch làm 3/4 khung đen; Trái Đất lệch tâm trong sa bàn) chỉ lộ sau render. Bước này đọc đúng file
cảnh đã render (build/chunks/<id>__final_<băm>.mp4, không đổi băm render) và trích khung đầu / giữa / cuối.

Cảnh được kiểm (`needs_check`): sa bàn, minh họa, doc có focus, ảnh tĩnh có motion (mặc định in), clip có push, cảnh có unify.
Clip đứng yên, ảnh motion none, màn đen: bỏ qua (đạt, không tốn kiểm).
Kiểm tự động (ngưỡng ở core/config.yaml khối frame_check):
 1. Vùng đen/trống: lưới 16x9, ô có độ sáng trung bình < empty_luma là ô trống. Đo theo THAY ĐỔI so với chính cảnh (khung ít trống
    nhất TRƯỚC khung đang xét là tham chiếu; khung đầu không bị báo vì doc mở bằng cả trang rồi đẩy vào): khung trống hơn tham chiếu quá empty_jump và > empty_min là lỗi (đẩy trang lệch làm trống khung).
    Không đo theo tỷ lệ tối tuyệt đối: thẻ chữ/sơ đồ nền lưới tối và ảnh thật vốn tối (không gian) không bị báo. Sa bàn/minh họa
    khung đầu trống do phần tử hiện dần không bị báo; chỉ còn đúng nền (>= bg_pure) ở khung giữa/cuối dù cảnh khai có phần tử là lỗi.
 2. Chủ thể (lớp PNG `layers` lớn nhất của minh họa; vật lớn nhất của sa bàn): tính hộp alpha thật của PNG, chiếu qua camera
    (Illus: translate + scale quanh 50% 60%; parallax lớp) tại khung đầu/giữa/cuối. Trượt khi hộp alpha bị cắt mép khung quá
    cut_max diện tích (mà khung đầu không bị cắt sẵn: chủ ý cắt thì cho qua), hoặc tâm chủ thể ra ngoài vùng an toàn, hoặc tâm trôi
    quá drift_max (theo bề khung) giữa khung đầu và khung cuối.
 3. Chữ/nhãn tràn khung: phần tử text của minh họa và nhãn vật sa bàn (ước lượng bề ngang theo cỡ chữ) vượt ra ngoài khung quá text_margin.
Kết quả mỗi cảnh giữ theo vân tay (sig của render.plan_chunks + thông số ngưỡng + mã file này): cảnh không đổi thì không kiểm lại.
Xuất: qa/frame_check/<chNN>.jpg (ảnh ghép khung render, mỗi hàng một cảnh, 3 khung, lỗi tô đỏ), qa/frame_check/<chNN>.md (báo cáo),
qa/frame_check.json (kết quả theo cảnh). Cổng `frame-check:<chNN>` ghi bằng người ghi frame_check.py; vân tay = sig các cảnh của chương.
Có lỗi: cổng KHÔNG ĐẠT, chỉ ra cảnh; gemini_run.py --role qc-chapter từ chối chấm tới khi cổng ĐẠT ở bản hiện tại. Sửa cảnh, render lại, chạy lại.
Ngoại lệ (chỉ Opus): status.py override E004 --gate frame-check:ch00 --reason "...".
"""
import argparse
import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import rz

K = rz.CFG.get('frame_check') or {}
EMPTY_LUMA = float(K.get('empty_luma', 14))
EMPTY_JUMP = float(K.get('empty_jump', 0.25))
EMPTY_MIN = float(K.get('empty_min', 0.5))
BG_PURE = float(K.get('bg_pure', 0.985))
CUT_MAX = float(K.get('cut_max', 0.10))
SAFE_X = tuple(K.get('safe_x', (0.10, 0.90)))
SAFE_Y = tuple(K.get('safe_y', (0.08, 0.92)))
DRIFT_MAX = float(K.get('drift_max', 0.25))
TEXT_MARGIN = float(K.get('text_margin', 0.01))
SW, SH = 480, 270           # cỡ khung phân tích/ảnh ghép
W, H = 1920, 1080
ORIGIN = (0.5, 0.6)         # transformOrigin của camera Illus.tsx
_STORE_LOCK = threading.Lock()


def code_sha() -> str:
    return rz.file_sha(Path(__file__)) + rz.sha(dict(K))


def applies(ep) -> bool:
    """Tập từ frame_check.from (mặc định E004) phải qua cổng này trước khi chấm chương."""
    return rz.ep_num(ep) >= int((rz.CFG.get('frame_check') or {}).get('from', 4))


def needs_check(s) -> str:
    """Lý do cảnh cần kiểm (có chuyển động camera/minh họa/đồ họa v5.9), '' nếu cảnh tĩnh."""
    k = s.get('kind')
    if k == 'black':
        return ''
    if k == 'sabaan':
        return 'sa bàn'
    if k == 'illus':
        return 'minh họa'
    if s.get('unify'):
        return 'unify'
    if s.get('callouts') or s.get('hero') or s.get('infocard'):
        return 'đồ họa v5.9'
    if k == 'doc':
        return 'doc có focus' if s.get('focus') else ''
    if k in ('still', 'ai'):
        return 'ảnh tĩnh có motion' if s.get('motion', 'in') != 'none' else ''
    if k == 'clip':
        return 'clip có push' if s.get('push') else ''
    return ''


def frame_idx(nf: int) -> list[int]:
    """Số thứ tự khung đầu / giữa / cuối của cảnh nf khung."""
    return sorted({min(max(0, nf - 1), 1), max(0, nf // 2), max(0, nf - 2)})


# ---------- kiểm điểm ảnh ----------
def empty_ratio(img: np.ndarray) -> float:
    """Tỉ lệ ô lưới 16x9 có độ sáng trung bình < empty_luma. img: HxWx3 uint8."""
    y = img.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    h, w = y.shape
    cells = y[:h // 9 * 9, :w // 16 * 16].reshape(9, h // 9, 16, w // 16).mean(axis=(1, 3))
    return float((cells < EMPTY_LUMA).mean())


def has_content(s: dict) -> bool:
    """Cảnh tổng hợp khai báo phần tử/lớp/vật hiện ra (nên khung cuối không thể chỉ còn nền)."""
    if s.get('kind') == 'illus':
        il = s.get('illus') or {}
        return bool(il.get('items') or il.get('layers') or il.get('under'))
    if s.get('kind') == 'sabaan':
        return bool((s.get('sabaan') or {}).get('items'))
    return False


def pixel_issues(frames: list[np.ndarray], kind: str, scene: dict | None = None) -> tuple[list[str], dict]:
    """Đen/trống tính theo THAY ĐỔI so với chính cảnh: khung tham chiếu = khung ít trống nhất TRƯỚC khung đang xét (khung đầu không bị báo: doc mở bằng cả trang rồi đẩy vào). Khung giữa/cuối
    trống hơn tham chiếu quá empty_jump (và > empty_min) là chuyển động đẩy nội dung ra ngoài. Không đo theo tỷ lệ tối tuyệt đối:
    thẻ chữ/sơ đồ nền lưới tối (chữ chiếm vài % khung) và ảnh thật vốn tối (không gian) không bị báo. Khung đầu của sa bàn/minh họa
    (phần tử hiện từ 0,2-1,2 s) làm tham chiếu thì chỉ thấp hơn nền; khung giữa/cuối của sa bàn/minh họa chỉ còn đúng nền bộ áo
    (trống >= bg_pure) trong khi cảnh khai có phần tử là lỗi (nội dung bị đẩy hẳn ra ngoài khung)."""
    er = [empty_ratio(f) for f in frames]
    names = ['đầu', 'giữa', 'cuối'] if len(frames) == 3 else [str(i) for i in range(len(frames))]
    scene = scene or {}
    synthetic = kind in ('sabaan', 'illus')
    issues = []
    for i in range(1, len(er)):  # khung đầu không bao giờ bị báo: không có gì trước nó để so (doc bắt đầu từ cả trang rồi mới đẩy vào)
        ref = min(er[:i])
        if er[i] > EMPTY_MIN and er[i] - ref > EMPTY_JUMP:
            issues.append(f'khung {names[i]} trống/đen {er[i]:.0%} (khung tốt hơn trước đó của cảnh {ref:.0%}): chuyển động đẩy nội dung ra ngoài khung')
    if not synthetic and not any('trống/đen' in x for x in issues):  # tư liệu thật: ảnh vốn tối thì được, nhưng khung ĐEN HẲN sau khung có hình là đẩy ra ngoài ảnh
        blk = [i for i in range(1, len(er)) if er[i] >= 0.999 and min(er[:i]) < 0.99]
        if blk:
            issues.append(f'khung {names[blk[0]]} đen hẳn sau khung có hình ở đầu cảnh: chuyển động đẩy ra ngoài ảnh')
    if synthetic and has_content(scene) and len(er) > 1:
        pure = [i for i in range(1, len(er)) if er[i] >= BG_PURE]
        if pure and not any('trống/đen' in x for x in issues):
            issues.append(f'khung {names[pure[0]]} chỉ còn nền ({er[pure[0]]:.0%}) dù cảnh khai có phần tử: nội dung bị đẩy ra ngoài khung')
    return issues, {'empty': [round(e, 3) for e in er]}


# ---------- kiểm hình học chủ thể ----------
def alpha_bbox(path: Path) -> tuple[float, float, float, float, float] | None:
    """(x0, y0, x1, y1, tỉ lệ cao/rộng của ảnh) theo phần trăm ảnh của vùng alpha > 8%; None nếu không đọc được."""
    try:
        im = Image.open(path)
        a = np.asarray(im.convert('RGBA'))[..., 3] if (im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info) else None
        h, w = im.height, im.width
    except Exception:  # noqa: BLE001
        return None
    if a is None or a.min() > 250:
        return (0.0, 0.0, 1.0, 1.0, h / w)
    ys, xs = np.where(a > 20)
    if not len(xs):
        return None
    return (xs.min() / w, ys.min() / h, (xs.max() + 1) / w, (ys.max() + 1) / h, h / w)


def _smooth(k: float) -> float:
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def _cam(il: dict, k: float):
    cf = (il.get('camera') or {}).get('from') or {}
    ct = (il.get('camera') or {}).get('to') or cf
    e = _smooth(k)
    g = lambda d, key, dv: d.get(key, dv) if d.get(key) is not None else dv  # noqa: E731
    lerp = lambda key, dv: g(cf, key, dv) + (g(ct, key, dv) - g(cf, key, dv)) * e  # noqa: E731
    return lerp('s', 1.0), lerp('x', 0.0), lerp('y', 0.0), lerp('tilt', 0.0)


def _project(px, py, cam):
    """Điểm px trong khung 1920x1080 chưa qua camera → sau camera (scale(s) translate(tx,ty) quanh ORIGIN)."""
    s, tx, ty, _ = cam
    ox, oy = ORIGIN[0] * W, ORIGIN[1] * H
    return ox + s * (px + tx - ox), oy + s * (py + ty - oy)


def subject_boxes(s: dict, pub: Path, k: float) -> list[dict]:
    """Hộp chủ thể (tọa độ khung 0..1) tại tiến độ k của cảnh: [{name, box:(x0,y0,x1,y1), full:(diện tích hộp đầy đủ)}], lớn nhất đầu tiên."""
    out = []
    if s.get('kind') == 'illus':
        il = s.get('illus') or {}
        cam = _cam(il, k)
        for ly in il.get('layers') or []:
            bb = alpha_bbox(pub / ly['src'])
            if not bb:
                continue
            wpx = ly['w'] * W
            hpx = wpx * bb[4]
            dx = (ly.get('depth') or 0) * (ly.get('pan') if ly.get('pan') is not None else 40) * (k - 0.5)
            sc = 1 + (ly.get('depth') or 0) * 0.04 * k
            cx0, cy0 = ly['x'] * W, ly['y'] * H
            left, top = cx0 - wpx / 2, (ly['y'] - (ly.get('h') or ly['w']) / 2) * H
            icx, icy = left + wpx / 2, top + hpx / 2     # scale của lớp quanh tâm ảnh
            pts = []
            for fx, fy in ((bb[0], bb[1]), (bb[2], bb[3])):
                px = icx + (left + fx * wpx - icx) * sc + dx
                py = icy + (top + fy * hpx - icy) * sc
                pts.append(_project(px, py, cam))
            out.append({'name': ly['src'], 'box': (pts[0][0] / W, pts[0][1] / H, pts[1][0] / W, pts[1][1] / H), 'tilt': cam[3]})
    elif s.get('kind') == 'sabaan':
        for it in (s.get('sabaan') or {}).get('items') or []:
            bb = alpha_bbox(pub / it['src'])
            if not bb:
                continue
            x, y = it['x'], it['y']
            if it.get('moveTo'):
                m = it['moveTo']
                d = max(1e-6, s['end'] - s['start'])
                m0, m1 = (m['at'] - s['start']) / d, (m['at'] + m['dur'] - s['start']) / d
                kk = _smooth((k - m0) / max(1e-6, m1 - m0))
                x, y = x + (m['x'] - x) * kk, y + (m['y'] - y) * kk
            wf = it['w']
            hf = wf * W * bb[4] / H
            out.append({'name': it['src'], 'box': (x + (bb[0] - 0.5) * wf, y + (bb[1] - 0.5) * hf, x + (bb[2] - 0.5) * wf, y + (bb[3] - 0.5) * hf),
                        'tilt': 0.0, 'w': wf})
    out.sort(key=lambda b: -(b['box'][2] - b['box'][0]) * (b['box'][3] - b['box'][1]))
    return out


def _cut(box) -> float:
    x0, y0, x1, y1 = box
    a = max(1e-9, (x1 - x0) * (y1 - y0))
    vis = max(0.0, min(x1, 1) - max(x0, 0)) * max(0.0, min(y1, 1) - max(y0, 0))
    return 1 - vis / a


def geom_issues(s: dict, pub: Path) -> tuple[list[str], dict]:
    """Chủ thể lớn nhất bị cắt mép khung / ra ngoài vùng an toàn / trôi tâm; chữ tràn khung. Dùng hộp alpha thật của PNG."""
    issues, met = [], {}
    if s.get('kind') in ('illus', 'sabaan'):
        ks = (0.0, 0.5, 1.0)
        per = [subject_boxes(s, pub, k) for k in ks]
        if per[0] and all(per):
            n = per[0][0]['name']
            tr = [next((b for b in p if b['name'] == n), p[0])['box'] for p in per]
            centers = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in tr]
            cuts = [_cut(b) for b in tr]
            met['subject'] = {'name': n, 'centers': [[round(c[0], 3), round(c[1], 3)] for c in centers], 'cut': [round(c, 3) for c in cuts]}
            tag = ['đầu', 'giữa', 'cuối']
            for i in range(1, 3):
                if cuts[i] > CUT_MAX and cuts[i] - cuts[0] > CUT_MAX:
                    issues.append(f'chủ thể {n} bị cắt mép khung {cuts[i]:.0%} ở khung {tag[i]} (khung đầu {cuts[0]:.0%})')
            for i, (cx, cy) in enumerate(centers):
                if not (SAFE_X[0] <= cx <= SAFE_X[1] and SAFE_Y[0] <= cy <= SAFE_Y[1]) and (i == 0 or cuts[i] <= CUT_MAX):
                    issues.append(f'tâm chủ thể {n} lệch ra ngoài vùng an toàn ở khung {tag[i]} ({cx:.2f}, {cy:.2f})')
                    break
            drift = max(abs(centers[2][0] - centers[0][0]), abs(centers[2][1] - centers[0][1]) * H / W)
            if drift > DRIFT_MAX:
                issues.append(f'tâm chủ thể {n} trôi {drift:.0%} bề khung từ đầu tới cuối cảnh (lệch tâm khi chuyển động)')
    issues += text_issues(s)
    return issues, met


def text_issues(s: dict) -> list[str]:
    """Chữ/nhãn tràn khung (ước lượng bề ngang: mono 0,62 cỡ chữ, sans 0,55; nhãn sa bàn 30 px + giãn 3 px)."""
    out = []
    if s.get('kind') == 'illus':
        il = s.get('illus') or {}
        for k in (0.0, 0.5, 1.0):
            cam = _cam(il, k)
            for el in il.get('items') or []:
                if el.get('tag') != 'text' or not el.get('text'):
                    continue
                size = el.get('size') or 30
                wt = len(el['text']) * size * (0.55 if el.get('font') == 'sans' else 0.62) + (0 if el.get('font') == 'sans' else 2 * len(el['text']))
                anc = el.get('anchor') or 'start'
                x0 = el['x'] - (wt / 2 if anc == 'middle' else wt if anc == 'end' else 0)
                (a0, b0), (a1, b1) = _project(x0, el['y'] - size, cam), _project(x0 + wt, el['y'], cam)
                if a0 < -TEXT_MARGIN * W or a1 > W * (1 + TEXT_MARGIN) or b0 < -TEXT_MARGIN * H or b1 > H * (1 + TEXT_MARGIN):
                    out.append(f"chữ „{el['text'][:30]}“ tràn khung (x {a0 / W:.2f}..{a1 / W:.2f}, y {b0 / H:.2f}..{b1 / H:.2f})")
                    break
            if out:
                break
    elif s.get('kind') == 'sabaan':
        for it in (s.get('sabaan') or {}).get('items') or []:
            lab = it.get('label')
            if not lab:
                continue
            wt = len(lab) * 33
            xs = [it['x']] + ([it['moveTo']['x']] if it.get('moveTo') else [])
            if any((x * W - wt / 2) < -TEXT_MARGIN * W or (x * W + wt / 2) > W * (1 + TEXT_MARGIN) for x in xs):
                out.append(f'nhãn „{lab[:30]}“ tràn khung ngang')
    return out


# ---------- V6 (v5.4): quét va chạm pixel thật đồ họa v5.9 ----------
def _animated_subject_mask(s: dict, pub: Path, k: float, amin: int = 32) -> np.ndarray | None:
    """Mặt nạ pixel thật (HxW bool, alpha > amin) của mọi lớp PNG chủ thể tại tiến độ k (0..1),
    có tính chuyển động camera/parallax (Illus.tsx) và moveTo (sabaan)."""
    placed = []
    if s.get('kind') == 'illus':
        il = s.get('illus') or {}
        cam = _cam(il, k)
        for ly in il.get('layers') or []:
            if not all(isinstance(ly.get(f), (int, float)) for f in ('x', 'y', 'w')):
                continue
            p = pub / ly['src']
            if not p.exists():
                continue
            wpx = float(ly['w']) * W
            try:
                with Image.open(p) as im:
                    asp = im.height / max(1, im.width)
            except OSError:
                continue
            hpx = wpx * asp
            dx = (ly.get('depth') or 0) * (ly.get('pan') if ly.get('pan') is not None else 40) * (k - 0.5)
            sc = 1.0 + (ly.get('depth') or 0) * 0.04 * k
            left = float(ly['x']) * W - wpx / 2.0
            top = (float(ly['y']) - float(ly.get('h') or ly['w']) / 2.0) * H
            icx, icy = left + wpx / 2.0, top + hpx / 2.0
            x0_raw = icx + (left - icx) * sc + dx
            y0_raw = icy + (top - icy) * sc
            x1_raw = icx + (left + wpx - icx) * sc + dx
            y1_raw = icy + (top + hpx - icy) * sc
            p0 = _project(x0_raw, y0_raw, cam)
            p1 = _project(x1_raw, y1_raw, cam)
            placed.append((p, p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]))
    elif s.get('kind') == 'sabaan':
        for it in (s.get('sabaan') or {}).get('items') or []:
            p = pub / it['src']
            if not p.exists():
                continue
            x, y = float(it['x']), float(it['y'])
            if it.get('moveTo'):
                m = it['moveTo']
                d = max(1e-6, float(s.get('end', 1.0)) - float(s.get('start', 0.0)))
                m0 = (float(m['at']) - float(s.get('start', 0.0))) / d
                m1 = (float(m['at']) + float(m['dur']) - float(s.get('start', 0.0))) / d
                kk = _smooth((k - m0) / max(1e-6, m1 - m0))
                x = x + (float(m['x']) - x) * kk
                y = y + (float(m['y']) - y) * kk
            wpx = float(it['w']) * W
            try:
                with Image.open(p) as im:
                    hpx = wpx * im.height / max(1, im.width)
            except OSError:
                continue
            placed.append((p, x * W - wpx / 2.0, y * H - hpx / 2.0, wpx, hpx))
    elif s.get('kind') in ('still', 'ai') and s.get('src'):
        # hỗ trợ ảnh tách nền PNG có alpha < 255
        p = pub / s['src']
        if p.exists() and p.suffix.lower() == '.png':
            try:
                with Image.open(p) as im:
                    if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info:
                        a = np.asarray(im.convert('RGBA').getchannel('A'))
                        if a.min() < 250:
                            placed.append((p, 0.0, 0.0, float(W), float(H)))
            except OSError:
                pass
    if not placed:
        return None
    canvas = Image.new('L', (W, H), 0)
    for p, x0, y0, wp, hp in placed:
        wi, hi = max(1, round(wp)), max(1, round(hp))
        try:
            with Image.open(p) as im:
                a = im.convert('RGBA').getchannel('A')
                m = a.resize((wi, hi), Image.BILINEAR).point(lambda v: 255 if v > amin else 0)
            canvas.paste(m, (round(x0), round(y0)), m)
        except OSError:
            continue
    arr = np.asarray(canvas) > 0
    return arr if arr.any() else None


def v59_collision_issues(s: dict, pub: Path, epi: dict | None = None) -> list[str]:
    """V6 (v5.4): quét va chạm pixel thật giữa hộp chữ v5.9 (callout / hero / infocard — đồng bộ tọa độ V59.tsx & Callout.tsx
    qua plan_lint) với mặt nạ alpha > 32 của chủ thể PNG (tại khung đầu/giữa/cuối có tính chuyển động camera/moveTo)
    và vùng ChapterBar59 + đáy 40 px."""
    import plan_lint  # noqa: PLC0415
    V = rz.CFG.get('v59') or {}
    amin = int(V.get('alpha_min', 32))
    safe_y = H - int(V.get('bottom_safe_px', 40))       # 1040 px (V59.bottomSafe = 40)
    bar_top = H - 40 - 30                               # 1010 px (V59.bar: bottom=40, height=30)
    bar_box = (64.0, float(bar_top), float(W - 64), float(safe_y))

    il = s.get('illus') or {}
    calls = list(il.get('callouts') or []) + list(s.get('callouts') or [])
    hero = s.get('hero') if isinstance(s.get('hero'), dict) else None
    ic = s.get('infocard') if isinstance(s.get('infocard'), dict) else None
    if not (calls or hero or ic):
        return []

    otons = (epi or {}).get('otons') or []
    ch_bars = (epi or {}).get('chapter_bars') or {}
    ch_id = str(s.get('ch') or '')
    has_bar = bool(ch_bars.get(ch_id)) or (bool(epi and epi.get('cards59')) and ch_id not in ('', 'ch00'))

    def in_oton(a0: float, a1: float) -> bool:
        return any(a0 < float(o['start']) + float(o['dur']) and float(o['start']) < a1 for o in otons)

    s0, s1 = float(s.get('start', 0.0)), float(s.get('end', 1.0))
    boxes: list[tuple[str, tuple[float, float, float, float], float, float]] = []
    for c in calls:
        if all(isinstance(c.get(f), (int, float)) for f in ('ax', 'ay', 'ex', 'ey', 'lx')):
            boxes.append((f'callout "{c.get("text", "")}"', plan_lint.callout_box(c),
                          float(c.get('at', s0)), float(c.get('until', s1))))
    if hero:
        h_norm = {**hero, 'at': hero.get('at') if hero.get('at') in ('bl', 'tl') else (hero.get('pos') or 'bl')}
        h_s = float(hero.get('start', s0))
        h_e = h_s + float(hero.get('dur', 4.0))
        boxes.append((f'hero "{hero.get("head", "")}"', plan_lint.hero_box(h_norm), h_s, h_e))
    if ic:
        ic_s = float(ic.get('start', s0))
        ic_e = ic_s + float(ic.get('dur', 3.5))
        boxes.append((f'infocard "{ic.get("text", "")}"', plan_lint.card2_box(ic.get('text', ''), top=in_oton(ic_s, ic_e)),
                      ic_s, ic_e))

    issues: list[str] = []
    seen: set[str] = set()

    def add(msg: str, key: str):
        if key not in seen:
            seen.add(key)
            issues.append(msg)

    # 1. Kiểm hộp chữ với vùng đáy 40 px và ChapterBar59
    for lab, b, *_ in boxes:
        if b[3] > safe_y + 0.5:
            add(f'v5.9 {lab} xâm phạm vùng đáy 40 px (y={b[3]:.0f} > {safe_y})', f'safe:{lab}')
        if has_bar and plan_lint._gap(b, bar_box) < 0:
            add(f'v5.9 {lab} đè thanh chương ChapterBar59 (y={b[1]:.0f}..{b[3]:.0f} vs bar {bar_top}..{safe_y})', f'bar:{lab}')

    # 2. Kiểm giao cắt pixel thật giữa hộp chữ và mặt nạ alpha > 32 của chủ thể PNG qua các khung (đầu/giữa/cuối)
    frame_labels = ((0.0, 'đầu'), (0.5, 'giữa'), (1.0, 'cuối'))
    for k, flab in frame_labels:
        t_cur = s0 + (s1 - s0) * k
        mask = _animated_subject_mask(s, pub, k, amin=amin)
        if mask is None:
            continue
        if has_bar and int(mask[bar_top:, :].sum()) > 0:
            low_y = int(max(i for i in range(bar_top, H) if mask[i].any()))
            add(f'v5.9 chủ thể PNG đè vùng ChapterBar59 / đáy 40 px ở khung {flab} (xuống tới y={low_y} px > {bar_top} px)', 'subj:bar')
        for lab, (x0, y0, x1, y1), t0, t1 in boxes:
            if not (t0 - 0.05 <= t_cur <= t1 + 0.05):
                continue
            X0, Y0 = max(0, int(round(x0 - 4))), max(0, int(round(y0 - 4)))
            X1, Y1 = min(W, int(round(x1 + 4))), min(H, int(round(y1 + 4)))
            if X1 <= X0 or Y1 <= Y0:
                continue
            sub = mask[Y0:Y1, X0:X1]
            hit = int(sub.sum())
            area = max(1, (X1 - X0) * (Y1 - Y0))
            if hit > 0.005 * area:
                add(f'v5.9 {lab} đè pixel chủ thể PNG ở khung {flab} ({hit} px alpha>{amin}, {100 * hit / area:.1f}% hộp chữ)',
                    f'pix:{lab}')
    return issues


# ---------- trích khung và chạy ----------
def grab_frames(chunk: Path, nf: int) -> list[np.ndarray]:
    """Khung đầu/giữa/cuối của file cảnh đã render, thu về SWxSH RGB."""
    idx = frame_idx(nf)
    sel = '+'.join(f'eq(n\\,{i})' for i in idx)
    for sync in (['-fps_mode', 'passthrough'], ['-vsync', '0']):  # ffmpeg mới bỏ -vsync, bản cũ chưa có -fps_mode
        r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(chunk), '-vf', f'select={sel},scale={SW}:{SH}', *sync,
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        if r.returncode == 0:
            break
    n = SW * SH * 3
    buf = r.stdout
    got = [np.frombuffer(buf[i * n:(i + 1) * n], dtype=np.uint8).reshape(SH, SW, 3) for i in range(len(buf) // n)]
    return got


def blank_runs(chunk: Path, fps: float, step: float = 0.5) -> list[float]:
    """Tỉ lệ trống (empty_ratio) của khung lấy mỗi `step` giây trong file cảnh đã render (A2, 2026-12-07)."""
    every = max(1, round(fps * step))
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(chunk), '-vf',
                        f"select=not(mod(n\\,{every})),scale={SW}:{SH}", '-fps_mode', 'passthrough', '-f', 'rawvideo',
                        '-pix_fmt', 'rgb24', '-'], capture_output=True)
    n = SW * SH * 3
    return [empty_ratio(np.frombuffer(r.stdout[i * n:(i + 1) * n], dtype=np.uint8).reshape(SH, SW, 3))
            for i in range(len(r.stdout) // n)]


def blank_issue(er: list[float], step: float = 0.5) -> str | None:
    """Sa bàn/minh họa để khung chỉ còn nền (lưới tối + logo) liền quá blank_max_s giây (cả ở đầu cảnh: phần tử hiện muộn).
    Phiếu chương lượt đầu E005 ch03, ch10: 4-5 giây khung trống đúng câu then chốt, ảnh ghép không thấy (khung lấy sau khi đã hiện)."""
    lim = float(K.get('blank_max_s', 2.0))
    run = best = 0
    for e in er:
        run = run + 1 if e >= BG_PURE else 0
        best = max(best, run)
    return (f'khung chỉ còn nền (lưới/logo, không hình không chữ) liền {best * step:.1f} s (tối đa {lim:.1f} s): cho phần tử hiện sớm '
            'hoặc rút cảnh') if best * step > lim else None


def analyze_scene(s: dict, frames: list[np.ndarray], pub: Path, epi: dict | None = None) -> dict:
    issues, met = pixel_issues(frames, s.get('kind', ''), s)
    gi, gm = geom_issues(s, pub)
    v59_i = v59_collision_issues(s, pub, epi=epi)
    return {'issues': issues + gi + v59_i, 'metrics': {**met, **gm}}


def chapter_sig(chunks_ch) -> str:
    return rz.sha([c['sig'] for c in chunks_ch], code_sha())


def sheet(ep, ch, rows) -> Path:
    """Trang ảnh ghép khung render của chương: mỗi hàng một cảnh (đầu/giữa/cuối), lỗi tô đỏ."""
    try:
        font = ImageFont.truetype(str(rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexMono-Regular.ttf'), 15)
    except Exception:  # noqa: BLE001
        font = ImageFont.load_default()
    LEFT, RH = 330, SH // 2 + 6
    tw, th = SW // 2, SH // 2
    out_dir = ep / 'qa' / 'frame_check'
    out_dir.mkdir(parents=True, exist_ok=True)
    per = 8
    pages = [rows[i:i + per] for i in range(0, max(1, len(rows)), per)] or [[]]
    paths = []
    for pi, pg in enumerate(pages):
        im = Image.new('RGB', (LEFT + 3 * tw + 8, max(1, len(pg)) * RH + 4), (18, 18, 22))
        d = ImageDraw.Draw(im)
        for r, row in enumerate(pg):
            y = r * RH + 2
            bad = bool(row['issues'])
            d.text((6, y + 2), f"{row['id']}  {row['kind']}  {row['reason']}", fill=(255, 120, 120) if bad else (220, 220, 220), font=font)
            for j, line in enumerate((row['issues'] or ['ĐẠT'])[:5]):
                d.text((6, y + 22 + 18 * j), line[:44], fill=(255, 120, 120) if bad else (120, 200, 120), font=font)
            for j, fr in enumerate(row['frames'][:3]):
                im.paste(Image.fromarray(fr).resize((tw, th)), (LEFT + j * tw, y))
            if bad:
                d.rectangle((LEFT - 2, y - 1, LEFT + 3 * tw + 1, y + th), outline=(220, 40, 40), width=2)
        p = out_dir / (f'{ch}.jpg' if len(pages) == 1 else f'{ch}_p{pi + 1}.jpg')
        im.save(p, quality=88)
        paths.append(p)
    return paths[0]


def check_chapter(ep, ch, force=False, chunks=None, epi=None, log=True) -> dict:
    """Kiểm chương ch; trả {'ok', 'rows', 'sig', 'cached'}. Ghi qa/frame_check.json, ảnh ghép, báo cáo, cổng frame-check:<ch>."""
    import render  # noqa: PLC0415
    epi = epi or rz.load_json(ep / 'build' / 'episode.json')
    chunks = chunks or render.plan_chunks(ep, epi, 'final')[0]
    cs = [c for c in chunks if c['ch'] == ch]
    if not cs:
        raise SystemExit(f'không có cảnh nào thuộc {ch}')
    scenes = {s['id']: s for s in epi['scenes']}
    pub = ep / 'build' / 'public'
    store_p = ep / 'qa' / 'frame_check.json'
    with _STORE_LOCK:
        store = rz.load_json(store_p, {}) or {}
    cv = code_sha()
    rows, missing, updates = [], [], {}
    for c in cs:
        s = scenes[c['id']]
        reason = needs_check(s)
        if not reason:
            continue
        chunk = Path(c['out'])
        if not chunk.exists():
            missing.append(c['id'])
            continue
        key = rz.sha(c['sig'], cv)
        rec = store.get(c['id'])
        nf = c['to'] - c['from'] + 1
        frames = grab_frames(chunk, nf)
        if not frames:
            missing.append(c['id'])
            continue
        if rec and rec.get('key') == key and not force:
            res = {'issues': rec['issues'], 'metrics': rec.get('metrics', {})}
            cached = True
        else:
            res = analyze_scene(s, frames, pub, epi=epi)
            if s.get('kind') in ('sabaan', 'illus') and rz.ep_num(ep) >= int(K.get('blank_from', 6)):
                bi = blank_issue(blank_runs(chunk, render.FPS))
                if bi:
                    res['issues'].append(bi)
            updates[c['id']] = {'key': key, 'issues': res['issues'], 'metrics': res['metrics'], 'ts': rz.now()}
            cached = False
        rows.append({'id': c['id'], 'kind': s['kind'], 'reason': reason, 'issues': res['issues'], 'frames': frames, 'cached': cached})
    if missing:
        raise SystemExit(f'chưa có file render của cảnh {", ".join(missing)}: chạy render.py --chapter {ch} (bản thật) trước')
    with _STORE_LOCK:
        cur = rz.load_json(store_p, {}) or {}
        cur.update(updates)
        store_clean = {k: v for k, v in cur.items() if k in scenes}
        store_p.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = store_p.with_name(f'.{store_p.name}.{threading.get_ident()}.tmp')
        tmp_p.write_text(json.dumps(store_clean, ensure_ascii=False, indent=2), encoding='utf-8')
        os.replace(tmp_p, store_p)
    page = sheet(ep, ch, rows)
    bad = [r for r in rows if r['issues']]
    rep = ep / 'qa' / 'frame_check' / f'{ch}.md'
    lines = [f'# frame-check {ch}: {"KHÔNG ĐẠT" if bad else "ĐẠT"}', '',
             f'{len(rows)} cảnh có chuyển động đã kiểm ({sum(1 for r in rows if r["cached"])} giữ kết quả cũ theo vân tay); ảnh ghép: {page.name}', '']
    lines += [f"- {r['id']} ({r['kind']}, {r['reason']}): " + '; '.join(r['issues']) for r in bad] or ['Không có lỗi.']
    rep.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    sig = chapter_sig(cs)
    verdict = 'KHÔNG ĐẠT' if bad else 'ĐẠT'
    if log:
        rz.gate_log(ep, f'frame-check:{ch}', verdict, 'frame_check.py', out=rep, note='; '.join(f"{r['id']}: {r['issues'][0]}" for r in bad)[:400] or f'{len(rows)} cảnh',
                    in_sha=sig)
    return {'ok': not bad, 'rows': rows, 'sig': sig, 'report': rep, 'page': page}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--chapter', default='', help='một chương hoặc nhiều chương cách dấu phẩy (vd ch01,ch02,ch03; v5.3)')
    ap.add_argument('--chapters', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--jobs', type=int, default=0, help='số chương kiểm song song (trần v53.parallel_chapters_max=4)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    import render  # noqa: PLC0415
    epi = rz.load_json(ep / 'build' / 'episode.json')
    chunks = render.plan_chunks(ep, epi, 'final')[0]
    chs = sorted({c['ch'] for c in chunks}) if a.chapters else [c.strip() for c in a.chapter.split(',') if c.strip()]
    for ch in chs:
        rz.assert_gate_allowed(ep, f'frame-check:{ch}')
    if not chs:
        sys.exit('chọn --chapter chNN[,chMM,...] hoặc --chapters')
    max_par = int((rz.CFG.get('v53') or {}).get('parallel_chapters_max', 4))
    jobs = min(len(chs), max_par, a.jobs if a.jobs > 0 else (int((rz.CFG.get('v53') or {}).get('parallel_chapters_default', 3)) if len(chs) > 1 else 1))
    worst = 0
    with rz.heavy_slot('frame-check ' + ','.join(chs), rz.code_of(ep)):  # v1.7.2: cả lô chương trong 1 slot việc nặng toàn máy
        if jobs > 1:
            from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
            with ThreadPoolExecutor(max_workers=jobs) as ex:
                results = list(ex.map(lambda ch: (ch, check_chapter(ep, ch, a.force, chunks, epi)), chs))
        else:
            results = [(ch, check_chapter(ep, ch, a.force, chunks, epi)) for ch in chs]
    for ch, r in results:
        bad = [x for x in r['rows'] if x['issues']]
        print(f"{ch}: {'ĐẠT' if r['ok'] else 'KHÔNG ĐẠT'} ({len(r['rows'])} cảnh) → {r['page']}")
        for x in bad:
            print(f"  {x['id']}: " + '; '.join(x['issues']))
        worst |= 0 if r['ok'] else 1
    sys.exit(worst)


if __name__ == '__main__':
    main()
