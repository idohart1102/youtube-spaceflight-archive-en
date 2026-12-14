"""Danh mục cảnh nguồn (luồng v3, bước B1b; research/pipeline-v3-proposal.md việc 0.1). Sổ lỗi 50: danh mục cũ lập từ 1 khung
mỗi cảnh gộp nhiều cú máy, kế hoạch cảnh E002 trượt 67/257 cảnh ở ảnh ghép lượt 1.

  .venv/bin/python core/scripts/shots.py E003 --src F05 --range 0:00-12:00 [--range 14:00-16:30]   # dò cảnh trong khúc dùng được
  .venv/bin/python core/scripts/shots.py E003 --describe          # GPT 6.2 sol mô tả các cảnh chưa mô tả (trang 12 cảnh, 3 khung/cảnh)
  .venv/bin/python core/scripts/shots.py E003 --report            # in qa/shots.md (chỉ mục chữ, vào git)

Dò cảnh bằng ffmpeg (scene > 0,2), cảnh dài trên 8 s chia đôi tới khi <= 8 s; cảnh dưới 2 s đánh dấu "ngắn" (luật nhịp cảnh 2026-12-06: cấm cảnh dưới 1 s, tối đa 3 cảnh dưới 2 s liền nhau).
GPT ghi mỗi cảnh: vật, nơi, người nhận ra được (chỉ khi có chữ/thẻ tên trên hình), năm nếu thấy, chữ trên hình (thẻ tiêu đề phim gốc),
chất lượng 1-5, điểm đẹp 1-10 (ứng viên hình mở), có chuyển động máy rõ không, khung hỏng. Khung ở media/shots/ (xóa theo luật 12 giờ
sau giao kho), danh mục ở qa/shots.json. plan_lint (tập v3) đòi mỗi đoạn cắt clip nằm trọn trong một cảnh đã mô tả.
Chưa làm (việc 0.16): chép lời thuyết minh phim gốc bằng mlx-whisper gắn vào cảnh.
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import rz

MAXLEN, SPLIT_TH = 8.0, 0.2
SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['shots'], 'properties': {'shots': {'type': 'array', 'items': {
    'type': 'object', 'additionalProperties': False,
    'required': ['id', 'vat', 'noi', 'nguoi', 'nam', 'chu', 'chat_luong', 'dep', 'motion', 'hong'],
    'properties': {'id': {'type': 'string'}, 'vat': {'type': 'string'}, 'noi': {'type': 'string'}, 'nguoi': {'type': 'string'},
                   'nam': {'type': 'string'}, 'chu': {'type': 'string'}, 'chat_luong': {'type': 'integer'}, 'dep': {'type': 'integer'},
                   'motion': {'type': 'boolean'}, 'hong': {'type': 'string'}}}}}}


def mmss(x):
    m = re.match(r'^(\d+):(\d+(?:[.,]\d+)?)$', x.strip())
    return int(m.group(1)) * 60 + float(m.group(2).replace(',', '.')) if m else float(x)


def detect(f: Path, a: float, b: float) -> list[float]:
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-ss', f'{a:.2f}', '-to', f'{b:.2f}', '-i', str(f), '-an', '-vf',
                        f"select='gt(scene,{SPLIT_TH})',showinfo", '-f', 'null', '-'], capture_output=True, text=True)
    return sorted({round(a + float(t), 2) for t in re.findall(r'pts_time:([\d.]+)', r.stderr)})


def cmd_detect(ep, a):
    foot = rz.load_yaml(ep / 'footage.yaml')
    db = rz.load_json(ep / 'qa' / 'shots.json', {})
    f = ep / foot[a.src]['file']
    for rg in a.range:
        x0, x1 = (mmss(v) for v in rg.split('-'))
        cuts = [x0] + [t for t in detect(f, x0, x1) if x0 + 0.3 < t < x1 - 0.3] + [x1]
        n = 0
        for s, e in zip(cuts, cuts[1:]):
            parts = max(1, int((e - s) // MAXLEN) + (1 if (e - s) % MAXLEN > 0.01 and e - s > MAXLEN else 0))
            step = (e - s) / parts
            for k in range(parts):
                ss, ee = round(s + k * step, 2), round(s + (k + 1) * step, 2)
                sid = f'{a.src}@{ss:.1f}'
                if sid not in db:
                    db[sid] = {'src': a.src, 'start': ss, 'end': ee, 'split': parts > 1, 'short': ee - ss < rz.CFG['pace']['short_lt'],
                               **({'group': f'{a.src}@{s:.1f}'} if parts > 1 else {})}
                    n += 1
        print(f'{a.src} {rg}: {n} cảnh mới')
    rz.save_json(ep / 'qa' / 'shots.json', db)


def cmd_describe(ep, a):
    import gpt_review  # noqa: PLC0415
    from PIL import Image, ImageDraw  # noqa: PLC0415
    foot = rz.load_yaml(ep / 'footage.yaml')
    db = rz.load_json(ep / 'qa' / 'shots.json', {})
    todo = [k for k, v in db.items() if 'vat' not in v][: a.limit or None]
    W, H = 320, 180
    out = ep / 'media' / 'shots'
    out.mkdir(parents=True, exist_ok=True)
    for n in range(0, len(todo), 12):
        page_ids = todo[n:n + 12]
        page = Image.new('RGB', (3 * W + 260, len(page_ids) * (H + 6)), (18, 18, 22))
        d = ImageDraw.Draw(page)
        for r, sid in enumerate(page_ids):
            v = db[sid]
            f = ep / foot[v['src']]['file']
            y = r * (H + 6)
            d.text((6, y + 6), f"{sid}\n{v['end'] - v['start']:.1f} s", fill=(143, 211, 255))
            for k, q in enumerate((0.12, 0.5, 0.88)):
                p = out / f"{sid.replace('@', '_')}_{k}.jpg"
                if not p.exists():
                    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f"{v['start'] + (v['end'] - v['start']) * q:.2f}",
                                    '-i', str(f), '-frames:v', '1', '-vf',
                                    f'scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={W}:{H}:-1:-1', str(p)])
                if p.exists():
                    page.paste(Image.open(p).convert('RGB'), (260 + k * W, y))
        with tempfile.TemporaryDirectory() as td:
            pp = Path(td) / 'page.jpg'
            page.save(pp, quality=85)
            years = {v['src']: foot[v['src']].get('year') for v in (db[i] for i in page_ids)}
            r = gpt_review.codex(
                'Mỗi hàng là một cảnh của phim tư liệu nguồn (3 khung: đầu, giữa, cuối). Mô tả từng cảnh (trường id = mã ở cột trái) bằng '
                'tiếng Việt ngắn: vat (vật chính), noi (nơi, nếu thấy), nguoi (CHỈ ghi tên khi có chữ/thẻ tên trên hình; còn lại "không rõ"), '
                'nam (năm nếu thấy chữ trên hình, không đoán), chu (chữ trên hình, nguyên văn, kể cả thẻ tiêu đề của phim gốc; không có thì ""), '
                'chat_luong 1-5 (nét, sáng), dep 1-10 (sức hút làm hình mở đầu: rõ, bố cục mạnh, gợi chuyện; trừ điểm khi có chữ phim gốc), '
                'motion (máy quay hoặc vật chuyển động rõ trong cảnh), hong (khung đen, nhiễu, mối nối, đứng hình; không có thì ""). '
                f'Năm làm phim theo người khai nguồn: {years}. Không đoán điều không thấy.', [pp], SCHEMA)
        for x in r.get('shots', []):
            if x['id'] in db:
                db[x['id']].update({k: x[k] for k in SCHEMA['properties']['shots']['items']['required'] if k != 'id'})
        gpt_review.jlog(ep, {'mode': 'shots', 'n': len(page_ids)})
        rz.save_json(ep / 'qa' / 'shots.json', db)
        print(f'trang {n // 12 + 1}: {len(r.get("shots", []))}/{len(page_ids)} cảnh đã mô tả')


def cmd_report(ep, a):
    db = rz.load_json(ep / 'qa' / 'shots.json', {})
    rows = [f"| {k} | {v['end'] - v['start']:.1f} | {v.get('vat', '?')} | {v.get('noi', '')} | {v.get('nguoi', '')} | {v.get('chu', '')} | "
            f"{v.get('chat_luong', '')} | {v.get('dep', '')} | {'có' if v.get('motion') else ''} | {v.get('hong', '')}{' NGẮN' if v.get('short') else ''} |"
            for k, v in sorted(db.items(), key=lambda kv: (kv[1]['src'], kv[1]['start']))]
    short = sum(1 for v in db.values() if v.get('short'))
    (ep / 'qa' / 'shots.md').write_text(f'# Danh mục cảnh nguồn ({rz.code_of(ep)})\n{len(db)} cảnh, {short} cảnh dưới 2 s (dùng tiết chế: tối đa 3 cảnh ngắn liền nhau, trừ montage_ok).\n\n'
                                        '| Mã | Dài | Vật | Nơi | Người | Chữ trên hình | CL | Đẹp | Chuyển động | Hỏng |\n|---|---|---|---|---|---|---|---|---|---|\n'
                                        + '\n'.join(rows) + '\n', encoding='utf-8')
    print(ep / 'qa' / 'shots.md')


def _same_shot(a, b) -> bool:
    """Hai mảnh liền nhau của CÙNG một cảnh gốc dài bị chia đều theo MAXLEN (không phải điểm cắt thật). Bản ghi mới có 'group';
    danh mục cũ thì suy: cả hai split, liền mốc, cùng độ dài mảnh (chia đều)."""
    if not (a.get('split') and b.get('split')) or abs(a['end'] - b['start']) > 0.02:
        return False
    if a.get('group') or b.get('group'):
        return a.get('group') == b.get('group')
    return abs((a['end'] - a['start']) - (b['end'] - b['start'])) <= 0.03


def shot_root(db, k):
    """Mã mảnh đầu của cảnh gốc chứa mảnh k (lần ngược các mảnh liền nhau của cùng cảnh gốc dài bị chia theo MAXLEN), hoặc k.
    Chạy thử E990: s018 (F05@89.7) và s011 (F05@83.2) là hai mảnh của một cú máy, kiểm lặp góc máy so mã mảnh nên bỏ lọt."""
    if not k or k not in db:
        return k
    seq = sorted((v['start'], x) for x, v in db.items() if v['src'] == db[k]['src'])
    i = [x for _, x in seq].index(k)
    while i > 0 and _same_shot(db[seq[i - 1][1]], db[seq[i][1]]):
        i -= 1
    return seq[i][1]


def within(db, src, t0, t1, tol=0.25):
    """Mã cảnh danh mục chứa trọn đoạn [t0, t1] của nguồn src (đã mô tả), hoặc None.
    Chạy thử E990 (audit trước E006): cảnh gốc dài bị chia mảnh ~8 s chỉ để mô tả; mép mảnh không phải điểm cắt của phim, nên đoạn
    vắt qua các mảnh liền nhau của cùng cảnh gốc (mảnh nào cũng đã mô tả) vẫn tính là nằm trọn một cảnh (trả mã mảnh đầu)."""
    for k, v in db.items():
        if v['src'] == src and 'vat' in v and v['start'] - tol <= t0 and t1 <= v['end'] + tol:
            return k
    seq = sorted((v['start'], k) for k, v in db.items() if v['src'] == src)
    for i, (st, k) in enumerate(seq):
        v = db[k]
        if not (v['start'] - tol <= t0 < v['end']) or 'vat' not in v:
            continue
        cur = v
        for _, k2 in seq[i + 1:]:
            if t1 <= cur['end'] + tol:
                return k
            nxt = db[k2]
            if 'vat' not in nxt or not _same_shot(cur, nxt):
                break
            cur = nxt
        if t1 <= cur['end'] + tol:
            return k
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--src')
    ap.add_argument('--range', action='append', default=[])
    ap.add_argument('--describe', action='store_true')
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    if a.src:
        cmd_detect(ep, a)
    if a.describe:
        cmd_describe(ep, a)
    if a.report or a.describe:
        cmd_report(ep, a)


if __name__ == '__main__':
    main()
