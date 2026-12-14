"""Tên lạ trong kịch bản, sổ tên đã nghe đạt (core/lexicon-heard.yaml), danh sách tên đã duyệt cho người chấm.
Không gọi trực tiếp; voice.py (--audition) và gemini_run.py dùng. Bộ máy bản 5, bước thử tên (B6) và chấm chương (C6).

Tên bắt buộc thử = (a) khóa từ điển phát âm có trong kịch bản; (b) viết tắt 2+ chữ hoa; (c) chữ trộn số (LM-3, 4B);
(d) tên Opus ghi ở qa/lexicon-test/terms.txt (mỗi dòng một tên: người, nơi, tàu, từ tiếng Anh).
Máy chỉ gợi ý thêm (từ viết hoa có dạng chữ không Đức: th, sh, ee, oo, ou...), vì tiếng Đức viết hoa mọi danh từ và nhiều tên nước
ngoài trông như chữ Đức (Kwajalein, Kauai, Hamilton): Opus đọc kịch bản và chép tên thật vào terms.txt.
"""
from __future__ import annotations

import re
from pathlib import Path

import rz

HEARD = rz.lexicon_heard_path()
FOREIGN = re.compile(r'th|sh|ee|oo|ou|ea|ay|ey$|aw|ow$|^C[aou]|^Wh|[a-z]y[a-z]|^[A-Z][a-z]+ll$|^Mc')
STOP = {'Kapitel', 'Und', 'Der', 'Die', 'Das', 'Ein', 'Eine', 'Im', 'In', 'Am', 'An', 'Auf', 'Mit', 'Von', 'Vom', 'Zum', 'Zur', 'Es',
        'Er', 'Sie', 'Wir', 'Ihr', 'Ich', 'Doch', 'Aber', 'Dann', 'Denn', 'Nach', 'Vor', 'Bei', 'Um', 'Als', 'Wie', 'Was', 'Wer',
        'Wo', 'Wenn', 'Noch', 'Nur', 'So', 'Da', 'Dort', 'Hier', 'Heute', 'Damals', 'Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
        'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember', 'Uhr', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag',
        'Freitag', 'Samstag', 'Sonntag'}


def heard() -> dict:
    p = rz.lexicon_heard_path()
    return (rz.load_yaml(p, default={}) or {}).get('terms', {}) or {}


def lex_map() -> dict:
    return {str(k): str(v) for k, v in (rz.load_yaml(rz.lexicon_path(), default={}).get('entries', {}) or {}).items()}


def say_of(term: str, lex: dict | None = None):
    lex = lex_map() if lex is None else lex
    return lex.get(term)


def is_heard(term: str, H: dict | None = None, lex: dict | None = None) -> bool:
    H = heard() if H is None else H
    e = H.get(term)
    return bool(e) and (e.get('say') or None) == (say_of(term, lex) or None)


def spoken_lines(ep: Path) -> list[str]:
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    return [rz.spoken(l) for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg' for l in it['lines']]


def extra_terms(ep: Path) -> list[str]:
    p = ep / 'qa' / 'lexicon-test' / 'terms.txt'
    if not p.exists():
        return []
    return [l.split('#')[0].strip() for l in p.read_text(encoding='utf-8').splitlines() if l.split('#')[0].strip()]


def suggestions(ep: Path) -> dict[str, str]:
    """Gợi ý cho Opus (không bắt buộc thử): từ viết hoa giữa câu có dạng chữ không Đức. Opus chọn tên thật rồi ghi vào terms.txt."""
    out: dict[str, str] = {}
    for line in spoken_lines(ep):
        words = line.split()
        for i, w in enumerate(words):
            c = w.strip(',.;:!?„“"()')
            if i > 0 and c[:1].isupper() and c not in STOP and FOREIGN.search(c) and not c.isupper() and c not in out:
                out[c] = line
    return out


def candidates(ep: Path) -> dict[str, str]:
    """Tên bắt buộc thử: {tên: câu đầu tiên trong kịch bản có tên đó}. Gồm khóa từ điển có trong kịch bản, viết tắt, chữ trộn số
    và tên Opus ghi ở qa/lexicon-test/terms.txt. Gợi ý thêm (suggestions) không bắt buộc."""
    lines = spoken_lines(ep)
    text = '\n'.join(lines)
    found: dict[str, str] = {}

    def add(t, line):
        t = t.strip(' ,.;:!?„“"()')
        if len(t) >= 2 and t not in found:
            found[t] = line

    def hit(t):
        pat = re.compile(r'(?<![\w-])' + re.escape(t) + r'(?![\w-])')
        return next((l for l in lines if pat.search(l)), None)

    for k in lex_map():
        h = hit(k)
        if h:
            add(k, h)
    for line in lines:
        for t in re.findall(r"[\wÄÖÜäöüß&'’\-]+", line):
            t = t.strip('-')
            if re.fullmatch(r'[A-ZÄÖÜ][A-ZÄÖÜ0-9&\-]+', t) and sum(c.isupper() for c in t) >= 2:
                add(t, line)
            elif re.search(r'\d', t) and re.search(r'[A-Za-z]', t):
                add(t, line)
    for t in extra_terms(ep):
        add(t, hit(t) or next((l for l in lines if t in l), t))
    if rz.v3(ep):  # luồng v3 (G1): mọi tên trong khối thực thể của facts.md có mặt trong kịch bản đều phải thử, không chỉ tên Opus chép tay
        import coverage  # noqa: PLC0415
        for t in coverage.entities(ep):
            h = hit(t)
            if h:
                add(t, h)
    keys = sorted(found, key=len, reverse=True)  # bỏ tên con chỉ xuất hiện bên trong một tên dài hơn đã có
    out = {}
    for k in keys:
        if any(k != b and k in b and text.count(k) == text.count(b) for b in out):
            continue
        out[k] = found[k]
    return dict(sorted(out.items(), key=lambda kv: text.find(kv[0]) if kv[0] in text else 1e9))


def pending(ep: Path) -> list[str]:
    H, lex = heard(), lex_map()
    return [t for t in candidates(ep) if not is_heard(t, H, lex)]


def record(term: str, say, src: str) -> None:
    """Ghi một tên đã nghe đạt (máy gọi sau lượt qc-lexicon). Giữ nguyên chú thích đầu file."""
    raw = HEARD.read_text(encoding='utf-8') if HEARD.exists() else 'terms:\n'
    data = rz.load_yaml(HEARD, default={}) or {}
    terms = data.get('terms') or {}
    if (terms.get(term) or {}).get('say') == say and term in terms:
        return
    import yaml  # noqa: PLC0415
    val = yaml.safe_dump({'say': say, 'src': src}, allow_unicode=True, default_flow_style=True, width=1000).strip()
    key = yaml.safe_dump(term, allow_unicode=True).strip().removesuffix('...').strip()
    lines = [l for l in raw.splitlines() if not re.match(rf'^  {re.escape(key)}:\s', l)]
    lines.append(f'  {key}: {val}')
    HEARD.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def approved_md(ep: Path) -> Path:
    """qa/lexicon_ok.md: tên trong kịch bản đã nghe đạt (sổ) hoặc đã qua cổng giọng ĐẠT ở bản giọng hiện tại, kèm cách đọc đã duyệt.
    Đưa cho người chấm giọng, chương, bản cuối: không chê lại cách đọc đã duyệt (sổ lỗi 37: hai cổng cùng model chấm lệch nhau)."""
    import sigs  # noqa: PLC0415
    H, lex = heard(), lex_map()
    try:
        voice_ok = sigs.state(ep, 'voice')[0]
    except Exception:  # noqa: BLE001
        voice_ok = False
    rows = []
    for t in candidates(ep):
        s = say_of(t, lex)
        how = f'đọc theo "{s}"' if s else 'đọc theo chữ gốc'
        if is_heard(t, H, lex):
            rows.append(f'| {t} | {how} | sổ tên đã nghe ({H[t].get("src", "")}) |')
        elif voice_ok:
            rows.append(f'| {t} | {how} | cổng giọng ĐẠT ở bản giọng hiện tại |')
    p = ep / 'qa' / 'lexicon_ok.md'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('# Tên đã duyệt cách đọc (máy lập, names.py)\n'
                 'Cách đọc dưới đây ĐÃ được Neon High nghe duyệt. Người chấm KHÔNG chê lại cách đọc này (không đòi đổi giọng Anh/Đức, '
                 'trọng âm, cách đọc chữ cái). Chỉ báo lỗi khi nghe khác hẳn cách đã duyệt (sai từ, mất âm tiết, vỡ tiếng, lẫn tên khác) '
                 'hoặc hai lần đọc cùng tên lệch nhau rõ.\n\n| Tên | Cách đọc đã duyệt | Căn cứ |\n|---|---|---|\n'
                 + '\n'.join(rows) + '\n', encoding='utf-8')
    return p
