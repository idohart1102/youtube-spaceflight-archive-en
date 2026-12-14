"""Tờ ứng viên cho phiên Opus chọn cảnh theo chương (luồng v5, research/model-roles-v5.md 4.2 bước 4b, 4.5 mục 5; áp từ E006).

  .venv/bin/python core/scripts/candidates.py E006 --chapter ch03              # tờ ứng viên của chương: qa/candidates/ch03/
  .venv/bin/python core/scripts/candidates.py E006 --more ch03_2.s3            # thêm 3 ứng viên chưa hiện của mốc đó
  .venv/bin/python core/scripts/candidates.py E006 --more ch03_2.s3 --src F06 --range 30:00-31:00   # ứng viên ngoài đoạn bảng phủ
  .venv/bin/python core/scripts/candidates.py E006 --zoom ch03_2.s3/B/2        # phóng khung 2 của ứng viên B (đọc chữ nhỏ)
  .venv/bin/python core/scripts/candidates.py E006 --replace p034,p035         # tờ thay thế cho cảnh lỗi nội dung sau ảnh ghép
  .venv/bin/python core/scripts/candidates.py E006 --replace-review            # mọi cảnh ở bảng "Cần sửa" của qa/sheet_review.md

Mốc lời = một câu của đoạn lời (script.de.md), mốc đặt ở từ đầu câu theo cú pháp timeline.py ("ch03_2:Dann", "#n" khi trùng).
Ứng viên = cảnh danh mục (qa/shots.json, shots.py) nằm trong đoạn nguồn mà bảng phủ (coverage.md) đã gán cho đoạn lời đó; các câu
của một đoạn chia nhau dải ứng viên theo thứ tự thời gian nguồn, mỗi câu lấy tối đa 3 cảnh điểm cao nhất (chất lượng, điểm đẹp,
chuyển động; trừ khung hỏng, thẻ chữ phim gốc, cảnh ngắn). Nguồn chưa có danh mục: máy chia đoạn nguồn thành khúc 6 s (ghi rõ).
Mỗi trang 1 mốc × tối đa 3 ứng viên × 3 khung (khung ~470 px, config roles_v5.candidates), kèm chữ: mã cảnh, nguồn, giây, vật,
chữ trên hình. Đoạn "minh họa" không có trang (Opus viết code minh họa ở phiên riêng), chỉ ghi ở index.md.
Ghi qa/candidates/<chương>/page_NN.jpg + index.md (cho Opus đọc) + index.json (cho người chạy máy ghép edl.json từ lựa chọn).
Khung lấy từ file nguồn ở máy; thiếu file thì --remote đọc thẳng url trong footage.yaml (chỉ đọc vài khung, không tải cả file);
không có thì dùng khung danh mục media/shots/; vẫn không có thì ô xám "thiếu media" (đếm trong báo cáo).
Ảnh trang là đồ máy tạo lại được (ngoài Git, luật cứng 9); chạy lại một chương thì trang cũ của chương đó bị thay.
Người chạy máy chạy lệnh này; Opus chỉ xem trang và chọn (không quyết ở đây).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import coverage
import rz

C = (rz.CFG.get('roles_v5') or {}).get('candidates') or {}
PER = int(C.get('per_page', 3))
NF = int(C.get('frames', 3))
FW = int(C.get('frame_w', 470))
FH = round(FW * 9 / 16)
PAGE_TOK = int(C.get('page_tokens', 1700))
GAP, HEAD, LAB = 6, 78, 28
FONT = rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexMono-Regular.ttf'
FONTB = rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexMono-Bold.ttf'
TAGS = 'ABCDEFGHIJ'
CHUNK = 6.0
MIN_MOC = float(C.get('min_moc_s', 4.0))


# ---------- mốc lời ----------
def words_of(ep, seg):
    d = rz.load_json(ep / 'voice' / f'{seg}.words.json', {})
    return d.get('words') or []


def anchor_word(tok):
    w = re.sub(r'^[^\wÄÖÜäöüß]+|[^\wÄÖÜäöüß]+$', '', tok)
    return w or tok


def merge_short(sents, ww, k0=0):
    """Gộp câu liền nhau trong một đoạn tới khi mốc dài ít nhất min_moc_s giây (câu ngắn như "Niemand hat es gemerkt." đi cùng câu
    trước): số mốc ≈ số cảnh (E003: ~4,8 s mỗi cảnh), giữ gói phiên chương trong trần token."""
    wpm = rz.CFG['voice'].get('words_per_min', 130)
    out, k = [], k0

    def dur(a, n):
        if ww and a + n - 1 < len(ww):
            return ww[a + n - 1]['e'] - ww[a]['s']
        return n / wpm * 60

    for s in sents:
        n = len(s.split())
        if out and (out[-1][2] < MIN_MOC or dur(k, n) < MIN_MOC / 2):
            a, txt, _ = out[-1]
            m = len(txt.split()) + n
            out[-1] = (a, txt + ' ' + s, dur(a, m))
        else:
            out.append((k, s, dur(k, n)))
        k += n
    if len(out) > 1 and out[-1][2] < MIN_MOC / 2:  # câu cuối quá ngắn: về mốc trước
        a, txt, _ = out[-2]
        out[-2:] = [(a, txt + ' ' + out[-1][1], 0.0)]
    return [s for _, s, _ in out]


def mocs(ep, chapter):
    """[(mốc id, đoạn, chỉ số câu, câu, mốc at, giây đầu trong đoạn, độ dài giây)] của chương."""
    sp = rz.script_path(ep)
    sc = rz.parse_script(sp.read_text(encoding='utf-8'))
    ch = next((c for c in sc['chapters'] if c['id'] == chapter), None)
    if not ch:
        sys.exit(f'không có chương {chapter} trong {sp.name}')
    out = []
    wpm = rz.CFG['voice'].get('words_per_min', 130)
    for it in ch['items']:
        if it['type'] != 'seg':
            continue
        seg, text = it['id'], rz.seg_text(it)
        ww = words_of(ep, seg)
        toks = text.split()
        k = 0
        for n, snt in enumerate(merge_short(coverage.sentences(text), ww, k0=0), 1):
            st = snt.split()
            first = anchor_word(st[0]) if st else ''
            q = rz.norm_word(first)
            nth = sum(1 for t in toks[:k + 1] if rz.norm_word(t).startswith(q)) if q else 1
            at = f'{seg}:{first}' + (f'#{nth}' if nth > 1 else '') if n > 1 else seg
            if ww and k < len(ww):
                t0 = ww[k]['s']
                t1 = ww[min(len(ww), k + len(st)) - 1]['e']
            else:
                t0, t1 = k / wpm * 60, (k + len(st)) / wpm * 60
            out.append((f'{seg}.s{n}', seg, n, snt, at, round(t0, 2), round(max(0.5, t1 - t0), 2)))
            k += len(st)
    return out


# ---------- ứng viên ----------
def score(v):
    s = 2.0 * float(v.get('chat_luong') or 3) + 0.5 * float(v.get('dep') or 5) + (1.0 if v.get('motion') else 0.0)
    if v.get('hong'):
        s -= 5
    if v.get('chu') and len(str(v.get('chu'))) > 40:
        s -= 2  # thẻ chữ phim gốc
    if v.get('short'):
        s -= 1.5
    return round(s, 2)


def pool_for(row, foot, shots, src=None, rng=None):
    """Ứng viên của một dòng bảng phủ (hoặc của --src/--range), theo thứ tự nguồn rồi thời gian."""
    refs = [{'key': src, 'raw': f'{src} {rng or ""}'.strip(), **({'t0': rng[0], 't1': rng[1]} if rng else {})}] if src \
        else coverage.refs_of(row.get('refs', '')) if row else []
    out = []
    for ref in refs:
        k = ref.get('key')
        if not k or k not in foot:
            continue
        f = foot[k] or {}
        if f.get('kind', 'video') != 'video':
            out.append({'sid': k, 'src': k, 'start': 0.0, 'end': 0.0, 'still': True, 'vat': f.get('title', ''), 'score': 5.0})
            continue
        t0, t1 = ref.get('t0'), ref.get('t1')
        hits = sorted((v | {'sid': sid} for sid, v in shots.items() if v.get('src') == k and 'vat' in v
                       and (t0 is None or (v['end'] > t0 + 0.3 and v['start'] < t1 - 0.3))), key=lambda v: v['start'])
        if hits:
            for v in hits:
                a, b = (max(v['start'], t0), min(v['end'], t1)) if t0 is not None else (v['start'], v['end'])
                out.append({**v, 'start': round(a, 2), 'end': round(b, 2), 'score': score(v)})
        elif t0 is not None:  # chưa có danh mục cảnh cho khúc này: chia khúc 6 s, ghi rõ
            n = max(1, math.ceil((t1 - t0) / CHUNK))
            for i in range(n):
                a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
                out.append({'sid': f'{k}@{a:.1f}*', 'src': k, 'start': round(a, 2), 'end': round(b, 2), 'vat': '(chưa có danh mục cảnh)',
                            'score': 5.0, 'nocat': True})
    seen, uniq = set(), []
    for v in out:
        if v['sid'] not in seen:
            seen.add(v['sid'])
            uniq.append(v)
    return uniq


def spread(pool, n, j, shown):
    """Ứng viên cho câu j (0-based) trong n câu của đoạn: dải pool tương ứng, mở rộng đủ 3, chọn điểm cao, ưu tiên cảnh chưa hiện."""
    if not pool:
        return []
    L = len(pool)
    lo, hi = int(j * L / n), max(int(j * L / n) + 1, int((j + 1) * L / n))
    while hi - lo < PER and (lo > 0 or hi < L):
        lo, hi = max(0, lo - 1), min(L, hi + 1)
    win = pool[lo:hi]
    pick = sorted(win, key=lambda v: (v['sid'] in shown, -v['score'], v['start']))[:PER]
    return sorted(pick, key=lambda v: (v['src'], v['start']))


# ---------- khung ----------
def frame_times(v):
    if v.get('still'):
        return [None]
    a, b = v['start'], v['end']
    return [round(a + (b - a) * q, 2) for q in ((0.12, 0.5, 0.88) if NF == 3 else [(i + 0.5) / NF for i in range(NF)])]


def grab(ep, foot, src, t, out: Path, remote: bool, w=FW, h=FH) -> str:
    """Ghi khung (giây t của nguồn src) vào out; trả cách lấy: file | url | danh mục | ''."""
    if out.exists():
        return 'cache'
    f = foot.get(src) or {}
    crop = f.get('crop')
    vf = (f'crop={crop},' if crop else '') + f'scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:-1:-1'
    local = ep / f['file'] if f.get('file') else None
    srcs = []
    if local and local.is_file():
        srcs.append(('file', str(local)))
    if remote and f.get('url'):
        srcs.append(('url', f['url']))
    for how, inp in srcs:
        args = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-y']
        if t is not None:
            args += ['-ss', f'{t:.2f}']
        if how == 'url':
            args += ['-rw_timeout', '30000000']
        args += ['-i', inp, '-frames:v', '1', '-vf', vf, str(out)]
        try:
            subprocess.run(args, capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            continue
        if out.exists() and out.stat().st_size > 0:
            return how
    return ''


def font(sz, bold=False):
    try:
        return ImageFont.truetype(str(FONTB if bold else FONT), sz)
    except OSError:
        return ImageFont.load_default()


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def placeholder(w, h, msg):
    im = Image.new('RGB', (w, h), (48, 48, 56))
    ImageDraw.Draw(im).text((12, h // 2 - 10), msg, font=font(16), fill=(200, 200, 210))
    return im


def rng_txt(c, dur=False):
    """Đoạn nguồn của ứng viên; ảnh (không có đoạn) ghi "ảnh" thay cho "0.0-0.0 s" (chạy khô A3, 2026-12-07)."""
    if c.get('still') or c['end'] <= c['start']:
        return 'ảnh'
    return f"{c['start']:.1f}-{c['end']:.1f} s" + (f" ({c['end'] - c['start']:.1f} s)" if dur else '')


def page(head: str, sub: str, cands: list, frames: dict, out: Path):
    W = NF * FW + (NF - 1) * GAP + 2 * GAP
    H = HEAD + len(cands) * (LAB + FH + GAP) + GAP
    im = Image.new('RGB', (W, max(H, HEAD + 40)), (14, 16, 22))
    d = ImageDraw.Draw(im)
    fh, fs, fl = font(19, True), font(17), font(16, True)
    lines = wrap(d, head, fh, W - 20)[:2]
    d.multiline_text((10, 6), '\n'.join(lines), font=fh, fill=(143, 211, 255), spacing=3)
    d.text((10, HEAD - 24), sub[:150], font=fs, fill=(200, 205, 215))
    y = HEAD
    for c in cands:
        lab = f"{c['tag']} · {c['sid']} · {c['src']} {rng_txt(c, True)} · {c.get('vat', '')}"
        if c.get('chu'):
            lab += f" · chữ: {str(c['chu']).splitlines()[0][:40]}"
        d.text((10, y + 4), lab[:150], font=fl, fill=(233, 238, 245))
        y += LAB
        for i, t in enumerate(frame_times(c)):
            p = frames.get((c['sid'], i))
            x = GAP + i * (FW + GAP)
            im.paste(Image.open(p).convert('RGB') if p and p.exists() else placeholder(FW, FH, 'thiếu media'), (x, y))
            d.text((x + 6, y + FH - 22), f'{c["tag"]}{i + 1}' + (f' {t:.1f}s' if t is not None else ' ảnh'), font=fl, fill=(255, 220, 90))
        y += FH + GAP
    im.save(out, quality=86)
    return im.size


def tokens_of(size):
    """Ước token một ảnh: Claude thu về ~1,15 MP (cạnh dài ≤ 1568), ~750 điểm ảnh mỗi token; sàn theo config."""
    w, h = size
    s = min(1.0, math.sqrt(1.15e6 / (w * h)), 1568 / max(w, h))
    return max(PAGE_TOK if w * h >= 1.0e6 else 0, round(w * s * h * s / 750))


def build(ep, items, out_dir: Path, remote: bool, prefix='page'):
    """items: [{'id','head','sub', 'cands': [...]}] → trang ảnh; trả (danh sách trang, số khung thiếu, cách lấy khung)."""
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    fdir = out_dir / 'frames'
    fdir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for it in items:
        for c in it['cands']:
            for i, t in enumerate(frame_times(c)):
                jobs.append((c, i, t, fdir / f"{c['src']}_{(t if t is not None else 0):08.2f}.jpg"))
    shotdir = ep / 'media' / 'shots'

    def one(j):
        c, i, t, p = j
        how = grab(ep, foot, c['src'], t, p, remote)
        if not how:
            cat = shotdir / f"{c['sid'].replace('@', '_')}_{i}.jpg"
            if cat.exists():
                Image.open(cat).convert('RGB').resize((FW, FH)).save(p, quality=86)
                how = 'danh mục'
        return (c['sid'], i), (p if how else None), how or 'thiếu'

    with ThreadPoolExecutor(6 if remote else 4) as ex:
        res = list(ex.map(one, jobs))
    frames = {k: p for k, p, _ in res}
    hows = {}
    for _, _, h in res:
        hows[h] = hows.get(h, 0) + 1
    pages = []
    for n, it in enumerate(items, 1):
        p = out_dir / f'{prefix}_{n:02d}.jpg'
        size = page(it['head'], it['sub'], it['cands'], frames, p)
        pages.append({'page': p.name, 'id': it['id'], 'size': size, 'tokens': tokens_of(size)})
    return pages, hows


# ---------- lệnh ----------
def load(ep):
    return (rz.load_yaml(ep / 'footage.yaml') or {}), rz.load_json(ep / 'qa' / 'shots.json', {}), coverage.parse_table(ep)


def tag(cands, start=0):
    return [{**c, 'tag': TAGS[start + i]} for i, c in enumerate(cands)]


def cmd_chapter(ep, chapter, remote):
    foot, shots, rows = load(ep)
    out_dir = ep / 'qa' / 'candidates' / chapter
    for pat in ('page_*.jpg', 'more_*.jpg', 'zoom_*.jpg'):  # trang cũ của chương (đồ máy tạo lại được); giữ khung cache frames/
        for old in out_dir.glob(pat):
            old.unlink()
    ms = mocs(ep, chapter)
    by_seg = {}
    for m in ms:
        by_seg.setdefault(m[1], []).append(m)
    items, illus, empty, shown = [], [], [], set()
    for seg, lst in by_seg.items():
        row = rows.get(seg) or {}
        if row.get('kind') == 'minh họa':
            illus.append((seg, row.get('refs', ''), [m[0] for m in lst]))
            continue
        pool = pool_for(row, foot, shots)
        for j, m in enumerate(lst):
            cands = tag(spread(pool, len(lst), j, shown))
            shown |= {c['sid'] for c in cands}
            if not cands:
                empty.append((m[0], row.get('kind') or 'chưa có dòng bảng phủ'))
                continue
            items.append({'id': m[0], 'seg': seg, 'at': m[4], 't0': m[5], 'dur': m[6], 'text': m[3], 'kind': row.get('kind', ''),
                          'head': f'{m[0]} · mốc "{m[4]}" · lời {m[6]:.1f} s · {m[3]}',
                          'sub': f"bảng phủ ({row.get('kind', '?')}): {row.get('refs', '')} · {row.get('note', '')}", 'cands': cands})
    # Mốc liền nhau trong cùng đoạn có đúng một bộ ứng viên (thường là một ảnh duy nhất cho 3-4 câu) dùng chung một trang:
    # chạy khô A3 trên E005 ch01 thấy 4 trang liền chỉ một ảnh I07 (~1.100 token mỗi trang). Opus vẫn chọn theo từng mốc.
    groups = []
    for it in items:
        key = (it['seg'], tuple(c['sid'] for c in it['cands']))
        if groups and groups[-1][0] == key:
            groups[-1][1].append(it)
        else:
            groups.append((key, [it]))
    page_items = []
    for _, g in groups:
        head = g[0]['head'] if len(g) == 1 else (f"{g[0]['id']}…{g[-1]['id']} ({len(g)} mốc cùng ứng viên) · "
                                                + ' | '.join(f'"{x["at"]}" {x["dur"]:.1f} s' for x in g))
        page_items.append({**g[0], 'head': head})
    upages, hows = build(ep, page_items, out_dir, remote)
    pages = [p for (_, g), p in zip(groups, upages) for _ in g]
    write_index(ep, out_dir, chapter, items, pages, hows, illus, empty)
    return items, pages, hows, illus, empty


def write_index(ep, out_dir, chapter, items, pages, hows, illus, empty):
    uniq = {p['page']: p for p in pages}
    tok = sum(p['tokens'] for p in uniq.values())
    L = [f'# Tờ ứng viên {rz.code_of(ep)} {chapter}', '',
         f'{len(uniq)} trang cho {len(items)} mốc (1 mốc lời × ≤ {PER} ứng viên × {NF} khung, khung {FW} px), ước {tok:,} token ảnh. '
         f'Khung: {", ".join(f"{k} {v}" for k, v in sorted(hows.items()))}.',
         'Chọn: ghi cho mỗi mốc mã cảnh (hoặc A/B/C), điểm vào/ra trong cảnh nếu cần, lý do một dòng. Cần thêm: '
         '`candidates.py <mã> --more <mốc>`; đọc chữ nhỏ: `--zoom <mốc>/<A|B|C>/<1-3>`.', '']
    for it, p in zip(items, pages):
        L.append(f"## {p['page']} · {it['id']} · `{it['at']}` · lời {it['dur']:.1f} s ({it['kind']})")
        L.append(f"> {it['text']}")
        for c in it['cands']:
            L.append(f"- {c['tag']} `{c['sid']}` {c['src']} {rng_txt(c)} · {c.get('vat', '')}"
                     + (f" · nơi {c['noi']}" if c.get('noi') else '') + (f" · năm {c['nam']}" if c.get('nam') else '')
                     + (' · NGẮN' if c.get('short') else '') + (f" · hỏng: {c['hong']}" if c.get('hong') else '')
                     + (' · chưa có danh mục' if c.get('nocat') else ''))
        L.append('')
    if illus:
        L.append('## Đoạn minh họa (không có trang; Opus viết code minh họa ở phiên riêng)')
        L += [f'- {s}: {r} (mốc {", ".join(m)})' for s, r, m in illus] + ['']
    if empty:
        L.append('## Mốc không có ứng viên (sửa bảng phủ hoặc --more --src/--range)')
        L += [f'- {m}: {why}' for m, why in empty] + ['']
    (out_dir / 'index.md').write_text('\n'.join(L), encoding='utf-8')
    rz.save_json(out_dir / 'index.json', {'chapter': chapter, 'pages': [
        {**p, 'size': list(p['size']), 'moc': it['id'], 'at': it['at'], 'seg': it.get('seg'), 'text': it['text'],
         'cands': [{k: c.get(k) for k in ('tag', 'sid', 'src', 'start', 'end', 'still')} for c in it['cands']]}
        for it, p in zip(items, pages)], 'tokens': tok, 'frames': hows})


def find_moc(ep, moc):
    chapter = moc.split('_')[0]
    idx = rz.load_json(ep / 'qa' / 'candidates' / chapter / 'index.json', {})
    pg = next((p for p in idx.get('pages', []) if p['moc'] == moc), None)
    return chapter, idx, pg


def cmd_more(ep, moc, src, rng, remote):
    foot, shots, rows = load(ep)
    chapter, idx, pg = find_moc(ep, moc)
    m = next((x for x in mocs(ep, chapter) if x[0] == moc), None)
    if not m:
        sys.exit(f'không có mốc {moc}')
    shown = {c['sid'] for p in idx.get('pages', []) for c in p['cands']}
    if src:
        if src not in foot:
            sys.exit(f'{src} không có trong footage.yaml')
        r = tuple(coverage.refs_of(f'{src} {rng}')[0].get(k) for k in ('t0', 't1')) if rng else None
        pool = pool_for(None, foot, shots, src, r if r and r[0] is not None else None)
    else:
        pool = pool_for(rows.get(m[1]) or {}, foot, shots)
    had = len((pg or {}).get('cands', [])) + sum(len(x['cands']) for x in idx.get('more', []) if x['moc'] == moc)
    if had + PER > len(TAGS):
        sys.exit(f'mốc {moc} đã hiện {had} ứng viên: sửa bảng phủ hoặc chọn trong số đã có')
    cands = tag(sorted((v for v in pool if v['sid'] not in shown), key=lambda v: (-v['score'], v['start']))[:PER], had)  # nhãn nối tiếp (D, E, F…)
    if not cands:
        sys.exit('không còn ứng viên chưa hiện trong đoạn này: thử --src/--range ngoài bảng phủ')
    out_dir = ep / 'qa' / 'candidates' / chapter
    n = len(list(out_dir.glob(f'more_{moc}_*.jpg'))) + 1
    it = {'id': moc, 'head': f'THÊM {moc} · mốc "{m[4]}" · lời {m[6]:.1f} s · {m[3]}',
          'sub': f'ứng viên thêm ({src + " " + (rng or "") if src else "trong đoạn bảng phủ"})', 'cands': cands}
    pages, hows = build(ep, [it], out_dir, remote, prefix=f'more_{moc}_{n}')
    idx.setdefault('more', []).append({**pages[0], 'size': list(pages[0]['size']), 'moc': moc,
                                       'cands': [{k: c.get(k) for k in ('tag', 'sid', 'src', 'start', 'end')} for c in cands]})
    rz.save_json(out_dir / 'index.json', idx)
    print(f"{out_dir / pages[0]['page']} ({pages[0]['tokens']} token): " + '; '.join(f"{c['tag']} {c['sid']}" for c in cands))


def cmd_zoom(ep, spec, remote):
    moc, t, k = spec.split('/')
    chapter, idx, pg = find_moc(ep, moc)
    pool = (pg or {}).get('cands', []) + [c for x in idx.get('more', []) if x['moc'] == moc for c in x['cands']]
    c = next((x for x in pool if x['tag'] == t.upper()), None)
    if not c:
        sys.exit(f'không có ứng viên {t} của mốc {moc} (chạy --chapter trước)')
    ts = frame_times(c)
    i = int(k) - 1
    if not 0 <= i < len(ts):
        sys.exit(f'khung 1-{len(ts)}')
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    out = ep / 'qa' / 'candidates' / chapter / f"zoom_{c['sid'].replace('@', '_').replace('*', '')}_{k}.jpg"
    out.unlink(missing_ok=True)
    how = grab(ep, foot, c['src'], ts[i], out, remote, w=1280, h=720)
    if not how:
        sys.exit('không lấy được khung (thiếu file nguồn; thử --remote)')
    print(f'{out} (~{tokens_of((1280, 720))} token)')


def review_rows(ep):
    import gpt_review  # noqa: PLC0415
    out = {sid: [f'{iss} → {fix}' for iss, fix, _ in lst] for sid, lst in gpt_review.open_sheet_rows(ep).items()}
    p = ep / 'qa' / 'sheet_review.md'
    if not p.exists():
        return out
    t = p.read_text(encoding='utf-8')
    i = t.find('## Cần sửa')
    part = t[i:].split('\n## ', 1)[0] if i >= 0 else t.split('## Đạt')[0]
    for l in part.splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) >= 4 and re.fullmatch(r'[a-z]?\d{2,4}[a-z]?', c[1]):
            t2 = f'{c[2]} → {c[3]}'
            if t2 not in out.setdefault(c[1], []):
                out[c[1]].append(t2)
    return out


def cmd_replace(ep, ids, remote):
    """Tờ thay thế (bước 4d): mỗi cảnh lỗi nội dung một trang: lỗi GPT, cảnh hiện tại, 3 ứng viên khác trong đoạn bảng phủ của mốc."""
    foot, shots, rows = load(ep)
    edl = rz.load_json(ep / 'edl.json', {})
    sc = {s['id']: s for s in edl.get('scenes', [])}
    rev = review_rows(ep)
    out_dir = ep / 'qa' / 'candidates' / 'thay'
    for old in out_dir.glob('page_*.jpg'):
        old.unlink()
    items, miss = [], []
    used = {(s.get('src'), round(float(s.get('in', -1)), 1)) for s in sc.values() if s.get('kind') == 'clip'}
    for sid in ids:
        s = sc.get(sid)
        if not s:
            miss.append(f'{sid}: không có trong edl.json')
            continue
        seg = (re.match(r'(ch\d\d_\d+)', str(s.get('at', ''))) or [None, None])[1]
        cur = {'sid': f"hiện tại {s.get('src', s.get('kind'))}@{float(s.get('in', 0)):.1f}", 'src': s.get('src', ''),
               'start': float(s.get('in', 0)), 'end': float(s.get('in', 0)) + 4.0, 'vat': '(cảnh đang dùng)', 'still': s.get('kind') == 'still'}
        pool = pool_for(rows.get(seg) or {}, foot, shots) if seg else []
        if not pool and s.get('src') in foot and s.get('kind') == 'clip':  # mốc tiếng gốc/không rõ đoạn: quanh điểm vào ± 20 s
            t0 = float(s.get('in', 0))
            pool = pool_for(None, foot, shots, s['src'], (max(0.0, t0 - 20), t0 + 20))
        inside = lambda v: v['src'] == s.get('src') and v['start'] - 0.25 <= float(s.get('in', -9)) <= v['end']  # noqa: E731
        alt = sorted((v for v in pool if not inside(v) and (v['src'], round(v['start'], 1)) not in used),
                     key=lambda v: (-v['score'], v['start']))[:PER - 1]
        cands = [c for c in [cur] if cur['src'] in foot] + alt
        if not alt:
            miss.append(f'{sid}: không có ứng viên thay trong đoạn bảng phủ {seg or "?"} (Opus: --more --src/--range hoặc sửa bảng phủ)')
        items.append({'id': sid, 'head': f"THAY {sid} · mốc \"{s.get('at')}\" · {s.get('kind')} {s.get('src', '')} · "
                                         + ' / '.join(rev.get(sid, ['(không có dòng lỗi trong sheet_review.md)']))[:220],
                      'sub': f"đoạn {seg}: {(rows.get(seg) or {}).get('refs', '')}", 'cands': tag(cands), 'at': s.get('at'), 'text': '',
                      'seg': seg, 'dur': 0.0, 'kind': 'thay'})
    pages, hows = build(ep, items, out_dir, remote)
    write_index(ep, out_dir, 'thay', items, pages, hows, [], [(m, '') for m in miss])
    return items, pages, hows, miss


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--chapter', default='')
    ap.add_argument('--more', default='')
    ap.add_argument('--src', default='')
    ap.add_argument('--range', default='')
    ap.add_argument('--zoom', default='')
    ap.add_argument('--replace', default='')
    ap.add_argument('--replace-review', action='store_true')
    ap.add_argument('--remote', action='store_true', help='thiếu file nguồn ở máy: đọc vài khung thẳng từ url footage.yaml')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    if not shutil.which('ffmpeg'):
        sys.exit('thiếu ffmpeg')
    if a.zoom:
        return cmd_zoom(ep, a.zoom, a.remote)
    if a.more:
        return cmd_more(ep, a.more, a.src, a.range, a.remote)
    if a.replace or a.replace_review:
        ids = [x.strip() for x in a.replace.split(',') if x.strip()] or [i for i in review_rows(ep) if i in {s['id'] for s in (rz.load_json(ep / 'edl.json', {}) or {}).get('scenes', [])}]
        items, pages, hows, miss = cmd_replace(ep, ids, a.remote)
        print(f"tờ thay thế: {len(pages)} trang, ~{sum(p['tokens'] for p in pages):,} token → {ep / 'qa' / 'candidates' / 'thay'}"
              + ''.join(f'\n  {m}' for m in miss))
        return
    if not a.chapter:
        sys.exit('cần --chapter chNN[,chMM,...] (hoặc --more/--zoom/--replace)')
    chs = [c.strip() for c in a.chapter.split(',') if c.strip()]
    max_par = int((rz.CFG.get('v53') or {}).get('parallel_chapters_max', 4))
    if len(chs) > max_par:
        sys.exit(f'song song tối đa {max_par} chương mỗi lô (đang truyền {len(chs)}: {", ".join(chs)}; v5.3)')
    def _run_one(ch):
        items, pages, hows, illus, empty = cmd_chapter(ep, ch, a.remote)
        uniq = {p['page']: p for p in pages}
        return (f"{ch}: {len(uniq)} trang / {len(items)} mốc, ~{sum(p['tokens'] for p in uniq.values()):,} token ảnh; khung {hows}; "
                f"{len(illus)} đoạn minh họa, {len(empty)} mốc không có ứng viên → {ep / 'qa' / 'candidates' / ch / 'index.md'}")
    if len(chs) == 1:
        print(_run_one(chs[0]))
    else:
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
        with ThreadPoolExecutor(max_workers=min(len(chs), max_par)) as ex:
            for msg in ex.map(_run_one, chs):
                print(msg)


if __name__ == '__main__':
    main()
