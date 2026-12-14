"""Hướng máy quay chậm (Ken Burns) cho ảnh tĩnh, chọn theo NỘI DUNG của chính cảnh, không theo vị trí (sổ lỗi 85).

Lỗi cũ (E004, script tập mkedl2): hướng gán theo số thứ tự cảnh nên thêm/bớt một cảnh làm đổi hướng ở mọi cảnh sau, chữ ký
chương đổi, phải render và chấm lại cả dây chuyền. Ở đây:
  - hướng gốc `base(cảnh)` = băm sha1 của (mã ảnh/nguồn, điểm vào `in`, caption) → 1 trong 4 hướng; cùng nội dung, cùng hướng,
    ở bất kỳ vị trí nào;
  - tránh hai cảnh kề cùng hướng bằng luật cục bộ chỉ nhìn cảnh LIỀN TRƯỚC, và chỉ nhìn HƯỚNG GỐC (hoặc `motion` khai tay) của nó,
    không nhìn hướng đã điều chỉnh: nên không lan truyền. Thêm/bớt một cảnh chỉ có thể đổi hướng đúng cảnh liền sau chỗ đó;
  - cảnh trùng hướng gốc với cảnh trước thì lấy hướng thay thế cũng từ băm của chính nó (không phải +1 cố định).
Giới hạn đã biết: cảnh được dịch hướng có thể trùng hướng gốc của cảnh liền sau (chỉ nhìn một cảnh trước thì không tránh hết; ~10% cặp kề, đổi lại không lan truyền; không phải lỗi chặn).

Dùng: `motion: "auto"` ở cảnh still/ai trong edl.json (hoặc bỏ trống `motion` khi `motion_auto.default_from` đã tới). Máy giải ở
timeline.py; episode.json luôn chứa hướng cụ thể. Bật theo tập: config.yaml `motion_auto` (rz.motion_auto_mode).
"""
import hashlib

DIRS = ('in', 'out', 'left', 'right')
KINDS = ('still', 'ai')


def _h(*parts) -> int:
    return int(hashlib.sha1('|'.join(str(p) for p in parts).encode('utf-8')).hexdigest(), 16)


def _key(s: dict) -> tuple:
    ref = s.get('src') or s.get('img') or ''
    return ref, s.get('in', ''), s.get('caption', '') or ''


def base(s: dict) -> str:
    return DIRS[_h(*_key(s)) % len(DIRS)]


def _declared(s: dict, auto_default: bool) -> str:
    """Hướng cố định của cảnh để so với cảnh sau: khai tay, hoặc hướng gốc nếu cảnh là auto; '' nếu không có (clip, minh họa...)."""
    m = s.get('motion')
    if s.get('kind') in KINDS and (m == 'auto' or (m is None and auto_default)):
        return base(s)
    return m if m in DIRS else ''


def resolve(scenes: list, auto_default: bool = False) -> dict:
    """{id cảnh: hướng} cho các cảnh cần giải (motion "auto", hoặc bỏ trống khi auto_default). scenes: danh sách cảnh theo edl.json."""
    out = {}
    for i, s in enumerate(scenes):
        m = s.get('motion')
        if s.get('kind') not in KINDS or not (m == 'auto' or (m is None and auto_default)):
            continue
        b = base(s)
        prev = _declared(scenes[i - 1], auto_default) if i else ''
        if b == prev:
            alt = [d for d in DIRS if d != b]
            b = alt[_h(*_key(s), 'alt') % len(alt)]
        out[s['id']] = b
    return out
