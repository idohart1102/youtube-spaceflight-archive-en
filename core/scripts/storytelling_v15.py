#!/usr/bin/env python3
"""Storytelling v1.5 — L0–L7 + Anti-AI (DE/EN) cho script_check.py (core v1.5.0).

Chỉ trả số đo, cảnh báo, info. KHÔNG BAO GIỜ trả lỗi chặn.
Luật theo ngôn ngữ: profile/validators/script_rules.yaml → khối storytelling_v15.
Luật chung (from, trần cảnh báo, ưu tiên, self_fix): core/config.yaml → khối storytelling_v15.

Vòng 3 (item 87): ch_of_line chỉ dời comment khi không có lời chen giữa (LN-2.2); trích tên phân biệt
hoa thường, bỏ tiêu đề và danh từ thường (LN-2.4); L0 date_open (LN-2.3) + ngoại lệ L0 >5 mốc bản lề
đặc biệt quan trọng cần biết chính xác; non_cold (M1); short_share_max theo YAML (M2); cta2 có ngoặc
kép (M3); lemma_groups nhận {re, max}.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean, pstdev

QUOTE = re.compile(r'„[^“”"]*[“”"]|»[^«]*«|«[^»]*»|“[^”]*”|"[^"]*"')
SPLIT = re.compile(r'(?<=[.!?…])\s+')
COMMENT = re.compile(r'<!--(.*?)-->', re.S)
CHAP = re.compile(r'^\s*\[(?:KAPITEL|CHAPTER)\b\s*:?\s*([^\]]*)\]', re.I)
OTON = re.compile(r'^\s*\[O-?TON\b', re.I)
BRACK = re.compile(r'\[[^\]]*\]')
NUM = re.compile(r'(?<![\w.,])\d+(?:[.,]\d+)*(?:\s+(?:Mio\.|Mrd\.|Millionen|Milliarden|Tausend|million|billion|thousand))?')
QMARK = re.compile(r'(?<!ZITAT)\?')            # dấu hỏi trong lời trích không phải câu hỏi người kể
FIRST = re.compile(r"\W*([^\W\d_][\w'’-]*)")
HEAD = re.compile(r'^\s*#')                     # tiêu đề markdown: không trích tên
LEAD = re.compile(r'^\s*(?:[-*+>|]|\d+[.)])?\s*\**\s*')
CAST_LINE = re.compile(r'^\s*(?:[-*+]\s*)?\**\s*(?:Personen|Figuren|Akteure|Besetzung|Cast|Characters|People|'
                       r'Nh[âa]n\s+v[ậa]t)\s*\**\s*:\s*\**\s*(.+)$', re.I)
NAME_FOLLOW = re.compile(r'\s*[,(–—|]')         # "Jim Lovell, Kommandant" / "Fred Haise (LMP)" / bảng
NOUNY = (r'(?:ung|heit|keit|schaft|tion|ment|ance|ence|ität|daten|werte|stufe|druck|pause|engine|shield|cell|pad|'
         r'wing|tank|orbit|mission|control|center|station|module|panel|shuttle|rocket|booster|launch|flight|crew|team)$')
CTA2_WINDOW = (0.65, 0.92)                      # PHẢI bằng cửa sổ Nhịp 2 trong script_check.py
DEFAULT_FIRST = ('L0', 'L2', 'L3', 'L4', 'L6', 'AI-08', 'AI-11')
DEFAULT_LAST = ('AI-06s',)
DEFAULT_FIX = ('L0', 'L2', 'L3', 'L4', 'AI-03', 'AI-05', 'AI-06', 'AI-07', 'AI-08',
               'AI-09', 'AI-11', 'AI-13', 'AI-14', 'AI-15')


@dataclass(eq=False)
class Sent:
    text: str
    ch: int
    para: int
    seg: int        # tăng ở mỗi [O-TON]: chặn nối hỏi–đáp, chuỗi câu cụt qua tiếng gốc
    idx: int
    line: int       # dòng bắt đầu đoạn trong script.md
    w0: int         # vị trí chữ đầu câu trong cả tập
    nw: int
    zone: str = 'normal'                        # normal | cold | realtime
    tags: set = field(default_factory=set)      # brand | cta2


# ---------- biên dịch luật ----------
def rx(p, flags=re.I):
    if not p:
        return None
    if isinstance(p, (list, tuple)):
        p = '|'.join(f'(?:{x})' for x in p)
    return re.compile(p, flags)


def _item(x):
    x = dict(x) if isinstance(x, dict) else {'re': x}
    x['rx'] = rx(x['re'])
    return x


def _lg(p):
    """lemma_groups: chuỗi (≤ 1/gốc/tập) hoặc {re, max} (ngân sách riêng, vd genau_moment: 2)."""
    if isinstance(p, dict):
        return rx(p.get('re')), max(1, int(p.get('max', 1)))
    return rx(p), 1


def compile_rules(R):
    C = dict(R)
    op = '|'.join(R.get('split_openers') or ['(?!)'])
    C['protect'] = [re.compile(p.replace('{OPEN}', op)) for p in R.get('split_protect') or []]
    for k, v in R.items():
        if k.endswith('_re'):
            C[k] = rx(v)
    C['codes'] = {c: [_item(x) for x in xs] for c, xs in (R.get('patterns') or {}).items()}
    C['groups'] = {c: {g: _lg(p) for g, p in gs.items()} for c, gs in (R.get('lemma_groups') or {}).items()}
    C['l7'] = [_item(x) for x in R.get('l7') or []]
    C['fold'] = [(re.compile(p, re.I), str(v)) for p, v in (R.get('same_start_fold') or {}).items()]
    C['ignore'] = {str(w).lower() for w in R.get('same_start_ignore') or []}
    C['triple_once'] = {str(w).lower() for w in R.get('triple_once') or []}
    C['tech'] = tuple(str(w).lower() for w in R.get('tech_nouns') or [])
    C['budget'] = set(R.get('budget_codes') or ('AI-01', 'AI-02', 'AI-04'))
    return C


# ---------- tiện ích ----------
def _short(t, n=70):
    return t if len(t) <= n else t[:n - 1] + '…'


def _key(t):
    return ' '.join(re.findall(r'\w+', t.lower())[-6:])


def finds(r, t):
    return [m.group(0) for m in r.finditer(t)] if r else []


def nwords(s):
    return sum(1 for w in s.split() if re.search(r'\w', w))


def _zitat(m):
    e = re.search(r'([.!?…])\W*$', m.group(0)[1:-1])
    return 'ZITAT' + (e.group(1) if e else '')          # giữ dấu kết câu → không gộp nhầm câu


def split_sents(t, C):
    t = QUOTE.sub(_zitat, re.sub(r'\s+', ' ', t))
    for p in C['protect']:
        t = p.sub(lambda m: m.group(0).replace('.', '§'), t)
    return [x.replace('§', '.').strip() for x in SPLIT.split(t) if x.strip()]


def strip_names(t, C):
    r = C.get('name_number_re')
    return r.sub(' NAME ', t) if r else t


def count_numbers(t, C):
    t = strip_names(t, C)
    for k in ('date_calendar_re', 'clock_re'):
        if C.get(k):
            t = C[k].sub(' ', t)
    n = 0
    if C.get('conv_pair_re'):
        t, n = C['conv_pair_re'].subn(' ', t)          # cặp quy đổi US + mét = 1 số
    for k in ('year_re', 'ordinal_re'):
        if C.get(k):
            t = C[k].sub(' ', t)
    return n + len(NUM.findall(t))


def has_cost(t, C):
    t = strip_names(t, C)
    for k in ('year_re', 'date_calendar_re'):
        if C.get(k):
            t = C[k].sub(' ', t)
    return bool(C.get('consequence_re') and C['consequence_re'].search(t))


def first_word(t, C):
    m = FIRST.match(t)
    w = m.group(1).lower() if m else ''
    return next((v for p, v in C['fold'] if p.fullmatch(w)), w)


def _blank(x):
    x = BRACK.sub(' ', x).strip()
    return not x or x.startswith('#') or not re.search(r'\w', x)


def ch_of_line(chs, ln, lines=None):
    """Chương của comment ở dòng ln (1-based).

    LN-2.2: chỉ dời sang chương c + 1 khi MỌI dòng từ ln tới ngay trước [KAPITEL] kế đều trống hoặc chỉ
    là comment / [PAUSE]: tức comment đặt ngay trên tiêu đề chương sau, không có lời thoại chen giữa.
    `lines` là văn bản đã gỡ comment (comment → dòng trống, giữ số dòng).
    """
    c = max(i for i, x in enumerate(chs) if x['line'] <= ln)
    if lines is not None and c + 1 < len(chs):
        gap = lines[ln - 1:chs[c + 1]['line'] - 1]
        if all(_blank(x) for x in gap):
            c += 1
    return c


# ---------- trích tên người (LN-2.4) ----------
def extract_names(ep, R, src='', files=('facts.md', 'brief.md', 'promise.md')):
    """Tên riêng (họ) từ facts/brief/promise. Phân biệt hoa thường; bỏ tiêu đề markdown; ưu tiên chức danh + tên
    và dòng khai nhân vật; lọc hậu tố danh từ thường; tên khớp ở đầu dòng/đầu câu chỉ nhận khi theo sau là
    dấu phẩy / ngoặc / gạch / ô bảng (dạng danh sách nhân vật)."""
    person = rx(R.get('person_re'), 0)
    role = rx(R.get('role_name_re'))
    nouny = re.compile(R.get('name_noun_suffix_re') or NOUNY, re.I)
    stop = {str(w).lower() for w in R.get('name_stop') or []}

    def bad(tok):
        tok = tok.strip(".,;:()'’")
        return not tok or tok.lower() in stop or bool(nouny.search(tok))

    def ok(tok):
        tok = tok.strip(".,;:()'’")
        return len(tok) >= 3 and tok[:1].isupper() and not bad(tok)

    names = set()
    for f in files:
        p = Path(ep) / f
        if not p.exists():
            continue
        for line in p.read_text(encoding='utf-8').splitlines():
            if not line.strip() or HEAD.match(line):
                continue
            m = CAST_LINE.match(line)
            if m:
                for item in re.split(r'[,;/]|\s[–—-]\s', re.sub(r'\([^)]*\)', ' ', m.group(1))):
                    toks = re.findall(r"[A-ZÄÖÜ][\w'’-]+", item)
                    if toks and ok(toks[-1]):
                        names.add(toks[-1].strip(".,;:()'’"))
                continue
            for m in (role.finditer(line) if role else ()):
                tok = m.group(0).split()[-1]
                if ok(tok):
                    names.add(tok.strip(".,;:()'’"))
            for m in (person.finditer(line) if person else ()):
                toks = m.group(0).split()
                pre = line[:m.start()]
                at_start = not LEAD.sub('', pre).strip() or bool(re.search(r'[.!?:;]\s*$', pre))
                if at_start and not NAME_FOLLOW.match(line[m.end():]):
                    continue                                   # "Wichtige Daten: …", "Heat Shield tiles…"
                if bad(toks[0]) or not ok(toks[-1]):
                    continue
                names.add(toks[-1].strip(".,;:()'’"))
    if src:
        names = {n for n in names if re.search(rf'\b{re.escape(n)}\b', src)}   # phân biệt hoa thường
    return sorted(names)


# ---------- đọc kịch bản ----------
def parse(src, C):
    hints = {'cta2': [], 'rt': [], 'cast': [], 'lines': []}

    def _c(m):                                   # gỡ MỌI comment, kể cả giữa dòng / nhiều dòng; giữ số dòng
        body = m.group(1).strip()
        ln = src.count('\n', 0, m.start()) + 1
        if re.match(r'cta\s*-?\s*2\b', body, re.I):
            hints['cta2'].append(ln)
        elif re.match(r'(?:act\s*-?\s*3|echt\s*-?\s*zeit)\b', body, re.I):
            hints['rt'].append(ln)
        elif re.match(r'cast\s*:', body, re.I):
            hints['cast'] += [x.strip() for x in body.split(':', 1)[1].split(',') if x.strip()]
        return '\n' * m.group(0).count('\n')

    text = COMMENT.sub(_c, src)
    lines = text.split('\n')
    # Sổ tay A.11 (khớp rz.parse_script): phần đầu tới dòng `---` đầu tiên là ghi chú cho người làm, không đọc; giữ số dòng
    for idx_sep, raw_sep in enumerate(lines):
        if re.match(r'^---\s*$', raw_sep):
            lines[:idx_sep + 1] = [''] * (idx_sep + 1)
            break
    hints['lines'] = lines
    sents, chs, buf = [], [{'title': '(Cold Open)', 'line': 1, 'end_oton': False}], []
    st = {'para': 0, 'seg': 0, 'w': 0, 'ln': 0}

    def flush():
        if not buf:
            return
        for s in split_sents(' '.join(buf), C):
            n = nwords(s)
            sents.append(Sent(s, len(chs) - 1, st['para'], st['seg'], len(sents), st['ln'], st['w'], n))
            st['w'] += n
        chs[-1]['end_oton'] = False
        st['para'] += 1
        buf.clear()

    for i, raw in enumerate(hints['lines'], 1):
        m = CHAP.match(raw)
        if m:
            flush()
            chs.append({'title': m.group(1).strip(), 'line': i, 'end_oton': False})
            continue
        if OTON.match(raw):
            flush()
            st['seg'] += 1
            chs[-1]['end_oton'] = True
            continue
        line = BRACK.sub(' ', raw).strip()        # [PAUSE], [RẼ], [BEAT_xx]
        if not line or line.startswith('#') or not re.search(r'\w', line):
            flush()
            continue
        if not buf:
            st['ln'] = i
        buf.append(line)
    flush()
    return sents, chs, hints


# Tín hiệu nhận diện CTA Nhịp 3 ở 25 s cuối (v1.6.1: KHÔNG yêu cầu tên kênh; dùng Like/Comment/kênh chung chung hoặc chữ ký cta_brand)
CLOSE_CTA_RE = re.compile(
    r'\b(like[nt]?\b|daumen hoch|gefällt mir|kommentier\w*|kommentar\w*|'
    r'comment\w*|drop\s+(a\s+)?comment|tell\s+us\s+below|'
    r'diesen\s+kanal|diesem\s+kanal|den\s+kanal|auf\s+dem\s+kanal|unserem?\s+kanal|'
    r'this\s+channel|the\s+channel)\b',
    re.I,
)


# ---------- phân tích ----------
def analyze(src, R, core=None, *, names=(), sent_times=(), total_sec=0.0, wpm=150, tail_sec=15.0,
            channel_name='', brand_signature='', close_cta_re='', status=None, minutes=0.0, length_group=''):
    core, status = core or {}, status or {}
    C = compile_rules(R)
    get = C.get
    sents, chs, hints = parse(src, C)
    out = {'rows': [], 'warns': [], 'info': [], 'self_fix': [], 'hits': [], 'budget': [], 'sents': [],
           'names': [], 'md': ''}
    if not sents:
        return out
    active = sorted({s.ch for s in sents})
    non_cold = [c for c in active if c > 0]          # M1: Chương 1 vẫn được kiểm khi không có Cold Open rời
    inner = set(non_cold[:-1])
    by_ch = {c: [s for s in sents if s.ch == c] for c in active}
    total_w = sum(s.nw for s in sents)

    # 1. Vùng: Cold Open; thời gian thực (comment, hoặc tự nhận ≥ rt_min_clocks mốc + nhịp ngắn)
    for s in sents:
        if s.w0 < get('cold_words', 100):
            s.zone = 'cold'
    rt = {ch_of_line(chs, ln, hints['lines']) for ln in hints['rt']}
    rt_src = 'comment' if rt else 'tự nhận'
    if not rt:
        for c, ss in by_ch.items():
            clocks = sum(len(finds(get('clock_re'), strip_names(s.text, C))) for s in ss)
            if clocks >= get('rt_min_clocks', 2) and sum(s.nw <= 12 for s in ss) >= get('rt_short_share', 0.6) * len(ss):
                rt.add(c)
    for s in sents:
        if s.ch in rt:
            s.zone = 'realtime'

    # 2. Miễn trừ: brand (= close_tail của script_check, nhận diện CTA Nhịp 3 không cần tên kênh), Nhịp 2 (= cửa sổ CTA v6.0)
    close_n = max(int(wpm * core.get('close_sec', 25) / 60), int(core.get('close_min_words', 40)))
    tail = [s for s in sents if s.w0 + s.nw > total_w - close_n]
    tail_txt = ' '.join(s.text for s in tail)
    has_close_cta = bool(CLOSE_CTA_RE.search(tail_txt))
    if not has_close_cta and close_cta_re:
        has_close_cta = bool(re.search(close_cta_re, tail_txt, re.I))
    if not has_close_cta and brand_signature:
        sig_parts = [p.strip() for p in re.split(r'[.!?—–]+', brand_signature) if len(p.strip().split()) >= 4]
        has_close_cta = any(p.lower() in tail_txt.lower() for p in sig_parts)
    if has_close_cta:
        for s in tail:
            s.tags.add('brand')
    T = max(float(total_sec or 0), 1.0)
    win = {_key(QUOTE.sub(_zitat, x)) for ts, x in sent_times          # M3: cùng phép thay ZITAT như s.text
           if '?' in x and CTA2_WINDOW[0] * T <= ts <= min(CTA2_WINDOW[1] * T, max(0.0, T - tail_sec))}
    for s in sents:
        if QMARK.search(s.text) and _key(s.text) in win:
            s.tags.add('cta2')
    for ln in hints['cta2']:
        qs = [s for s in sents if QMARK.search(s.text) and abs(s.line - ln) <= 3]
        if qs:
            min(qs, key=lambda s: abs(s.line - ln)).tags.add('cta2')
    out['sents'] = [(s.text, s.zone, sorted(s.tags)) for s in sents]
    live = [s for s in sents if 'brand' not in s.tags]
    if not live:
        return out

    H, budget, rep, once = [], {}, {}, {}

    def hit(code, s, msg):
        H.append((code, s, msg))

    # 3. Mẫu theo câu / cặp câu (1 mẫu mỗi mã mỗi câu)
    for i, s in enumerate(live):
        prev = live[i - 1] if i and live[i - 1].seg == s.seg and live[i - 1].ch == s.ch else None
        ch_end = i + 1 == len(live) or live[i + 1].ch != s.ch
        for code, items in C['codes'].items():
            if code == 'AI-07' and 'cta2' in s.tags:
                continue
            for it in items:
                if it.get('max_words') and s.nw > it['max_words']:
                    continue
                if it.get('pos') == 'ch_end' and not (ch_end and (code != 'AI-08' or s.ch in inner)):
                    continue
                if it.get('pair') and prev is None:
                    continue
                m = it['rx'].search(f'{prev.text} || {s.text}' if it.get('pair') else s.text)
                if not m:
                    continue
                if it.get('repeat'):                       # AI-09 lời dặn: lần 1 là info
                    rep[code] = rep.get(code, 0) + 1
                    if rep[code] == 1:
                        out['info'].append(f'[{code}] ~dòng {s.line}: lời dặn meta lần 1/tập (không trừ): "{_short(s.text)}"')
                        break
                if it.get('ep_once'):                      # Kein/No ×3 ≤ 1/tập
                    k = str(it['ep_once']).lower()
                    once[k] = once.get(k, 0) + 1
                    if once[k] > 1:
                        hit('L3', s, f'"{k}…" ×3 lần {once[k]} trong tập (≤ 1/tập)')
                        break
                if code in C['budget']:
                    budget.setdefault(s.ch, []).append((s, code))
                else:
                    hit(code, s, f'mẫu "{_short(m.group(0), 50)}"')
                break

    # 4. AI-02: 3 câu liền mở cùng một từ (trừ mạo từ, đại từ)
    last_t = -9
    for i in range(2, len(live)):
        a, b, c = live[i - 2:i + 1]
        w = first_word(c.text, C)
        if (c.idx - a.idx != 2 or not (a.seg == b.seg == c.seg) or not w or w in C['ignore']
                or first_word(a.text, C) != w or first_word(b.text, C) != w):
            continue
        chained, last_t = i - 1 == last_t, i
        if chained:                                       # chuỗi 4+ câu chỉ tính 1 lần
            continue
        if w in C['triple_once']:
            once[w] = once.get(w, 0) + 1
            if once[w] > 1:
                hit('L3', c, f'"{w}…" ×3 lần {once[w]} trong tập (≤ 1/tập)')
                continue
        budget.setdefault(c.ch, []).append((c, 'AI-02'))

    # 5. Nhóm gốc từ (AI-03 hạng B, AI-14): mặc định ≤ 1/gốc/tập, hoặc {re, max}
    for code, groups in C['groups'].items():
        for g, (r, mx) in groups.items():
            if r is None:
                continue
            for n, s in enumerate([x for x in live if r.search(x.text)][mx:], mx + 1):
                hit(code, s, f'gốc "{g}" lần {n} (≤ {mx}/gốc/tập)')

    # 6. AI-10: nhãn cảm xúc khi ±1 câu không có điều kiện / hạn chót
    lab = get('ai10_re')
    for i, s in enumerate(live):
        m = lab.search(s.text) if lab else None
        if m and not any(has_cost(x.text, C) for x in live[max(0, i - 1):i + 2] if x.ch == s.ch):
            hit('AI-10', s, f'nhãn cảm xúc "{m.group(0)}" không kèm điều kiện/hạn chót ở ±1 câu')

    # 7. AI-12: chuỗi danh từ hóa (dấu hiệu + ≥ 3 danh từ trừu tượng ngoài danh sách kỹ thuật)
    mk, ab = get('nominal_marker_re'), get('abstract_noun_re')
    for s in live if mk and ab else []:
        if mk.search(s.text):
            abstr = [w for w in ab.findall(s.text) if not w.lower().endswith(C['tech'])]
            if len(abstr) >= 3:
                hit('AI-12', s, 'chuỗi danh từ hóa: ' + ', '.join(abstr[:4]))

    # 8. AI-06 / AI-06s / AI-06o; L1 câu quá dài
    def lim(z):
        sh = get('short') or {}
        return sh.get(z) or sh.get('normal') or {'max_words': 5, 'run': 3}

    runs, cur = [], []
    for s in live:
        is_short = s.nw <= lim(s.zone)['max_words']
        if is_short and cur and cur[-1].idx == s.idx - 1 and cur[-1].seg == s.seg and cur[-1].zone == s.zone:
            cur.append(s)
        else:
            runs.append(cur)
            cur = [s] if is_short else []
    runs.append(cur)
    for r in runs:
        if r and len(r) >= lim(r[0].zone)['run']:
            hit('AI-06', r[-1], f'{len(r)} câu ≤ {lim(r[0].zone)["max_words"]} chữ liền nhau')
        elif len(r) == 2 and r[0].zone == 'normal':
            hit('AI-06s', r[-1], '2 câu cụt liền nhau (chỉ báo, 0đ)')
    conj = get('conj_open_re')
    share = sum(1 for s in live if conj and conj.search(s.text)) / len(live)
    if share > get('conj_max', 0.12):
        hit('AI-06o', None, f'{share:.0%} câu mở bằng liên từ (> {get("conj_max", 0.12):.0%}); −1 một lần/tập')
    long_max, per_ch, n_long = get('long_max', 22), get('long_per_ch', 1), 0
    for c in active:
        ls = [s for s in live if s.ch == c and s.nw > long_max]
        n_long += len(ls)
        for s in ls[per_ch:]:
            hit('L1', s, f'{s.nw} chữ (> {long_max}; mục tiêu {get("long_max_target")})')

    # 9. L0 mốc thời gian (kỹ thuật 1 + 4; kèm ngoại lệ Sếp duyệt >5 mốc nếu đặc biệt quan trọng), L2 con số chủ
    short_ep = length_group in (get('short_groups') or []) or 0 < minutes <= get('short_minutes_max', 20)
    cap = get('dates_max_short', 4) if short_ep else get('dates_max', 5)
    dates = [(s, d) for s in live for d in finds(get('date_calendar_re'), strip_names(s.text, C))]
    for n, (s, d) in enumerate(dates[cap:], cap + 1):
        hit('L0', s, f'mốc ngày lịch thứ {n} "{d}" (cả tập ≤ {cap}): vượt trần mặc định — chỉ giữ nếu là mốc '
                     f'bản lề đặc biệt quan trọng cần biết chính xác (ngoại lệ L0), ngược lại đổi sang '
                     f'khoảng cách tương đối + thẻ Cấp 2')
    dopen, dmax = get('date_open_re'), int(get('date_open_max', 1))
    opens = [s for s in live if s.zone != 'realtime' and dopen is not None and dopen.search(s.text)]
    for n, s in enumerate(opens[dmax:], dmax + 1):
        hit('L0', s, f'câu thứ {n} mở bằng ngày lịch (≤ {dmax}/tập): dẫn bằng hành động/cảm giác/hệ quả, '
                     f'ngày đặt cuối câu hoặc lên thẻ')
    for c in active:
        ck = [(s, k) for s in live if s.ch == c and s.zone != 'realtime'
              for k in finds(get('clock_re'), strip_names(s.text, C))]
        for s, k in ck[1:]:
            hit('L0', s, f'mốc đồng hồ "{k}" ngoài vùng thời gian thực (≤ 1/chương)')
    paras = {}
    for s in live:
        paras.setdefault(s.para, []).append(s)
    for p in paras.values():
        if p[0].zone == 'realtime':
            continue
        ys = {y for s in p for y in finds(get('year_re'), strip_names(s.text, C))}
        if len(ys) >= 3:
            hit('L0', p[-1], f'chuỗi niên biểu {len(ys)} năm trong 1 đoạn ({", ".join(sorted(ys))})')
        q = [(s, count_numbers(s.text, C)) for s in p]
        tot, (ws, wn) = sum(n for _, n in q), max(q, key=lambda x: x[1])
        if tot > 2 or wn > 2:
            hit('L2', ws if wn > 2 else p[0], f'đoạn có {tot} con số, câu nhiều nhất {wn} (≤ 2/đoạn, ≤ 2/câu; cặp quy đổi = 1)')

    # 10. L4 + AI-07: câu hỏi người kể
    ans, qmax_ch, qn = get('answer_re'), get('q_per_ch_max', 2), {c: 0 for c in active}
    for i, s in enumerate(live):
        if not QMARK.search(s.text):
            continue
        nxt = live[i + 1] if i + 1 < len(live) and live[i + 1].seg == s.seg else None
        answered = bool(nxt and ans and ans.search(nxt.text))
        if 'cta2' in s.tags:
            if answered:
                hit('L4', nxt, 'câu kế trả lời ngay câu hỏi Nhịp 2 (Nhịp 2 phải treo tới Nhịp 3)')
            continue
        if answered:
            hit('AI-07', nxt, f'tự hỏi tự đáp sau "{_short(s.text, 50)}"')
        if s.zone != 'cold':
            qn[s.ch] += 1
            if qn[s.ch] > qmax_ch:
                hit('L4', s, f'câu hỏi thứ {qn[s.ch]} trong chương (≤ {qmax_ch}/chương ngoài Cold Open)')

    # 11. L5: không 2 chương liền kết bằng liên từ + điều sắp tới (bỏ Cold Open và chương cuối; M1)
    ends = {s.ch: s for s in live}
    ce, fc, prev_flag = get('conj_end_re'), get('forecast_re'), False
    for c in non_cold[:-1]:
        s = ends.get(c)
        flag = bool(s and ce and fc and not chs[c]['end_oton'] and ce.search(s.text) and fc.search(s.text))
        if flag and prev_flag:
            hit('AI-08', s, '2 chương liền kết bằng liên từ + điều sắp tới (L5)')
        prev_flag = flag

    # 12. L6: người có tên hành động (Mục 3, một lần/chương; KHÔNG dùng mã AI-10)
    names = {n for n in set(names) | {h.split()[-1] for h in hints['cast'] if h.split()} if len(n) >= 3}
    out['names'] = sorted(names)
    cast = rx([rf'\b{re.escape(n)}\b' for n in sorted(names)], 0)      # LN-2.4: phân biệt hoa thường
    role, coll = get('role_name_re'), get('collective_re')
    if cast or (role and role.search(' '.join(s.text for s in live))):
        for c in non_cold:
            ss = [s for s in live if s.ch == c]
            txt = ' '.join(s.text for s in ss)
            if sum(s.nw for s in ss) >= get('l6_min_words', 80) and not ((cast and cast.search(txt)) or (role and role.search(txt))):
                hit('L6', ss[0], f'chương "{chs[c]["title"]}" không có người có tên/vai cụ thể hành động '
                                 f'({len(finds(coll, txt))} chủ ngữ tập thể; −2 Mục 3, một lần/chương)')
    else:
        out['info'].append('L6: không lấy được tên (facts/brief/promise, <!-- cast -->) và không thấy chức danh + tên '
                           '→ máy không kiểm, Neon chấm tay')

    # 13. L7: đi đường vòng (luôn); góc DACH sau cao trào (trừ tập DACH-core)
    dach = [it for it in C['l7'] if it.get('dach')]
    body = non_cold or active                      # _auto_dach: đếm trên chương thân (M1)
    auto = get('dach_core_auto') or {}
    with_dach = sum(1 for c in body if any(it['rx'].search(' '.join(s.text for s in by_ch[c])) for it in dach))
    dach_core = bool(status.get('dach_core')) or (bool(dach) and len(body) >= auto.get('min_chapters', 3)
                                                  and with_dach >= auto.get('share', 0.5) * len(body))
    for s in live:
        for it in C['l7']:
            m = None if it.get('dach') else it['rx'].search(s.text)
            if m:
                hit('L7', s, f'đi đường vòng "{m.group(0)}"')
                break
    rts = [s for s in live if s.zone == 'realtime']
    if dach and rts and not dach_core:
        end = rts[-1]
        stop = end.w0 + end.nw + get('after_climax_words', 130)
        for s in live:
            if s.idx > end.idx and s.w0 < stop and s.zone != 'realtime':
                for it in dach:
                    m = it['rx'].search(s.text)
                    if m:
                        hit('L7', s, f'góc DACH "{m.group(0)}" trong ~60 s sau cao trào')
                        break

    # 14. Ngân sách L3: câu 1/chương = info; từ câu 2 = L3. Khử trùng lặp theo câu, theo thứ tự xuất hiện
    for c, lst in budget.items():
        per = {}
        for s, code in sorted(lst, key=lambda x: x[0].idx):
            codes = per.setdefault(id(s), (s, []))[1]
            if code not in codes:
                codes.append(code)
        items = list(per.values())
        out['budget'] += [(cd, s.text) for s, cs in items for cd in cs]
        s0, c0 = items[0]
        out['info'].append(f'[{"+".join(c0)}] ~dòng {s0.line}: câu chốt 1/chương, trong ngân sách L3 '
                           f'(không trừ, không tự sửa): "{_short(s0.text)}"')
        for s, cs in items[1:]:
            hit('L3', s, f'vượt ngân sách 1 câu chốt/chương ({"+".join(cs)})')

    # 15. Gộp theo câu → ưu tiên → trần cho người chấm → danh sách tự sửa
    first = core.get('warn_priority_first') or DEFAULT_FIRST
    lastp = core.get('warn_priority_last') or DEFAULT_LAST
    fix = set(core.get('self_fix_codes') or DEFAULT_FIX)

    def pr(code):
        return 0 if code in first else (2 if code in lastp else 1)

    grouped = {}
    for code, s, msg in H:
        e = grouped.setdefault(id(s) if s is not None else code, {'s': s, 'codes': [], 'msgs': []})
        if code not in e['codes']:
            e['codes'].append(code)
        e['msgs'].append(msg)
    lines = []
    for e in grouped.values():
        s = e['s']
        where = f' ~dòng {s.line} · "{_short(s.text)}" —' if s else ''
        text = ''.join(f'[{c}]' for c in e['codes']) + where + ' ' + '; '.join(e['msgs'])
        lines.append((min(pr(c) for c in e['codes']), s.idx if s else -1, e['codes'], text))
    lines.sort(key=lambda x: (x[0], x[1]))
    capn = int(core.get('warn_cap_to_reviewer', 60))
    kept, cut = lines[:capn], lines[capn:]
    out['warns'] = [f'v1.5 {t}' for _p, _i, _c, t in kept]
    out['self_fix'] = [t for _p, _i, cs, t in kept if fix & set(cs)]
    out['hits'] = [(code, s.text if s else None) for code, s, _ in H]

    # 16. Số đo + mục markdown
    real = [s.nw for s in live if s.zone != 'realtime']
    lens = real or [0]
    mu = mean(lens)
    cv = pstdev(lens) / mu if mu else 0.0
    smax = int(get('short_max', 5))
    ssh = int(round(float(get('short_share_max', 0.15)) * 100))      # M2: DE 15% / EN 12%
    rt_w = sum(s.nw for s in sents if s.zone == 'realtime') / max(total_w, 1)
    l3 = ', '.join(f'{chs[c]["title"][:20]}: {len({id(s) for s, _ in lst})}' for c, lst in sorted(budget.items()))
    cut_codes = sorted({c for _p, _i, cs, _t in cut for c in cs})
    out['rows'] = [
        f'| Nhịp câu (ngoài vùng thời gian thực) | {len(real)} câu; TB {mu:.1f} chữ; CV {cv:.2f} '
        f'(chỉ đo, tham chiếu ≈ {get("cv_min")}); ≤ {smax} chữ {sum(x <= smax for x in lens) / len(lens):.0%} (≤ {ssh}%) |',
        f'| Câu quá dài (> {long_max} chữ) | {n_long} (mục tiêu {get("long_max_target")}) |',
        f'| Câu mở bằng liên từ | {share:.0%} (≤ {get("conj_max", 0.12):.0%}) |',
        f'| Mốc ngày lịch đọc thành lời | {len(dates)} (≤ {cap}; ngoại lệ L0 cho mốc đặc biệt quan trọng) |',
        f'| Câu mở bằng ngày lịch (ngoài vùng thời gian thực) | {len(opens)} (≤ {dmax}) |',
        f'| Câu hỏi người kể / chương (ngoài Cold Open, trừ Nhịp 2) | tối đa {max(qn.values(), default=0)} (≤ {qmax_ch}) |',
        f'| Câu chốt L3 / chương (ngân sách 1) | {l3 or "0"} |',
        f'| Vùng thời gian thực | {", ".join(chs[c]["title"] for c in sorted(rt)) or "không"} ({rt_src}); {rt_w:.0%} số từ |',
        f'| Miễn trừ | brand {sum("brand" in s.tags for s in sents)} câu · Nhịp 2 {sum("cta2" in s.tags for s in sents)} câu'
        f' · [O-TON] {max(s.seg for s in sents)} ranh giới |',
        f'| DACH-core | {"có" if dach_core else "không"} ({"khai status.yaml" if status.get("dach_core") else "tự nhận"}) |',
        f'| Người có tên (L6) | {len(names)} tên + chức danh |',
    ]
    md = ['', '## Storytelling v1.5', '', '| Mục | Giá trị |', '|---|---|', *out['rows'], '',
          f'Cảnh báo v1.5: {len(lines)} (đưa người chấm {len(kept)}; cắt {len(cut)} mục ưu tiên thấp'
          + (f': {", ".join(cut_codes)}' if cut else '') + '). **Số đo không phải điểm cộng.**', '',
          '### Trong ngân sách (info: không trừ, không tự sửa)', *(f'- {x}' for x in out['info'] or ['(không có)']), '',
          '### Tự sửa 1 lượt (self_fix)', *(f'- {x}' for x in out['self_fix'] or ['(không có)']), '']
    out['md'] = '\n'.join(md) + '\n'
    return out


def run(ep, src, R, core=None, **kw):
    """Lấy tên từ facts/brief/promise (extract_names) rồi gọi analyze(); dùng trong script_check.py."""
    extra = set(kw.pop('names', ()) or ())
    names = set(extract_names(ep, R, src)) | extra
    return analyze(src, R, core, names=sorted(names), **kw)


def in_scope(ep, cfg, lang='de'):
    """from phẳng ('E013') như cta_v6.from, hoặc dict {de: 'E013', en: 'E002'}."""
    cfg = cfg or {}
    if not cfg.get('enabled', True):
        return False
    frm = cfg.get('from')
    if isinstance(frm, dict):
        frm = frm.get(lang or 'de')
    m_ep, m_fr = re.match(r'E(\d{3})', Path(ep).name), re.match(r'E?(\d{1,3})', str(frm or ''))
    return bool(m_ep and m_fr) and int(m_ep.group(1)) >= int(m_fr.group(1))


if __name__ == '__main__':   # đo thực nghiệm (6.5): storytelling_v15.py <script.md> <script_rules.yaml> [thư mục tập]
    import sys
    import yaml
    _R = yaml.safe_load(Path(sys.argv[2]).read_text(encoding='utf-8'))['storytelling_v15']
    _src = Path(sys.argv[1]).read_text(encoding='utf-8')
    _res = run(sys.argv[3], _src, _R) if len(sys.argv) > 3 else analyze(_src, _R)
    print(_res['md'])
