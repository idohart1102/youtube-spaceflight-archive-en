"""Lớp chặn 2: ảnh ghép từng cảnh trước khi render, kèm câu lời và năm của sự kiện (bộ máy bản 4, bước 4c).

  .venv/bin/python core/scripts/contact_sheet.py E001              # dựng qa/sheet/page_NN.jpg + manifest.json
  .venv/bin/python core/scripts/contact_sheet.py E001 --only s012,s013   # chỉ dựng lại các cảnh đã sửa
Mỗi hàng một cảnh: id, chương, mốc, loại, nguồn (năm, tên), nhãn khai báo, năm của sự kiện trong lời, lời đang đọc,
và 3-4 khung lấy mỗi 1-3 giây (đầu, giữa, cuối). Khung cuối hàng trên và khung đầu hàng dưới cho thấy điểm cắt.
Tập có logo (logo.on: từ E002, status.yaml logo không false): mọi ô ảnh ghép có logo R vẽ đúng như LogoBug lúc render
(ảnh, cỡ, lề, độ đậm của bộ áo trong skins.ts, tỉ lệ theo cỡ ô); cảnh minh họa chụp bằng bộ mẫu dựng nên đã có sẵn (sổ lỗi 70).
Người phán là GPT 6.2 sol (gpt_review.py sheet). Duyệt ghi vào qa/sheet_ok.json kèm h0 (băm nội dung cảnh);
cảnh đổi nội dung thì mất duyệt. Người dựng không tự ghi duyệt; ngoại lệ chỉ Opus ghi ở qa/asset_override.md.
--stale chỉ lấy cảnh chưa duyệt ở bản hiện tại, trừ cảnh có ngoại lệ còn hiệu lực (h0 khớp). Id cảnh ổn định giữa các lần
dựng lại kế hoạch (scene_ids.py, timeline.py): cảnh không đổi giữ id và h0, nên chỉ cảnh mới/đổi vào trang soi (sổ lỗi 74, 75).
Sổ lỗi 79: từ chối (mã thoát khác 0) khi build/ không phải của edl.json hiện tại, plan_lint.py hoặc prep_assets.py chưa ĐẠT đúng
bản hiện tại (so băm trong qa/gates.jsonl), cảnh thiếu media, hoặc có ô khung trống/lỗi; khi đó không ghi trang nào.
Mỗi bước một lệnh: không nối contact_sheet/gpt_review sau prep_assets trong cùng lệnh.
"""
import argparse
import re
import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import rz

ROWS = 6
TW, TH = 336, 189
LEFT = 560
FONT = rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexMono-Regular.ttf'
FONTB = rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexMono-Bold.ttf'


def scene_h0(ep, s, ctx):
    pub = ep / 'build' / 'public'
    files = ([s.get('src')] + [i['src'] for i in (s.get('sabaan') or {}).get('items', [])]
             + [l['src'] for l in (s.get('illus') or {}).get('layers', []) + (s.get('illus') or {}).get('under', [])])
    shas = []
    for f in filter(None, files):
        meta = pub / (str(f)[:-4] + '.json')
        shas.append(rz.load_json(meta, {}).get('hash') if str(f).startswith('clips/') else rz.file_sha(pub / f))
    cut = next(({k: c.get(k) for k in ('src', 'in', 'dur', 'speed')} for c in rz.load_json(ep / 'build' / 'cuts.json', [])
                if c['id'] == s['id']), None)  # mốc cắt clip nằm ở cuts.json, không ở episode.json
    import render  # noqa: PLC0415
    f0 = round(s['start'] * render.FPS)
    nf = round(s['end'] * render.FPS) - f0
    if cut:
        cut = {**cut, 'dur': round(cut['dur'] * render.FPS)}  # độ dài theo số khung, không theo giây làm tròn
    bar = scene_bar(ep, s)  # thanh dòng thời gian chương (từ E006) vẽ trên ảnh ghép: đổi mốc thanh thì ảnh ghép cũ (Fable 5.2 vòng 2)
    return rz.sha(render.rel({k: v for k, v in s.items() if k not in ('start', 'end')}, f0), nf, shas,
                  ctx.get('year'), ctx.get('line'), cut, *([bar] if bar else []))


def overrides(ep) -> dict:
    """Dòng ngoại lệ ảnh ghép của Opus ở qa/asset_override.md: {id cảnh: {h0, ...}} (bảng | cảnh | h0 | lý do |)."""
    f = ep / 'qa' / 'asset_override.md'
    out = {}
    if f.exists():
        for sid, h in re.findall(r'^\|\s*([A-Za-z_]\w*)\s*\|\s*([0-9a-f]{6,})\s*\|', f.read_text(encoding='utf-8'), re.M):
            out.setdefault(sid, set()).add(h)
    return out


def overridden(ep, cur: dict) -> set:
    """Cảnh có ngoại lệ CÒN hiệu lực: h0 trong dòng ngoại lệ khớp h0 hiện tại (cur: {id: h0}). Cảnh này không vào --stale,
    không gửi GPT chấm lại, không cộng lượt trượt (sổ lỗi 75: E003 p046 bị đếm lượt 5). Cảnh đổi nội dung thì ngoại lệ hết hiệu lực."""
    ov = overrides(ep)
    return {i for i, h in cur.items() if h and h in ov.get(i, ())}


def illus_stills(ep, scenes, times_of):
    """Chụp khung cảnh minh họa bằng chính bộ mẫu dựng (render_chunks.mjs, chế độ stills), để ảnh ghép giống bản render."""
    import json  # noqa: PLC0415
    import render  # noqa: PLC0415
    out = {}
    stills = []
    td = Path(tempfile.mkdtemp(prefix='illus_'))
    for s in scenes:
        for k, t in enumerate(times_of(s)):
            p = td / f"{s['id']}_{k}.jpg"
            stills.append({'frame': round((s['start'] + t) * render.FPS), 'out': str(p)})
            out.setdefault(s['id'], []).append(p)
    if not stills:
        return out
    job = td / 'job.json'
    job.write_text(json.dumps({'comp': 'Episode', 'stills': stills, 'publicDir': str(ep / 'build' / 'public'),
                               'propsFile': str(ep / 'build' / 'episode.json'), 'opts': {'scale': 0.5}}), encoding='utf-8')
    with rz.heavy_slot('chup-minh-hoa', rz.code_of(ep)):  # luồng v4 (V12)
        subprocess.run(['node', str(rz.CORE / 'remotion' / 'render_chunks.mjs'), str(job)], cwd=rz.CORE / 'remotion', check=False)
    return out


def burn_caption(im, text):
    """Vẽ chú thích thời điểm lên khung như bản render (góc dưới trái), để người soi thấy đúng chữ trên hình."""
    if not text:
        return im
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONTB), 12)
    w = d.textlength(text, font=f)
    d.rectangle((6, TH - 24, 14 + w, TH - 6), fill=(5, 8, 15))
    d.text((10, TH - 22), text, font=f, fill=(233, 238, 245))
    return im


def burn_bar(im, bar, v59=False):
    """Thanh dòng thời gian chương (từ E006) như bản render: đường mảnh sát mép dưới, hai mốc nhỏ hai đầu (Fable 5.2 vòng 1: ảnh ghép
    phải có mọi lớp chữ của bản render để GPT thấy thẻ/thanh che chủ thể, cùng lớp lỗi sổ lỗi 56).
    Khi v59=True (cards59): vẽ ở đúng cao độ ChapterBar59 (đáy 40 px trên 1080p, tâm ~55 px đáy → giữ trống vùng 0-40 px đáy)."""
    if not bar:
        return im
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONTB), 8)
    l, r = str(bar.get('left') or ''), str(bar.get('right') or '')
    if v59:
        y = TH - round(55 * TH / RENDER_H) - 1
        pad = round(96 * TW / RENDER_W)
    else:
        y = TH - 5
        pad = 6
    x0 = pad + d.textlength(l, font=f) + 4
    x1 = TW - pad - d.textlength(r, font=f) - 4
    d.text((pad, y - 5), l, font=f, fill=(233, 238, 245))
    d.text((x1 + 4, y - 5), r, font=f, fill=(233, 238, 245))
    d.line((x0, y, x1, y), fill=(200, 205, 215), width=1)
    return im


def scene_bar(ep, s):
    """Thanh dòng thời gian của chương chứa cảnh (build/episode.json, chỉ có từ E006 khi edl khai chapter_bars)."""
    epi = rz.load_json(ep / 'build' / 'episode.json', {}) or {}
    return next((c['bar'] for c in epi.get('chapters', []) if c.get('bar') and c['start'] <= s['start'] < c.get('end', c['start'])), None)


RENDER_W = 1920  # khung gốc của bản render; ô ảnh ghép thu nhỏ theo tỉ lệ TW / RENDER_W
RENDER_H = RENDER_W * 9 // 16  # 1080
LOGO_DEFAULT = {'src': 'brand/raumzeugen-r-bug-color-256.png', 'size': 88, 'right': 52, 'top': 44, 'opacity': 0.8}
V59_KEYS = ('hero', 'infocard', 'caption', 'callouts', 'brackets')


def use_remotion(s, v59=False) -> bool:
    """Cảnh cần chụp bằng Remotion (render_chunks.mjs) để ảnh ghép giống 100% bản render:
    luôn gồm cảnh illus; khi cards59 bật, gồm thêm mọi cảnh có phần tử v5.9 (hero Cấp 1, infocard Cấp 2, caption, callouts, brackets)."""
    if s.get('kind') == 'illus':
        return True
    return bool(v59 and any(s.get(k) for k in V59_KEYS))


def remotion_times(s) -> list:
    """Mốc lấy khung (giây tương đối từ s['start']) khi chụp bằng Remotion: khớp số ô expected_frames(s),
    và bảo đảm có ít nhất một khung nằm giữa khoảng hiện thẻ hero / infocard / caption để người soi thấy rõ thẻ."""
    d = max(0.4, s['end'] - s['start'])
    if s.get('kind') == 'illus':
        return [0.3, d / 2, max(0.3, d - 0.3)]
    n = expected_frames(s)
    focus = None
    for k in ('hero', 'infocard'):
        obj = s.get(k)
        if isinstance(obj, dict) and 'start' in obj and 'dur' in obj:
            mid = (obj['start'] + obj['dur'] / 2) - s['start']
            focus = max(0.2, min(d - 0.25, mid))
            break
    if focus is None and s.get('caption'):
        focus = max(0.2, min(d - 0.25, min(1.5, d / 2)))
    if n <= 1:
        return [focus if focus is not None else d / 2]
    ts = frame_times(d, n)
    if focus is not None and all(abs(t - focus) > 0.8 for t in ts):
        mid_i = min(range(1, n - 1), key=lambda i: abs(ts[i] - focus)) if n > 2 else 0
        ts[mid_i] = focus
        ts.sort()
    return ts


def skin_logo(name=None):
    """Ô logo của bộ áo trong skins.ts / skins.extra.ts (cùng nguồn với LogoBug). Bộ áo không có ô logo: None."""
    name = name or rz.default_skin()
    src_dir = rz.CORE / 'remotion' / 'src'
    blk = None
    for fname in ('skins.ts', 'skins.extra.ts'):
        fp = src_dir / fname
        if not fp.exists():
            continue
        ts = fp.read_text(encoding='utf-8')
        blk = re.search(rf"\n  {re.escape(name)}: \{{(.*?)\n  \}},", ts, re.S)
        if blk:
            break
    if not blk:
        return dict(LOGO_DEFAULT)
    m = re.search(r"\n    logo: \{(.*?)\}", blk.group(1), re.S)
    if not m:
        return None
    out = {k: (v.strip("'") if v.startswith("'") else float(v))
           for k, v in re.findall(r"(\w+):\s*('[^']*'|[\d.]+)", m.group(1))}
    return {**LOGO_DEFAULT, **out}


def logo_stamp(ep, epi):
    """Lớp logo RGBA cỡ ô (TW x TH) như LogoBug vẽ trên khung render, hoặc None nếu tập không có logo."""
    import logo  # noqa: PLC0415
    if not logo.on(ep):
        return None
    cfg = skin_logo(epi.get('skin') or rz.status(ep).get('skin') or rz.default_skin())
    if not cfg:
        return None
    rel = str(cfg['src'])
    sub = rel[len('brand/'):] if rel.startswith('brand/') else rel
    src = next((p for p in (ep / 'build' / 'public' / rel, rz.brand_dir() / sub, rz.CORE / 'remotion' / 'public' / rel) if p.exists()), None)
    if not src:
        raise SystemExit(f"thiếu ảnh logo {cfg['src']} (bộ áo): ảnh ghép không logo sẽ bị soi trượt")
    # dựng lớp logo ở khung gốc 1920x1080 đúng như LogoBug (right/top/size/opacity), rồi thu nhỏ cả lớp về cỡ ô: hình học khớp bản render
    lg = Image.open(src).convert('RGBA').resize((round(cfg['size']),) * 2, Image.LANCZOS)
    lg.putalpha(lg.getchannel('A').point(lambda v: round(v * cfg['opacity'])))
    layer = Image.new('RGBA', (RENDER_W, RENDER_W * 9 // 16), (0, 0, 0, 0))
    layer.paste(lg, (RENDER_W - round(cfg['right'] + cfg['size']), round(cfg['top'])))
    return layer.resize((TW, TH), Image.LANCZOS)


def burn_logo(im, stamp):
    if stamp is None:
        return im
    if im.size != stamp.size:  # ô nhỏ hơn cỡ chuẩn: lớp logo theo cỡ ô
        stamp = stamp.resize(im.size, Image.LANCZOS)
    return Image.alpha_composite(im.convert('RGBA'), stamp).convert('RGB')


def frame_times(d, n):
    """Mốc lấy khung trong cảnh dài d giây: luôn có khung sát đầu (0,2 s) và sát cuối (d - 0,25 s), tức hai phía mỗi điểm cắt
    (sổ lỗi 5: ảnh ghép mỗi 40 giây không bắt lỗi ở điểm cắt), cộng khung giữa."""
    return [0.2, d / 2, max(0.2, d - 0.25)] if n == 3 else [0.2 + (d - 0.45) * k / (n - 1) for k in range(n)]


def cover(im, anchor=None):
    """Ảnh tĩnh như bản render (Scenes.tsx Still: objectFit cover, objectPosition = anchor). Chạy thử E990: ảnh ghép dán ảnh kiểu
    contain có dải đen hai bên, GPT báo "hai mép ảnh còn dải đen" (không có trong bản render) và không thấy mặt người bị cắt."""
    ax, ay = ((anchor or {}).get('x', 0.5), (anchor or {}).get('y', 0.5))
    k = max(TW / im.width, TH / im.height)
    im = im.resize((max(TW, round(im.width * k)), max(TH, round(im.height * k))))
    x0 = round((im.width - TW) * ax)
    y0 = round((im.height - TH) * ay)
    return im.crop((x0, y0, x0 + TW, y0 + TH))


def grab(ep, s, n, illus=None, stamp=None, v59=None):
    if v59 is None:
        v59 = bool((rz.load_json(ep / 'build' / 'episode.json', {}) or {}).get('cards59'))
    pub = ep / 'build' / 'public'
    d = s['end'] - s['start']
    times = frame_times(d, n)
    out = []
    if illus and s['id'] in illus:
        for p in illus.get(s['id'], []):
            try:
                im = Image.open(p).convert('RGB')
                im.thumbnail((TW, TH))
                out.append(im)
            except Exception:  # noqa: BLE001
                out.append(Image.new('RGB', (TW, TH), (80, 0, 0)))
        return out
    if s['kind'] == 'clip':
        for t in times:
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(pub / s['src']),
                                '-frames:v', '1', '-vf', f'scale={TW}:{TH}', f.name], check=False)
                try:
                    out.append(Image.open(f.name).convert('RGB'))
                except Exception:  # noqa: BLE001
                    out.append(Image.new('RGB', (TW, TH), (80, 0, 0)))
    elif s['kind'] in ('still', 'ai'):
        out = [cover(Image.open(pub / s['src']).convert('RGB'), s.get('anchor'))]
    elif s['kind'] == 'doc':
        im = Image.open(pub / s['src']).convert('RGB')
        im.thumbnail((TW, TH))
        canvas = Image.new('RGB', (TW, TH), (5, 8, 15))
        canvas.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
        out = [canvas]
    elif s['kind'] == 'sabaan':
        for it in (s.get('sabaan') or {}).get('items', [])[:4]:
            im = Image.open(pub / it['src']).convert('RGBA')
            im.thumbnail((TW, TH))
            canvas = Image.new('RGB', (TW, TH), (5, 8, 15))
            canvas.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2), im)
            out.append(canvas)
    elif s['kind'] == 'illus' and illus:
        for p in illus.get(s['id'], []):
            try:
                im = Image.open(p).convert('RGB')
                im.thumbnail((TW, TH))
                out.append(im)
            except Exception:  # noqa: BLE001
                out.append(Image.new('RGB', (TW, TH), (80, 0, 0)))
    else:
        out = [Image.new('RGB', (TW, TH), (5, 8, 15))]
    if s['kind'] != 'illus':  # cảnh chụp bằng Remotion đã trả ở trên (đủ lớp chữ + logo)
        text = s.get('caption') or (s.get('infocard') or {}).get('text')  # thẻ thông tin (từ E006) cùng góc, cùng kiểu chữ chú thích
        bar = scene_bar(ep, s)
        out = [burn_logo(burn_bar(burn_caption(im, text), bar, v59=v59), stamp) for im in out]  # cảnh minh họa: bộ dựng đã vẽ logo
    return out


# ---------- chặn ảnh ghép thiếu khung (sổ lỗi 79, E005 2026-12-06) ----------
# Lỗi: contact_sheet + gpt_review chạy nối trong cùng lệnh sau khi prep_assets từ chối → clip/ảnh chưa có, ô khung đỏ (khung lỗi)
# hoặc trống, GPT chấm "cả ba khung nền đỏ, thiếu logo R" là SỬA và máy cộng lượt trượt cho cảnh (s014, s067, s177 lên trần).
BLANK_RGB = (80, 0, 0)       # ô khung lỗi grab() vẽ khi không chụp được khung
PAGE_BG = (18, 18, 22)       # nền trang: ô không có khung nào


def build_src_problem(ep) -> str:
    """'' nếu build/ dựng từ edl.json hiện tại (không phải nháp); ngược lại lý do (timeline.py ghi build/plan_src.json)."""
    ps = rz.load_json(ep / 'build' / 'plan_src.json', None)
    if not ps:
        return ('build/ chưa ghi bản edl nguồn (build/plan_src.json, timeline.py bản cũ): chạy timeline.py <mã> trên edl chính, '
                'rồi plan_lint.py, prep_assets.py')
    if ps.get('draft'):
        return (f"build/ đang là của edl NHÁP ({ps.get('plan')}): chạy timeline.py <mã> trên edl chính, rồi plan_lint.py, "
                'prep_assets.py')
    if ps.get('edl_sha') != rz.file_sha(ep / 'edl.json'):
        return 'edl.json đã đổi sau lần timeline.py cuối: chạy timeline.py, plan_lint.py, prep_assets.py'
    return ''


def preflight(ep) -> list:
    """Điều kiện chạy ảnh ghép và soi ảnh ghép: build/ là của edl.json hiện tại, plan_lint.py và prep_assets.py ĐẠT đúng bản
    hiện tại (so băm trong qa/gates.jsonl). Trả danh sách lỗi (rỗng = được chạy)."""
    import sigs  # noqa: PLC0415
    errs = []
    b = build_src_problem(ep)
    if b:
        errs.append(b)
    for gate, tool in (('plan-lint', 'plan_lint.py'), ('prep-assets', 'prep_assets.py')):
        ok, why = sigs.state(ep, gate)
        if not ok:
            errs.append(f'{tool} chưa ĐẠT ở bản edl hiện tại ({why}): chạy {tool} <mã> tới khi ĐẠT, mỗi bước một lệnh')
    return errs


def media_problems(ep, s) -> list:
    """Media cảnh cần mà build/public chưa có (clip chưa cắt, ảnh chưa chép, lớp minh họa thiếu)."""
    pub = ep / 'build' / 'public'
    out = []
    if s.get('kind') == 'clip':
        if not (pub / str(s.get('src'))).exists():
            out.append(f"thiếu clip {s.get('src')}")
        elif not rz.load_json(pub / (str(s['src'])[:-4] + '.json'), {}).get('hash'):
            out.append(f"clip {s.get('src')} chưa có dấu cắt (prep_assets.py chưa chạy xong)")
    elif s.get('kind') in ('still', 'doc', 'ai'):
        if not s.get('src') or not (pub / s['src']).exists():
            out.append(f"thiếu ảnh {s.get('src')}")
    elif s.get('kind') == 'sabaan':
        items = (s.get('sabaan') or {}).get('items', [])
        if not items:
            out.append('sa bàn không có vật nào')
        out += [f"thiếu ảnh sa bàn {i['src']}" for i in items if not (pub / i['src']).exists()]
    il = s.get('illus') or {}
    out += [f"thiếu lớp minh họa {ly['src']}" for ly in il.get('layers', []) + il.get('under', []) if not (pub / ly['src']).exists()]
    return out


def expected_frames(s) -> int:
    """Số ô khung một hàng phải có (khớp grab())."""
    k = s.get('kind')
    if k == 'clip':
        return 4 if s['end'] - s['start'] > 6 else 3
    if k == 'sabaan':
        return max(1, min(4, len((s.get('sabaan') or {}).get('items', []))))
    if k == 'illus':
        return 3
    return 1


def cell_blank(im, colors=(BLANK_RGB,), tol=12, frac=0.85) -> bool:
    """Ô khung lỗi: ≥ frac điểm ảnh gần màu ô lỗi (logo R góc trên vẫn tính là trống). Ô thiếu hẳn (không dán) thì đếm theo số ô."""
    im = im.convert('RGB')
    if im.width > 96:
        im = im.resize((96, max(1, round(96 * im.height / im.width))))
    px = list(im.getdata())
    for c in colors:
        near = sum(1 for p in px if all(abs(p[j] - c[j]) <= tol for j in range(3)))
        if near >= frac * len(px):
            return True
    return False


def page_blanks(page_img, man: dict, ids) -> dict:
    """Soi lại trang đã dựng: {id: [ô trống]} cho các cảnh có vị trí hàng trong manifest (contact_sheet bản sổ lỗi 79)."""
    out = {}
    for sid in ids:
        v = man.get(sid) or {}
        if 'row' not in v:
            continue
        y = 8 + v['row'] * (TH + 14)
        bad = [k for k in range(int(v.get('n') or 1))
               if cell_blank(page_img.crop((LEFT + k * (TW + 8), y, LEFT + k * (TW + 8) + TW, y + TH)), (BLANK_RGB, PAGE_BG), tol=4,
                             frac=0.97)]
        if bad:
            out[sid] = bad
    return out


def tail_black(epi) -> set:
    """Cảnh màn đen chạm vùng màn hình nguồn/màn hình kết cuối tập (trống theo thiết kế, hiến pháp Điều 7a): không gửi soi,
    không tính lượt trượt (sổ lỗi 49). So theo điểm KẾT của cảnh: khi bỏ màn QUELLEN, màn đen bắt đầu sau lời cuối, có thể trước
    vùng màn hình kết vài trăm ms (E002 2026-12-06: s247 bắt đầu 0,8 s trước endscreen.start)."""
    end0 = (epi.get('sources') or {}).get('start') or epi['endscreen']['start']
    return {s['id'] for s in epi['scenes'] if s['kind'] == 'black' and s['end'] > end0 + 0.5}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--only', default='')
    ap.add_argument('--stale', action='store_true', help='chỉ dựng lại cảnh chưa duyệt ở bản hiện tại (sau Pha 2)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    pre = preflight(ep)  # sổ lỗi 79: không dựng ảnh ghép trên build chưa chuẩn bị xong
    if pre:
        raise SystemExit('KHÔNG dựng ảnh ghép:\n- ' + '\n- '.join(pre))
    epi = rz.load_json(ep / 'build' / 'episode.json')
    tl = rz.load_json(ep / 'build' / 'timeline.json')
    ctx = {c['id']: c for c in tl['scenes_ctx']}
    foot = rz.load_yaml(ep / 'footage.yaml')
    imgs = rz.load_yaml(ep / 'images.yaml')
    only = set(filter(None, a.only.split(',')))
    if a.stale:
        ok = rz.load_json(ep / 'qa' / 'sheet_ok.json', {})
        cur = {s['id']: scene_h0(ep, s, ctx[s['id']]) for s in epi['scenes']}
        only = {i for i, h in cur.items() if (ok.get(i) or {}).get('h0') != h} - overridden(ep, cur)
        if not only:
            print('mọi cảnh đã duyệt ở bản hiện tại')
            return
    new_pages = []
    scenes = [s for s in epi['scenes'] if not only or s['id'] in only]  # gồm cả cảnh dưới màn nguồn/màn kết
    # màn đen cuối tập (vùng màn hình nguồn/kết theo thiết kế) không gửi soi (sổ lỗi 49)
    tb = tail_black(epi)
    scenes = [s for s in scenes if s['id'] not in tb]
    miss = {s['id']: m for s in scenes for m in [media_problems(ep, s)] if m}
    if miss:
        raise SystemExit(f'KHÔNG dựng ảnh ghép: {len(miss)} cảnh thiếu media (chạy prep_assets.py tới khi ĐẠT):\n- '
                         + '\n- '.join(f"{k}: {'; '.join(v)}" for k, v in list(miss.items())[:30]))
    v59 = bool(epi.get('cards59')) or rz.cards59(ep)
    ill = illus_stills(ep, [s for s in scenes if use_remotion(s, v59)], remotion_times)
    sd = ep / 'qa' / 'sheet'
    sd.mkdir(parents=True, exist_ok=True)
    man = rz.load_json(sd / 'manifest.json', {}) if only else {}
    stamp = logo_stamp(ep, epi)
    f = ImageFont.truetype(str(FONT), 17)
    fb = ImageFont.truetype(str(FONTB), 19)
    start_page = max([v['page'] for v in man.values()], default=0) + 1
    blanks, pages_out = {}, []
    for pi in range(0, len(scenes), ROWS):
        chunk = scenes[pi:pi + ROWS]
        page = Image.new('RGB', (LEFT + 4 * (TW + 8) + 8, ROWS * (TH + 14) + 10), (18, 18, 22))
        d = ImageDraw.Draw(page)
        pno = start_page + pi // ROWS
        for r, s in enumerate(chunk):
            y = 8 + r * (TH + 14)
            c = ctx[s['id']]
            src = foot.get(c.get('src') or '', {}) or {}
            img = imgs.get(c.get('src') or '', {}) or {}
            lab = {'ki': 'KI-Illustration (chỉ E001)', 'symbolbild': 'Symbolbild (chỉ E001)'}.get(s.get('label') or '', '—')
            if c.get('stand_in'):
                lab += f" | [NỘI BỘ, không hiện trên hình] hình đứng thay: {c['stand_in']}"
            if s['kind'] == 'illus':
                lab += f" | minh họa cách {(s.get('illus') or {}).get('method', '?')}"
            head = f"{s['id']} {s['ch']} {s['start']:.1f}-{s['end']:.1f}s {s['kind']}"
            info = (f"nguồn: {c.get('src') or '—'} năm {src.get('year') or img.get('year') or '?'} "
                    f"{(src.get('title') or img.get('kind') or '')[:40]}\n"
                    f"nhãn: {lab}{' | chữ trên hình (đã vẽ lên khung): ' + s['caption'] if s.get('caption') else ''}\n"
                    f"năm sự kiện trong lời: {c.get('year') or '?'}\nlời: " + c.get('line', ''))
            d.text((10, y), head, font=fb, fill=(143, 211, 255))
            wrapped = [w for ln in info.split('\n') for w in (textwrap.wrap(ln, 50) or [''])][:8]
            d.multiline_text((10, y + 26), '\n'.join(wrapped), font=f,
                             fill=(233, 238, 245), spacing=3)
            n = 4 if s['kind'] == 'clip' and s['end'] - s['start'] > 6 else 3
            ims = grab(ep, s, n, ill, stamp, v59=v59)[:4]
            want = expected_frames(s)
            bad = [k for k, im in enumerate(ims) if cell_blank(im)] + list(range(len(ims), want))
            if bad:
                blanks[s['id']] = bad
            for k, im in enumerate(ims):
                page.paste(im, (LEFT + k * (TW + 8), y))
            man[s['id']] = {'page': pno, 'h0': scene_h0(ep, s, c), 'row': r, 'n': want}
        pages_out.append((pno, page))
        new_pages.append(pno)
    if blanks:  # không ghi trang nào: trang có khung trống không được gửi GPT (sổ lỗi 79)
        raise SystemExit(f'KHÔNG ghi ảnh ghép: {len(blanks)} cảnh có khung trống/lỗi ('
                         + ', '.join(f'{k} ô {v}' for k, v in list(blanks.items())[:30])
                         + '). Kiểm media của cảnh (prep_assets.py, chụp minh họa render_chunks) rồi dựng lại.')
    if not only:
        for p in sd.glob('page_*.jpg'):
            p.unlink()
    for pno, page in pages_out:
        page.save(sd / f'page_{pno:02d}.jpg', quality=86)
    keep = {s['id'] for s in epi['scenes']}
    man = {k: v for k, v in man.items() if k in keep}  # bỏ cảnh đã xóa khỏi kế hoạch (sổ lỗi 48)
    rz.save_json(sd / 'manifest.json', man)
    rz.set_status(ep, step='4c-anh-ghep')
    print(f'{len(scenes)} cảnh, trang mới: {",".join(map(str, new_pages))} → {sd}\n'
          f'tiếp: gpt_review.py sheet {rz.code_of(ep)} (tự chấm các trang có cảnh chưa duyệt)')


if __name__ == '__main__':
    main()
