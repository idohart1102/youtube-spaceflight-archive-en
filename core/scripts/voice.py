"""Bước 4a: giọng Konrad theo đoạn → mốc từng từ → máy so với kịch bản → danh sách nghi cho Neon High.

  .venv/bin/python core/scripts/voice.py E001                # tạo đoạn mới/đổi chữ, căn chữ, so, ghi qa/voice_check.md
  .venv/bin/python core/scripts/voice.py E001 --redo ch03_2  # tạo lại một đoạn (Neon High bắt lỗi đọc); tốn credit
  .venv/bin/python core/scripts/voice.py E001 --check-only   # chỉ căn chữ và so, không gọi TTS
  .venv/bin/python core/scripts/voice.py E003 --audition     # THỬ TÊN trước khi tạo giọng cả tập (bộ máy bản 5, bước B6)
  .venv/bin/python core/scripts/voice.py E003 --audition --terms "Kwajalein,Kauai"   # chỉ thử các tên này
  .venv/bin/python core/scripts/voice.py E005 --redo-sentence ch08_7   # SỬA MỘT CÂU (kể cả sau giao kho): sửa câu trong script.de.md,
                                                                      # máy TTS riêng câu đó và ghép vào đúng chỗ, giữ nguyên độ dài đoạn

Sửa một câu (audit trước E006, sửa E005 sau giao kho): đoạn trong script.de.md chỉ được khác bản đã đọc đúng một câu. Máy tìm mốc câu
cũ bằng mốc Whisper, TTS riêng câu mới (cùng giọng, cùng thông số), cắt lặng hai đầu, đặt vào khoảng giữa từ cuối câu trước và từ đầu
câu sau, giữ nguyên độ dài đoạn (nên timeline, cảnh và các chương khác không đổi); câu mới dài hơn chỗ trống thì cho nhanh tối đa
6 %, quá nữa thì dừng (rút câu, hoặc --redo cả đoạn và dựng lại từ đoạn đó). Sao lưu đoạn cũ trước (sổ lỗi 40), căn Whisper lại,
rồi chạy voice.py --check-only và qc-voice như thường.

Thử tên (từ E003, config voice.audition_from): Opus ghi tên lạ (người, nơi, tàu, từ tiếng Anh) vào qa/lexicon-test/terms.txt,
mỗi dòng một tên (file rỗng nếu không có; máy gợi ý ở qa/lexicon-test/goi-y.md). Máy lấy thêm khóa từ điển, viết tắt, chữ trộn số.
Tên chưa có trong core/lexicon-heard.yaml (hoặc đã đổi mục từ điển) thì: mỗi tên một câu của kịch bản → TTS từng câu → nối thành
qa/lexicon-test/v<N>/thu.mp3 → Neon High nghe mù (gemini_run.py --role qc-lexicon, máy tự gọi) → tên ĐÚNG vào sổ đã nghe.
Tên SAI: sửa core/lexicon.yaml theo đề xuất rồi chạy lại --audition (chỉ thử tên còn thiếu). Còn tên chưa nghe đạt thì
voice.py không tạo giọng cả tập (trừ --skip-audition "lý do", ghi log.md).

- Mỗi đoạn (seg) của script.de.md là một lượt TTS (cắt ở [KAPITEL], [O-TON], [PAUSE]). Chữ gửi TTS đã áp core/lexicon.yaml.
- Cache theo băm (chữ + thông số giọng): đoạn không đổi thì không gọi lại TTS, không tốn credit.
- Thông số giọng ở core/config.yaml (voice). Gọi qua lệnh `tts` của platform/tts; không có API key trong dự án.
- Máy so bản chép Whisper với chữ đã gửi TTS: tỉ lệ khớp, từ thiếu/thừa, và đánh dấu nghi mọi tên riêng, số, năm lệch.
  Đoạn khớp dưới 85% coi như TTS hỏng: tự tạo lại 1 lần. Sau đó Neon High nghe toàn bộ, soi kỹ danh sách nghi
  (gemini_run.py --role qc-voice).
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import rz
import sigs

NUMW = {'null': '0', 'eins': '1', 'ein': '1', 'zwei': '2', 'drei': '3', 'vier': '4', 'fünf': '5', 'sechs': '6',
        'sieben': '7', 'acht': '8', 'neun': '9', 'zehn': '10', 'elf': '11', 'zwölf': '12'}


_UNIT = {'ein': 1, 'eins': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5, 'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9}
_TEEN = {'zehn': 10, 'elf': 11, 'zwölf': 12, 'dreizehn': 13, 'vierzehn': 14, 'fünfzehn': 15, 'sechzehn': 16, 'siebzehn': 17,
         'achtzehn': 18, 'neunzehn': 19}
_TENS = {'zwanzig': 20, 'dreißig': 30, 'vierzig': 40, 'fünfzig': 50, 'sechzig': 60, 'siebzig': 70, 'achtzig': 80, 'neunzig': 90}
_ORD_IRR = {'erst': 1, 'dritt': 3, 'siebt': 7, 'acht': 8}

# Bộ đọc số thuần Python cho tiếng Anh (Profile Contract mục 9: không cài thêm thư viện ngoài)
_EN_UNIT = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
_EN_TEEN = {'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16,
            'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
_EN_TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_EN_ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9,
           'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16,
           'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40,
           'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90, 'hundredth': 100}
_EN_SCALE = {'hundred': 100, 'thousand': 1000, 'million': 1000000, 'billion': 1000000000}


def _card_en(w: str):
    w = w.replace('-', '')
    if w in _EN_UNIT:
        return _EN_UNIT[w]
    if w in _EN_TEEN:
        return _EN_TEEN[w]
    if w in _EN_TENS:
        return _EN_TENS[w]
    if w in _EN_SCALE:
        return _EN_SCALE[w]
    for tw, tv in _EN_TENS.items():
        if w.startswith(tw):
            rem = w[len(tw):]
            if rem in _EN_UNIT and _EN_UNIT[rem] > 0:
                return tv + _EN_UNIT[rem]
    return None


def _ord_en(w: str):
    w = w.replace('-', '')
    if w in _EN_ORD:
        return _EN_ORD[w]
    m = re.fullmatch(r'(\d+)(?:st|nd|rd|th)', w)
    if m:
        return int(m.group(1))
    for tw, tv in _EN_TENS.items():
        if w.startswith(tw):
            rem = w[len(tw):]
            if rem in _EN_ORD and 1 <= _EN_ORD[rem] <= 9:
                return tv + _EN_ORD[rem]
    return None


def _card(w: str):
    if rz.lang() == 'en':
        c = _card_en(w)
        if c is not None:
            return c
    if w in ('null',):
        return 0
    if w in _UNIT and w != 'ein':
        return _UNIT[w]
    if w in _TEEN:
        return _TEEN[w]
    if w in _TENS:
        return _TENS[w]
    m = re.fullmatch(r'(ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun)und(' + '|'.join(_TENS) + ')', w)
    return _UNIT[m.group(1)] + _TENS[m.group(2)] if m else None


def num_word(w: str):
    """Số đếm/số thứ tự viết bằng chữ (DE hoặc EN tùy studio-profile.yaml) → chuỗi số."""
    if rz.lang() == 'en':
        c = _card_en(w)
        if c is not None:
            return str(c)
        o = _ord_en(w)
        if o is not None:
            return str(o)
        return None
    if w in NUMW:
        return NUMW[w]
    c = _card(w)
    if c is not None:
        return str(c)
    for end in ('e', 'er', 'en', 'es', 'em'):
        if not w.endswith(end):
            continue
        b = w[:-len(end)]
        if b in _ORD_IRR:
            return str(_ORD_IRR[b])
        c = _card(b[:-2]) if b.endswith('st') else None
        if c is not None and c >= 20:
            return str(c)
        c = _card(b[:-1]) if b.endswith('t') else None
        if c is not None and 2 <= c <= 19:
            return str(c)
    return None


def heard_phrases(H: dict | None = None, lex: dict | None = None) -> set:
    """Tên đã qua thử tên (core/lexicon-heard.yaml, Neon High nghe đạt), mỗi tên là một bộ từ đã chuẩn hóa, khớp NGUYÊN CỤM.
    Chỉ tên riêng (viết hoa đầu), còn hiệu lực (names.is_heard: "say" trùng từ điển hiện tại), có ít nhất một từ chữ >= 3 ký tự.
    Fable vòng 3 (audit trước E006): tách tên thành từng từ thì "und", "1", "zeit" thành từ đã thử đạt, "ein → kein" tính khớp."""
    try:
        import names  # noqa: PLC0415
        H = (names.heard() if H is None else H) or {}
        lex = names.lex_map() if lex is None else lex
    except Exception:  # noqa: BLE001
        return set()
    out = set()
    for k in H:
        k = str(k)
        if not k[:1].isupper():
            continue
        try:
            if not names.is_heard(k, H, lex):
                continue
        except Exception:  # noqa: BLE001
            continue
        toks = tuple(num_word(n) or n for n in (rz.norm_word(t) for t in k.split()) if n)
        if toks and any(t.isalpha() and len(t) >= 3 for t in toks):
            out.add(toks)
    return out


def name_mask(toks: list, phrases: set) -> list:
    """Vị trí nào của toks nằm trong một lần xuất hiện nguyên cụm của tên đã thử đạt."""
    m = [False] * len(toks)
    for P in phrases:
        L = len(P)
        for i in range(len(toks) - L + 1):
            if tuple(toks[i:i + L]) == P:
                m[i:i + L] = [True] * L
    return m


def num_form(n: str):
    """Dạng chữ của số viết bằng chữ: 'card' (số đếm), 'ord' (số thứ tự), None (không phải số viết bằng chữ, hoặc là chữ số)."""
    if not n or n[:1].isdigit():
        return None
    if n in NUMW or _card(n) is not None:
        return 'card'
    return 'ord' if num_word(n) else None


def _merge_en_number_phrases(toks: list[tuple]) -> list[tuple]:
    """Gộp cụm số nhiều từ tiếng Anh bằng pure Python (vd 'nineteen sixty-nine' -> '1969',
    'twenty twenty-six' -> '2026', 'two thousand twenty-four' -> '2024', 'one hundred twenty' -> '120')."""
    if rz.lang() != 'en' or not toks:
        return toks
    out: list[tuple] = []
    i = 0
    n = len(toks)
    while i < n:
        t0 = toks[i]
        v0 = int(t0[0]) if t0[0].isdigit() else None
        if v0 is None:
            out.append(t0)
            i += 1
            continue
        # 1) Năm hai vế: "nineteen sixty-nine" (19 + 69 -> 1969), "nineteen sixty nine" (19 + 60 + 9 -> 1969), "twenty twenty-six" (20 + 26 -> 2026)
        if 11 <= v0 <= 29 and i + 1 < n and toks[i + 1][0].isdigit():
            v1 = int(toks[i + 1][0])
            if 10 <= v1 <= 99:
                # kiểm xem v1 là hàng chục (20,30..90) + đơn vị (1..9) tách rời không
                if v1 % 10 == 0 and v1 >= 20 and i + 2 < n and toks[i + 2][0].isdigit() and 1 <= int(toks[i + 2][0]) <= 9:
                    val = v0 * 100 + v1 + int(toks[i + 2][0])
                    out.append((str(val), f'{t0[1]} {toks[i + 1][1]} {toks[i + 2][1]}', t0[2]))
                    i += 3
                    continue
                val = v0 * 100 + v1
                out.append((str(val), f'{t0[1]} {toks[i + 1][1]}', t0[2]))
                i += 2
                continue
        # 2) Cụm số tiêu chuẩn với hundred / thousand / million / billion (+ tùy chọn 'and' + phần dư)
        total = 0
        cur = v0
        j = i + 1
        consumed = False
        while j < n:
            tj = toks[j]
            if tj[0] == 'and' and j + 1 < n and toks[j + 1][0].isdigit():
                j += 1
                continue
            if not tj[0].isdigit():
                break
            vj = int(tj[0])
            if vj == 100 and cur < 100:
                cur *= 100
                consumed = True
                j += 1
            elif vj in (1000, 1000000, 1000000000):
                total += (cur if cur else 1) * vj
                cur = 0
                consumed = True
                j += 1
            elif vj < 100 and (cur >= 100 or total >= 1000 or (cur >= 20 and cur % 10 == 0 and vj < 10)):
                cur += vj
                consumed = True
                j += 1
            else:
                break
        if consumed:
            val = total + cur
            raw = ' '.join(x[1] for x in toks[i:j])
            out.append((str(val), raw, t0[2]))
            i = j
            continue
        out.append(t0)
        i += 1
    return out


def merge_nums(toks):
    """Gộp số bị Whisper tách ('321' '.000' -> '321000') và cụm số nhiều từ tiếng Anh."""
    out = []
    for t in toks:
        if out and t[0].isdigit() and out[-1][0].isdigit() and (t[1].startswith('.') or t[1].startswith(',')):
            out[-1] = (out[-1][0] + t[0], out[-1][1] + t[1], out[-1][2])
        else:
            out.append(t)
    return _merge_en_number_phrases(out)


def check_tts_budget(chars_needed: int, probe_fn=None) -> tuple[bool, str]:
    """Chốt bảo vệ sàn TTS 55.000 credits cho kênh phụ (B4):
    Kiểm `credits - chars_needed * 1.15 >= tts_min` TRƯỚC khi gọi TTS; không đọc được số dư thì CHẶN."""
    if rz.profile().get('priority') != 'secondary':
        return True, 'kênh chính'
    import doctor  # noqa: PLC0415
    pcfg = ((rz.CFG.get('v54') or {}).get('preflight') or {})
    tts_min = int(pcfg.get('tts_min_credits', 55000))
    res = (probe_fn or doctor._probe_tts)(tts_min)
    cr = res.get('credits')
    if cr is None:
        return False, f"CHẶN TTS (kênh phụ): không đọc được số dư KingCong TTS ({res.get('detail')})"
    need = round(float(chars_needed) * 1.15, 1)
    remain = float(cr) - need
    if remain < tts_min:
        return False, (f'CHẶN TTS (kênh phụ): số dư {cr:,.0f} - dự kiến {need:,.0f} (1,15× {chars_needed} ký tự) '
                       f'= {remain:,.0f} < sàn bảo vệ DE {tts_min:,} credits')
    return True, f'TTS đạt: còn {cr:,.0f}, sau lượt này ước còn {remain:,.0f} ≥ {tts_min:,}'


def words_of(text):
    out = []
    for w in text.split():
        n = rz.norm_word(w)
        if n:
            out.append((num_word(n) or n, w, None))
    return merge_nums(out)


def tts(text, out: Path, v: dict) -> None:
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8') as f:
        f.write(text)
    proj = str(rz.profile().get('tts_project') or 'raumfahrt')
    cmd = ['tts', 'say', '--file', f.name, '--out', str(out), '--project', proj, '--provider', v['provider'],
           '--voice', v['voice_id'], '--model', v['model']]
    for k in ('stability', 'similarity', 'style', 'speed'):
        if v.get(k) is not None:
            cmd += [f'--{k}', str(v[k])]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        msg = (r.stdout + r.stderr).strip()
        if 'uncertain' in msg:
            sys.exit(f'TTS trạng thái uncertain (có thể đã trừ credit) ở {out.name}: báo Sếp, không tự gửi lại.\n{msg}')
        sys.exit(f'TTS lỗi ở {out.name}: {msg}')


def align(files: list[Path], vdir: Path) -> None:
    import os  # noqa: PLC0415
    py = rz.HUB / rz.CFG['paths']['whisper_python']
    if not py.exists():
        sys.exit(f'không thấy Python căn chữ {py}')
    env = {**os.environ, 'RZ_WHISPER_LANG': rz.whisper_lang()}
    with rz.heavy_slot('whisper', vdir.parent.name[:4]):  # luồng v4 (V12): hàng đợi việc nặng toàn máy
        subprocess.run([str(py), '-I', str(rz.CORE / 'scripts' / 'whisper_words.py'), rz.CFG['paths']['whisper_model'],
                        str(vdir), *map(str, files)], env=env, check=True)


def breaths(mp3, words, floor_db=-32.0):
    """Tiếng thở/âm rác trong khoảng lặng giữa hai từ (luồng v3, G4; E002 qc-voice v1 chê thở gắt ở ch01_4, ch02_4, ch04_3):
    khoảng >= 0,25 s mà có đoạn 80-450 ms to hơn floor_db. Chỉ đánh dấu nghi cho Neon High, không tự tạo lại."""
    import numpy as np  # noqa: PLC0415
    sr = 16000
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(mp3), '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    out = []
    for w0, w1 in zip(words, words[1:]):
        g0, g1 = w0['e'] + 0.04, w1['s'] - 0.04
        if g1 - g0 < 0.25:
            continue
        seg = x[int(g0 * sr):int(g1 * sr)]
        if not len(seg):
            continue
        hop = int(0.02 * sr)
        rms = np.array([np.sqrt(np.mean(seg[i:i + hop] ** 2) + 1e-12) for i in range(0, max(1, len(seg) - hop), hop)])
        loud = 20 * np.log10(rms) > floor_db
        run = best = 0
        for v in loud:
            run = run + 1 if v else 0
            best = max(best, run)
        if 4 <= best <= 22:
            out.append({'t': round(g0, 2), 'kind': 'tiếng thở/âm rác', 'crit': False, 'script': f"{w0['w']} … {w1['w']}",
                        'heard': f'{best * 20} ms to hơn {floor_db:.0f} dB trong khoảng lặng'})
    return out


def compare(expected: str, original: str, words: list[dict]):
    """So bản chép Whisper với chữ GỐC của kịch bản (Whisper viết tên theo chính tả gốc, không theo chữ phiên âm
    của từ điển phát âm). Trả (tỉ lệ khớp, danh sách nghi). Tên nghe gần giống (vd Haise/Hayes) tính là khớp nhưng
    vẫn đưa vào danh sách nghi (không nặng) để Neon High nghe lại."""
    exp = words_of(original or expected)
    hyp = merge_nums([(num_word(rz.norm_word(w['w'])) or rz.norm_word(w['w']), w['w'], w) for w in words if rz.norm_word(w['w'])])
    NM = name_mask([e[0] for e in exp], heard_phrases())
    sm = difflib.SequenceMatcher(a=[e[0] for e in exp], b=[h[0] for h in hyp], autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    sus = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            # số viết bằng chữ khớp số nhưng khác dạng ("dritte" ↔ "drei", "ersten" ↔ "erster"): tính khớp, đưa vào danh sách
            # nghi nhẹ để Neon High nghe lại (Fable vòng 3, audit trước E006)
            for a, b in zip(exp[i1:i2], hyp[j1:j2]):
                na, nb = rz.norm_word(a[1]), rz.norm_word(b[1])
                if num_form(na) and num_form(nb) and na != nb:
                    sus.append({'t': round(b[2]['s'], 2) if b[2] else 0, 'kind': 'số viết bằng chữ khác dạng', 'crit': False,
                                'script': a[1], 'heard': b[1]})
            continue
        e = [x[1] for x in exp[i1:i2]]
        h = [x[1] for x in hyp[j1:j2]]
        t0 = hyp[j1][2]['s'] if j1 < len(hyp) else (hyp[-1][2]['e'] if hyp else 0)
        if tag == 'insert' and len(h) < 3:
            continue
        near = tag == 'replace' and i2 - i1 == j2 - j1 and all(
            difflib.SequenceMatcher(a=a[0], b=b[0]).ratio() >= 0.5 and not (a[0].isdigit() or b[0].isdigit())
            for a, b in zip(exp[i1:i2], hyp[j1:j2]))
        if near:
            matched += i2 - i1
            sus.append({'t': round(t0, 2), 'kind': 'nghe gần giống', 'crit': False, 'script': ' '.join(e), 'heard': ' '.join(h)})
            continue
        # tên đã qua thử tên (Neon High nghe đạt) mà Whisper chép khác chính tả (Eagle → Igel): tính khớp, vẫn đưa vào danh
        # sách nghi (không nặng) để Neon High nghe lại ở cổng giọng. Chạy thử E990.
        if tag == 'replace' and abs((i2 - i1) - (j2 - j1)) <= 1 and all(NM[i1:i2]) and not any(x[0][:1].isdigit() for x in exp[i1:i2]) \
                and not any(x[0].isdigit() for x in hyp[j1:j2]):
            matched += i2 - i1
            sus.append({'t': round(t0, 2), 'kind': 'tên đã thử đạt, Whisper chép khác', 'crit': False,
                        'script': ' '.join(e), 'heard': ' '.join(h)})
            continue
        crit = any(re.search(r'\d', x) or (x[:1].isupper() and k > 0) for k, x in enumerate(e)) \
            or any(t[0].isdigit() for t in exp[i1:i2]) or any(t[0].isdigit() for t in hyp[j1:j2])  # số viết bằng chữ (E990)
        kind = 'thiếu' if tag == 'delete' else 'thừa' if tag == 'insert' else 'khác'
        if tag == 'delete' and len(e) >= 3:
            kind = 'mất câu/cụm'
        sus.append({'t': round(t0, 2), 'kind': kind, 'crit': crit or kind == 'mất câu/cụm',
                    'script': ' '.join(e), 'heard': ' '.join(h)})
    return matched / max(len(exp), 1), sus


def audition_required(ep) -> bool:
    m = re.match(r'E(\d{3})', ep.name)
    return bool(m) and int(m.group(1)) >= int(rz.CFG['voice'].get('audition_from', 3))


def audition_work(terms, lex, say_of):
    """[(nhãn, tên, từ điển dùng khi TTS)]. A10 (sổ lỗi 71, tổng kết E001-E005): tên Anh/Mỹ đã Đức hóa trong từ điển thì thử thêm
    CHỮ GỐC (Musgrave đọc ổn, Massgreyv lúc đúng lúc sai). Nhãn "<tên> (chữ gốc)": Neon High nghe mù cả hai; chữ gốc ĐÚNG thì
    máy gợi ý bỏ mục Đức hóa."""
    work = []
    for term in terms:
        work.append((term, term, lex))
        if say_of(term) and re.fullmatch(r"[A-Za-z][A-Za-z .'-]+", term):
            pat = r'(?<![\w-])' + re.escape(term) + r'(?![\w-])'  # đúng mẫu rz.load_lexicon dựng cho mục của tên này
            work.append((f'{term} (chữ gốc)', term, [x for x in lex if x[0].pattern != pat]))
    return work


def audition(ep, terms_arg: str) -> None:
    """Bước thử tên: TTS mỗi tên một câu, nối thành một file, Neon High nghe mù (vai qc-lexicon)."""
    import names  # noqa: PLC0415
    d = ep / 'qa' / 'lexicon-test'
    d.mkdir(parents=True, exist_ok=True)
    sug = names.suggestions(ep)
    have = set(names.candidates(ep))
    (d / 'goi-y.md').write_text('# Gợi ý tên lạ (máy, names.py) — Opus chép tên thật vào terms.txt\n\n'
                                + ''.join(f'- {t}: {l}\n' for t, l in sug.items() if t not in have), encoding='utf-8')
    cand = names.candidates(ep)
    terms = [t.strip() for t in terms_arg.split(',') if t.strip()] if terms_arg else names.pending(ep)
    if not terms:
        print('không còn tên nào cần thử (mọi tên đã có trong core/lexicon-heard.yaml đúng cách đọc hiện tại)')
        return
    lex = rz.load_lexicon()
    v = rz.CFG['voice']
    n = 1 + len(list(d.glob('mau-v*.json')))
    vd = d / f'v{n}'
    vd.mkdir(exist_ok=True)
    items, chars, t = [], 0, 0.0
    GAP = 1.2
    parts = []
    work = audition_work(terms, lex, names.say_of)
    est_chars = sum(len(rz.tts_text(cand.get(term) or next((l for l in names.spoken_lines(ep) if term in l), term), lx))
                    for _, term, lx in work)
    ok_tts, why_tts = check_tts_budget(est_chars)
    if not ok_tts:
        sys.exit(why_tts)
    for k, (label, term, lx) in enumerate(work, 1):
        sent = cand.get(term) or next((l for l in names.spoken_lines(ep) if term in l), term)
        say = rz.tts_text(sent, lx)
        out = vd / f'{k:02d}.mp3'
        tts(say, out, v)
        chars += len(say)
        dur = rz.duration(out)
        items.append({'n': k, 'term': label, 'sentence': sent, 'sent_to_tts': say,
                      'lexicon': None if label != term else names.say_of(term),
                      'start': round(t, 1), 'end': round(t + dur, 1)})
        parts.append(out)
        t += dur + GAP
    ins, fl = [], []
    for k, p in enumerate(parts):  # mỗi câu + 1,2 giây lặng; đưa về cùng định dạng rồi nối
        ins += ['-i', p]
        fl.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={GAP}[a{k}]')
    fl.append(''.join(f'[a{k}]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1[o]')
    rz.ff(*ins, '-filter_complex', ';'.join(fl), '-map', '[o]', '-c:a', 'libmp3lame', '-b:a', '128k', vd / 'thu.mp3')
    for p in vd.glob('*.mp3'):  # luật cứng 13: giữ file nối để nghe, xóa từng câu lẻ
        if p.name != 'thu.mp3':
            p.unlink()
    rz.save_json(d / f'mau-v{n}.json', items)
    rz.save_json(d / 'mau.json', {'round': n, 'items': items, 'audio': f'v{n}/thu.mp3'})
    st = rz.status(ep)
    cost = st.get('cost') or {}
    cost['tts_chars'] = int(cost.get('tts_chars') or 0) + chars
    rz.set_status(ep, cost=cost)
    rz.log(ep, f'thử tên lượt {n}: {len(items)} mẫu ({", ".join(x[0] for x in work)}), {chars} ký tự TTS')
    print(f'thử tên lượt {n}: {len(items)} tên, {chars} ký tự → {vd / "thu.mp3"}; gọi Neon High nghe (qc-lexicon)')
    r = subprocess.run([sys.executable, str(rz.CORE / 'scripts' / 'gemini_run.py'), '--role', 'qc-lexicon', str(ep)])
    if r.returncode:
        sys.exit('qc-lexicon lỗi: xem qa/runs/qc-lexicon_*')
    for it in items:  # A10: chữ gốc nghe ĐÚNG (sổ đã nghe ghi say rỗng) → gợi ý bỏ mục Đức hóa của tên đó
        if it['term'].endswith(' (chữ gốc)'):
            base = it['term'][:-len(' (chữ gốc)')]
            e = (names.heard() or {}).get(base) or {}
            if e and not e.get('say') and names.say_of(base):
                print(f'{base}: chữ gốc nghe ĐÚNG → bỏ mục "{base}" khỏi core/lexicon.yaml (chỉ Đức hóa khi chữ gốc sai; A10)')
    left = names.pending(ep) if not terms_arg else [x for x in terms if not names.is_heard(x)]
    if left:
        print(f'còn {len(left)} tên chưa đạt: {", ".join(left)} → sửa core/lexicon.yaml theo qa/qc-lexicon_v*.md rồi chạy lại --audition')
    else:
        print('mọi tên đã nghe đạt: chạy voice.py để tạo giọng cả tập')


def backup_before_redo(ep, vdir: Path, ids) -> Path | None:
    """G8 / sổ lỗi 40: chép voice/<đoạn>.mp3/.json/.words.json sang build/voice_before_redo/<giờ>/ TRƯỚC khi --redo ghi đè (bản đã
    chấm có thể còn cần khi một quyết định còn treo). build/ ngoài Git, bị dọn cùng media sau giao kho (deliver.py --purge-due)."""
    import shutil  # noqa: PLC0415
    import time  # noqa: PLC0415
    files = [f for i in sorted(ids) for f in (vdir / f'{i}.mp3', vdir / f'{i}.json', vdir / f'{i}.words.json') if f.exists()]
    if not files:
        return None
    d = ep / 'build' / 'voice_before_redo' / time.strftime('%Y%m%d-%H%M%S')
    d.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy2(f, d / f.name)
    rz.log(ep, f'voice --redo {",".join(sorted(ids))}: sao lưu {len(files)} file giọng cũ → {d.relative_to(ep)} (sổ lỗi 40)')
    print(f'sao lưu giọng cũ trước --redo: {d}')
    return d


SENT = re.compile(r'(?<=[.!?…])\s+')
PAD_MIN, TEMPO_MAX = 0.12, 1.06


# dấu chấm không kết câu: viết tắt thường gặp ("ca.", "z. B.", "Dr."), và số thứ tự 1-2 chữ số khi chữ sau là tháng hoặc chữ thường
# ("20. Juli 1969", "3. stufe"); năm cuối câu ("… Juli 1969. Die …") vẫn là hết câu.
ABBR = re.compile(r'(\b(ca|bzw|usw|vgl|Nr|Dr|Prof|St|Jh|Mio|Mrd|ggf|evtl|inkl)\.|\b[A-Za-zÄÖÜäöü]\.)$', re.I)
ART_ORD = re.compile(r'\b(der|die|das|den|dem|des|am|im|zum|zur|vom|beim|ab|bis|seit)\s+\d{1,2}\.$', re.I)
ORD = re.compile(r'\b\d{1,2}\.$')
MONTH_OR_LOWER = re.compile(r'^(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b|^[a-zäöüß]')


def sentences(text: str) -> list:
    """Câu của một đoạn lời. Không cắt sau viết tắt hay ngày/số thứ tự (Fable 5.2 vòng 1: "20. Juli 1969" bị cắt giữa câu thì
    --redo-sentence gửi TTS một mảnh câu, ngữ điệu gãy chỗ ghép)."""
    out = []
    for x in SENT.split((text or '').strip()):
        if not x:
            continue
        if out and (ABBR.search(out[-1]) or ART_ORD.search(out[-1]) or (ORD.search(out[-1]) and MONTH_OR_LOWER.match(x))):
            out[-1] = f'{out[-1]} {x}'
        else:
            out.append(x)
    return out


def sentence_plan(old_text: str, new_text: str, words: list, dur: float) -> dict:
    """Câu khác nhau duy nhất giữa chữ đã đọc và chữ mới, và khoảng [a, b] trong đoạn cũ để thay (giây). Lỗi thì SystemExit."""
    import timeline  # noqa: PLC0415
    so, sn = sentences(old_text), sentences(new_text)
    if len(so) != len(sn):
        sys.exit(f'đoạn đổi số câu ({len(so)} → {len(sn)}): --redo-sentence chỉ thay đúng một câu; dùng --redo <đoạn>')
    diff = [k for k in range(len(so)) if so[k] != sn[k]]
    if len(diff) != 1:
        sys.exit(f'đoạn khác {len(diff)} câu (cần đúng 1): ' + ('chữ không đổi' if not diff else 'dùng --redo <đoạn>'))
    k = diff[0]
    al = timeline.align_script(' '.join(so), words)
    i0 = sum(len(x.split()) for x in so[:k])
    i1 = i0 + len(so[k].split())
    s_k, e_k = al[i0]['s'], al[i1 - 1]['e']
    a = al[i0 - 1]['e'] if i0 > 0 else 0.0
    b = al[i1]['s'] if i1 < len(al) else dur
    return {'k': k, 'old': so[k], 'new': sn[k], 'a': round(a, 3), 'b': round(b, 3), 'pre': max(0.0, s_k - a), 'post': max(0.0, b - e_k)}


def fit_sentence(room: float, L: float, pre: float, post: float) -> tuple[float, float]:
    """(tempo, lặng trước) để câu dài L vừa khoảng room, giữ tỉ lệ lặng trước/sau của câu cũ, mỗi bên ít nhất PAD_MIN."""
    tempo = 1.0
    if L + 2 * PAD_MIN > room:
        tempo = L / max(room - 2 * PAD_MIN, 0.01)
        if tempo > TEMPO_MAX:
            sys.exit(f'câu mới dài {L:.2f} s, chỗ trống {room:.2f} s: cần nhanh {tempo:.2f}× (tối đa {TEMPO_MAX}×). Rút câu, hoặc '
                     '--redo cả đoạn (độ dài đoạn đổi: dựng lại từ đoạn đó)')
        L = L / tempo
    extra = room - L
    share = pre / (pre + post) if pre + post > 0 else 0.5
    p0 = min(max(extra * share, PAD_MIN), extra - PAD_MIN) if extra >= 2 * PAD_MIN else extra / 2
    return tempo, p0


def redo_sentence(ep, seg_id: str) -> None:
    sp = rz.script_path(ep)
    sc = rz.parse_script(sp.read_text(encoding='utf-8'))
    seg = next((it for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg' and it['id'] == seg_id), None)
    if not seg:
        sys.exit(f'không có đoạn {seg_id} trong {sp.name}')
    v, lex, vdir = rz.CFG['voice'], rz.load_lexicon(), ep / 'voice'
    orig = rz.seg_text(seg)
    text = rz.tts_text(orig, lex)
    h = rz.sha(text, {k: v.get(k) for k in ('voice_id', 'model', 'stability', 'similarity', 'style', 'speed')})
    mp3, meta_p = vdir / f'{seg_id}.mp3', vdir / f'{seg_id}.json'
    meta, wj = rz.load_json(meta_p, {}), rz.load_json(vdir / f'{seg_id}.words.json', {})
    if not (mp3.exists() and meta.get('text') and wj.get('words')):
        sys.exit(f'thiếu voice/{seg_id}.mp3/.json/.words.json (máy đã dọn: deliver.py restore <mã> trước)')
    if meta.get('hash') == h:
        sys.exit(f'{seg_id}: chữ không đổi so với bản đã đọc')
    dur = rz.duration(mp3)
    pl = sentence_plan(meta['text'], text, wj['words'], dur)
    ok_tts, why_tts = check_tts_budget(len(pl['new']))
    if not ok_tts:
        sys.exit(why_tts)
    backup_before_redo(ep, vdir, {seg_id})
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        raw, cut = td / 'cau.mp3', td / 'cau.wav'
        tts(pl['new'], raw, v)
        trim = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
        rz.ff('-i', raw, '-af', trim + ',aformat=sample_rates=44100:channel_layouts=stereo', cut)
        room = pl['b'] - pl['a']
        tempo, pre = fit_sentence(room, rz.duration(cut), pl['pre'], pl['post'])
        fx = (f'[1:a]{"atempo=%.4f," % tempo if tempo > 1 else ""}adelay={int(pre * 1000)}:all=1,apad=whole_dur={room:.3f},'
              f'atrim=0:{room:.3f},asetpts=PTS-STARTPTS[n];'
              f'[0:a]atrim=0:{pl["a"]:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,afade=t=out:st={max(pl["a"] - 0.01, 0):.3f}:d=0.01[x];'
              f'[0:a]atrim=start={pl["b"]:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d=0.01[y];'
              '[x][n][y]concat=n=3:v=0:a=1[o]')
        out = td / 'doan.mp3'
        rz.ff('-i', mp3, '-i', cut, '-filter_complex', fx, '-map', '[o]', '-c:a', 'libmp3lame', '-b:a', '128k', '-ar', 44100, out)
        d2 = rz.duration(out)
        if abs(d2 - dur) > 0.06:
            sys.exit(f'ghép lệch độ dài ({dur:.3f} → {d2:.3f} s): không thay, đoạn cũ giữ nguyên')
        import shutil  # noqa: PLC0415
        shutil.copy2(out, mp3)
    rz.save_json(meta_p, {'hash': h, 'text': text, 'original': orig, 'created': rz.now(),
                          'sentence_redo': {**{k: pl[k] for k in ('k', 'old', 'new', 'a', 'b')}, 'tempo': round(tempo, 4), 'ts': rz.now()}})
    (vdir / f'{seg_id}.words.json').unlink(missing_ok=True)
    align([mp3], vdir)
    with (ep / 'qa' / 'tts_ledger.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ts': rz.now(), 'segs': [seg_id], 'chars': len(pl['new']), 'sentence': True}, ensure_ascii=False) + '\n')
    rz.log(ep, f'giọng: thay câu {pl["k"] + 1} của {seg_id} ({pl["a"]:.2f}-{pl["b"]:.2f} s, nhanh {tempo:.3f}×, độ dài đoạn giữ '
               f'{dur:.2f} s): „{pl["old"][:80]}“ → „{pl["new"][:80]}“')
    print(f'{seg_id}: đã thay câu {pl["k"] + 1} ({pl["a"]:.2f}-{pl["b"]:.2f} s, nhanh {tempo:.3f}×); tiếp: voice.py {rz.code_of(ep)} '
          '--check-only → gemini_run.py --role qc-voice → timeline/mix_audio → render chương có đoạn này')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--redo', default='', help='id đoạn, cách nhau dấu phẩy: tạo lại dù cache còn')
    ap.add_argument('--redo-sentence', default='', help='id đoạn: chỉ tạo lại đúng câu đã sửa trong script.de.md, giữ độ dài đoạn')
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--audition', action='store_true', help='thử tên lạ trước khi tạo giọng cả tập (Neon High nghe mù)')
    ap.add_argument('--terms', default='', help='với --audition: chỉ thử các tên này (cách nhau dấu phẩy)')
    ap.add_argument('--skip-audition', default='', help='lý do bỏ qua bước thử tên (ghi log.md); chỉ khi thật cần')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    if not a.check_only:
        ok, why = sigs.state(ep, 'script')
        if not ok:
            sys.exit(f'cổng kịch bản (Neon High) chưa ĐẠT ở bản hiện tại ({why}): chưa được tạo giọng (tốn credit)')
    if a.audition:
        return audition(ep, a.terms)
    if a.redo_sentence:
        return redo_sentence(ep, a.redo_sentence)
    if not a.check_only and not a.redo and audition_required(ep):
        import names  # noqa: PLC0415
        if not (ep / 'qa' / 'lexicon-test' / 'terms.txt').exists() and not a.skip_audition:
            sys.exit('chưa có qa/lexicon-test/terms.txt: Opus ghi tên lạ của kịch bản (mỗi dòng một tên; để rỗng nếu không có), '
                     'rồi chạy voice.py --audition')
        left = names.pending(ep)
        if left and not a.skip_audition:
            sys.exit(f'còn {len(left)} tên chưa nghe đạt ({", ".join(left[:12])}): chạy voice.py {rz.code_of(ep)} --audition trước')
        if left:
            rz.log(ep, f'bỏ qua thử tên cho {", ".join(left)}: {a.skip_audition}')
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    v = rz.CFG['voice']
    lex = rz.load_lexicon()
    vdir = ep / 'voice'
    vdir.mkdir(exist_ok=True)
    redo = set(filter(None, a.redo.split(',')))
    if redo and not a.check_only:
        backup_before_redo(ep, vdir, redo)
    segs = [it for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg']
    if not a.check_only:
        est_new_chars = 0
        for s in segs:
            orig_e = rz.seg_text(s)
            text_e = rz.tts_text(orig_e, lex)
            h_e = rz.sha(text_e, {k: v.get(k) for k in ('voice_id', 'model', 'stability', 'similarity', 'style', 'speed')})
            mp3_e, meta_e = vdir / f"{s['id']}.mp3", vdir / f"{s['id']}.json"
            old_e = rz.load_json(meta_e, {})
            if s['id'] in redo or old_e.get('hash') != h_e or not mp3_e.exists():
                est_new_chars += len(text_e)
        if est_new_chars > 0:
            ok_tts, why_tts = check_tts_budget(est_new_chars)
            if not ok_tts:
                sys.exit(why_tts)
    made, chars = [], 0
    for s in segs:
        orig = rz.seg_text(s)
        text = rz.tts_text(orig, lex)
        h = rz.sha(text, {k: v.get(k) for k in ('voice_id', 'model', 'stability', 'similarity', 'style', 'speed')})
        mp3, meta = vdir / f"{s['id']}.mp3", vdir / f"{s['id']}.json"
        old = rz.load_json(meta, {})
        if not a.check_only and (s['id'] in redo or old.get('hash') != h or not mp3.exists()):
            # chèn/xóa đoạn văn làm đổi số thứ tự đoạn: đoạn không đổi chữ thì lấy lại giọng cũ, không gọi TTS
            twin = None if s['id'] in redo else next((m for m in vdir.glob('*.json') if not m.name.endswith('.words.json')
                                                      and m != meta and rz.load_json(m, {}).get('hash') == h
                                                      and m.with_suffix('.mp3').exists()), None)
            if twin is not None:
                import shutil  # noqa: PLC0415
                shutil.copy2(twin.with_suffix('.mp3'), mp3)
                w = twin.with_name(twin.stem + '.words.json')
                if w.exists():
                    shutil.copy2(w, vdir / f"{s['id']}.words.json")
                rz.save_json(meta, {**rz.load_json(twin, {}), 'copied_from': twin.stem})
                continue
            tts(text, mp3, v)
            chars += len(text)
            rz.save_json(meta, {'hash': h, 'text': text, 'original': orig, 'created': rz.now(),
                                **({'retried': old['retried']} if old.get('retried') and old.get('hash') == h else {})})
            (vdir / f"{s['id']}.words.json").unlink(missing_ok=True)
            made.append(s['id'])
    need = [vdir / f"{s['id']}.mp3" for s in segs
            if (vdir / f"{s['id']}.mp3").exists() and not (vdir / f"{s['id']}.words.json").exists()]
    if need:
        align(need, vdir)

    rows, all_sus, low = [], [], []
    tot_exp = tot_match = 0
    for s in segs:
        meta = rz.load_json(vdir / f"{s['id']}.json", {})
        wj = rz.load_json(vdir / f"{s['id']}.words.json")
        if not wj:
            rows.append(f"| {s['id']} | — | thiếu giọng hoặc mốc từ |")
            low.append(s['id'])
            continue
        ratio, sus = compare(meta.get('text', ''), meta.get('original', ''), wj['words'])
        n = len(words_of(meta.get('original') or meta.get('text', '')))
        tot_exp += n
        tot_match += ratio * n
        dur = rz.duration(vdir / f"{s['id']}.mp3")
        rows.append(f"| {s['id']} | {ratio:.1%} | {dur:.1f} s, {sum(1 for x in sus if x['crit'])} nghi nặng |")
        if ratio < 0.85:
            low.append(s['id'])
        all_sus += [dict(x, seg=s['id']) for x in sus]
        if rz.v3(ep):
            all_sus += [dict(x, seg=s['id']) for x in breaths(vdir / f"{s['id']}.mp3", wj['words'])]

    # đoạn dưới 85%: tạo lại 1 lần (TTS hỏng), lần thứ hai vẫn dưới thì để Neon High nghe và báo
    if low and not a.check_only and not a.redo:
        retry = [x for x in low if rz.load_json(vdir / f'{x}.json', {}).get('retried') is None]
        if retry:
            for x in retry:
                m = rz.load_json(vdir / f'{x}.json', {})
                m['retried'] = rz.now()
                rz.save_json(vdir / f'{x}.json', m)
            print(f'đoạn khớp dưới 85%, tạo lại 1 lần: {", ".join(retry)}')
            st0 = rz.status(ep)  # ghi credit đã dùng ở lượt này trước khi gọi lại
            c0 = st0.get('cost') or {}
            c0['tts_chars'] = int(c0.get('tts_chars') or 0) + chars
            rz.set_status(ep, cost=c0)
            sys.argv = [sys.argv[0], a.episode, '--redo', ','.join(retry)]
            return main()

    total = tot_match / max(tot_exp, 1)
    crit = [x for x in all_sus if x['crit']]
    out = ep / 'qa' / 'voice_check.md'
    out.write_text(
        '# Máy so giọng với kịch bản (bước 4a)\n\n'
        f'Khớp chữ toàn tập: **{total:.1%}** (ngưỡng {rz.CFG["voice"]["min_match"]:.0%}); '
        f'{len(crit)} chỗ nghi nặng (tên riêng, số, năm, mất câu); đoạn dưới 85%: {", ".join(low) or "không"}.\n'
        f'Đoạn vừa tạo: {", ".join(made) or "không"} ({chars} ký tự).\n\n'
        '## Danh sách nghi cho Neon High (nghe kỹ từng chỗ)\n| Đoạn | Giây trong đoạn | Loại | Kịch bản | Whisper nghe |\n|---|---|---|---|---|\n'
        + ''.join(f"| {x['seg']} | {x['t']} | {x['kind']}{' ‼' if x['crit'] else ''} | {x['script']} | {x['heard']} |\n" for x in all_sus)
        + '\n## Từng đoạn\n| Đoạn | Khớp | Ghi chú |\n|---|---|---|\n' + '\n'.join(rows) + '\n'
        '\nLưu ý: Whisper hay viết sai chính tả tên nước ngoài (vd Haise → Heise) dù máy đọc đúng; người nghe quyết định.\n',
        encoding='utf-8')
    st = rz.status(ep)
    cost = st.get('cost') or {}
    cost['tts_chars'] = int(cost.get('tts_chars') or 0) + chars
    # sổ lỗi E005 (sửa sau giao kho): --check-only không kéo step lùi về 4a khi tập đã đi xa hơn (vd trong-kho)
    keep_step = a.check_only and str(st.get('step') or '') not in ('', '4a-giong') and not str(st.get('step')).startswith(('2', '3'))
    rz.set_status(ep, cost=cost, voice_match=round(total, 4), **({} if keep_step else {'step': '4a-giong'}))
    if chars:  # sổ ký tự TTS đã gửi (status.py metrics cộng từ đây; sổ lỗi 60: bộ đếm cũ hụt khi giọng tạo ở phiên khác)
        with (ep / 'qa' / 'tts_ledger.jsonl').open('a', encoding='utf-8') as f:
            f.write(__import__('json').dumps({'ts': rz.now(), 'segs': made, 'chars': chars}, ensure_ascii=False) + '\n')
    verdict = 'ĐẠT' if total >= rz.CFG['voice']['min_match'] and not low else 'KHÔNG ĐẠT'
    rz.gate_log(ep, 'voice-machine', verdict, 'voice.py', out, score=round(total * 100, 1), note=f'{len(crit)} nghi nặng',
                in_sha=sigs.current(ep, 'voice-machine'))
    rz.log(ep, f'giọng: khớp {total:.1%}, {len(crit)} nghi nặng, tạo {len(made)} đoạn ({chars} ký tự)')
    print(f'{out}: khớp {total:.1%}, {len(crit)} nghi nặng, đoạn thấp: {low or "không"}')
    import prune  # noqa: PLC0415  luật cứng 13: dọn media bị loại cuối bước giọng
    prune.auto(ep, 'giong')


if __name__ == '__main__':
    main()
