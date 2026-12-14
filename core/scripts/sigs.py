"""Mã băm "bản hiện tại" của đầu vào từng cổng. Lượt chấm ghi mã này (gate_log in_sha); khi kiểm cổng thì so với
bản hiện tại: sửa kịch bản, giọng, cảnh, âm thanh hay bản cuối sau khi ĐẠT thì cổng mất ĐẠT và phải chấm lại.
Không gọi trực tiếp; status.py, render.py, gemini_run.py, gpt_review.py, script_check.py, voice.py dùng.
"""
import re
from pathlib import Path

import rz


# Tên file thumbnail (Sếp chốt 2026-12-06): <tên gốc>-vidiq<điểm>-vi-<nghĩa tiếng Việt không dấu>.jpg ở máy,
# <mã>_thumb_<cùng tên>.jpg trên kho (vd E002_thumb_PA1-atombombe-400km-vidiq94-vi-bom-nguyen-tu-cao-400-km.jpg). Mọi so khớp
# tên (mã băm cổng, cặp đã trình Sếp, chốt) dùng tên gốc, nên đổi tên sau khi chấm hay trình không làm mất ĐẠT.
THUMB_TAG = re.compile(r'(?:-vidiq(?P<score>\d+))?(?:-vi-(?P<vi>[a-z0-9]+(?:-[a-z0-9]+)*))?$')


def thumb_base(name: str) -> str:
    """Tên gốc của thumbnail, bỏ đuôi -vidiq<điểm> và -vi-<nghĩa> (PA1-x-vidiq94-vi-bom.jpg → PA1-x.jpg)."""
    p = Path(name)
    return THUMB_TAG.sub('', p.stem, count=1) + p.suffix


def thumb_tag_score(name: str):
    """Điểm vidIQ ghi trong tên file, None nếu tên chưa có."""
    m = THUMB_TAG.search(Path(name).stem)
    return int(m.group('score')) if m and m.group('score') else None


def vi_slug(text) -> str:
    """Nghĩa tiếng Việt không dấu, nối gạch ngang: "bom nguyên tử / cao 400 km" → "bom-nguyen-tu-cao-400-km"."""
    import unicodedata  # noqa: PLC0415
    t = unicodedata.normalize('NFD', str(text or '').replace('đ', 'd').replace('Đ', 'D'))
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def vi_of_text(chu_tren_anh) -> str:
    """Nghĩa tiếng Việt từ ô chữ trên ảnh dạng "ATOMBOMBE / 400 KM HOCH (bom nguyên tử / cao 400 km)": phần ngoặc cuối."""
    m = re.search(r'\(([^()]*)\)\s*$', str(chu_tren_anh or ''))
    return vi_slug(m.group(1)) if m else ''


THUMB_WORDS_MAX = 6  # luật tiêu đề/thumbnail v5.2 mục 3.1 điểm 3 (Sếp chốt 2026-12-06, mọi tập): chữ trên thumbnail tối đa 6 từ


def thumb_words(chu_tren_anh) -> int:
    """Số từ tiếng Đức của chữ trên ảnh, bỏ phần nghĩa tiếng Việt trong ngoặc cuối và dấu ngăn dòng "/" (như check_title.py: tách
    theo khoảng trắng, số và chữ viết tắt đều là một từ)."""
    t = re.sub(r'\([^()]*\)\s*$', '', str(chu_tren_anh or ''))
    return len([w for w in re.split(r'\s+', t.replace('/', ' ')) if re.search(r'[A-Za-zÄÖÜäöüß0-9]', w)])


def thumb_layers_on(ep) -> bool:
    """Luật thumbnail ghép layer AI (Sếp duyệt 2026-12-08; title-thumbnail-rules v5.7 mục 3.6): áp từ thumb_layers.from (E006);
    E001-E005 chỉ khi tập CTR thấp làm lại thumbnail và đã bật (thumb_layers.py optin, ô thumb_layers_optin của status.yaml)."""
    k = rz.CFG.get('thumb_layers') or {}
    if rz.ep_num(ep) >= int(k.get('from', 6)):
        return True
    try:
        return bool((rz.status(Path(ep)) or {}).get('thumb_layers_optin'))
    except Exception:  # noqa: BLE001  status.yaml hỏng: theo luật cũ
        return False


def thumb_pa(name: str) -> int:
    """Số phương án trong tên thumbnail (PA2-x-vidiq71.jpg → 2), 0 nếu tên không bắt đầu bằng PA<n>."""
    m = re.match(r'PA(\d)\b|PA(\d)-', thumb_base(name))
    return int(m.group(1) or m.group(2)) if m else 0


def thumb_v2_on(ep) -> bool:
    """Bộ luật Thumbnail chuẩn toàn hệ thống v2.0 (Space Studio Thumbnail Standard v2.0): DE từ E011+, kênh mới EN/JA/ES từ E001."""
    return rz.thumb_v2_on(ep)


def vidiq_grade_v2(score: float, hook_approved: bool = False, opt_rounds: int = 0) -> tuple[bool, str]:
    """Thang điểm vidIQ v2.0 (Tầng 2):
      ≥ 80: Tốt (ĐẠT)
      70–79: Đạt (ĐẠT)
      65–69: Chỉ ĐẠT khi là đúng Hook Sếp đã chốt VÀ đã tối ưu tương phản/bố cục ≥ 1 vòng
      < 65: Trượt — bắt buộc làm lại hình (giữ nguyên Hook Sếp chốt)
    """
    v2 = rz.CFG.get('thumb_v2') or {}
    t_good = float(v2.get('vidiq_good', 80))
    t_pass = float(v2.get('vidiq_pass', 70))
    t_app = float(v2.get('vidiq_approved_min', 65))
    s = float(score)
    if s >= t_good:
        return True, 'Tốt'
    if s >= t_pass:
        return True, 'Đạt'
    if s >= t_app:
        if hook_approved and int(opt_rounds) >= 1:
            return True, 'Đạt (Hook Sếp chốt + đã tối ưu hình ≥ 1 vòng)'
        return False, 'Chưa đạt (65-69 chỉ ĐẠT khi là đúng Hook Sếp chốt VÀ đã tối ưu tương phản/bố cục ≥ 1 vòng)'
    return False, f'Trượt (< {int(t_app)}: bắt buộc làm lại hình, giữ nguyên Hook Sếp chốt)'


def vidiq_min(ep, name: str, hook_approved: bool = False, opt_rounds: int = 0) -> int:
    """Ngưỡng vidIQ của một thumbnail.
    - v2.0 (từ thumb_v2.from): ≥ 80 Tốt, 70-79 Đạt, 65-69 chỉ ĐẠT khi Hook Sếp chốt + ≥ 1 vòng tối ưu hình, < 65 Trượt.
    - Luật ghép layer cũ (v5.7 mục 3.6, E006-E010): PA1 ≥ 80, PA2 ≥ 70 (khác hướng rõ).
    - Tập chưa áp luật ghép layer (E001-E005): mọi phương án ≥ 80 (v4.9)."""
    if ep is not None and thumb_v2_on(ep):
        v2 = rz.CFG.get('thumb_v2') or {}
        if hook_approved and int(opt_rounds) >= 1:
            return int(v2.get('vidiq_approved_min', 65))
        return int(v2.get('vidiq_pass', 70))
    k = rz.CFG.get('thumb_layers') or {}
    if not thumb_layers_on(ep):
        return int(k.get('vidiq_min_legacy', 80))
    return int(k.get('vidiq_min_pa2', 70)) if thumb_pa(name) == 2 else int(k.get('vidiq_min_pa1', 80))


def code_text_from() -> int:
    return int((rz.CFG.get('packaging') or {}).get('code_text_from', 6))


CODE_TEXT_FROM = code_text_from()  # DE: E006; kênh mới đặt packaging.code_text_from: 1
_CODE_STOP = {'der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'und', 'oder', 'im', 'in', 'am', 'an', 'auf', 'aus',
              'bei', 'mit', 'von', 'vom', 'zu', 'zum', 'zur', 'für', 'nach', 'vor', 'über', 'unter', 'ist', 'war', 'wie', 'was', 'nur',
              'noch', 'schon', 'nie', 'kein', 'keine', 'nicht', 'the', 'and', 'of'}
_UNITS = {'km', 'm', 'cm', 'mm', 'kg', 't', 's', 'h', 'min', 'g', 'mph', '%', '°c', 'k', 'mio', 'mrd', 'kmh', 'km/h'}
_CODE_OK = {'CO2'}


def _is_code(w: str) -> bool:
    """Số >= 3 chữ số (không tính dấu nghìn; năm 1900-2099 không tính) hoặc mã chữ + số (LM-3, AS-506, STS-51-L, S69)."""
    if not w or w.upper() in _CODE_OK:
        return False
    d = re.sub(r'(?<=\d)[.,](?=\d)', '', w)
    if d.isdigit():
        return len(d) >= 3 and not (len(d) == 4 and 1900 <= int(d) <= 2099)
    if re.fullmatch(r'[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*', w) and re.search(r'\d', w) and re.search(r'[A-Za-z]', w):
        return not any(re.fullmatch(r'[A-Za-zÄÖÜäöüß]{4,}', x) for x in w.split('-'))  # "Apollo-11", "26-Jährige" là chữ
    return False


def _explains(w: str) -> bool:
    lw = w.lower()
    return lw in _UNITS or (bool(re.fullmatch(r'[A-Za-zÄÖÜäöüß]{3,}(?:-[A-Za-zÄÖÜäöüß]+)*', w)) and lw not in _CODE_STOP)


def bare_codes(text) -> list:
    """Mã hoặc số kỹ thuật đứng trơ một mình trong tiêu đề / chữ thumbnail (Sếp chốt 2026-12-07: "1202" phải thành "Alarm 1202").
    "Đứng một mình" = trong cùng vế (tách bởi : ; | ? ! / – —, dấu chấm/phẩy cuối câu) không có từ đứng sát trước hoặc sau là chữ
    thật (>= 3 chữ cái, không phải mạo từ/giới từ) hay đơn vị đo. Bỏ phần nghĩa tiếng Việt trong ngoặc cuối. Chỉ tiêu đề và chữ
    thumbnail; lời đọc không thuộc luật này."""
    t = re.sub(r'\([^()]*\)\s*$', '', str(text or ''))
    out = []
    for seg in re.split(r'\s*(?:[:;|?!/…]|–|—|\s-\s|[.,](?=\s|$))\s*', t):
        toks = [x.strip('„“"\'»«()[]') for x in seg.split()]
        for i, w in enumerate(toks):
            if _is_code(w) and not any(_explains(toks[j]) for j in (i - 1, i + 1) if 0 <= j < len(toks)):
                out.append(w)
    return out


def rotation_from() -> int:
    return int((rz.CFG.get('packaging') or {}).get('rotation_from', 6))


ROTATION_FROM = rotation_from()  # DE: E006; kênh mới đặt packaging.rotation_from: 1


def rotation_on(ep) -> bool:
    """Máy kiểm xoay vòng đóng gói: tập thật từ packaging.rotation_from, và tập chạy thử E9xx có probe: true."""
    n = rz.ep_num(ep)
    return rotation_from() <= n < 900 or rz.probe(ep)


def _pack_rows(text: str) -> dict:
    """{mã: {skin, khuon, bocuc(set A/B/C), dau(bool), posted(bool), chot(ngày chốt tiêu đề 'YYYY-MM-DD' hoặc '')}} từ bảng
    research/so-dong-goi.md. Đọc theo tên cột ở dòng đầu bảng; dòng có số ô khác dòng đầu (dòng cũ gộp từ nhánh tập qua
    ledger_main) đọc theo vị trí cũ (không có cột ngày chốt)."""
    out, head = {}, None
    for line in (text or '').splitlines():
        c = [x.strip() for x in line.replace('\\|', '¦').strip().strip('|').split('|')]
        if c and c[0] == 'Mã tập':
            head = {h.lower(): i for i, h in enumerate(c)}
            n_head = len(c)
            continue
        if len(c) < 7 or not re.fullmatch(r'E\d{3}', c[0]):
            continue
        H = head if head and len(c) == n_head else None
        col = lambda name, pos: c[H[name]] if H and name in H else (c[pos] if not H and pos is not None and pos < len(c) else '')  # noqa: E731
        lay_raw = col('bố cục', 3)
        lay = lay_raw.split('(')[0]
        posted = col('ngày đăng', 6)
        m = re.search(r'\d{4}-\d{2}-\d{2}', col('ngày chốt tiêu đề', None))
        out[c[0]] = {'skin': col('bộ áo', 1), 'khuon': col('khuôn', 2).upper(), 'bocuc': set(re.findall(r'\b([ABC])\b', lay.upper())),
                     'bocuc_ngoai_le': 'ngoại lệ' in lay_raw.lower(),
                     'dau': col('có dấu ¦', 4).lower().startswith('có'), 'posted': bool(posted and posted not in ('-',)),
                     'chot': m.group(0) if m else ''}
    return out


def pack_rows(root=None) -> dict:
    """Sổ đóng gói của worktree này gộp với bản trên origin/main (tập gối đầu ở nhánh khác ghi sổ lên main qua ledger_main)."""
    root = Path(root or rz.ROOT)
    rows = {}
    sdg = rz.ledger_path('so_dong_goi', 'research/so-dong-goi.md')
    rel_sdg = str(sdg.relative_to(rz.ROOT)) if sdg.is_relative_to(rz.ROOT) else 'research/so-dong-goi.md'
    try:
        import subprocess  # noqa: PLC0415
        r = subprocess.run(['git', '-C', str(root), 'show', f'origin/main:{rel_sdg}'], capture_output=True, text=True, timeout=20)
        if r.returncode == 0:
            rows.update(_pack_rows(r.stdout))
    except Exception:  # noqa: BLE001
        pass
    p = root / rel_sdg
    if p.exists():
        rows.update(_pack_rows(p.read_text(encoding='utf-8')))
    return rows


def pack_order(rows: dict, code: str, skin: str, warns: list | None = None) -> list:
    """Các tập cùng bộ áo chốt tiêu đề TRƯỚC tập code, xếp theo thứ tự chốt tiêu đề (cột "Ngày chốt tiêu đề" của sổ đóng gói;
    cùng ngày thì theo mã tập). Thiếu ngày (tập này hoặc tập đem so) thì so theo mã tập và ghi cảnh báo vào warns
    (MrBeast quyết 2026-12-08, audit trước E006 mục 6.6). Bỏ tập thử E9xx."""
    me = rows.get(code) or {}
    same = [(c, r) for c, r in rows.items() if c != code and r['skin'] == skin and not 900 <= int(c[1:])]
    def before(c, r):
        if me.get('chot') and r.get('chot'):
            return (r['chot'], c) < (me['chot'], code)
        return c < code
    prev = sorted(((c, r) for c, r in same if before(c, r)), key=lambda x: (x[1].get('chot') or '', x[0]))
    miss = ([code] if not me.get('chot') else []) + [c for c, r in prev[-2:] if not r.get('chot')]
    if miss and warns is not None:
        warns.append(f"sổ đóng gói thiếu ngày chốt tiêu đề ở {', '.join(miss)}: xoay vòng so theo mã tập")
    return [r | {'code': c} for c, r in prev]


def pack_rotation(ep, khuon: str | None = None, bocuc=None, rows: dict | None = None, warns: list | None = None) -> list:
    """Luật xoay vòng của title-thumbnail-rules (mục 2.2: khuôn chỉ dùng lại sau ít nhất 2 tập khác khuôn; mục 3.4: cả 2 phương án
    thumbnail khác biến thể tập ngay trước; mục 2.1: không 2 tập liền dùng "|"), tính theo bộ áo, theo thứ tự chốt tiêu đề
    (pack_order). Dòng của tập lấy ở sổ đóng gói; khuon/bocuc truyền vào thì kiểm giá trị đó thay dòng sổ. Trả danh sách lỗi;
    tập trước E006 → []. warns None thì cảnh báo in ra màn hình."""
    code = rz.code_of(ep)
    if not rotation_on(ep):
        return []
    rows = pack_rows() if rows is None else rows
    me = dict(rows.get(code) or {})
    if not me and khuon is None:
        return [f'{code} chưa có dòng trong research/so-dong-goi.md (ghi ngay khi chốt tiêu đề, skill dong-goi gđ 1)']
    skin = me.get('skin') or rz.status(ep).get('skin') or rz.default_skin()
    if khuon:
        me['khuon'] = khuon.upper()
    if bocuc:
        me['bocuc'] = set(bocuc)
    w = [] if warns is None else warns
    prev = pack_order(rows, code, skin, w)
    if warns is None:
        for x in w:
            print('CẢNH BÁO:', x)
    errs = []
    k = me.get('khuon', '')
    if (k or '').startswith('NGOÀI BẢNG'):
        pass  # tiêu đề ngoài 10 khuôn, Sếp duyệt riêng (E003): không tính xoay vòng khuôn
    elif not re.fullmatch(r'K\d{1,2}', k or ''):
        errs.append(f'{code}: sổ đóng gói chưa ghi mã khuôn tiêu đề (K1-K10, hoặc "ngoài bảng (Sếp duyệt)")')
    else:
        used = [(p['code'], p['khuon']) for p in prev[-2:]]
        if k in [u[1] for u in used]:
            errs.append(f'{code}: khuôn {k} đã dùng ở 2 tập gần nhất cùng bộ áo {skin} ({used}); mục 2.2: chỉ dùng lại sau ít nhất 2 tập khác khuôn')
    if prev:
        p = prev[-1]
        e008 = rz.ep_num(ep) >= int((rz.CFG.get('thumb_e008') or {}).get('from', 9))
        same = set() if e008 else (me.get('bocuc') or set()) & p['bocuc']   # từ E009 một bố cục chuẩn (mục 3.8), không xoay A/B/C
        if same:
            if me.get('bocuc_ngoai_le'):
                w.append(f"{code}: biến thể thumbnail {sorted(same)} trùng {p['code']} ({sorted(p['bocuc'])}) nhưng đã có ngoại lệ trong sổ đóng gói")
            else:
                errs.append(f"{code}: biến thể thumbnail {sorted(same)} trùng tập ngay trước {p['code']} ({sorted(p['bocuc'])}); mục 3.4: "
                            'cả 2 phương án giao kho phải khác biến thể tập trước')
        if me.get('dau') and p['dau']:
            errs.append(f"{code}: tiêu đề có dấu '|' như tập ngay trước {p['code']}")
    return errs


def thumb_vidiq_name(name: str, score, vi: str = '') -> str:
    """Tên có điểm vidIQ (làm tròn số nguyên) rồi nghĩa tiếng Việt, trước phần mở rộng; phần nào chưa có thì không chèn."""
    b = Path(thumb_base(name))
    stem = b.stem + ('' if score is None else f'-vidiq{int(round(float(score)))}') + (f'-vi-{vi_slug(vi)}' if vi_slug(vi) else '')
    return stem + b.suffix


def pa_name(name: str, n) -> str:
    """Đặt số phương án theo thứ tự đã trình: PA2c-x.jpg với n=1 → PA1-x.jpg; tên không có tiền tố PA thì thêm. Chạy thử E990:
    nháp tên PA2c được trình làm phương án 1, lên kho thành E990_thumb_PA2c-… trong khi phương án 2 là PA1d-…, Sếp dễ chọn nhầm."""
    return f'PA{n}-' + re.sub(r'^PA?\d+[a-z]?-', '', name, flags=re.I)  # Fable vòng 3: không nuốt panorama-/papier-/pad39-


def kho_thumb_name(code: str, name: str, score, vi: str = '') -> str:
    """Tên thumbnail trên kho Drive: <mã>_thumb_<tên gốc>-vidiq<điểm>-vi-<nghĩa>.jpg."""
    return f'{code}_thumb_{thumb_vidiq_name(name, score, vi)}'


def thumb_vi(ep) -> dict:
    """Nghĩa tiếng Việt (không dấu) theo tên gốc: ô vi hoặc phần ngoặc của chu_tren_anh trong qa/thumb_choice.json; nếu chưa có
    thì lấy phần -vi- đang có trong tên file."""
    out = {}
    for p in rz.thumbs(ep):
        m = THUMB_TAG.search(p.stem)
        if m and m.group('vi'):
            out[thumb_base(p.name)] = m.group('vi')
    for o in (thumb_choice(ep).get('offer') or {}).values():
        v = vi_slug(o.get('vi')) or vi_of_text(o.get('chu_tren_anh'))
        if v:
            out[thumb_base(o['file'])] = v
    return out


def vidiq_scores(ep) -> dict:
    """Điểm vidIQ mới nhất của từng thumbnail ở goi-dang/thumb/ đúng bản hiện tại (qa/vidiq_thumb.md, so theo tên gốc + mã
    băm, nên dòng ghi trước khi đổi tên vẫn khớp); None nếu chưa chấm (kể cả cờ chưa chấm vidIQ)."""
    rec = ep / 'qa' / 'vidiq_thumb.md'
    got = {}
    for m in re.finditer(r'^\| (.+?)@([0-9a-f]+) \| (\d+(?:\.\d+)?) ', rec.read_text(encoding='utf-8') if rec.exists() else '', re.M):
        got[(thumb_base(m.group(1)), m.group(2))] = float(m.group(3))
    out = {}
    for p in rz.thumbs(ep):
        v = got.get((thumb_base(p.name), rz.file_sha(p, 10)))
        out[p.name] = None if v is None else int(round(v))
    return out


def tag_thumbs(ep, vi: dict | None = None) -> list:
    """Đổi tên thumbnail ở goi-dang/thumb/ cho khớp điểm vidIQ mới nhất và nghĩa tiếng Việt (vi: {tên gốc: nghĩa}, mặc định
    thumb_vi), kèm tờ kiểm -check; sửa tên trong qa/thumb_choice.json và qa/signoff.json (nội dung, mã băm giữ nguyên).
    Trả [(tên cũ, tên mới)]."""
    sc = vidiq_scores(ep)
    vi = {**thumb_vi(ep), **{thumb_base(k): v for k, v in (vi or {}).items()}}
    moved = []
    for p in rz.thumbs(ep):
        new = thumb_vidiq_name(p.name, sc[p.name], vi.get(thumb_base(p.name), ''))
        if new == p.name:
            continue
        q = p.with_name(new)
        if q.exists():
            raise SystemExit(f'không đổi được {p.name} → {new}: đã có file trùng tên')
        chk = p.with_name(p.stem + '-check' + p.suffix)
        p.rename(q)
        if chk.exists():
            chk.rename(q.with_name(q.stem + '-check' + q.suffix))
        moved.append((p.name, new))
    if moved:
        ren = {thumb_base(o): n for o, n in moved}
        fix = lambda n: ren.get(thumb_base(n), n)  # noqa: E731
        tcp = ep / 'qa' / 'thumb_choice.json'
        tc = rz.load_json(tcp, {}) or {}
        if tc.get('offer'):
            for o in tc['offer'].values():
                o['file'] = fix(o['file'])
            if tc.get('pick'):
                tc['pick'] = [fix(n) for n in tc['pick']]
            rz.save_json(tcp, tc)
        so = ep / 'qa' / 'signoff.json'
        sig = rz.load_json(so) if so.exists() else None
        if sig:
            sig['thumbs'] = {fix(n): h for n, h in (sig.get('thumbs') or {}).items()}
            if sig.get('thumb_choice'):
                sig['thumb_choice'] = [fix(n) for n in sig['thumb_choice']]
            rz.save_json(so, sig)
        rz.log(ep, 'thumbnail: đổi tên theo điểm vidIQ và nghĩa tiếng Việt (Sếp chốt 2026-12-06): '
               + '; '.join(f'{o} → {n}' for o, n in moved))
    return moved


def _f(ep, *rel):
    # images.yaml: bỏ qua trường origin/tool (sổ lỗi 80), file chưa có hai trường này cho đúng mã cũ
    return rz.sha(*[rz.images_yaml_sha(ep / r) if r == 'images.yaml' else rz.file_sha(ep / r) for r in rel])


def voice_sig(ep):
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    ids = [it['id'] for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg']
    return rz.sha([(i, rz.file_sha(ep / 'voice' / f'{i}.mp3')) for i in ids])


def chapter_sig(ep, ch, code=None):
    """Hình: băm các đoạn cảnh của chương (đã tính theo mốc tương đối), không tính lớp logo góc (render.code_sha neutral;
    lớp logo do GPT 6.2 sol soi ảnh ghép khung có logo, sổ lỗi 54). Tiếng: các mục của audio_plan chạm vào khoảng
    thời gian của chương, quy về mốc tương đối với đầu chương, cộng băm file nguồn và mã trộn âm. Không băm cả master.wav
    (chuẩn hóa âm lượng một lần cho cả tập làm mọi mẫu đổi khi sửa một chỗ)."""
    import render  # noqa: PLC0415  (tránh vòng import)
    import mix_audio  # noqa: PLC0415
    epi = rz.load_json(ep / 'build' / 'episode.json')
    chunks, _ = render.plan_chunks(ep, epi, 'final', code=code)
    cs = [c for c in chunks if c['ch'] == ch]
    if not cs:
        return rz.sha('rỗng', ch)
    F = render.FPS
    f0, f1 = cs[0]['from'], cs[-1]['to'] + 1
    t0, t1 = f0 / F, f1 / F
    fr = lambda v: round(v * F) - f0  # noqa: E731  (mốc → số khung tương đối với đầu chương)
    plan = rz.load_json(ep / 'build' / 'audio_plan.json', {})
    items = []
    for kind in ('voice', 'oton', 'sfx', 'music', 'bed'):
        for x in plan.get(kind, []):
            a = x.get('start', x.get('from', 0))
            b = x.get('to', a + (float(x['dur']) if x.get('dur') else 30))  # mục có độ dài thì không gom nhầm sang chương sau
            if a < t1 and b > t0:
                src = ep / x['file'] if x.get('file') and (ep / x['file']).exists() else None
                fid = rz.file_sha(src) if src else x.get('file') or x.get('name')
                if kind == 'music':  # bài, mức, chỗ tắt trong chương; không băm "pha" của bài (đoạn nào của bài đang chạy)
                    items.append((kind, fid, x.get('gain_db'), [[fr(m0), fr(m1)] for m0, m1 in x.get('mute', []) if m0 < t1 and m1 > t0],
                                  fr(a) if a >= t0 else None, fr(b) if b <= t1 else None))
                else:
                    rel_ = {k: (fr(v) if k in ('start', 'from', 'to') and isinstance(v, (int, float)) else v) for k, v in x.items()
                            if k != 'file'}
                    items.append((kind, fid, rel_))
    speech = [[fr(a), fr(b)] for a, b in plan.get('speech', []) if a < t1 and b > t0]
    return rz.sha([c['sig'] for c in cs], items, speech, rz.file_sha(Path(mix_audio.__file__)), rz.CFG['audio'])


def code_sha_at(commit: str) -> str:
    """Mã băm bộ mẫu (như render.code_sha neutral) ở một commit git: core/remotion/src, render_chunks.mjs, fonts."""
    import subprocess  # noqa: PLC0415
    import render  # noqa: PLC0415
    root = rz.ROOT
    rel = lambda p: str(Path(p).relative_to(root))  # noqa: E731
    ls = subprocess.run(['git', '-C', str(root), 'ls-tree', '-r', '--name-only', commit, rel(render.REM / 'src')],
                        capture_output=True, text=True)
    if ls.returncode or not ls.stdout.strip():
        raise ValueError(f'không đọc được core/remotion/src ở commit {commit}')
    files = sorted(ls.stdout.split()) + [rel(render.REM / 'render_chunks.mjs')] + sorted(rel(f) for f in (render.REM / 'public' / 'fonts').glob('*'))
    out = []
    for f in files:
        r = subprocess.run(['git', '-C', str(root), 'show', f'{commit}:{f}'], capture_output=True)
        if r.returncode:
            raise ValueError(f'thiếu {f} ở commit {commit}')
        b = r.stdout
        if f.endswith('LogoBug.tsx'):
            continue
        b = render.strip_optin(f, b)  # phần chọn bật [optin] không vào băm bộ mẫu (render.code_sha)
        if f.endswith(('.ts', '.tsx')) and render.LOGO_TAG in b:
            b = b''.join(l for l in b.splitlines(keepends=True) if render.LOGO_TAG not in l)
        out.append(b)
    return rz.sha(*out)


CARRY_FILE = 'qa/chapter_carry.json'


def chapter_carry_check(ep, ch, rec=None):
    """Mang kết quả chấm chương sang bản chỉ khác mã bộ mẫu (sổ lỗi 63, MrBeast duyệt 2026-12-06). Trả (chữ ký đã chấm | None, lý do).
    Hợp lệ khi đủ: dòng carried có người duyệt + lý do; qa/chapter_carry.json có số đo khung của chương; chữ ký hiện tại đúng
    bằng to_sig lúc ghi; tính lại chữ ký hiện tại với mã bộ mẫu ở code_commit ra đúng from_sig (tức kế hoạch cảnh, clip, ảnh, thẻ,
    tiếng, mã trộn âm trùng bản đã chấm, chỉ mã bộ mẫu khác); from_sig là bản đã ĐẠT cổng chapter. Chỉ cổng chapter:chNN."""
    d = rz.load_json(ep / CARRY_FILE, {})
    rec = rec if rec is not None else (d.get('carried') or {}).get(ch)
    if not rec:
        return None, 'không có dòng carried'
    if rec.get('mode') == 'overlay':
        return _carry_overlay(ep, ch, rec, d)
    if not (str(rec.get('by') or '').strip() and str(rec.get('reason') or '').strip()):
        return None, 'dòng carried thiếu người duyệt hoặc lý do'
    if not (d.get('chapters') or {}).get(ch):
        return None, f'chưa có số đo khung của {ch} trong {CARRY_FILE}'
    cur = chapter_sig(ep, ch)
    if rec.get('to_sig') and cur != rec['to_sig']:
        return None, f'bản hiện tại {cur} đã đổi sau khi ghi carry ({rec["to_sig"]})'
    try:
        old = chapter_sig(ep, ch, code=code_sha_at(rec['code_commit']))
    except Exception as e:  # noqa: BLE001
        return None, f'không tính lại được với mã cũ: {e}'
    if old != rec.get('from_sig'):
        return None, (f'tính lại với mã bộ mẫu {rec.get("code_commit")} ra {old}, khác bản đã chấm {rec.get("from_sig")}: kế hoạch cảnh, '
                      'clip, ảnh hoặc tiếng của chương đã đổi, phải chấm lại')
    ok, why = rz.gate_state(ep, f'chapter:{ch}', rec['from_sig'])
    if not ok:
        return None, f'bản {rec["from_sig"]} chưa ĐẠT cổng chapter:{ch} ({why})'
    return rec['from_sig'], f'carry từ {rec["from_sig"]} (mã bộ mẫu {rec["code_commit"]}), {rec["by"]}: {rec["reason"]}'


# Trường chỉ là lớp chữ phủ hoặc ghi chú nội bộ: được phép khác khi carry chế độ overlay (sổ lỗi 68, MrBeast 2026-12-06).
OVERLAY_SCENE = {'caption', 'label', 'speaker_shot', 'stand_in', 'illus_reason', 'reuse_ok', 'short_ok', 'montage_ok', 'hook_reuse',
                 'note', 'source_short'}
OVERLAY_OTON = {'speaker', 'speaker_checked', 'speaker_absent', 'note'}


def _git_text(rel: str, commit: str) -> str | None:
    import subprocess  # noqa: PLC0415
    r = subprocess.run(['git', '-C', str(rz.ROOT), 'show', f'{commit}:{rel}'], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def overlay_neutral(ep, ch, edl: dict, oton: dict, skip=()) -> str:
    """Băm phần KHÔNG phải lớp chữ phủ của một chương: thứ tự và nội dung cảnh (bỏ OVERLAY_SCENE), nhạc/SFX/nền của edl,
    tiếng gốc (bỏ OVERLAY_OTON). Chương lấy theo build/episode.json hiện tại (id cảnh ổn định)."""
    import yaml  # noqa: PLC0415,F401
    chs = {s['id']: s['ch'] for s in rz.load_json(ep / 'build' / 'episode.json')['scenes']}
    sc = [({k: v for k, v in s.items() if k not in OVERLAY_SCENE} if s['id'] not in skip else {'id': s['id'], 'at': s.get('at')})
          for s in edl.get('scenes', []) if chs.get(s['id']) == ch]
    ot = {k: {kk: vv for kk, vv in (v or {}).items() if kk not in OVERLAY_OTON} for k, v in (oton or {}).items()}
    au = {k: edl.get(k) for k in ('music', 'sfx', 'bed', 'cards', 'quotes')}
    return rz.sha(sc, ot, au)


def _carry_overlay(ep, ch, rec, d):
    """Carry chế độ overlay (sổ lỗi 68): bản hiện tại chỉ khác bản gốc (base_commit, đã được chấp nhận) ở lớp chữ phủ (nhãn,
    tên người nói, thẻ chương, logo) và mã bộ mẫu; clip từng cảnh, thứ tự cảnh, mốc, tiếng trùng. Bắt buộc có bằng chứng GPT
    soi khung đổi và Neon High xem nhanh quanh cảnh đứng thay bỏ nhãn, người duyệt và lý do."""
    for k in ('by', 'reason', 'base_commit', 'base_clips', 'gpt', 'neon', 'from_sig'):
        if not rec.get(k):
            return None, f'carry overlay thiếu {k}'
    for k in ('gpt', 'neon'):
        if not (ep / rec[k]).exists():
            return None, f'carry overlay: không thấy bằng chứng {k} ({rec[k]})'
    if not (d.get('chapters') or {}).get(ch):
        return None, f'chưa có số đo của {ch} trong {CARRY_FILE}'
    cur = chapter_sig(ep, ch)
    if rec.get('to_sig') and cur != rec['to_sig']:
        return None, f'bản hiện tại {cur} đã đổi sau khi ghi carry ({rec["to_sig"]})'
    rel = str(ep.relative_to(rz.ROOT))
    import yaml  # noqa: PLC0415
    e0, o0 = _git_text(f'{rel}/edl.json', rec['base_commit']), _git_text(f'{rel}/oton.yaml', rec['base_commit'])
    if e0 is None or o0 is None:
        return None, f'không đọc được edl.json/oton.yaml ở commit {rec["base_commit"]}'
    import json  # noqa: PLC0415
    allow = rec.get('allow_scenes') or []
    if allow:  # cảnh đổi hình thật theo quyết định người duyệt: chỉ cảnh nêu tên, giữ id và mốc, GPT đã duyệt ảnh ghép đúng bản hiện tại
        import render  # noqa: PLC0415
        if 'quyết' not in rec['reason']:
            return None, 'allow_scenes cần lý do ghi người quyết'
        miss = render.sheet_gate(ep, allow)
        if miss:
            return None, f'cảnh {", ".join(miss)} chưa được GPT duyệt ảnh ghép ở bản hiện tại'
    n0 = overlay_neutral(ep, ch, json.loads(e0), yaml.safe_load(o0), allow)
    n1 = overlay_neutral(ep, ch, rz.load_json(ep / 'edl.json'), rz.load_yaml(ep / 'oton.yaml'), allow)
    if n0 != n1:
        return None, (f'kế hoạch {ch} khác bản {rec["base_commit"]} ngoài lớp chữ phủ (cảnh, thứ tự, mốc, nguồn hoặc tiếng đổi): '
                      'không carry được, phải chấm lại hoặc ngoại lệ')
    pub = ep / 'build' / 'public'
    for s in rz.load_json(ep / 'build' / 'episode.json')['scenes']:
        if s['ch'] != ch or s['kind'] != 'clip' or s['id'] in allow:
            continue
        h = rz.load_json(pub / 'clips' / f"{s['id']}.json", {}).get('hash')
        if rec['base_clips'].get(s['id']) != h:
            return None, f"clip {s['id']} khác bản gốc ({rec['base_clips'].get(s['id'])} → {h}): không carry được"
    ok, why = rz.gate_state(ep, 'voice', voice_sig(ep))
    if not ok:
        return None, f'giọng đã đổi sau khi duyệt ({why})'
    ok, why = rz.gate_state(ep, f'chapter:{ch}', rec['from_sig'])
    if not ok:
        return None, f'bản {rec["from_sig"]} chưa ĐẠT cổng chapter:{ch} ({why})'
    return rec['from_sig'], f'carry overlay từ {rec["from_sig"]} (gốc {rec["base_commit"]}), {rec["by"]}: {rec["reason"]}'


def thumb_choice_on(ep) -> bool:
    """Luật thumbnail v5.0/v5.4 (Sếp chốt 2026-12-06): mỗi tập đúng 2 phương án (thumb-offer). Từ v5.4 không chờ Sếp chọn:
    trình xong (đủ cổng, điểm vidIQ trong tên) là giao kho cả 2, Sếp tự chọn khi đăng; Sếp có ghi pick thì tôn trọng.
    Áp từ tập config thumb_choice.from (E001 đã đăng theo luật cũ)."""
    return rz.ep_num(ep) >= int((rz.CFG.get('thumb_choice') or {}).get('from', 2))


def thumb_choice_active(ep) -> bool:
    """Luật v5.0 có hiệu lực cho tập này: từ mốc thumb_choice.from, trừ tập đã chốt (signoff) theo luật cũ mà chưa từng trình Sếp
    (signoff.json không có ô thumb_choice, không có qa/thumb_choice.json; vd E002 đã vào kho trước 2026-12-06)."""
    if not thumb_choice_on(ep):
        return False
    if thumb_choice(ep).get('offer'):
        return True
    so = rz.load_json(ep / 'qa' / 'signoff.json')
    return not (so and 'thumb_choice' not in so)


def thumb_choice(ep) -> dict:
    """qa/thumb_choice.json: {offer: {'1': {file, sha, vidiq, nguon}, '2': {...}}, recommended, pick: [file…] | None, by, ts, note}."""
    return rz.load_json(ep / 'qa' / 'thumb_choice.json', {}) or {}


def thumbs_sig(ep):
    """Mã băm bộ thumbnail chốt. Sau khi trình Sếp (status.py thumb-offer): nếu goi-dang/thumb/ chỉ còn các file của cặp đã
    trình, đúng mã băm (vd bản không được chọn đã bị prune.py dọn), vẫn tính theo cả cặp để các cổng đã ĐẠT trên cặp giữ ĐẠT."""
    cur = {thumb_base(p.name): rz.file_sha(p) for p in rz.thumbs(ep)}  # tên gốc: đổi tên theo điểm vidIQ không đổi mã băm
    offer = {thumb_base(o['file']): o['sha'][:12] for o in (thumb_choice(ep).get('offer') or {}).values()}
    if offer and cur and all(offer.get(n) == h for n, h in cur.items()):
        return rz.sha([(n, offer[n]) for n in sorted(offer)])
    return rz.sha([(n, h) for n, h in sorted(cur.items())])


def current(ep: Path, gate: str):
    """Trả mã băm đầu vào hiện tại của cổng, hoặc None nếu cổng không gắn với bản cụ thể."""
    sname = rz.script_name()
    if gate in ('script-machine', 'script'):
        return _f(ep, sname)
    if gate in ('voice-machine', 'voice'):
        return voice_sig(ep)
    if gate in ('coverage', 'coverage-machine'):
        return _f(ep, 'coverage.md', sname, 'footage.yaml')
    if gate == 'lexicon':
        return _f(ep, 'qa/lexicon-test/mau.json')
    if gate == 'facts':
        return _f(ep, 'facts.md')
    if gate == 'promise':
        return _f(ep, 'promise.md')
    if gate == 'plan-lint':
        return _f(ep, 'build/episode.json', 'build/audio_plan.json', 'build/cuts.json', 'footage.yaml', 'images.yaml', 'oton.yaml')
    if gate == 'prep-assets':  # sổ lỗi 79: chuẩn bị dựng ĐẠT cho đúng edl.json + build/ hiện tại
        return _f(ep, 'build/episode.json', 'build/audio_plan.json', 'build/cuts.json', 'footage.yaml', 'images.yaml', 'oton.yaml',
                  'edl.json', 'build/plan_src.json')
    if gate.startswith('chapter:'):
        ch = gate.split(':', 1)[1]
        if (rz.load_json(ep / CARRY_FILE, {}).get('carried') or {}).get(ch):  # sổ lỗi 63: chỉ khác mã bộ mẫu
            got, _ = chapter_carry_check(ep, ch)
            if got:
                return got
        return chapter_sig(ep, ch)
    if gate.startswith('frame-check:'):  # sổ lỗi 83: vân tay các cảnh của chương (khớp frame_check.chapter_sig), không đổi băm render
        import frame_check  # noqa: PLC0415
        import render  # noqa: PLC0415
        ch = gate.split(':', 1)[1]
        return frame_check.chapter_sig([c for c in render.plan_chunks(ep, rz.load_json(ep / 'build' / 'episode.json'), 'final')[0] if c['ch'] == ch])
    if gate == 'audio-master':
        return _f(ep, 'build/audio/master.wav', 'build/audio_plan.json')
    if gate in ('final', 'vs-reference'):  # bản chỉ thêm lớp logo giữ kết quả chấm của bản cũ (logo.py carry, sổ lỗi 54)
        import logo  # noqa: PLC0415
        return rz.sha(logo.carried(ep, rz.file_sha(ep / 'render' / 'final.mp4')))
    if gate == 'render-check':
        return _f(ep, 'render/final.mp4')
    if gate in ('meta', 'package'):
        return _f(ep, 'goi-dang/metadata.md', 'goi-dang/chapters.txt')
    if gate in ('thumbnail', 'thumbnail-gpt', 'thumbnail-vidiq'):
        return thumbs_sig(ep)
    return None


ASSET_OV = re.compile(r'^\|[ \t]*([^|\n]+?)\.png[ \t]*\|[ \t]*([0-9a-f]{10,64})[ \t]*\|[ \t]*[^|\s]', re.M)


def asset_overridden(ep) -> set:
    """Ảnh AI có ngoại lệ Opus CÒN hiệu lực: dòng `| <tên>.png | <mã băm ≥ 10 ký tự> | lý do |` trong qa/asset_override.md,
    mã băm khớp file media/img/<tên>.png hiện tại (đổi ảnh thì ngoại lệ mất). Đuôi .png bắt buộc: dòng cảnh của ảnh ghép
    (contact_sheet.overrides, trần dòng ở render.sheet_gate) không bao giờ khớp dòng ảnh và ngược lại."""
    f = ep / 'qa' / 'asset_override.md'
    if not f.exists():
        return set()
    return {k for k, h in ASSET_OV.findall(f.read_text(encoding='utf-8'))
            if (ep / 'media' / 'img' / f'{k}.png').is_file() and rz.file_sha(ep / 'media' / 'img' / f'{k}.png', 64).startswith(h)}


def thumbs_overridden(ep) -> bool:
    """Ngoại lệ Opus cổng thumbnail-gpt (status.py override, qa/gates.jsonl) cho ĐÚNG bộ thumbnail hiện tại (thumbs_sig: tên
    gốc + mã băm từng file). Không xét thứ tự so với lượt GPT: ảnh đã chấm không được chấm lại, lượt gpt_review sau ngoại lệ
    trên cùng bộ chỉ ghi lại kết luận cũ. Đổi, thêm, bớt file thì ngoại lệ mất hiệu lực."""
    cur = thumbs_sig(ep)
    return any(g['gate'] == 'override:thumbnail-gpt' and g['verdict'] == 'ĐẠT' and g['by'] == 'opus (ngoại lệ)'
               and g.get('in_sha') == cur for g in rz.gates(ep))


def asset_missing(ep):
    """Ảnh AI (origin ai, thiếu origin, hoặc dấu hiệu AI: rz.ai_images) chưa có dòng ĐẠT đúng mã băm hiện tại trong
    qa/asset_check.md. Ảnh thật cắt nền / 3D NASA không qua lượt soi kiểu ảnh AI (đi theo check_cutout); kết quả soi cũ của
    chúng bị bỏ qua, không xóa. Ảnh có ngoại lệ còn hiệu lực (asset_overridden) không tính thiếu."""
    done = (ep / 'qa' / 'asset_check.md').read_text(encoding='utf-8') if (ep / 'qa' / 'asset_check.md').exists() else ''
    miss = []
    ov = asset_overridden(ep)
    for k in rz.ai_images(ep):
        if k in ov:
            continue
        p = ep / 'media' / 'img' / f'{k}.png'
        if not p.exists() or not re.search(rf'\|\s*{re.escape(k)}\.png@{rz.file_sha(p, 10)}\s*\|\s*ĐẠT', done):
            miss.append(k)
    return miss


def vidiq_state(ep):
    """Cổng thumbnail-vidiq (luật tiêu đề/thumbnail v4.9 mục 5.6, MrBeast chốt 2026-12-06; v5.3 tự bỏ qua khi hết credit):
    ĐẠT khi điểm vidIQ đạt ngưỡng đúng bản hiện tại; hoặc cờ thumb_hold_vidiq / vidiq_pending (thiếu credit/quota)
    gắn đúng bộ thumbnail hiện tại và chưa có lượt chấm thật KHÔNG ĐẠT cho bộ đó. Cho xong tập và vào kho; chấm bù bắt buộc trước khi đăng."""
    ok, why = state(ep, 'thumbnail-vidiq')
    if ok:
        return ok, why
    st = rz.status(ep)
    pend = st.get('vidiq_pending') or {}
    cur = thumbs_sig(ep)
    failed = [g for g in rz.gates(ep) if g['gate'] == 'thumbnail-vidiq' and g.get('in_sha') == cur and g['verdict'] == 'KHÔNG ĐẠT']
    if pend and pend.get('thumbs_sha') == cur and not failed:
        why_p = pend.get('reason') or 'thiếu credit'
        return True, f"vidiq: SKIPPED ({why_p}) — chưa chấm vidIQ; chấm bù trước khi đăng"
    hold_sha = pend.get('thumbs_sha') or st.get('thumb_hold_vidiq_sha')
    if rz.v53(ep) and st.get('thumb_hold_vidiq') and hold_sha == cur and cur != 'missing' and not failed:
        reason = st.get('thumb_hold_vidiq_reason') or pend.get('reason') or 'hết credit/quota vidIQ'
        return True, f"vidiq: SKIPPED ({reason}) — chưa chấm vidIQ (thumb_hold_vidiq); chấm bù trước khi đăng"
    return ok, why


def thumb_offer_ready(ep):
    """(ĐẠT?, lý do) cho luật v5.4: đã thumb-offer đúng 2 phương án, goi-dang/thumb/ khớp cặp đã trình (đúng mã băm; bản
    không chọn đã dọn thì thôi), bộ hiện tại qua đủ cổng (Carbon, GPT) và mỗi file có điểm vidIQ thật, mang -vidiq<điểm> trong
    tên. Đây là điều kiện đủ để giao kho cả 2 và dọn nháp thumbnail bị loại; không cần Sếp chọn."""
    offer = thumb_choice(ep).get('offer') or {}
    if len(offer) != 2:
        return False, 'chưa trình đúng 2 phương án (status.py thumb-offer)'
    cur = {thumb_base(p.name): (p.name, rz.file_sha(p, 16)) for p in rz.thumbs(ep)}
    want = {thumb_base(o['file']): o['sha'] for o in offer.values()}
    bad = [n for n, (_, h) in cur.items() if want.get(n) != h]
    if bad:
        return False, f"goi-dang/thumb/ khác cặp đã trình ({', '.join(bad)}): trình lại bằng thumb-offer"
    done, why = thumbs_done(ep)
    if not done:
        return False, why
    sc = vidiq_scores(ep)
    miss = [f for f, _ in cur.values() if sc.get(f) is None or not re.search(r'-vidiq\d+', f)]
    if miss:
        return False, f"chưa có điểm vidIQ trong tên ({', '.join(miss)})"
    return True, 'đã trình 2 phương án, đủ cổng, có điểm vidIQ'


def thumbs_done(ep):
    """Bộ thumbnail chốt ở goi-dang/thumb/ đã qua cả ba cổng (Carbon, GPT, vidIQ hoặc cờ chưa chấm vidIQ)."""
    if not rz.thumbs(ep):
        return False, 'chưa có thumbnail chốt trong goi-dang/thumb/'
    for g in ('thumbnail', 'thumbnail-gpt'):
        ok, why = state(ep, g)
        if not ok:
            return False, f'{g}: {why}'
    return vidiq_state(ep)


def thumbs_missing(ep):
    """Thumbnail chưa có dòng ĐẠT đúng mã băm hiện tại trong qa/thumb_check.md (GPT 6.2 sol); bộ có ngoại lệ Opus đúng bản
    (thumbs_overridden) thì không thiếu file nào."""
    done = (ep / 'qa' / 'thumb_check.md').read_text(encoding='utf-8') if (ep / 'qa' / 'thumb_check.md').exists() else ''
    th = rz.thumbs(ep)
    if not th:
        return ['(chưa có thumbnail)']
    if thumbs_overridden(ep):
        return []
    # dòng ghi trước hay sau khi đổi tên theo điểm vidIQ đều khớp (so tên gốc + mã băm)
    return [p.name for p in th if not re.search(rf'\|\s*{re.escape(Path(thumb_base(p.name)).stem)}(?:-vidiq\d+)?(?:-vi-[a-z0-9-]+)?\.png@{rz.file_sha(p, 10)}\s*\|\s*ĐẠT', done)]


def state(ep, gate):
    """(ĐẠT?, lý do) theo bản hiện tại, kể cả hai cổng tính theo từng phần tử (sheet, asset)."""
    if gate == 'sheet':
        import render  # noqa: PLC0415
        epi = rz.load_json(ep / 'build' / 'episode.json', {})
        miss = render.sheet_gate(ep, [s['id'] for s in epi.get('scenes', [])]) if epi else ['(chưa có episode.json)']
        return (not miss, 'mọi cảnh đã duyệt' if not miss else f'{len(miss)} cảnh chưa duyệt ở bản hiện tại')
    if gate == 'thumbnail-gpt':
        miss = thumbs_missing(ep)
        okw = 'ngoại lệ Opus' if not miss and thumbs_overridden(ep) else 'mọi thumbnail ĐẠT'
        return (not miss, okw if not miss else f'chưa ĐẠT: {", ".join(miss)}')
    if gate == 'asset':
        miss = asset_missing(ep)
        n = len(asset_overridden(ep) & set(rz.ai_images(ep)))
        okw = 'mọi ảnh AI ĐẠT' + (f' ({n} ngoại lệ Opus)' if n else '')
        return (not miss, okw if not miss else f'chưa ĐẠT: {", ".join(miss)}')
    try:
        cur = current(ep, gate)
    except Exception:  # noqa: BLE001  (thiếu file đầu vào)
        cur = 'missing'
    return rz.gate_state(ep, gate, cur)


# ---------- A0 (tổng kết E001-E005, 2026-12-07): carry tự động sau nâng core ----------
AUTO_MAX_DIFF = float((rz.CFG.get('carry') or {}).get('auto_max_diff', 3.0))  # sai khác trung bình RGB ngoài ô logo (E002 đo tay: ≤ 2,1)


def _remotion_commits(n: int = 40) -> list[str]:
    import subprocess  # noqa: PLC0415
    r = subprocess.run(['git', '-C', str(rz.ROOT), 'log', '--format=%h', f'-n{n}', '--', 'core/remotion'], capture_output=True, text=True)
    return r.stdout.split()


def auto_carry_scan(ep, reason: str, commits: list[str] | None = None) -> dict:
    """Sau upgrade-core: mỗi chương đã ĐẠT mà chữ ký đổi. Tính lại chữ ký với mã bộ mẫu ở các commit core/remotion gần đây; ra
    đúng bản đã ĐẠT là chỉ mã bộ mẫu đổi (kế hoạch cảnh, clip, ảnh, thẻ, tiếng, mã trộn âm giữ nguyên) → giữ bản render cũ
    (qa/chapters/chNN.truoc-nang-core.mp4) và ghi chờ carry; không ra là nội dung đổi → phải chấm lại. Trả {'ready', 'recheck'}."""
    out = {'ready': {}, 'recheck': []}
    if not (ep / 'build' / 'episode.json').exists():
        return out
    epi = rz.load_json(ep / 'build' / 'episode.json')
    chs = sorted({s['ch'] for s in epi['scenes']})
    commits = commits if commits is not None else _remotion_commits()
    codes = {}
    d = rz.load_json(ep / CARRY_FILE, {})
    for ch in chs:
        G = [g for g in rz.gates(ep) if g['gate'] in (f'chapter:{ch}', f'override:chapter:{ch}') and g['verdict'] == 'ĐẠT']
        if not G:
            continue
        frm, cur = G[-1]['in_sha'], chapter_sig(ep, ch)
        if cur == frm:
            continue
        hit = None
        for c in commits:
            if c not in codes:
                try:
                    codes[c] = code_sha_at(c)
                except Exception:  # noqa: BLE001
                    codes[c] = None
            if codes[c] and chapter_sig(ep, ch, code=codes[c]) == frm:
                hit = c
                break
        if not hit:
            out['recheck'].append(ch)
            continue
        old = ep / 'qa' / 'chapters' / f'{ch}.mp4'
        keep = old.with_name(f'{ch}.truoc-nang-core.mp4')
        if old.exists() and (rz.load_json(old.with_suffix('.json'), {}) or {}).get('sig') == frm:
            import shutil  # noqa: PLC0415
            shutil.copy2(old, keep)
        d.setdefault('auto_pending', {})[ch] = {'from_sig': frm, 'code_commit': hit, 'reason': reason, 'ts': rz.now(),
                                               'old': keep.name if keep.exists() else ''}
        out['ready'][ch] = hit
    rz.save_json(ep / CARRY_FILE, d)
    return out


def _frame_diff(a, b, step: float = 1.0) -> float:
    """Sai khác trung bình RGB lớn nhất giữa hai bản render cùng chương (1 khung/giây, 480 px, bỏ ô logo góc phải trên)."""
    import subprocess  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    W, H = 480, 270

    def frames(p):
        r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(p), '-vf', f'fps=1/{step},scale={W}:{H}', '-f', 'rawvideo',
                            '-pix_fmt', 'rgb24', '-'], capture_output=True)
        n = W * H * 3
        return [np.frombuffer(r.stdout[i * n:(i + 1) * n], dtype=np.uint8).reshape(H, W, 3).astype(np.int16)
                for i in range(len(r.stdout) // n)]
    fa, fb = frames(a), frames(b)
    if not fa or abs(len(fa) - len(fb)) > 1:
        return 999.0
    worst = 0.0
    for x, y in zip(fa, fb):
        m = np.ones((H, W), bool)
        m[: int(H * 0.2), int(W * 0.85):] = False  # ô logo (LogoBug không vào băm bộ mẫu)
        worst = max(worst, float(np.abs(x - y)[m].mean()))
    return round(worst, 3)


def auto_carry_finish(ep, ch) -> tuple[bool, str]:
    """Sau khi render lại chương (render.py --chapter): đo khung bản mới so bản đã chấm giữ lại lúc nâng core; ≤ carry.auto_max_diff
    thì ghi số đo + dòng carried (người duyệt = người quyết upgrade-core) và kiểm bằng chapter_carry_check. Quá ngưỡng hoặc
    thiếu bản cũ: bỏ chờ, phải chấm lại."""
    d = rz.load_json(ep / CARRY_FILE, {})
    p = (d.get('auto_pending') or {}).get(ch)
    if not p:
        return False, 'không có chương chờ carry tự động'
    new = ep / 'qa' / 'chapters' / f'{ch}.mp4'
    old = ep / 'qa' / 'chapters' / (p.get('old') or '_')
    cur = chapter_sig(ep, ch)
    if not new.exists() or (rz.load_json(new.with_suffix('.json'), {}) or {}).get('sig') != cur:
        return False, 'chưa render lại chương ở bản hiện tại'
    why = None
    if not old.exists():
        why = 'không còn bản render đã chấm để đo'
    else:
        diff = _frame_diff(old, new)
        if diff > AUTO_MAX_DIFF:
            why = f'khung khác bản đã chấm {diff} > {AUTO_MAX_DIFF}'
    d.setdefault('auto_pending', {}).pop(ch, None)
    if why:
        rz.save_json(ep / CARRY_FILE, d)
        rz.log(ep, f'carry tự động chapter:{ch} không áp ({why}): chấm lại chương')
        return False, why
    d.setdefault('chapters', {})[ch] = {'auto': True, 'max_mean_diff_outside_logo': diff, 'old': old.name, 'ts': rz.now(),
                                        'method': '1 khung/giây 480 px, sai khác trung bình RGB ngoài ô logo (sigs._frame_diff)'}
    who = 'Sếp quyết' if 'Sếp quyết' in p['reason'] else 'MrBeast quyết'
    rec = {'from_sig': p['from_sig'], 'to_sig': cur, 'code_commit': p['code_commit'], 'by': who,
           'reason': f'tự động sau upgrade-core ({p["reason"]})', 'ts': rz.now(), 'auto': True}
    rz.save_json(ep / CARRY_FILE, d)
    got, why = chapter_carry_check(ep, ch, rec)
    if not got:
        return False, why
    d = rz.load_json(ep / CARRY_FILE, {})
    d.setdefault('carried', {})[ch] = rec
    rz.save_json(ep / CARRY_FILE, d)
    old.unlink(missing_ok=True)
    rz.log(ep, f'carry tự động chapter:{ch}: khung khác {diff} ≤ {AUTO_MAX_DIFF}; {why}')
    return True, why
