"""Kiểm metadata trước khi vào kho (sổ tay C.1, C.3; title-thumbnail-rules 2.1).

  .venv/bin/python core/scripts/meta_check.py E001
Đọc goi-dang/metadata.md (mục "## Titel" bảng, "## Beschreibung" khối ```, "## Tags" khối ```, "## Keywords" khối ```)
và goi-dang/chapters.txt (mốc thật từ timeline.py). Ghi qa/meta_check.md + dòng cổng 'meta'.

Luật mô tả Sếp chốt 2026-12-06 (hiệu lực ngay, mọi tập từ E002; sổ tay C.1 mục 11-12):
- Mô tả không có link nào: không URL, không "www.", không tên miền. Nguồn ghi bằng chữ (cơ quan/kho + mã hồ sơ + giấy phép).
- Khai ít nhất 3 từ khóa chính ở khối "## Keywords" (mỗi dòng một từ khóa, dòng đầu là từ khóa chính nhất); mỗi từ khóa
  xuất hiện ít nhất 3 lần trong mô tả (không tính hashtag); từ khóa đầu nằm trong 150 ký tự đầu (phần trước nút "mehr").
"""
import argparse
import re

import rz
import sigs

# đồng bộ với .agents/skills/dong-goi/scripts/check_title.py (FORBIDDEN, ALLOWED_CAPS)
BANNED = [r'NASA bestätigt', r'SENSATION', r'EILMELDUNG', r'\bIRRE\b', r'schockiert(e)?', r'\bENDLICH\b', r'\bverrät\b',
          r'Die Antwort schockierte', r'\bLeichen\b', r'\bHorror\b', r'echte Aufnahmen', r'ergab keinen Sinn',
          r'Hier ist der Haken', r'Hier ist der Grund', r'Die gespenstischen letzten Bilder', r'Gebaut für', r'Geplant für',
          r'die dunkle Seite', r'die NASA schickte .+ ins All']
RIVALS = ['Sternenakte', 'Tiefe & Ferne', 'Tiefe und Ferne', 'Akte Ernstfall', 'Weltraumwissen']
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]')
ABBR = {'NASA', 'ISS', 'ESA', 'DLR', 'DDR', 'N1', 'USA', 'UdSSR', 'JPL', 'KSC', 'SS', 'V2', 'II', 'III', 'IV', 'V', 'VI',
        'KGB', 'CO2', 'STS', 'SCE', 'AUX', 'MIR', 'LRO', 'MMX'}


def block(text, head):
    m = re.search(rf'^## {head}[^\n]*\n```[^\n]*\n(.*?)\n```', text, re.S | re.M)
    return m.group(1) if m else ''


def desc_rules_from() -> int:
    return int((rz.CFG.get('meta') or {}).get('desc_rules_from', 2))


# luật mô tả 2026-12-06: không link, từ khóa chính
DESC_RULES_FROM = desc_rules_from()          # DE: áp từ E002; kênh mới đặt meta.desc_rules_from: 1
KW_MIN, KW_REPEAT, KW_STUFF = 3, 3, 8
TLD = (r'de|at|ch|com|org|net|gov|edu|mil|int|eu|uk|io|info|tv|be|fr|it|nl|ru|us|me|ly|gl|gle|co|app|news|online|site|'
       r'html?|php|pdf')
URL_RE = re.compile(rf'(https?://|\bwww\.|\b[a-z0-9][a-z0-9-]*(\.[a-z0-9-]+)*\.({TLD})\b(?!-))', re.I)


def load_rules() -> dict:
    """Nạp bộ luật kiểm metadata từ profile/validators/meta_rules.yaml (mặc định là bộ luật DE gốc)."""
    defaults = {
        'banned': BANNED,
        'title_extra_banned': [r'\bjetzt\b', r'\bneu\b'],
        'rivals': RIVALS,
        'channel_names': ['Raumzeugen'],
        'abbr': sorted(ABBR),
        'desc_heading': (rz.CFG.get('meta') or {}).get('desc_heading', 'Beschreibung'),
        'required_sections': ['Kapitel', 'Quellen', 'Bild- und Tonmaterial', 'Transparenz'],
        'transparency_section': 'Transparenz',
        'voice_synth_re': r'synthetisch',
        'ai_token_re': r'\bKI\b',
        'ai_img_words_re': r'Bild|Illustration|Grafik|Modell|Szene|Animation|erstellt|generiert|erzeugt',
        'voice_words_re': r'Stimme|Sprecher|Erzähl|Ton\b|Vertonung',
        'neg_words_re': r'\b(kein\w*|ohne)\b[^.]*\bKI\b|\bKI\b[^.]{0,60}\bnicht\b|\bnicht\s+(mit|durch|von)\s+KI\b',
        'cc_modified_words': ['bearbeitet'],
        'stem_suffix_re': r'(en|er|es|em|e|n|s)$',
        'long_suffix': '– Originalaufnahmen',
        'warn_straight_quotes': True,
        'greeting_re': r'\s*(hallo|willkommen|hi\b)',
        'question_words_re': r'\b(wie|warum|was|wer|wieso)\b',
    }
    vp = rz.validator_path('meta_rules')
    if vp:
        data = rz.load_yaml(vp) or {}
        if isinstance(data, dict):
            defaults.update(data)
    return defaults


def url_hits(desc):
    """Mọi chuỗi trông như link trong mô tả: http(s)://, www., tên miền (vd nasa.gov, archive.org)."""
    out = []
    for m in URL_RE.finditer(desc):
        a, b = desc.rfind('\n', 0, m.start()) + 1, desc.find('\n', m.end())
        out.append(desc[a:b if b >= 0 else None].strip())
    return list(dict.fromkeys(out))


def keywords(md):
    """Từ khóa chính khai ở khối "## Keywords" (mỗi dòng hoặc cách nhau dấu phẩy; dòng đầu là từ khóa chính nhất)."""
    raw = block(md, 'Keywords')
    return [k.strip() for k in re.split(r'[,\n]', raw) if k.strip() and not k.strip().startswith('#')]


def _stem(w, rules=None):
    w = w.lower()
    if len(w) > 4:
        suf = (rules or load_rules()).get('stem_suffix_re', r'(en|er|es|em|e|n|s)$')
        if suf:
            w = re.sub(suf, '', w)
    return w


def kw_pattern(kw, rules=None):
    """Khớp từ khóa có biến cách theo ngôn ngữ của profile; không khớp giữa từ ghép."""
    r = rules or load_rules()
    words = re.findall(r'[\wÄÖÜäöüß]+', kw)
    body = r'[\s\-]+'.join(re.escape(_stem(w, r)) + r'[a-zäöüß]{0,3}' for w in words)
    return re.compile(rf'(?<![\w#]){body}(?!\w)', re.I)


def kw_count(desc, kw, rules=None):
    text = re.sub(r'(?<!\w)#\w+', ' ', desc)   # hashtag không tính
    return len(kw_pattern(kw, rules).findall(text))


def desc_rules(desc, kws, rules=None):
    """Lỗi và cảnh báo theo luật mô tả 2026-12-06. Trả (E, W, counts)."""
    r = rules or load_rules()
    E, W = [], []
    for h in url_hits(desc):
        E.append(f'mô tả có link/tên miền (luật 2026-12-06: nguồn ghi bằng chữ, không link): „{h[:90]}“')
    if len(kws) < KW_MIN:
        E.append(f'khai {len(kws)} từ khóa chính ở khối "## Keywords" (cần từ {KW_MIN})')
    counts = {k: kw_count(desc, k, r) for k in kws}
    for k, n in counts.items():
        if n < KW_REPEAT:
            E.append(f'từ khóa chính „{k}“ xuất hiện {n} lần trong mô tả (cần từ {KW_REPEAT}, không tính hashtag)')
        elif n > KW_STUFF:
            W.append(f'từ khóa „{k}“ xuất hiện {n} lần: coi chừng nhồi từ khóa')
    if kws and not kw_pattern(kws[0], r).search(desc[:150]):
        E.append(f'từ khóa chính nhất „{kws[0]}“ không nằm trong 150 ký tự đầu mô tả (phần trước nút „mehr“/„more“)')
    return E, W, counts


AI_IMG_WORDS = re.compile(r'Bild|Illustration|Grafik|Modell|Szene|Animation|erstellt|generiert|erzeugt', re.I)
VOICE_WORDS = re.compile(r'Stimme|Sprecher|Erzähl|Ton\b|Vertonung', re.I)
NEG_WORDS = re.compile(r'\b(kein\w*|ohne)\b[^.]*\bKI\b|\bKI\b[^.]{0,60}\bnicht\b|\bnicht\s+(mit|durch|von)\s+KI\b', re.I)
CC_RE = re.compile(r'\bCC[ -]?BY|Creative Commons', re.I)


def ai_image_claim(desc: str, rules=None) -> bool:
    """Mô tả có câu khẳng định dùng ảnh AI (theo bộ luật profile: DE tìm KI, EN tìm AI; không phải câu về giọng, không phủ định)."""
    r = rules or load_rules()
    tok_re = re.compile(r['ai_token_re'])
    img_re = re.compile(r['ai_img_words_re'], re.I)
    voice_re = re.compile(r['voice_words_re'], re.I)
    neg_re = re.compile(r['neg_words_re'], re.I)
    for s in re.split(r'(?<=[.!?])\s+|\n', desc):
        if tok_re.search(s) and img_re.search(s) and not voice_re.search(s) and not neg_re.search(s):
            return True
    return False


def image_checks(ep, desc, rules=None):
    """Ảnh trong images.yaml theo trường `origin` (sổ lỗi 80): chỉ ảnh AI đòi câu báo ảnh AI ở mục minh bạch;
    ảnh thật cắt nền / mô hình 3D NASA đòi ghi công như tư liệu (ảnh CC: Creative Commons + bearbeitet/modified)."""
    r = rules or load_rules()
    E, W = [], []
    imgs = rz.load_yaml(ep / 'images.yaml') or {}
    origins, probs = rz.image_origins(ep)
    W += [f'images.yaml: {p}' for p in probs]
    ai = [k for k, o in origins.items() if o == 'ai']
    claim = ai_image_claim(desc, r)
    if ai and not claim:
        E.append(f'tập có ảnh AI ({", ".join(map(str, ai[:6]))}{"…" if len(ai) > 6 else ""}) mà {r["transparency_section"]} chưa có câu '
                 'nói rõ ảnh nào làm bằng AI/KI')
    if not ai and claim:
        W.append(f'mô tả nói có ảnh AI/KI nhưng images.yaml không có ảnh AI (mọi mục khai origin real_cutout/nasa3d): '
                 f'sửa {r["transparency_section"]} cho đúng sự thật')
    low = desc.lower()
    mod_words = [str(w).lower() for w in (r.get('cc_modified_words') or ['bearbeitet'])]
    for k, o in origins.items():
        if o not in rz.IMG_REAL:
            continue
        it = imgs.get(k) or {}
        lic = str(it.get('license') or '')
        if CC_RE.search(lic) and not re.search(r'\bCC0\b', lic):
            if 'creative commons' not in low:
                E.append(f'{k}: ảnh CC ({lic}) cắt nền, mô tả chưa ghi tên đầy đủ giấy phép „Creative Commons …“ (C.1 mục 11)')
            if not any(w in low for w in mod_words):
                E.append(f'{k}: ảnh CC ({lic}) đã cắt/chỉnh, mô tả chưa ghi {"/".join(mod_words)} (sổ tay B.5 mục 7)')
        for f in ('credit', 'author'):
            if it.get(f) and str(it[f]).lower() not in low:
                E.append(f'{k}: mô tả chưa ghi công „{it[f]}“ (trường {f} trong images.yaml)')
    return E, W


def secs(ts):
    p = [int(x) for x in ts.split(':')]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    rz.assert_gate_allowed(ep, 'meta')
    rules = load_rules()
    md = (ep / 'goi-dang' / 'metadata.md').read_text(encoding='utf-8')
    E, W = [], []
    m = re.search(r'^\|\s*1\s*\|\s*([^|]+?)\s*\|', md, re.M)
    title = m.group(1).strip() if m else ''
    d_head = rules.get('desc_heading') or 'Beschreibung'
    desc = block(md, d_head) or (block(md, 'Description') if d_head == 'Beschreibung' else block(md, 'Beschreibung'))
    tags_raw = block(md, 'Tags')
    if not title:
        E.append('thiếu tiêu đề chính (dòng | 1 | trong bảng Titel/Title)')
    if not desc:
        E.append(f'thiếu khối mô tả (## {d_head} + ```)')

    # tiêu đề
    n = len(title)
    lsuf = rules.get('long_suffix') or '– Originalaufnahmen'
    long_ok = bool(lsuf and title.endswith(lsuf) and n <= 75)
    if title and not (45 <= n <= 70 or long_ok):
        E.append(f'tiêu đề dài {n} ký tự (45-70; tới 75 nếu có hậu tố „{lsuf}“)')
    abbr = set(rules.get('abbr') or ABBR)
    for w in re.findall(r'\b[A-ZÄÖÜ]{3,}\b', title):
        if w not in abbr:
            E.append(f'tiêu đề in hoa cả từ "{w}" (2.1 mục 5)')
    if EMOJI.search(title):
        E.append('tiêu đề có emoji')
    banned = list(rules.get('banned') or [])
    for pat in banned + list(rules.get('title_extra_banned') or []):
        if re.search(pat, title, re.I):
            E.append(f'tiêu đề có từ cấm "{pat}" (2.1 mục 4)')
    if rules.get('warn_straight_quotes', True) and '"' in title:
        W.append('tiêu đề dùng ngoặc kép "…", luật dùng „…“')
    bare = sigs.bare_codes(title)
    if bare:  # Sếp chốt 2026-12-07: mã kỹ thuật trong tiêu đề phải kèm chữ giải thích ("Alarm 1202")
        (E if rz.ep_num(ep) >= sigs.code_text_from() else W).append(
            f'tiêu đề có mã/số kỹ thuật đứng một mình {bare}: kèm chữ giải thích (vd „Alarm 1202“; 2.1 mục 6b)')

    # mô tả
    head150 = desc[:150]
    if title and desc[:30].strip().lower() == title[:30].strip().lower():
        E.append('30 ký tự đầu mô tả trùng tiêu đề')
    qw_re = rules.get('question_words_re') or r'\b(wie|warum|was|wer|wieso)\b'
    if '?' not in head150 and not re.search(qw_re, head150, re.I):
        W.append('150 ký tự đầu chưa thấy câu hỏi lớn của tập')
    if EMOJI.search(desc):
        E.append('mô tả có emoji')
    gr_re = rules.get('greeting_re') or r'\s*(hallo|willkommen|hi\b)'
    if re.match(gr_re, desc, re.I):
        E.append('mô tả mở bằng lời chào')
    for sec in (rules.get('required_sections') or []):
        if not re.search(rf'^{re.escape(sec)}\s*$', desc, re.M):
            E.append(f'thiếu mục "{sec}"')
    if '[KANAL]' not in desc:
        E.append('thiếu chỗ [KANAL] (bản trong kho trung lập về kênh)')
    if not re.search(rules.get('voice_synth_re') or r'synthetisch', desc, re.I):
        E.append(f'{rules["transparency_section"]} chưa nói rõ giọng tổng hợp')
    e3, w3 = image_checks(ep, desc, rules)
    E += e3
    W += w3
    for pat in banned:
        if re.search(pat, desc, re.I):
            E.append(f'mô tả có từ cấm "{pat}"')
    for r in (rules.get('rivals') or []):
        if r.lower() in (desc + tags_raw).lower():
            E.append(f'có tên kênh khác "{r}"')
    for nm in (rules.get('channel_names') or []):
        if nm.lower() in (desc + tags_raw).lower():
            E.append(f'bản trong kho có tên kênh "{nm}" (gắn lúc đăng qua [KANAL])')
    kws = keywords(md)
    counts = {}
    if rz.ep_num(ep) >= desc_rules_from():
        e2, w2, counts = desc_rules(desc, kws, rules)
        E += e2
        W += w2
    if len(desc) > 5000:
        E.append(f'mô tả {len(desc)} ký tự > 5.000')

    # hashtag
    tr_sec = rules.get('transparency_section') or 'Transparenz'
    tr = desc.find(tr_sec)
    tags_h = re.findall(r'(?<!\w)#\w+', desc)
    if not 2 <= len(tags_h) <= 5:
        E.append(f'{len(tags_h)} hashtag (cần 2-5)')
    if tr >= 0 and any(desc.find(h) < tr for h in tags_h):
        E.append(f'hashtag nằm trước mục {tr_sec}')

    # chương: khớp mốc thật
    ch_desc = re.findall(r'^(\d+:\d{2}(?::\d{2})?)\s+(.+)$', desc, re.M)
    real = [ln.split(' ', 1) for ln in (ep / 'goi-dang' / 'chapters.txt').read_text(encoding='utf-8').splitlines() if ln.strip()] \
        if (ep / 'goi-dang' / 'chapters.txt').exists() else []
    if len(ch_desc) < 3:
        E.append(f'{len(ch_desc)} chương trong mô tả (cần từ 3)')
    if ch_desc and ch_desc[0][0] != '0:00':
        E.append('chương đầu phải là 0:00')
    t = [secs(x[0]) for x in ch_desc]
    for x, y in zip(t, t[1:]):
        if y - x < 10:
            E.append(f'chương ngắn hơn 10 giây ở {y}s')
    if any(c[1].strip().lower() == 'intro' for c in ch_desc):
        E.append('tên chương "Intro" (C.1 mục 4)')
    if real and [x[0] for x in ch_desc] != [x[0] for x in real]:
        E.append('mốc chương trong mô tả không khớp goi-dang/chapters.txt (mốc thật của bản dựng): chép lại từ file đó')

    # tag
    tags = [x.strip() for x in re.split(r'[,\n]', tags_raw) if x.strip()]
    tot = len(', '.join(tags))
    if not 12 <= len(tags) <= 20:
        E.append(f'{len(tags)} tag (cần 12-20)')
    if tot >= 500:
        E.append(f'tag tổng {tot} ký tự (YouTube giới hạn 500)')
    elif not 200 <= tot <= 350:
        W.append(f'tag tổng {tot} ký tự (khuyên 200-350)')

    out = ep / 'qa' / 'meta_check.md'
    out.write_text('# Kiểm metadata bằng máy (C.3)\n\n'
                   f'Tiêu đề ({n} ký tự): {title}\n\nKết luận: **{"ĐẠT" if not E else "KHÔNG ĐẠT"}** ({len(E)} lỗi, {len(W)} cảnh báo)\n\n'
                   '## Lỗi\n' + ''.join(f'- {x}\n' for x in E) + '\n## Cảnh báo\n' + ''.join(f'- {x}\n' for x in W) +
                   f'\n## Số đo\n- Mô tả {len(desc)} ký tự; {len(tags_h)} hashtag; {len(tags)} tag ({tot} ký tự); {len(ch_desc)} chương\n'
                   + ''.join(f'- Từ khóa „{k}“: {n} lần\n' for k, n in counts.items()),
                   encoding='utf-8')
    rz.gate_log(ep, 'meta', 'ĐẠT' if not E else 'KHÔNG ĐẠT', 'meta_check.py', out, note=f'{len(E)} lỗi',
                in_sha=sigs.current(ep, 'meta'))
    print(out.read_text(encoding='utf-8'))
    raise SystemExit(0 if not E else 1)


if __name__ == '__main__':
    main()
