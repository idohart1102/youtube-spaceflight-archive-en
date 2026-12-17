#!/usr/bin/env python3
"""Hook Standard v1.7 — kiểm máy H1/H2/H3 (+ H6 nhắc) cho script_check.py (core v1.7.0; Sếp duyệt 2026-12-17).

Chỉ trả CẢNH BÁO (`warns`) và `info`. KHÔNG BAO GIỜ trả lỗi chặn (thí nghiệm 3 tập, nhãn [S] EN / [T] DE).
Luật gốc: sổ tay A.4 "Hook v1.7 (H1–H6)", chấm ở qc-checklist mục 1 (H1–H4) và mục 2 (H5).

Đo theo số chữ LỜI ĐỌC (không tính O-Ton; DE 130 chữ/phút, EN 155 từ/phút):
- H1: câu đầu không mở bằng ngày tháng / bối cảnh lịch sử / câu triết lý; ~7 s đầu có 1 con số (info).
- H2: khoảng trống trung tâm (câu hỏi `?` của người kể, hoặc câu khẳng định treo đánh dấu `<!-- H2 -->` ngay sau câu)
  trước ≈ 76 chữ DE / 90 từ EN lời đọc; mở bằng O-Ton ≥ 12 s thì ≤ 25 s lời đọc (≈ 54 / 65); phải trước Nhịp 1.
- H3: người/nhóm cụ thể trong ≈ 65 chữ DE / 78 từ EN; người có tên trước ≈ 195 chữ DE / 232 từ EN.
- H6: Nhịp 1 muộn hơn ~70 s lời đọc → nhắc bỏ kiểu hook dài 95–140 s (info; CTA v6.0 đã cảnh báo > 120 s).
Cờ rollback: config `hook_v17.enabled: false`. Mốc áp: `hook_v17.from` (DE E013, EN E003).
"""
from __future__ import annotations

import re

COMMENT = re.compile(r'<!--(.*?)-->', re.S)
MARK = re.compile(r'^\s*\[(KAPITEL|CHAPTER|O-?TON|PAUSE)\b\s*:?\s*([^\]]*)\]', re.I)
BRACK = re.compile(r'\[[^\]]*\]')
QUOTE = re.compile(r'„[^“”"]*[“”"]|»[^«]*«|«[^»]*»|“[^”]*”|"[^"]*"')
SPLIT = re.compile(r'(?<=[.!?…])(?<!\b\d\.)(?<!\b\d\d\.)(?<!\bDr\.)(?<!\bSt\.)(?<!\bNr\.)(?<!\bca\.)(?<!\bMr\.)(?<!\bMs\.)\s+')  # 28. Januar, 3. Stufe

# năm đứng đầu câu nhưng thật ra là số đo ("2000 Meter über …") thì không tính là mở bằng năm
_NOUNIT_DE = (r'(?![.,]?\d|\s*(?:[a-zäöü]*meter\b|km\b|kilo\w*|grad\b|°|sekunde\w*|minute\w*|stunde\w*|tag\w*\b|tonne\w*|'
              r'liter\b|menschen\b|mal\b|euro\b|dollar\b|mark\b|teile\w*|schrauben\w*|kabel\w*))')
_NOUNIT_EN = (r'(?![.,]?\d|\s*(?:feet\b|foot\b|miles?\b|meters?\b|metres?\b|kilo\w*|km\b|degrees?\b|°|seconds?\b|minutes?\b|'
              r'hours?\b|days?\b|tons?\b|pounds?\b|gallons?\b|people\b|times\b|dollars?\b|parts?\b|bolts?\b|wires?\b))')

LANG_DEFAULTS = {
    'de': {
        'h1_words': 15, 'h2_words': 76, 'h2_words_oton': 54, 'h3_people_words': 65, 'h3_name_words': 195,
        'nhip1_words': 152,
        # Mở câu bằng ngày tháng / năm / bối cảnh lịch sử / câu triết lý (H1, L0)
        'date_open_re': (
            r'^(?:am|im|seit|bis|anfang|ende|mitte|herbst|frühjahr|frühling|sommer|winter)?\s*'
            r'(?:\d{1,2}\.\s*(?:januar|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember)'
            r'|(?:januar|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember)\s+\d{4}'
            r'|(?:jahr(?:e)?\s+)?(?:1[89]|20)\d\d\b' + _NOUNIT_DE + r')'
            r'|^es\s+ist\s+(?:der|das\s+jahr|(?:januar|februar|märz|april|mai|juni|juli|august|september|oktober|'
            r'november|dezember)|(?:1[89]|20)\d\d)'
            r'|^wir\s+schreiben\b|^in\s+den\s+(?:19|20)?\d0er'
            r'|^(?:im|während\s+des)\s+kalten\s+krieg'
            r'|^(?:seit\s+(?:jahrhunderten|jahrtausenden|anbeginn|menschengedenken)|schon\s+immer|der\s+mensch\s+hat\s+schon\s+immer'
            r'|seit\s+es\s+menschen\s+gibt|die\s+menschheit\s+(?:hat|träumt))'),
        'number_re': (r'\d|\w*(?:hundert|tausend)\w*|\b(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|'
                      r'\w*zwanzig|\w*dreißig|\w*vierzig|\w*fünfzig|million\w*|milliard\w*|dutzend\w*|halb\w*)\b'),
        'people_re': (r'\b(?:mensch\w*|famili\w*|crew\w*|besatzung\w*|astronaut\w*|kosmonaut\w*|raumfahrer\w*|kommandant\w*|'
                      r'pilot\w*|ingenieur\w*|techniker\w*|wissenschaftler\w*|forscher\w*|team\w*|mannschaft\w*|'
                      r'flugdirektor\w*|fluglotse\w*|kontrolleur\w*|bodenkontrolle|kontrollraum|leute|männer|frauen|kinder|'
                      r'mutter|vater|tochter|sohn|ehefrau|ehemann|witwe\w*|zuschauer\w*|einwohner\w*|bewohner\w*|'
                      r'arbeiter\w*|mitarbeiter\w*|direktor\w*|chef\w*|leiter\w*|sprecher\w*)\b'),
    },
    'en': {
        'h1_words': 18, 'h2_words': 90, 'h2_words_oton': 65, 'h3_people_words': 78, 'h3_name_words': 232,
        'nhip1_words': 181,
        'date_open_re': (
            r'^(?:on|in|by|since|until|back\s+in|early|late|mid)?[\s-]*'
            r'(?:(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b'
            r'|(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+(?:of\s+)?\d{4}'
            r'|(?:the\s+)?(?:year\s+)?(?:1[89]|20)\d\d\b' + _NOUNIT_EN + r')'
            r'|^it\s+is\s+(?:(?:january|february|march|april|may|june|july|august|september|october|november|december)'
            r'|(?:1[89]|20)\d\d|the\s+year)'
            r'|^the\s+year\s+is\b|^in\s+the\s+(?:19|20)?\d0s'
            r'|^(?:during|in)\s+the\s+(?:height\s+of\s+the\s+)?cold\s+war'
            r'|^(?:since\s+the\s+dawn|for\s+(?:centuries|millennia|thousands\s+of\s+years)|throughout\s+(?:human\s+)?history'
            r'|humans?\s+(?:have|has)\s+always|humanity\s+has\s+always|mankind\s+has\s+always|ever\s+since\s+humans)'),
        'number_re': (r'\d|\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|'
                      r'hundred|thousand|million\w*|billion\w*|dozen\w*|half)\b'),
        'people_re': (r'\b(?:people|person|families|family|crew\w*|astronaut\w*|cosmonaut\w*|commander\w*|pilot\w*|'
                      r'engineer\w*|technician\w*|scientist\w*|researcher\w*|team\w*|controller\w*|flight\s+director\w*|'
                      r'mission\s+control|men|women|children|kids|mother|father|daughter|son|wife|husband|widow\w*|'
                      r'reporters?|residents?|workers?|director\w*|chief|manager\w*|spokes(?:man|woman|person))\b'),
    },
}
DEFAULT_MARKERS = ('h2', 'luecke', 'lücke', 'gap', 'treo')
SUB_DEFAULT = r'\b(abonnier\w*|Abo\b|Glocke|Kanal abonnieren|subscrib\w*)'


def _cfg_lang(cfg, key, lang, default):
    v = (cfg or {}).get(key, default)
    if isinstance(v, dict):
        v = v.get(lang, default)
    return v


def nwords(s):
    return sum(1 for w in s.split() if re.search(r'\w', w))


def parse(src, oton_dur=None):
    """Chuỗi sự kiện lời đọc từ script.md: ('say', câu, chữ_trước), ('oton', id, giây, chữ_trước), ('mark', tên, chữ_trước).

    Bỏ phần đầu tới dòng `---` đầu tiên (sổ tay A.11), bỏ tiêu đề `#`, dừng ở hết mở đầu + Chương 1 (đủ cho hook)."""
    oton_dur = oton_dur or {}
    lines = src.split('\n')
    for i, raw in enumerate(lines):
        if re.match(r'^---\s*$', raw):
            lines = lines[i + 1:]
            break
    ev, w, buf, chap = [], 0, [], 0

    def flush():
        nonlocal w
        if not buf:
            return
        txt = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
        for s in (x.strip() for x in SPLIT.split(txt)):
            if s and re.search(r'\w', s):
                ev.append(('say', s, w))
                w += nwords(s)
        buf.clear()

    for raw in lines:
        marks = [m.group(1).strip() for m in COMMENT.finditer(raw)]
        line = COMMENT.sub(' ', raw)
        m = MARK.match(line)
        if m:
            flush()
            kind = m.group(1).upper().replace('-', '')
            if kind in ('KAPITEL', 'CHAPTER'):
                chap += 1
                if chap >= 2:
                    break
                ev.append(('chap', m.group(2).strip(), w))
            elif kind == 'OTON':
                oid = (m.group(2).split() or [''])[0]
                ev.append(('oton', oid, float(oton_dur.get(oid, 0) or 0), w))
            continue
        line = BRACK.sub(' ', line).strip()
        if not line or line.startswith('#'):
            flush()
        else:
            buf.append(line)
        if marks:
            flush()                                    # marker đứng sau câu nó đánh dấu
            for mk in marks:
                ev.append(('mark', mk.lower(), w))
    flush()
    return ev


def check(src, lang='de', cfg=None, *, names=(), oton_dur=None, subscribe_re=None, rules=None):
    """Trả {'warns': [...], 'info': [...], 'rows': [...], 'md': str}. Không bao giờ có lỗi chặn."""
    lang = (lang or 'de').lower()
    base = dict(LANG_DEFAULTS.get(lang) or LANG_DEFAULTS['de'])
    base.update((rules or {}).get('hook_v17') or {})          # ghi đè theo kênh: profile/validators/script_rules.yaml
    cfg = cfg or {}
    num = {k: int(_cfg_lang(cfg, k, lang, base[k])) for k in
           ('h1_words', 'h2_words', 'h2_words_oton', 'h3_people_words', 'h3_name_words', 'nhip1_words')}
    oton_open = float(cfg.get('h2_oton_open_sec', 12))
    markers = {str(x).lower() for x in (cfg.get('h2_markers') or DEFAULT_MARKERS)}
    date_re = re.compile(base['date_open_re'], re.I)
    num_re = re.compile(base['number_re'], re.I)
    ppl_re = re.compile(base['people_re'], re.I)
    sub_re = re.compile(subscribe_re or SUB_DEFAULT, re.I)
    out = {'warns': [], 'info': [], 'rows': [], 'md': ''}
    ev = parse(src, oton_dur)
    says = [e for e in ev if e[0] == 'say']
    if not says:
        return out

    def W(code, msg):
        out['warns'].append(f'Hook v1.7 [{code}] {msg}')

    def I(code, msg):
        out['info'].append(f'Hook v1.7 [{code}] {msg}')

    # mở bằng O-Ton? (sự kiện đầu tiên trước mọi lời đọc)
    first = next((e for e in ev if e[0] in ('say', 'oton')), None)
    open_oton = first is not None and first[0] == 'oton'
    open_oton_sec = first[2] if open_oton else 0.0

    # Nhịp 1 (đăng ký) — vị trí theo chữ lời đọc
    sub = next((e for e in says if sub_re.search(e[1])), None)
    sub_w = sub[2] if sub else None

    # ---- H1 ----
    s0 = says[0][1]
    if not open_oton:
        if date_re.search(s0.strip(' „"»“*-–—')):
            W('H1', f'câu đầu mở bằng ngày tháng / bối cảnh lịch sử / câu triết lý — mở bằng cảnh cụ thể '
                    f'(nơi chốn + người/vật + 1 con số): "{s0[:80]}"')
        head = ' '.join(e[1] for e in says if e[2] < num['h1_words'])
        if not num_re.search(head):
            I('H1', f'~7 s đầu (≈ {num["h1_words"]} chữ) chưa thấy con số; H1 khuyên nơi chốn + người/vật + 1 con số')
    else:
        I('H1', f'mở bằng O-Ton ({open_oton_sec:.0f} s): Neon kiểm O-Ton tự rõ nghĩa; mở bằng đại từ mơ hồ thì cần 1 câu dẫn (A.8)')

    # ---- H2 ----
    lim2 = num['h2_words_oton'] if open_oton and open_oton_sec >= oton_open else num['h2_words']
    gap_w, gap_kind = None, ''
    for e in ev:
        if e[0] == 'say' and '?' in QUOTE.sub(' ', e[1]):
            gap_w, gap_kind = e[2] + nwords(e[1]), 'câu hỏi'
            break
        if e[0] == 'mark' and e[1] in markers:
            gap_w, gap_kind = e[2], 'câu treo <!-- H2 -->'
            break
    oton_note = f' (mở bằng O-Ton ≥ {oton_open:.0f} s: trần rút còn ≈ {lim2} chữ)' if lim2 != num['h2_words'] else ''
    if gap_w is None:
        W('H2', f'chưa thấy khoảng trống trung tâm (câu hỏi trực tiếp, hoặc câu khẳng định treo đánh dấu `<!-- H2 -->`) '
                f'trong ≈ {lim2} chữ lời đọc đầu{oton_note}')
    else:
        if gap_w > lim2:
            W('H2', f'khoảng trống trung tâm ({gap_kind}) xuất hiện ở chữ ~{gap_w}, muộn hơn ≈ {lim2} chữ lời đọc '
                    f'(~35 s, không tính O-Ton){oton_note}')
        if sub_w is not None and gap_w > sub_w:
            W('H2', 'khoảng trống trung tâm phải đứng trước Nhịp 1 (lời mời đăng ký)')

    # ---- H3 ----
    nm = [n for n in (names or ()) if n and len(n) >= 3]
    nm_re = re.compile(r'\b(?:' + '|'.join(re.escape(n) for n in sorted(nm, key=len, reverse=True)) + r')\b') if nm else None
    p_hit = next((e for e in says if e[2] < num['h3_people_words'] and
                  (ppl_re.search(e[1]) or (nm_re and nm_re.search(e[1])))), None)
    if p_hit is None:
        W('H3', f'≈ {num["h3_people_words"]} chữ lời đọc đầu (~30 s) chưa có người hoặc nhóm cụ thể và điều họ có thể mất / '
                f'chưa biết (vd „zwei Menschen an Bord“, "seven families")')
    if nm_re is None:
        I('H3', 'không lấy được tên từ facts/brief/promise: Neon chấm tay "người có tên trước giây 90"')
    else:
        n_hit = next((e for e in says if e[2] < num['h3_name_words'] and nm_re.search(e[1])), None)
        if n_hit is None:
            W('H3', f'chưa có người có tên trong ≈ {num["h3_name_words"]} chữ lời đọc đầu (~90 s)')

    # ---- H6 (nhắc) ----
    if sub_w is not None and sub_w > num['nhip1_words']:
        I('H6', f'Nhịp 1 ở chữ ~{sub_w}: hook đang dài; v1.7 bỏ kiểu hook dài 95–140 s — dời phần liệt kê điều lạ sang mở Chương 1')

    out['rows'] = [
        f'| Mở đầu | {"O-Ton " + format(open_oton_sec, ".0f") + " s" if open_oton else "lời đọc"} |',
        f'| Khoảng trống trung tâm (H2) | {f"chữ ~{gap_w} ({gap_kind})" if gap_w is not None else "chưa thấy"}; trần ≈ {lim2} |',
        f'| Nhịp 1 (đăng ký) | {f"chữ ~{sub_w}" if sub_w is not None else "chưa thấy"} |',
    ]
    md = ['', '## Hook v1.7 (H1–H6, chỉ cảnh báo; thí nghiệm 3 tập)', '', '| Mục | Giá trị |', '|---|---|', *out['rows'], '',
          '### Cảnh báo', *(f'- {x}' for x in out['warns'] or ['(không có)']), '',
          '### Info (không trừ)', *(f'- {x}' for x in out['info'] or ['(không có)']), '',
          'H4 (vật chứng / độ vênh trước Nhịp 1) và H5 (neo lại mỗi 25–30%) do Neon High chấm tay.', '']
    out['md'] = '\n'.join(md) + '\n'
    return out


def in_scope(ep, cfg, lang='de'):
    """Như storytelling_v15.in_scope: `enabled` + `from` phẳng ('E013') hoặc {de: 'E013', en: 'E003'}."""
    from pathlib import Path
    cfg = cfg or {}
    if not cfg.get('enabled', True):
        return False
    frm = cfg.get('from')
    if isinstance(frm, dict):
        frm = frm.get(lang or 'de')
    m_ep, m_fr = re.match(r'E(\d{3})', Path(ep).name), re.match(r'E?(\d{1,3})', str(frm or ''))
    return bool(m_ep and m_fr) and int(m_ep.group(1)) >= int(m_fr.group(1))
