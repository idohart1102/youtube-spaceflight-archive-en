"""Kiểm phiếu đề theo lô (research/phieu-de-<ngày>.md, skill quet-song) trước khi gửi MrBeast trình Sếp.

  .venv/bin/python core/scripts/phieu_de.py check research/phieu-de-2026-12-08.md
  .venv/bin/python core/scripts/phieu_de.py floor research/phieu-de-2026-12-08.md 3     # in sàn đề nghị của đề #3

Luật (Sếp duyệt 2026-12-08, B4 tổng kết E001-E005): mỗi đề trong phiếu ghi dòng ước độ phủ tư liệu thật
("- **Độ phủ tư liệu thật (ước tính)**: **70-75%** ..."). Đề có mức ước thấp nhất dưới sàn chung (config v3.video_min_total, 75%)
phải kèm dòng sàn đề nghị để Sếp duyệt một lần cùng đề:

  - **Sàn đề nghị**: cả tập 55%, 6 phút đầu 55%, mỗi đoạn 6 phút sau 50%

(tiền lệ E005: 55%, mỗi đoạn ≥ 50%; không mức nào dưới rz.FLOOR_MIN = 50%). Thiếu thì máy chặn (thoát mã 1).
Khi mở tập, new_episode.py --phieu <file> --de <số> ghi sàn đã duyệt vào status.yaml floor_override ("Sếp quyết ...").
"""
import argparse
import re
import sys
from pathlib import Path

import rz

HEAD = re.compile(r'^###\s+(#\d+|Dự phòng)\b.*$', re.M)
PCT = re.compile(r'(\d{1,3})(?:[,.]\d+)?\s*%')


def topics(text: str) -> list[tuple[str, str, str]]:
    """[(số đề "#3" / "Dự phòng", dòng tiêu đề, thân)] của các đề trong phiếu."""
    hs = list(HEAD.finditer(text))
    out = []
    for i, m in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(text)
        nxt = re.search(r'^##\s', text[m.end():end], re.M)  # mục "## ..." sau đề cuối không thuộc đề
        body = text[m.end():m.end() + nxt.start()] if nxt else text[m.end():end]
        out.append((m.group(1), m.group(0).strip(), body))
    return out


def estimate(body: str):
    """Mức ước thấp nhất (0-1) ở dòng "độ phủ tư liệu thật"; None nếu không có dòng hay không có số %."""
    for line in body.splitlines():
        if re.search(r'(độ phủ|phủ)\s+tư liệu thật|sàn ước', line, re.I) and not re.search(r'sàn đề nghị', line, re.I):
            nums = [int(x) for x in PCT.findall(line.split('6 phút đầu')[0])]
            if nums:
                rng = re.search(r'(\d{1,3})\s*[-–]\s*(\d{1,3})\s*%', line)
                return (int(rng.group(1)) if rng else nums[0]) / 100
    return None


def proposed_floor(body: str) -> dict | None:
    """{video_min_total, video_min_first6, video_min_window} từ dòng "Sàn đề nghị"; None nếu không có dòng."""
    line = next((l for l in body.splitlines() if re.search(r'sàn đề nghị', l, re.I)), None)
    if line is None:
        return None
    f = {}
    for key, pat in (('video_min_total', r'cả tập\D{0,12}?(\d{1,3})\s*%'), ('video_min_first6', r'6 phút đầu\D{0,12}?(\d{1,3})\s*%'),
                     ('video_min_window', r'mỗi đoạn[^%]*?(\d{1,3})\s*%')):
        m = re.search(pat, line, re.I)
        if m:
            f[key] = int(m.group(1)) / 100
    return f


def check(text: str) -> tuple[list, list]:
    """(lỗi, ghi chú). Lỗi: đề thiếu dòng ước độ phủ; đề ước dưới sàn chung mà thiếu sàn đề nghị đủ 3 mức, hay mức dưới FLOOR_MIN."""
    floor = rz.floor_default().get('video_min_total')
    E, N = [], []
    ts = topics(text)
    if not ts:
        E.append('không thấy đề nào (tiêu đề đề dạng "### #1 ..." hoặc "### Dự phòng: ...")')
    for no, head, body in ts:
        est = estimate(body)
        if est is None:
            E.append(f'{no}: thiếu dòng ước độ phủ tư liệu thật có số % ("- **Độ phủ tư liệu thật (ước tính)**: **80-85%** ...")')
            continue
        if est >= floor - 1e-9:
            continue
        pf = proposed_floor(body)
        if not pf:
            E.append(f'{no}: ước {est:.0%} dưới sàn chung {floor:.0%} mà thiếu dòng "- **Sàn đề nghị**: cả tập …%, 6 phút đầu …%, '
                     f'mỗi đoạn 6 phút sau …%" để Sếp duyệt cùng đề (tiền lệ E005: 55%, mỗi đoạn ≥ 50%)')
            continue
        miss = [k for k in rz.FLOOR_KEYS if k not in pf]
        if miss:
            E.append(f'{no}: sàn đề nghị thiếu mức {", ".join(miss)} (cần cả tập, 6 phút đầu, mỗi đoạn 6 phút sau)')
        low = [f'{k} {v:.0%}' for k, v in pf.items() if v < rz.FLOOR_MIN]
        if low:
            E.append(f'{no}: sàn đề nghị dưới mức tối thiểu {rz.FLOOR_MIN:.0%}: {", ".join(low)}')
        if not miss and not low:
            N.append(f'{no}: ước {est:.0%} < {floor:.0%}, sàn đề nghị cả tập {pf.get("video_min_total"):.0%}, 6 phút đầu '
                     f'{pf.get("video_min_first6"):.0%}, mỗi đoạn {pf.get("video_min_window"):.0%} (Sếp duyệt cùng đề)')
    return E, N


def floor_for(text: str, no: str):
    """(ước, sàn đề nghị hoặc None) của đề số `no` ("3" hoặc "#3"); thoát nếu không có đề đó."""
    no = no if no.startswith('#') or no.lower().startswith('dự') else f'#{no}'
    for n, _, body in topics(text):
        if n == no or (no.lower().startswith('dự') and n.lower().startswith('dự')):
            est = estimate(body)
            return est, proposed_floor(body)
    sys.exit(f'phiếu không có đề {no}')


def floor_override(phieu: Path, no: str, by: str) -> dict | None:
    """Ô floor_override cho tập mở từ đề `no` của phiếu: None khi ước >= sàn chung (dùng sàn chung); thoát khi ước dưới sàn mà
    phiếu thiếu sàn đề nghị hợp lệ. `by` là người duyệt và ngày (--title-by của new_episode.py)."""
    text = Path(phieu).read_text(encoding='utf-8')
    est, pf = floor_for(text, no)
    floor = rz.floor_default().get('video_min_total')
    if est is None:
        sys.exit(f'{phieu} đề {no}: thiếu dòng ước độ phủ tư liệu thật (phieu_de.py check)')
    if est >= floor - 1e-9:
        return None
    if not pf or any(k not in pf for k in rz.FLOOR_KEYS):
        sys.exit(f'{phieu} đề {no}: ước {est:.0%} dưới sàn chung {floor:.0%} mà thiếu sàn đề nghị đủ 3 mức: không mở tập '
                 '(Sếp duyệt sàn một lần cùng đề, 2026-12-08)')
    ov = dict(pf, by=f'Sếp quyết {by}: duyệt sàn cùng đề ({Path(phieu).name} {no if no.startswith("#") else "#" + no}, ước {est:.0%})')
    bad = rz.floor_problem(ov)
    if bad:
        sys.exit(f'{phieu} đề {no}: {bad}')
    return ov


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('check')
    p.add_argument('file')
    p = sub.add_parser('floor')
    p.add_argument('file')
    p.add_argument('de')
    a = ap.parse_args()
    text = Path(a.file).read_text(encoding='utf-8')
    if a.cmd == 'floor':
        est, pf = floor_for(text, a.de)
        print(f'ước {est:.0%}' if est is not None else 'không có dòng ước', '| sàn đề nghị:', pf or 'không có')
        return
    E, N = check(text)
    for n in N:
        print('  ghi chú:', n)
    for e in E:
        print('  LỖI:', e)
    print(f'{a.file}: {"ĐẠT" if not E else "KHÔNG ĐẠT"} ({len(topics(text))} đề, {len(E)} lỗi)')
    sys.exit(1 if E else 0)


if __name__ == '__main__':
    main()
