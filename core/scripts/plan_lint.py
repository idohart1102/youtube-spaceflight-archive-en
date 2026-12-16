"""Lớp chặn 1: kiểm kế hoạch cảnh trước khi có hình (bộ máy bản 4 mục 4). Chạy sau timeline.py.

  .venv/bin/python core/scripts/plan_lint.py E001
Ghi qa/plan_lint.md và dòng cổng 'plan-lint'. LỖI chặn đường ống máy (prep_assets, render).
Kiểm: tỉ lệ tư liệu thật = video + ảnh/tài liệu gốc có chuyển động (luật 1; video thuần in riêng), ngân sách và mật độ thẻ (card-rules), nhãn (hiến pháp Điều 3 mục 3, 9), đoạn tư liệu dùng
hai lần (luật 1), trùng tư liệu tập khác trong kho (docs/footage-used.tsv), băng tử nạn (Điều 3 mục 5), giấy phép (luật 2),
thẻ trùng lời đọc, thẻ đè phụ đề tiếng gốc, vùng màn hình kết trống, độ dài cảnh, khối sa bàn, có nhạc.
Bộ máy bản 5 (máy bắt lỗi vặt trước người chấm, checks.py): cảnh dưới 1,5 giây là LỖI (trừ short_ok; từ E002 bản dựng lại
theo luật nhịp cảnh Sếp chốt 2026-12-06: cảnh dưới 1 s, chuỗi > 3 cảnh dưới 2 s trừ montage_ok, chuyển cảnh đầu giây 5-8), cảnh tư liệu dài trên
12 giây và ảnh tĩnh trên 10 giây là cảnh báo, mặt người bị khung Ken Burns cắt (gợi ý anchor), hai cảnh từ hai bản sao của cùng
một cuộn phim (dHash), thẻ đè tên chương. Ảnh và nguồn chưa có trên máy thì bỏ qua phần kiểm đó (ghi cảnh báo).
Nhãn kiểu phim tài liệu (Sếp chốt 2026-12-06, hiệu lực ngay, từ E002 bản dựng lại; label_checks): không nhãn giải thích loại hình
(Fernsehbild, Aufnahme, Animation…), không nhãn trên hình đứng thay, lời ở cảnh đứng thay không chỉ thẳng vào hình, dấu FALSCH / X đỏ
tối đa labels.stamp_max mỗi tập, nhãn Mono người/nơi/thời điểm chỉ ở lần đầu (không lặp).
Từ E003 (Sếp chốt 2026-12-06, config captions; caption_checks, doc_look_checks M1b): chú thích hình khó hiểu một dòng ngắn, không ở hook
8 s đầu, cách nhau từ 10 s, tối đa 3 trong mỗi phút, hình đứng thay chỉ mô tả đúng cái trong hình; người nói không rõ tên ghi
"Vai trò, nguồn · năm".
"""
import argparse
import copy
import csv
import math
import re
import subprocess
import sys
from pathlib import Path

import rz
import sigs


def overlap(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


CREDIT_PREFIX = re.compile(r'^\s*(foto|bild|quelle|quellen|video|archiv|credit|courtesy|mit freundlicher genehmigung|aufnahme|'
                           r'simulation|rekonstruktion|grafik|animation)\s*:', re.I)
CREDIT_ANY = re.compile(r'©|\(c\)|\bcc[ -]?by\b|\bcc0\b|public domain|gemeinfrei|\blizenz\b|wikimedia|archive\.org|9router|'
                        r'gpt-image|\bcourtesy\b|\bcredit\b', re.I)
# Sếp chốt 2026-12-06: thẻ chương chỉ ghi tên chương (kiểu phim tài liệu), không "Kapitel" và không số chương.
CH_NUM = re.compile(r'^\s*((kapitel|chapter)\b|(teil|akt)\s+(\d+|[ivx]{1,4})\b|\d{1,2}\s*[.:)\u2013\u2014-]\s|[ivx]{1,4}\s*[.:)]\s)', re.I)
PHOTO_ID = re.compile(r'\b(AS\d\d-\d+-\d+|S\d\d-\d{4,}|KSC-\d|JSC\d|EC\d\d-\d+|GPN-\d|NARA \d)', re.I)


def credit_problem(text: str) -> str | None:
    """Chữ trên hình mang dạng credit/nguồn/giấy phép (luật cứng 14, từ E003). Tên tổ chức đứng giữa câu (ví dụ
    "NASA-Pressekonferenz, 1968") vẫn hợp lệ; chỉ lỗi khi có tiền tố credit, chuỗi giấy phép, mã ảnh lưu trữ, hoặc cả dòng là tên tổ chức."""
    t = (text or '').strip()
    if not t:
        return None
    orgs = [o.lower() for o in rz.CFG.get('v3', {}).get('credit_orgs', [])]
    if CREDIT_PREFIX.search(t):
        return 'tiền tố kiểu credit/nguồn ("Foto:", "Quelle:", "Simulation:"…)'
    if CREDIT_ANY.search(t):
        return 'chuỗi giấy phép/credit/kho'
    if PHOTO_ID.search(t):
        return 'mã ảnh lưu trữ'
    core = re.sub(r'[\s,;/·|–-]+', ' ', t).strip().lower()
    if core in orgs or all(w in orgs for w in [x.strip() for x in re.split(r'[/,;|]', t.lower()) if x.strip()]):
        return 'dòng chỉ gồm tên tổ chức'
    return None


# Sếp chốt 2026-12-06 (hiệu lực ngay, config labels): nhãn trên hình kiểu phim tài liệu.
# (2) nhãn không giải thích loại hình: danh từ chỉ loại hình đứng cuối từ ghép (Fernsehbild, Testbild, Luftaufnahme, Satellitenfoto,
# Trickkarte, NASA-Visualisierung…). "Ausbildung" không dính vì đuôi là "-bildung"; "Unterzeichnung" (lễ ký) được loại trừ.
TYPE_WORD = re.compile(r'\w*(bild|bilder|aufnahmen?|fotos?|(?<!unter)zeichnung(en)?|animation(en)?|visualisierung(en)?|simulation(en)?|'
                       r'rekonstruktion(en)?|grafik(en)?|illustration(en)?|trickkarten?|trickfilm|modell|nachbau|attrappe|'
                       r'filmausschnitt|archivmaterial|szene)\b', re.I)
# lời ở cảnh đứng thay chỉ thẳng vào hình ("hier sehen wir", "dieses Foto", "zu sehen ist") = khẳng định hình là chính sự kiện
DEICTIC = re.compile(r'\b(hier|da|jetzt)\s+(sieht man|sehen (wir|sie)|ist zu sehen|sind zu sehen)\b|\bzu sehen (ist|sind)\b|'
                     r'\b(dies(es|e|er|en)?|auf (diesem|dem|diesen))\s+(bild(ern)?|fotos?|aufnahmen?|videos?|film(en)?|filmaufnahmen?)\b|'
                     r'\bwas (sie|wir) (hier |da )?sehen\b|\b(sehen|seht) sie (hier|da)\b', re.I)
# (3) dấu đóng kiểu FALSCH / X đỏ
STAMP = re.compile(r'^\W*(falsch|nein|gescheitert|abgesagt|gestrichen|ungültig|✗|✕|×|❌|x)\W*$', re.I)
STAMP_IN = re.compile(r'\bFALSCH\b|[✗✕❌]')
# (4) nhãn Mono: chủ thể (đoạn trước dấu phẩy đầu) đã có ở nhãn trước thì là lặp. Bỏ từ chung chung và chữ chỉ ngày tháng.
LABEL_STOP = set('der die das den dem des und von vom aus an am im in bei auf über unter zu zur zum vor nach mit ohne für '
                 'bord the of and start starts landung bergung training crew besatzung foto bild aufnahme'.split())
MONTHS = set('januar februar märz april mai juni juli august september oktober november dezember jan feb mär apr jun jul aug sep '
             'sept okt nov dez frühjahr sommer herbst winter anfang mitte ende'.split())


def label_keys(text: str) -> set:
    """Khóa chủ thể của một nhãn Mono: tên riêng/vật/nơi, gộp tên + số ("Apollo 8", "Transit 4B") để Apollo 7 khác Apollo 8."""
    subj = (text or '').split(',')[0]
    toks = re.findall(r'[A-Za-zÄÖÜäöüß]+|\d+[A-Za-z]?', subj.replace('-', ' '))
    keys, i = set(), 0
    while i < len(toks):
        t = toks[i].lower()
        if t.isalpha() and i + 1 < len(toks) and toks[i + 1][0].isdigit() and len(toks[i + 1]) <= 3:
            keys.add(f'{t} {toks[i + 1].lower()}')
            i += 2
            continue
        if t.isalpha() and len(t) >= 3 and t not in LABEL_STOP and t not in MONTHS:
            keys.add(t)
        i += 1
    return keys


def label_checks(epi, tl, ctx, plan, content_end, E, W, l3=False):
    """Nhãn trên hình kiểu phim tài liệu (Sếp chốt 2026-12-06, hiệu lực ngay, config labels; từ E002 bản dựng lại).
    l3 (từ E003, rz.labels3): hình đứng thay được mang chú thích mô tả đúng cái trong hình, caption_checks kiểm thay mục (2b)."""
    L = rz.CFG.get('labels', {})
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    stand = lambda s: (ctx.get(s['id']) or {}).get('stand_in') or plan.get(s['id'], {}).get('stand_in')  # noqa: E731
    mono = [(s['start'], s['id'], s['caption']) for s in scenes if s.get('caption')] + \
        [(c['at'], 'thẻ nơi chốn', c['text']) for c in epi['cards'] if c.get('kind') == 'place']
    # (2a) nhãn giải thích loại hình
    for _, where, t in mono:
        m = TYPE_WORD.search(t)
        if m:
            E.append(f'{where}: nhãn "{t}" có chữ giải thích loại hình ("{m.group(0)}"): chỉ ghi người/nơi/thời điểm, '
                     'không ghi Fernsehbild, Aufnahme, Animation… (Sếp chốt 2026-12-06)')
    # (2b) không nhãn trên hình đứng thay (nhãn gắn tên vật/sứ mệnh/năm khác lên hình là lộ hình thay, kiểu kênh khuôn mẫu)
    for s in scenes:
        if s.get('caption') and stand(s) and not l3:
            E.append(f"{s['id']}: hình đứng thay (stand_in) mang nhãn \"{s['caption']}\": bỏ nhãn; hình đứng thay không nhãn nào "
                     "(Sếp chốt 2026-12-06)")
    # (2c) lời ở cảnh đứng thay không chỉ thẳng vào hình
    words = sorted((w for sg in tl.get('segs', {}).values() for w in sg.get('words', [])), key=lambda w: w['s'])
    for s in scenes:
        if not stand(s):
            continue
        said = ' '.join(w['w'] for w in words if s['start'] - 0.3 <= w['s'] < s['end'])
        m = DEICTIC.search(said)
        if m:
            E.append(f"{s['id']}: hình đứng thay nhưng lời chỉ thẳng vào hình (\"{m.group(0)}\"): đổi hình đúng, hoặc lời không khẳng "
                     "hình là chính sự kiện (luật cứng 3, Sếp chốt 2026-12-06)")
    # (3) dấu FALSCH / X đỏ: dùng rất ít
    stamps = [f"{s['id']} (X sa bàn)" for s in scenes for m in (s.get('sabaan') or {}).get('marks', []) if m.get('type') == 'cross']
    stamps += [f"{s['id']} (\"{it.get('text')}\")" for s in scenes for it in (s.get('illus') or {}).get('items', [])
               if it.get('tag') == 'text' and (STAMP.match(it.get('text') or '') or STAMP_IN.search(it.get('text') or ''))]
    stamps += [f'thẻ "{c["text"]}"' for c in epi['cards'] if STAMP_IN.search(f"{c.get('text', '')} {c.get('sub', '')}")]
    mx = int(L.get('stamp_max', 1))
    if len(stamps) > mx:
        E.append(f'{len(stamps)} dấu kiểu FALSCH / X đỏ ({", ".join(stamps[:6])}): tối đa {mx} mỗi tập, để cho cú lật lớn nhất '
                 '(Sếp chốt 2026-12-06)')
    # (4) nhãn Mono chỉ ở lần đầu người/nơi/vật xuất hiện, không lặp
    seen_txt, seen_key = {}, {}
    for _, where, t in sorted(mono, key=lambda x: x[0]):
        norm = re.sub(r'\s+', ' ', t.strip().lower())
        if norm in seen_txt:
            E.append(f'{where}: nhãn "{t}" lặp lại (đã có ở {seen_txt[norm]}): nhãn người/nơi/thời điểm chỉ ở lần đầu (Sếp chốt 2026-12-06)')
            continue
        seen_txt[norm] = where
        rep = sorted(k for k in label_keys(t) if k in seen_key)
        if rep:
            E.append(f'{where}: nhãn "{t}" nhắc lại "{rep[0]}" (đã gắn nhãn ở {seen_key[rep[0]]}): nhãn người/nơi chỉ ở lần đầu xuất '
                     'hiện (Sếp chốt 2026-12-06)')
        for k in label_keys(t):
            seen_key.setdefault(k, where)


ANON_WHO = re.compile(r'sprecher|erzähler|kommentar|des films|narrator', re.I)
ROLE_WHO = re.compile(r'^\s*(sprecher(in)?|erzähler(in)?|kommentator(in)?|kommentar|reporter(in)?|moderator(in)?|korrespondent(in)?|'
                      r'ansager(in)?|stimme|narrator|off-sprecher(in)?)\b', re.I)  # giống timeline.ROLE_WHO
# "Vai trò, nguồn · năm" (Sếp chốt 2026-12-06, từ E003): "Sprecher, US-Militärfilm · 1962", "Reporter, CBS · 20. Juli 1969"
ROLE_FMT = re.compile(r'^[^,·]+,\s*[^,·]+?\s+·\s+.*\b(1[89]\d\d|20\d\d)$')


def role_who_ok(who) -> bool:
    w = str(who or '').strip()
    return bool(ROLE_WHO.search(w) and ROLE_FMT.match(w))


def key_oton_checks(edl, oton, E, roles=False):
    """Lời trích then chốt (Sếp chốt 2026-12-06): edl.json otons.<id>.speaker: true hiện lại tên người nói + ngày; tối đa
    doc_look.key_oton_max mỗi tập, id phải có trong oton.yaml, người nói phải có tên (không phải người đọc vô danh)."""
    keys = [k for k, v in (edl.get('otons') or {}).items() if (v or {}).get('speaker')]
    mx = int((rz.CFG.get('doc_look') or {}).get('key_oton_max', 3))
    if len(keys) > mx:
        E.append(f'{len(keys)} lời trích then chốt (edl.json otons.*.speaker: {", ".join(keys)}), tối đa {mx} mỗi tập: chỉ đỉnh, cú lật '
                 '(Sếp chốt 2026-12-06)')
    for k in keys:
        o = (oton or {}).get(k)
        if o is None:
            E.append(f'edl.json otons.{k}.speaker: không có {k} trong oton.yaml')
        elif not str(o.get('who') or '').strip() or (ANON_WHO.search(str(o.get('who'))) and not (roles and role_who_ok(o.get('who')))):
            E.append(f'edl.json otons.{k}.speaker: tiếng gốc {k} không có người nói có tên, không hiện tên được')


def doc_look_checks(epi, ctx, plan, oton, content_end, E, W, roles=False):
    """Hình kiểu phim tài liệu (rà "khuôn mẫu / kênh AI" trên E002, Fable 5.2 vòng 1 SỬA, config doc_look; từ doc_look.from).
    roles (từ E003, rz.labels3; Sếp chốt 2026-12-06): người nói không rõ tên ghi vai trò + nguồn + năm thay vì để trống (M1b)."""
    K = rz.CFG['doc_look']
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    # M1: tên người nói ngắn, không tên phim; người đọc lời phim vô danh để trống (bộ dựng cũng ẩn)
    # M1b (từ E003): người vô danh ghi "Vai trò, nguồn · năm", ví dụ "Sprecher, US-Militärfilm · 1962" (không tên phim trong ngoặc)
    for k, o in (oton or {}).items():
        w = str(o.get('who') or '').strip()
        if roles:
            rmax = int(rz.CFG['captions'].get('role_who_max', 44))
            if not w:
                E.append(f'{k}: tiếng gốc không ghi người nói: người không rõ tên ghi vai trò + nguồn + năm, ví dụ '
                         '"Sprecher, US-Militärfilm · 1962" (Sếp chốt 2026-12-06, M1b)')
                continue
            if ROLE_WHO.search(w) or ANON_WHO.search(w):
                if not role_who_ok(w) or re.search(r'„|"|“|”', w) or len(w) > rmax:
                    E.append(f'{k}: người nói vô danh "{w}": ghi đúng "Vai trò, nguồn · năm" ≤ {rmax} ký tự, không tên phim trong ngoặc, '
                             'ví dụ "Sprecher, US-Militärfilm · 1962" (Sếp chốt 2026-12-06, M1b)')
                elif credit_problem(w):
                    E.append(f'{k}: người nói "{w}" mang dạng credit ({credit_problem(w)}) (luật cứng 14, M1b)')
                continue
        if not w or ANON_WHO.search(w) and not re.search(r'„|"|film', w, re.I):
            continue
        if re.search(r'des films|film\b|„|"|“', w, re.I) or len(w) > K['who_max']:
            E.append(f'{k}: tên người nói "{w}" dài/kiểu credit: chỉ "Tên · năm" ≤ {K["who_max"]} ký tự, không tên phim; người đọc lời '
                     'phim vô danh để trống (rà khuôn mẫu M1)')
    # M3: khối tiếng gốc của người có tên mở bằng hình người đó
    for i, o in enumerate(epi['otons']):
        w = (o.get('who') or '').strip()
        if not w or ANON_WHO.search(w):
            continue
        src = [k for k, x in (oton or {}).items() if x.get('sub') == o['sub']]
        if src and (oton[src[0]].get('speaker_absent') or '').strip():
            continue
        t0, t1 = o['start'], o['start'] + min(K['speaker_open'], o['dur'])
        ok = any(plan.get(s['id'], {}).get('speaker_shot') for s in scenes if s['start'] < t1 and s['end'] > t0)
        if not ok:
            E.append(f'tiếng gốc "{w}" lúc {t0:.1f} s: {K["speaker_open"]:.0f} giây đầu không có hình người nói (khai speaker_shot: true cho '
                     'cảnh người đó, hoặc speaker_absent: "<lý do>" trong oton.yaml) (rà khuôn mẫu M3)')
    # M4: push chỉ cảnh dài, tối đa 1/5 clip
    clips = [s for s in scenes if s['kind'] == 'clip']
    pushed = [s for s in clips if s.get('push')]
    for s in pushed:
        if s['end'] - s['start'] < K['push_min'] - 0.01:
            E.append(f"{s['id']}: push trên cảnh {s['end'] - s['start']:.1f} s (chỉ cảnh từ {K['push_min']:.0f} s) (rà khuôn mẫu M4)")
    if clips and len(pushed) / len(clips) > K['push_share_max']:
        E.append(f'{len(pushed)}/{len(clips)} clip có push (tối đa {K["push_share_max"]:.0%}): tư liệu chạy thẳng (rà khuôn mẫu M4)')
    # M7: tài liệu phải đẩy vào dòng được kể, ít cảnh tài liệu mỗi chương
    per_ch = {}
    for s in scenes:
        if s['kind'] != 'doc':
            continue
        per_ch.setdefault(s['ch'], []).append(s['id'])
        f = s.get('focus')
        if not f or f.get('scale', 1) < K['doc_focus_scale'] or f['at'] - s['start'] > K['doc_focus_within'] + 0.01:
            E.append(f"{s['id']}: cảnh tài liệu phải có focus phóng ≥ {K['doc_focus_scale']} bắt đầu trong {K['doc_focus_within']} s đầu "
                     '(đẩy vào dòng được kể; tờ nhỏ giữa nền đen là hình chết) (rà khuôn mẫu M7)')
    for ch, ids in per_ch.items():
        if len(ids) > K['doc_per_chapter_max']:
            E.append(f'{ch}: {len(ids)} cảnh tài liệu ({", ".join(ids)}), tối đa {K["doc_per_chapter_max"]} mỗi chương (rà khuôn mẫu M7)')
    # M9: một nguồn đứng thay không lấn tập
    clip_t = sum(min(s['end'], content_end) - s['start'] for s in clips) or 1
    by_src, run, prev = {}, 0, None
    for s in clips:
        c = ctx.get(s['id']) or {}
        st = c.get('stand_in') or plan.get(s['id'], {}).get('stand_in')
        src = c.get('src')
        if st and src:
            by_src[src] = by_src.get(src, 0) + min(s['end'], content_end) - s['start']
            run = run + 1 if prev == src else 1
            prev = src
            if run == K['stand_in_run_max'] + 1:
                E.append(f"{s['id']}: hơn {K['stand_in_run_max']} cảnh đứng thay liền nhau cùng nguồn {src} (rà khuôn mẫu M9)")
        else:
            run, prev = 0, None
    for src, t in by_src.items():
        if t / clip_t > K['stand_in_src_max']:
            E.append(f'nguồn {src} đứng thay {t / clip_t:.0%} thời lượng tư liệu (tối đa {K["stand_in_src_max"]:.0%} mỗi nguồn; E002 lặp '
                     'một hoạt hình ~30 cảnh) (rà khuôn mẫu M9)')
    # M6: nhãn trên cảnh mở chương bị bộ dựng ẩn khi tên chương còn hiện
    for c in epi['chapters']:
        t1 = c['start'] + c.get('titleDur', 3.2) + 0.3
        for s in scenes:
            if s.get('caption') and s['start'] < t1 and s['end'] > c['start'] and s['end'] - t1 < 2.0:
                W.append(f"{s['id']}: nhãn \"{s['caption']}\" trùng tên chương {c['id']}: bộ dựng ẩn nhãn tới khi tên chương tắt, còn "
                         f"{max(0.0, s['end'] - t1):.1f} s; dời nhãn sang cảnh sau (rà khuôn mẫu M6)")


SLIDE = re.compile(r'\n|^\s*([•▪►▶→✓✔·*–—-]|\d+[.)])\s|[A-Za-zÄÖÜäöüß)]:\s|\||[✓✔►▶→]')
YEAR = re.compile(r'\b(1[89]\d\d|20\d\d)\b')


def caption_checks(epi, ctx, plan, foot, content_end, E, W):
    """Chú thích hình khó hiểu kiểu phim tài liệu (Sếp chốt 2026-12-06, áp từ E003; config captions; card-rules mục 6.7).
    Trường caption trên cảnh edl.json: một dòng ngắn mô tả hình (cái gì, ở đâu, khi nào), góc dưới trái, hiện captions.show giây
    đầu cảnh. Kiểm: độ dài, kiểu slide, cảnh đủ dài, không ở hook, khoảng cách, mật độ, hình đứng thay không ngụ ý chính sự kiện.
    Cần hay không và đúng sự thật: người chấm (qc-chapter, qc-final) soi."""
    K = rz.CFG['captions']
    caps = sorted(((s['start'], s) for s in epi['scenes'] if s.get('caption') and s['start'] < content_end), key=lambda x: x[0])
    for t, s in caps:
        c = s['caption'].strip()
        words = [w for w in re.findall(r"[^\s,·/]+", c) if not re.fullmatch(r'[\d.:–-]+', w)]
        if len(words) > K['words_max'] or len(c) > K['chars_max']:
            E.append(f"{s['id']}: chú thích \"{c}\" dài ({len(words)} chữ, {len(c)} ký tự): một dòng ngắn tối đa {K['words_max']} chữ "
                     f"(không tính năm/số), {K['chars_max']} ký tự (Sếp chốt 2026-12-06)")
        if SLIDE.search(c):
            E.append(f"{s['id']}: chú thích \"{c}\" kiểu slide (xuống dòng, gạch đầu dòng, dấu hai chấm hay tiêu đề): chỉ một dòng mô tả "
                     'hình, kiểu phim tài liệu (Sếp chốt 2026-12-06)')
        if s['end'] - s['start'] < K['scene_min'] - 0.01:
            E.append(f"{s['id']}: chú thích trên cảnh {s['end'] - s['start']:.1f} s (cần từ {K['scene_min']} s để kịp đọc) (Sếp chốt 2026-12-06)")
        if t < K['hook_free'] - 0.01:
            E.append(f"{s['id']}: chú thích lúc {t:.1f} s, trong hook {K['hook_free']:.0f} s đầu: để hình mở tự nói (Sếp chốt 2026-12-06)")
        # hình đứng thay: chú thích chỉ mô tả đúng cái trong hình, năm (nếu ghi) phải là năm thật của tư liệu
        st = (ctx.get(s['id']) or {}).get('stand_in') or plan.get(s['id'], {}).get('stand_in')
        if st:
            src = (foot or {}).get((ctx.get(s['id']) or {}).get('src') or '') or {}
            yrs = YEAR.findall(c)
            ev = (ctx.get(s['id']) or {}).get('year') or plan.get(s['id'], {}).get('year')
            if yrs and src.get('year') and any(int(y) != int(src['year']) for y in yrs):
                E.append(f"{s['id']}: hình đứng thay (tư liệu năm {src['year']}) nhưng chú thích \"{c}\" ghi năm {', '.join(yrs)}: chú thích "
                         'chỉ mô tả đúng cái trong hình, không ngụ ý đó là chính sự kiện (Sếp chốt 2026-12-06)')
            elif yrs and ev and not src.get('year') and any(int(y) == int(ev) for y in yrs):
                W.append(f"{s['id']}: hình đứng thay, chú thích \"{c}\" ghi năm sự kiện {ev} mà nguồn không khai năm: kiểm lại")
            else:
                W.append(f"{s['id']}: hình đứng thay mang chú thích \"{c}\" (stand_in: {st}): người chấm soi chú thích chỉ mô tả cái trong hình")
    for (t0, a), (t1, b) in zip(caps, caps[1:]):
        if t1 - t0 < K['gap_min'] - 0.01:
            E.append(f"{b['id']}: chú thích cách chú thích trước ({a['id']}) {t1 - t0:.1f} s (tối thiểu {K['gap_min']:.0f} s) (Sếp chốt 2026-12-06)")
    win, mx = float(K.get('window', 60)), int(K['per_min'])
    for i, (t0, a) in enumerate(caps):
        inwin = [b for t1, b in caps[i:] if t1 - t0 < win - 0.01]
        if len(inwin) > mx:
            E.append(f"{len(inwin)} chú thích trong {win:.0f} s từ {t0:.0f} s ({', '.join(b['id'] for b in inwin)}): tối đa {mx} mỗi phút; "
                     'chỉ chú thích hình người xem khó tự hiểu (Sếp chốt 2026-12-06)')
            break


AI_WORD = re.compile(r'\b(KI|AI|künstlich\w*|generiert\w*|synthetisch\w*)\b')
NUMS = re.compile(r'\d+(?:[.,:]\d+)*')
IC_TYPES = {'person': 'thẻ nhân vật', 'time': 'thẻ mốc thời gian/địa điểm', 'craft': 'thẻ tàu/thiết bị'}


_THOUS = re.compile(r'\d{1,3}(?:[.,\u00a0\u202f ]\d{3})+(?!\d)')


def _in_facts(tok: str, facts: str) -> bool:
    """tok có trong facts.md. Chuẩn hóa (MrBeast quyết 2026-12-08, audit mục 8): dấu nghìn ("400.000" = "400 000" = "400,000")
    và mốc giờ cắt ngắn ("20:17" khớp "20:17:40")."""
    if re.search(r'(?<![\w.,:])' + re.escape(tok) + r'(?![\w]|[.,:]\d)', facts):
        return True
    if ':' in tok and re.search(r'(?<![\w.,:])' + re.escape(tok) + r':\d{2}(?!\d)', facts):
        return True
    if _THOUS.fullmatch(tok):
        d = re.sub(r'\D', '', tok)
        return any(re.sub(r'\D', '', m) == d for m in _THOUS.findall(facts))
    return False


IC_KEYS = {'type', 'text', 'at', 'dur'}


def drawn_text_facts(epi, facts, E, W, strict):
    """Số trên chữ vẽ trong minh họa / sa bàn (illus.items, sabaan.items tag text/label) phải có trong facts.md, như thẻ thông tin
    (chạy thử E990: tờ giấy mã báo động vẽ "1201" mà facts.md không có, chỉ Neon High bắt ở vòng chương). strict: E006 trở đi chặn."""
    for sc in epi['scenes']:
        for key in ('illus', 'sabaan'):
            for it in ((sc.get(key) or {}).get('items') or []):
                txt = str(it.get('text') or it.get('label') or '') if isinstance(it, dict) else ''
                miss = [x for x in dict.fromkeys(NUMS.findall(txt)) if not _in_facts(x, facts)]
                ok = str(it.get('num_ok') or '').strip() if isinstance(it, dict) else ''
                if miss and len(ok) >= 8:  # lối khai có lý do: tỉ lệ, đếm ngược, vạch thang đo (MrBeast quyết 2026-12-08)
                    W.append(f'{sc["id"]}: chữ "{txt[:40]}" có {", ".join(miss)} ngoài facts.md, khai num_ok: {ok}')
                elif miss:
                    (E if strict else W).append(f'{sc["id"]}: chữ "{txt[:40]}" trên hình có {", ".join(miss)} không có trong facts.md: '
                                                'mọi con số trên hình phải qua cổng kiểm sự thật (thêm dòng facts có nguồn, bỏ số, hoặc số không phải '
                                                'dữ kiện như tỉ lệ 1:1, đếm ngược T-10, vạch thang đo thì khai "num_ok": "<lý do>" trên phần tử)')


def infocard_decl_checks(plan, epi, on, E):
    """Thẻ / thanh khai trong edl.json mà bộ dựng không vẽ (Fable 5.2 vòng 1): khai ở tập trước E006, infocard không phải dict hay
    có khóa lạ, chapter_bars cho chương không có (kể cả chương 0 mở đầu, không có thanh) thì báo lỗi thay vì bỏ im lặng."""
    ics = [(s.get('id'), s['infocard']) for s in plan.get('scenes', []) if 'infocard' in s]
    bars = plan.get('chapter_bars') or {}
    if not on:
        if ics or bars:
            E.append('edl.json khai infocard / chapter_bars nhưng tập này trước E006: bộ dựng không vẽ (card-rules mục 7 áp từ E006)')
        return
    for sid, ic in ics:
        if not isinstance(ic, dict):
            E.append(f'{sid}: infocard phải là {{"type", "text", "at"?, "dur"?}}, không phải {type(ic).__name__}')
        elif set(ic) - IC_KEYS:
            E.append(f'{sid}: infocard có khóa lạ {sorted(set(ic) - IC_KEYS)} (chỉ type, text, at, dur): bộ dựng bỏ qua')
    drawn = {c['id'] for c in epi.get('chapters', [])}
    for k in bars:
        if k not in drawn:
            E.append(f'edl.json chapter_bars.{k}: không có chương {k} được vẽ (chương 0 mở đầu không có thanh): bỏ hoặc sửa mã chương')


def infocard_checks(epi, content_end, facts, E, W):
    """Thẻ thông tin và thanh dòng thời gian chương (Sếp chốt 2026-12-07, phương án A+B, áp từ E006; config infocards; card-rules mục 7).
    Kiểm: loại thẻ và dạng chữ, ≤ 10 chữ, chữ loại hình/AI/credit, hiện 3-4 s gọn trong cảnh, không chồng chú thích/tên chương/thẻ khác,
    trần 4 lớp chữ mỗi 60 s (thẻ + chú thích), thẻ trong 8 s đầu không đè hình mở, thẻ nhân vật không cùng lúc tên người nói dưới phụ
    đề tiếng gốc, thẻ trùng chữ, số/tên trên thẻ và thanh có trong facts.md; mỗi chương từ chương 1 có thanh dòng thời gian.
    Đúng sự thật theo bản nguồn mới nhất và có cần không: người chấm (qc-chapter, qc-final) soi."""
    K, KC = rz.CFG['infocards'], rz.CFG['captions']
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    first = scenes[0]['id'] if scenes else None
    layers, seen = [], {}
    for s in scenes:
        if s.get('caption'):
            layers.append((s['start'], s['start'] + float(KC.get('show', 3.5)), s['id'], 'chú thích'))
        ic = s.get('infocard')
        if not ic:
            continue
        sid, t, d, typ, txt = s['id'], float(ic['start']), float(ic['dur']), ic.get('type'), (ic.get('text') or '').strip()
        tag = f'{sid}: thẻ "{txt}"'
        if typ not in K['types']:
            E.append(f'{sid}: thẻ thông tin loại "{typ}" không hợp lệ (person, time, craft; card-rules mục 7)')
        if not txt:
            E.append(f'{sid}: thẻ thông tin rỗng')
            continue
        words = [w for w in re.findall(r"[^\s,·/]+", txt) if not re.fullmatch(r'[\d.:–-]+', w)]
        if len(words) > K['words_max'] or len(txt) > K['chars_max']:
            E.append(f'{tag} dài ({len(words)} chữ, {len(txt)} ký tự): tối đa {K["words_max"]} chữ, {K["chars_max"]} ký tự (Sếp chốt 2026-12-07)')
        if SLIDE.search(re.sub(r'^\s*\d{1,2}\.\s+(?=(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b)', '', txt)):  # „20. Juli 1969 …“ là ngày, không phải gạch số
            E.append(f'{tag} kiểu slide (xuống dòng, gạch đầu dòng, dấu hai chấm, "|"): một dòng ngăn bằng " · " (Sếp chốt 2026-12-07)')
        if '·' not in txt:
            E.append(f'{tag}: {IC_TYPES.get(typ, "thẻ")} ghi các phần ngăn bằng " · " theo mẫu Sếp (VD „Steve Bales · Flugdirektor-Assistent, 26“)')
        elif typ == 'person' and not re.search(r'\b\d{1,3}\s*$', txt):
            W.append(f'{tag}: thẻ nhân vật nên kết bằng tuổi lúc đó („…, 26“); không rõ tuổi thì ghi lý do trong log.md')
        if typ in ('time', 'craft') and not re.search(r'\d', txt):
            E.append(f'{tag}: {IC_TYPES[typ]} phải có ' + ('ngày/giờ' if typ == 'time' else '1 con số đáng nhớ') + ' (Sếp chốt 2026-12-07)')
        if TYPE_WORD.search(txt) or AI_WORD.search(txt):
            E.append(f'{tag} có chữ loại hình hoặc AI (Symbolbild, Fernsehbild, KI…): thẻ chỉ ghi người, mốc, vật (Sếp chốt 2026-12-07)')
        why = credit_problem(txt)
        if why:
            E.append(f'{tag} là {why}: không nguồn/credit trên hình (luật cứng 14)')
        d0, d1 = (rz.CFG['v59']['card_dur'] if epi.get('cards59') else (K['dur_min'], K['dur_max']))  # v5.9 từ E008: 3-6 s
        if not d0 - 0.01 <= d <= d1 + 0.01:
            E.append(f'{tag} hiện {d:.1f} s: thẻ hiện {d0:.0f}-{d1:.0f} s (' + ('v5.9, Sếp duyệt 2026-12-09; thẻ tự co theo cảnh: cảnh còn '
                     'dưới 3 s sau mốc thẻ thì dời thẻ sớm hơn hoặc đặt ở cảnh dài hơn)' if epi.get('cards59') else 'Sếp chốt 2026-12-07)'))
        if t < s['start'] - 0.01 or t + d > s['end'] + 0.01:
            E.append(f'{tag} lúc {t:.1f}-{t + d:.1f} s tràn ngoài cảnh ({s["start"]:.1f}-{s["end"]:.1f} s): thẻ nằm gọn trong cảnh của chủ thể')
        if s.get('caption'):
            E.append(f'{sid}: cảnh có cả chú thích và thẻ thông tin: cùng góc dưới trái, chỉ một lớp chữ mỗi cảnh (Sếp chốt 2026-12-08)')
        if sid == first:
            E.append(f'{tag} trên cảnh mở: cảnh mở sạch, không che hình ấn tượng nhất; thẻ trong hook đặt ở cảnh sau lần chuyển cảnh '
                     'đầu (giây 5-8) (Sếp chốt 2026-12-08; card-rules 7.3)')
        elif t < K.get('hook_from', 5.0) - 0.01:
            E.append(f'{tag} bắt đầu lúc {t:.1f} s: thẻ trong 8 giây đầu chỉ từ giây {K.get("hook_from", 5.0):.0f} (Sếp chốt 2026-12-08; card-rules 7.3)')
        for c in epi['chapters']:
            if overlap(t, t + d, c['start'], c['start'] + float(c.get('titleDur', 3.2)) + 0.3):
                E.append(f'{tag} chồng tên chương "{c["title"]}": dời thẻ ra sau tên chương')
        if typ == 'person':
            for o in epi['otons']:
                if overlap(t, t + d, o['start'], o['start'] + o['dur']) and o.get('showWho') and (o.get('who') or '').strip():
                    E.append(f'{tag} cùng lúc tên người nói dưới phụ đề tiếng gốc ("{o["who"]}"): không thêm thẻ nhân vật lúc đó (Sếp chốt 2026-12-07)')
                    break
        if any(overlap(t, t + d, o['start'], o['start'] + o['dur']) for o in epi['otons']):
            W.append(f'{tag} hiện cùng phụ đề tiếng gốc: bộ dựng đưa thẻ lên góc trên trái, không đè phụ đề; xem ảnh 480p')
        k = re.sub(r'\s+', ' ', txt.lower())
        if k in seen:
            E.append(f'{tag} lặp đúng thẻ ở {seen[k]}: thẻ chỉ khi mang thông tin mới; mốc then chốt chỉ 1 lần (Sếp chốt 2026-12-07)')
        seen.setdefault(k, sid)
        miss = [x for x in dict.fromkeys(NUMS.findall(txt)) if not _in_facts(x, facts)]
        if typ in ('person', 'craft'):
            name = txt.split('·')[0].strip()
            if name and name.lower() not in facts.lower():
                miss.insert(0, name)
        if miss:
            E.append(f'{tag}: {", ".join(miss)} không có trong facts.md: mọi tên, ngày, con số trên thẻ phải qua cổng kiểm sự thật (Sếp chốt 2026-12-07)')
        layers.append((t, t + d, sid, 'thẻ'))
    layers.sort()
    win_layers = sorted(layers + ([(float(x['hero']['start']), float(x['hero']['start']) + float(x['hero']['dur']), x['id'], 'thẻ Cấp 1')
                                   for x in scenes if x.get('hero')] if epi.get('cards59') else []))  # v5.9: Cấp 1 tính 1 lớp
    for (a0, a1, ia, ka), (b0, b1, ib, kb) in zip(layers, layers[1:]):
        if b0 < a1 + float(K['gap']) - 0.01:
            E.append(f'{ib}: {kb} lúc {b0:.1f} s chồng {ka} của {ia} (hiện tới {a1:.1f} s): hai lớp chữ góc dưới trái cách nhau từ {K["gap"]} s')
    win, mx = float(K['window']), int(K['layers_per_min'])
    for i, (t0, *_r) in enumerate(win_layers):
        inwin = [x for x in win_layers[i:] if x[0] - t0 < win - 0.01]
        if len(inwin) > mx:
            E.append(f'{len(inwin)} lớp chữ (thẻ thông tin + chú thích) trong {win:.0f} s từ {t0:.0f} s ({", ".join(x[2] for x in inwin)}): '
                     f'tối đa {mx} mỗi phút; thanh dòng thời gian chương không tính (Sếp chốt 2026-12-07)')
            break
    for c in epi['chapters']:
        if c['start'] >= content_end - 0.01 or c.get('num', 0) < int(K.get('bar_from_ch', 1)):
            continue
        b = c.get('bar')
        if not b:
            E.append(f'chương "{c["title"]}" ({c["id"]}) chưa có thanh dòng thời gian (edl.json chapter_bars.{c["id"]}: left, right; Sếp chốt 2026-12-07)')
            continue
        for side in ('left', 'right'):
            v = (b.get(side) or '').strip()
            if not v or len(v) > int(K['bar_chars_max']):
                E.append(f'{c["id"]}: thanh dòng thời gian "{side}" = "{v}" rỗng hoặc quá {K["bar_chars_max"]} ký tự (mốc gọn: "20:05 UTC", "1962")')
                continue
            if TYPE_WORD.search(v) or AI_WORD.search(v) or credit_problem(v):
                E.append(f'{c["id"]}: thanh dòng thời gian "{v}" có chữ loại hình/AI/credit')
            miss = [x for x in dict.fromkeys(NUMS.findall(v)) if not _in_facts(x, facts)]
            if miss:
                E.append(f'{c["id"]}: thanh dòng thời gian "{v}": {", ".join(miss)} không có trong facts.md (cổng kiểm sự thật)')

# ---------------------------------------------------------------------------------------------------------------------------
# Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09, áp từ E008, cờ rz.cards59 / episode.json cards59; card-rules mục 8,
# research/visual-v59-proto/proposal-qc.md). Hình học khớp bộ dựng components/V59.tsx, Callout.tsx (khung 1920x1080).
FW, FH = 1920, 1080
MONO_EM = 0.6       # bề rộng ký tự IBM Plex Mono theo em
COND_EM = 0.47      # Barlow Condensed in hoa ~0,45-0,5 em
LOGO_BOX = (1920 - 52 - 88 - 8, 44 - 8, 1920, 44 + 88 + 8)   # skins.ts logo: size 88, right 52, top 44 (nới 8 px)
V59_KEYS = {'hero', 'callouts', 'brackets', 'keepout'}


def _v59():
    return rz.CFG.get('v59') or {}


def callout_box(c):
    """Hộp nhãn của Callout.tsx: Mono 32 in hoa (giãn 2,5) + dòng phụ Mono 24, đệm 18/10, vạch nhấn 3 px."""
    head = len(str(c.get('text', ''))) * (MONO_EM * 32 + 2.5)
    sub = len(str(c.get('sub') or '')) * (MONO_EM * 24 + 0.6)
    w = 18 * 2 + max(head, sub) + 3
    h = 32 * 1.1 + 20 + (24 * 1.3 + 4 if c.get('sub') else 0)
    x0 = c['lx'] if c['lx'] >= c['ex'] else c['lx'] - w
    return (x0, c['ey'] - h / 2, x0 + w, c['ey'] + h / 2)


def card2_box(text, top=False):
    """Thẻ Cấp 2 (InfoCard2): Mono 38, đệm 10/84/10/22, mép trái 42 px, đáy 104 px (có phụ đề tiếng gốc: trên trái 60 px)."""
    w = 22 + 84 + len(text or '') * (MONO_EM * 38 + 0.3)
    h = 38 * 1.2 + 20
    return (42, 60, 42 + w, 60 + h) if top else (42, FH - 104 - h, 42 + w, FH - 104)


def hero_box(h):
    """Thẻ Cấp 1 (HeroCard): vạch 4 px + khe 26, dòng trên Mono 30, dòng chính Barlow Condensed 104, dòng phụ Plex Sans 36."""
    kw = len(h.get('kicker', '')) * (MONO_EM * 30 + 3)
    hw = len(h.get('head', '')) * (COND_EM * 104 + 0.5)
    sw = len(h.get('sub') or '') * (0.5 * 36)
    w = min(1240, 30 + max(kw, hw, sw))
    ht = 30 * 1.2 + 10 + 104 + (12 + 36 * 1.25 if h.get('sub') else 0)
    return (96, 132, 96 + w, 132 + ht) if h.get('at') == 'tl' else (96, FH - 150 - ht, 96 + w, FH - 150)


def _gap(a, b):
    return max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3])


def object_mask(ep, s, pl, W):
    """Mặt nạ vật (numpy bool FHxFW) của cảnh: alpha > alpha_min của lớp PNG chủ thể (illus.layers role subject, sabaan.items, cả vị trí
    đầu và cuối của moveTo) + vùng cấm keepout khai trong edl.json (hộp [x0, y0, x1, y1] px hoặc {"poly": [[x, y], ...]}) cho ảnh nền
    phức tạp. Trả (mặt nạ, mặt nạ chủ thể sa bàn/minh họa) hoặc (None, None) khi không có gì để đo."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageDraw  # noqa: PLC0415
    amin = int(_v59().get('alpha_min', 32))
    canvas = Image.new('L', (FW, FH), 0)
    subj = Image.new('L', (FW, FH), 0)
    pub = ep / 'build' / 'public'
    placed = []
    if s.get('kind') == 'illus':
        for ly in (s.get('illus') or {}).get('layers', []):  # lớp role bg đã tách sang 'under' ở episode.json
            if all(isinstance(ly.get(k), (int, float)) for k in ('x', 'y', 'w')):
                placed.append((ly['src'], (ly['x'] - ly['w'] / 2) * FW, (ly['y'] - ly.get('h', ly['w']) / 2) * FH, ly['w'] * FW, False))
    if s.get('kind') == 'sabaan':
        for it in (s.get('sabaan') or {}).get('items', []):
            for x, y in [(it['x'], it['y'])] + ([(it['moveTo']['x'], it['moveTo']['y'])] if it.get('moveTo') else []):
                placed.append((it['src'], x * FW, y * FH, it['w'] * FW, True))
    for src, x, y, w, centered in placed:
        try:
            with Image.open(pub / src) as im:
                a = im.convert('RGBA').getchannel('A')
        except OSError:
            W.append(f"{s['id']}: không đọc được {src} để kiểm va chạm chữ ↔ vật (v5.9): chạy prep_assets.py rồi plan_lint lại")
            continue
        wi = max(1, round(w))
        hi = max(1, round(a.height * wi / a.width))
        m = a.resize((wi, hi), Image.BILINEAR).point(lambda v: 255 if v > amin else 0)
        x0, y0 = (round(x - wi / 2), round(y - hi / 2)) if centered else (round(x), round(y))
        canvas.paste(m, (x0, y0), m)
        subj.paste(m, (x0, y0), m)
    d = ImageDraw.Draw(canvas)
    for k in (pl.get('keepout') or []):
        if isinstance(k, dict) and k.get('poly'):
            d.polygon([tuple(p) for p in k['poly']], fill=255)
        elif isinstance(k, (list, tuple)) and len(k) == 4:
            d.rectangle(tuple(k), fill=255)
    if not placed and not pl.get('keepout'):
        return None, None
    return np.asarray(canvas) > 0, np.asarray(subj) > 0


def v59_decl_checks(plan, on, E):
    """Khóa v5.9 (hero, callouts, brackets, keepout) khai ở tập trước E008: bộ dựng không vẽ, báo thay vì bỏ im lặng."""
    if on:
        return
    for s in plan.get('scenes', []):
        keys = sorted((V59_KEYS & set(s)) | ({'illus.callouts'} if (s.get('illus') or {}).get('callouts') else set())
                      | ({'illus.brackets'} if (s.get('illus') or {}).get('brackets') else set()))
        if keys:
            E.append(f"{s.get('id')}: khai {', '.join(keys)} nhưng tập này trước E008: đồ họa v5.9 áp từ E008 (Sếp duyệt 2026-12-09)")


def v59_checks(ep, epi, plan, content_end, facts, E, W):
    """v5.9 (từ E008). (a) chặn chữ đặt tay (illus.items tag "text") và vòng tròn nét đứt (circle dashed): dùng callouts / brackets;
    hình học chú thích (đoạn chéo 45°, ≤ 22 ký tự, ≤ 3 mỗi cảnh, ≤ 2 cùng lúc). (b) thẻ hook Cấp 1 bắt buộc, bật sau lần chuyển
    cảnh đầu + 0,3 s và ≤ 7,0 s; Cấp 1 ≤ 28 ký tự, số có trong facts.md, không chồng phụ đề tiếng gốc, tối đa 1 mỗi 120 s ngoài hook.
    (c) va chạm theo mặt nạ từng điểm ảnh / keepout: 0 điểm vật trong hộp chữ (dung sai 0,5% quầng alpha), đoạn ngang đường dẫn không
    chạm vật, hai hộp chữ cách ≥ 12 px, không chữ trong 40 px đáy, chủ thể sa bàn/minh họa cách đáy ≥ 180 px, chữ không vào hộp logo."""
    V = _v59()
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    tol = float(V.get('callout_angle_tol', 6))
    floor = FH - int(V.get('sabaan_min_bottom_px', 180))
    safe = FH - int(V.get('bottom_safe_px', 40))
    gap_min = float(V.get('text_gap_px', 12))
    otons = epi.get('otons', [])
    # (b) thẻ hook Cấp 1
    first = next((s for s in scenes if s['kind'] != 'black'), None)
    cut = first['end'] if first else 0.0
    heroes = [(s, s['hero']) for s in scenes if s.get('hero')]
    by = float(V.get('hook_card_by', 7.0))
    after = float(V.get('hook_card_after_cut', 0.3))
    hook = [h for s, h in heroes if s is not first and h['start'] <= by + 0.01]
    if not hook:
        E.append(f'thiếu thẻ hook Cấp 1: bắt buộc một thẻ "hero" (kicker · head) ở cảnh sau lần chuyển cảnh đầu ({cut:.2f} s), bật từ '
                 f'{cut + after:.1f} s, chậm nhất {by:.1f} s (v5.9, Sếp duyệt 2026-12-09; card-rules 8.2)')
    for s, h in heroes:
        tag = f'{s["id"]}: thẻ Cấp 1 "{h.get("head", "")}"'
        if s is first:
            E.append(f'{tag} trên cảnh mở: cảnh mở sạch, thẻ hook đặt ở cảnh sau lần chuyển cảnh đầu (Sếp chốt 2026-12-08)')
        elif h['start'] <= by + 0.01 and h['start'] < cut + after - 0.01:
            E.append(f'{tag} bật lúc {h["start"]:.2f} s: thẻ hook bật từ lần chuyển cảnh đầu + {after} s ({cut + after:.2f} s)')
        if not h.get('head') or not h.get('kicker'):
            E.append(f'{tag}: thẻ Cấp 1 cần đủ "kicker" (ngày · giờ · nơi) và "head" (dòng chính)')
        if len(h.get('head', '')) > int(V.get('hero_chars_max', 28)):
            E.append(f'{tag}: dòng chính {len(h["head"])} ký tự, tối đa {V.get("hero_chars_max", 28)} (Barlow Condensed 104 px một dòng)')
        lo, hi = V.get('hero_dur', [3.5, 6.0])
        if not lo - 0.01 <= h['dur'] <= hi + 0.01:
            E.append(f'{tag} hiện {h["dur"]:.1f} s: thẻ Cấp 1 hiện {lo:g}-{hi:g} s, gọn trong cảnh (cảnh quá ngắn thì dời thẻ)')
        txt = ' '.join(str(h.get(k) or '') for k in ('kicker', 'head', 'sub'))
        if TYPE_WORD.search(txt) or AI_WORD.search(txt) or credit_problem(txt):
            E.append(f'{tag} có chữ loại hình/AI/credit (luật cứng 12, 14)')
        miss = [x for x in dict.fromkeys(NUMS.findall(txt)) if not _in_facts(x, facts)]
        if miss:
            E.append(f'{tag}: {", ".join(miss)} không có trong facts.md: chữ Cấp 1 qua cùng cổng sự thật như thẻ thông tin')
        if any(overlap(h['start'], h['start'] + h['dur'], o['start'], o['start'] + o['dur']) for o in otons):
            E.append(f'{tag} chồng phụ đề tiếng gốc: Cấp 1 không hiện cùng lúc phụ đề (v5.9 V1.7)')
        for c in epi['chapters']:
            if overlap(h['start'], h['start'] + h['dur'], c['start'], c['start'] + float(c.get('titleDur', 3.2)) + 0.3):
                E.append(f'{tag} chồng tên chương "{c["title"]}"')
    if len(heroes) > int(V.get('hero_max_per_ep', 4)):
        E.append(f'{len(heroes)} thẻ Cấp 1: tối đa {V.get("hero_max_per_ep", 4)} mỗi tập (hook + mốc trọng đại)')
    rest = sorted(h['start'] for s, h in heroes if h['start'] > by + 0.01)
    for a, b in zip(rest, rest[1:]):
        if b - a < 120 - 0.01:
            E.append(f'hai thẻ Cấp 1 lúc {a:.0f} s và {b:.0f} s cách dưới 120 s: tối đa 1 thẻ Cấp 1 mỗi 120 s ngoài thẻ hook')
    for s in scenes:
        pl = plan.get(s['id']) or {}
        il = s.get('illus') or {}
        # (a) chữ đặt tay và vòng tròn nét đứt
        for it in il.get('items', []):
            if it.get('tag') == 'text' and V.get('ban_illus_text', True):
                E.append(f'{s["id"]}: chữ đặt tay "{str(it.get("text", ""))[:30]}" (illus.items tag "text"): từ E008 nhãn trên minh họa phải là '
                         'callouts (neo + đường gập 45° + hộp nhãn ở vùng trống, máy kiểm đè vật) (v5.9, Sếp duyệt 2026-12-09)')
            if it.get('tag') == 'circle' and it.get('dashed') and V.get('ban_dashed_circle', True):
                E.append(f'{s["id"]}: vòng tròn nét đứt quanh chi tiết: từ E008 dùng brackets (khung 4 góc) hoặc callouts (v5.9)')
        for it in (s.get('sabaan') or {}).get('items', []):
            if it.get('label'):
                W.append(f'{s["id"]}: nhãn sa bàn "{it["label"]}" đặt dưới vật: từ E008 nên dùng callouts (máy kiểm đè vật)')
        for m in (s.get('sabaan') or {}).get('marks', []):
            if m.get('type') == 'dashed-rect':
                W.append(f'{s["id"]}: dấu dashed-rect trên sa bàn: từ E008 nên dùng brackets (khung 4 góc)')
        calls = list(il.get('callouts', [])) + list(s.get('callouts', []))
        if len(calls) > int(V.get('callout_max_scene', 3)):
            E.append(f'{s["id"]}: {len(calls)} chú thích kỹ thuật, tối đa {V.get("callout_max_scene", 3)} mỗi cảnh')
        spans = [(float(c.get('at', s['start'])), float(c.get('until', s['end']))) for c in calls]  # until: mốc tắt (mờ ra 8 khung)
        conc = max([sum(1 for a0, a1 in spans if a0 <= t + 0.01 and t < a1 - 0.01) for t, _ in spans] or [0])
        if conc > int(V.get('callout_max_concurrent', 2)):
            E.append(f'{s["id"]}: {conc} chú thích kỹ thuật cùng lúc (tối đa {V.get("callout_max_concurrent", 2)}): tách cảnh hoặc bỏ bớt')
        for c in calls:
            tag = f'{s["id"]}: chú thích "{c.get("text", "")}"'
            if not all(isinstance(c.get(k), (int, float)) for k in ('ax', 'ay', 'ex', 'ey', 'lx')):
                E.append(f'{tag} thiếu tọa độ ax, ay, ex, ey, lx (px khung 1920x1080)')
                continue
            if len(str(c.get('text', ''))) > int(V.get('callout_chars_max', 22)) or len(str(c.get('sub') or '')) > int(V.get('callout_sub_chars_max', 28)):
                E.append(f'{tag}: dòng chính ≤ {V.get("callout_chars_max", 22)} ký tự, dòng phụ ≤ {V.get("callout_sub_chars_max", 28)}')
            dx, dy = abs(c['ex'] - c['ax']), abs(c['ey'] - c['ay'])
            ang = math.degrees(math.atan2(dy, dx)) if dx or dy else 0
            if not (60 - 0.5 <= math.hypot(dx, dy) <= 255) or abs(ang - 45) > tol:
                E.append(f'{tag}: đoạn chéo {ang:.0f}° dài {math.hypot(dx, dy):.0f} px: đúng 45° (± {tol:g}°), 60-180 px theo mỗi trục')
            hl = abs(c['lx'] - c['ex'])
            if not 40 - 0.5 <= hl <= 180 + 0.5:
                E.append(f'{tag}: đoạn ngang {hl:.0f} px, cần 40-180 px')
            txt = f'{c.get("text", "")} {c.get("sub") or ""}'
            miss = [x for x in dict.fromkeys(NUMS.findall(txt)) if not _in_facts(x, facts)]
            if miss and len(str(c.get('num_ok') or '').strip()) < 8:
                E.append(f'{tag}: {", ".join(miss)} không có trong facts.md (hoặc khai "num_ok": "<lý do>")')
        # (c) va chạm: hộp chữ của cảnh, theo thời gian
        boxes = []  # (nhãn, hộp, t0, t1)
        for c in calls:
            if all(isinstance(c.get(k), (int, float)) for k in ('ax', 'ay', 'ex', 'ey', 'lx')):
                boxes.append((f'chú thích "{c.get("text", "")}"', callout_box(c), float(c.get('at', s['start'])), float(c.get('until', s['end']))))
        ic = s.get('infocard')
        in_ot = lambda a, b: any(overlap(a, b, o['start'], o['start'] + o['dur']) for o in otons)  # noqa: E731
        if ic:
            a0, a1 = float(ic['start']), float(ic['start']) + float(ic['dur'])
            boxes.append((f'thẻ "{ic.get("text", "")}"', card2_box(ic.get('text', ''), top=in_ot(a0, a1)), a0, a1))
        if s.get('caption'):
            a0 = s['start']
            a1 = a0 + float(rz.CFG['captions'].get('show', 3.5))
            boxes.append((f'chú thích hình "{s["caption"]}"', card2_box(s['caption'], top=in_ot(a0, a1)), a0, a1))
        if s.get('hero'):
            h = s['hero']
            boxes.append((f'thẻ Cấp 1 "{h.get("head", "")}"', hero_box(h), float(h['start']), float(h['start']) + float(h['dur'])))
        for lab, b, *_t in boxes:
            if b[3] > safe + 0.5:
                E.append(f'{s["id"]}: {lab} xuống tới {b[3]:.0f} px: không chữ nào trong {FH - safe} px đáy (thanh YouTube)')
            if _gap(b, LOGO_BOX) < 0:
                E.append(f'{s["id"]}: {lab} chạm hộp logo R góc phải trên')
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                (la, ba, a0, a1), (lb, bb, b0, b1) = boxes[i], boxes[j]
                if overlap(a0, a1, b0, b1) and _gap(ba, bb) < gap_min - 0.01:
                    E.append(f'{s["id"]}: {la} ↔ {lb}: hai hộp chữ cách {_gap(ba, bb):.0f} px (cần ≥ {gap_min:g} px)')
        mask, subj = object_mask(ep, s, pl, W)
        if mask is None:
            if calls and s['kind'] not in ('illus', 'sabaan'):
                W.append(f'{s["id"]}: chú thích kỹ thuật trên ảnh/clip không có keepout: khai "keepout" (hộp px) quanh vật để máy kiểm đè')
            continue
        for lab, (x0, y0, x1, y1), *_t in boxes:
            X0, Y0, X1, Y1 = (int(round(v)) for v in (x0 - 8, y0 - 8, x1 + 8, y1 + 8))
            sub = mask[max(0, Y0):min(FH, Y1), max(0, X0):min(FW, X1)]
            hit, area = int(sub.sum()), max(1, (X1 - X0) * (Y1 - Y0))
            if hit > 0.005 * area:
                E.append(f'{s["id"]}: {lab} đè vật ({hit} điểm ảnh vật trong hộp chữ, {100 * hit / area:.1f}%): dời ra vùng trống '
                         '(LỖI NẶNG v5.9, Sếp duyệt 2026-12-09)')
        for c in calls:
            if not all(isinstance(c.get(k), (int, float)) for k in ('ax', 'ay', 'ex', 'ey', 'lx')):
                continue
            y = int(round(c['ey']))
            if 0 <= y < FH:
                xs = slice(max(0, int(min(c['ex'], c['lx']))), min(FW, int(max(c['ex'], c['lx']))))
                if int(mask[y, xs].sum()) > 0:
                    E.append(f'{s["id"]}: đoạn ngang đường dẫn của chú thích "{c.get("text", "")}" chạm vật: điểm gập phải ra ngoài vật')
            n = int(max(abs(c['ex'] - c['ax']), abs(c['ey'] - c['ay'])))
            inside = sum(1 for k in range(1, n + 1) if 0 <= int(c['ay'] + (c['ey'] - c['ay']) * k / n) < FH and 0 <= int(c['ax'] + (c['ex'] - c['ax']) * k / n) < FW
                         and mask[int(c['ay'] + (c['ey'] - c['ay']) * k / n), int(c['ax'] + (c['ex'] - c['ax']) * k / n)]) * math.sqrt(2)
            if inside > 120:
                E.append(f'{s["id"]}: đoạn chéo của chú thích "{c.get("text", "")}" đi trong vật {inside:.0f} px (> 120): neo gần mép vật hơn')
        if s['kind'] in ('illus', 'sabaan') and subj is not None and int(subj[floor:, :].sum()) > 0:
            low = int(max(i for i in range(floor, FH) if subj[i].any()))
            E.append(f'{s["id"]}: chủ thể sa bàn/minh họa xuống tới {low} px (cách đáy {FH - low} px): vật chính cách đáy ≥ '
                     f'{FH - floor} px để thanh chương + thẻ Cấp 2 không đè (v5.9; co/kéo lên bằng camera, y, w)')


def depth_check(ctx, scenes, E):
    """Sa bàn hoặc minh họa có chiều sâu 6-15 s bắt đầu trước 2:00 (luật cứng 1; v3 từ E003, E002 bản dựng lại 2026-12-06)."""
    K = rz.CFG['v3']
    lo, hi = K['depth_dur']
    deep = [s for s in scenes if s['kind'] in ('illus', 'sabaan') and (ctx.get(s['id']) or {}).get('depth')
            and s['start'] < K['depth_before'] and lo - 0.05 <= s['end'] - s['start'] <= hi + 0.05]
    if not deep:
        E.append(f'chưa có cảnh sa bàn hoặc minh họa có chiều sâu ({lo}-{hi} s) bắt đầu trước {K["depth_before"] // 60}:'
                 f'{K["depth_before"] % 60:02d} (luật cứng 1, Sếp chốt 2026-12-06): khai "depth": true cho sa bàn, hoặc minh họa có '
                 'camera.tilt >= 8 hay >= 2 lớp khác depth')


def pace_checks(epi, plan, content_end, E, W):
    """Nhịp cảnh (Sếp chốt 2026-12-06, config pace, từ E002 bản dựng lại): cấm cảnh dưới 1 s; không quá 3 cảnh dưới 2 s liền nhau
    trừ đoạn dựng nhanh có chủ ý (mọi cảnh trong chuỗi ghi montage_ok: "<lý do>"); lần chuyển cảnh đầu trong giây 5-8."""
    P = rz.CFG['pace']
    scenes = [s for s in epi['scenes'] if s['start'] < content_end and s['kind'] != 'black']
    dur = lambda s: min(s['end'], content_end) - s['start']  # noqa: E731
    for s in scenes:
        if dur(s) < P['min_scene'] - 0.01:
            E.append(f"{s['id']}: cảnh {dur(s):.2f} s, dưới {P['min_scene']:.0f} s (cấm trên toàn tập, không ngoại lệ)")
    if any(x.get('short_ok') for x in plan.values()):
        W.append('edl.json còn cờ short_ok: từ E002 không có tác dụng (dựng nhanh có chủ ý thì ghi montage_ok: "<lý do>")')
    for x in plan.values():
        if 'montage_ok' in x and not (isinstance(x['montage_ok'], str) and x['montage_ok'].strip()):
            E.append(f"{x['id']}: montage_ok phải là lý do bằng chữ (đoạn dựng nhanh có chủ ý, khai rõ)")
    run = []
    for s in scenes + [None]:
        if s is not None and dur(s) < P['short_lt'] - 0.01:
            run.append(s)
            continue
        if len(run) > P['short_run_max']:
            ok = all(isinstance(plan.get(r['id'], {}).get('montage_ok'), str) and plan[r['id']]['montage_ok'].strip() for r in run)
            msg = (f"{run[0]['id']}..{run[-1]['id']}: {len(run)} cảnh dưới {P['short_lt']:.0f} s liền nhau từ {run[0]['start']:.1f} s "
                   f"(tối đa {P['short_run_max']})")
            if ok:
                W.append(msg + ': đoạn dựng nhanh có chủ ý (montage_ok), cho qua')
            else:
                E.append(msg + ': gộp/kéo dài cảnh, hoặc nếu là dựng nhanh có chủ ý thì ghi montage_ok: "<lý do>" cho mọi cảnh trong chuỗi')
        run = []
    c0, c1 = rz.CFG['v59']['hook_cut'] if epi.get('cards59') else P['hook_cut']  # v5.9 (từ E008): 5,0-6,5 s để thẻ hook bật ≤ 7,0 s
    if scenes and not (c0 - 0.01 <= scenes[0]['end'] <= c1 + 0.01):
        E.append(f"lần chuyển cảnh đầu ở {scenes[0]['end']:.2f} s ({scenes[0]['id']}): phải nằm trong giây {c0:g}-{c1:g} "
                 + ("(v5.9, Sếp duyệt 2026-12-09: thu hẹp từ 5-8 s để thẻ hook Cấp 1 bật ≤ 7,0 s, cảnh mở vẫn sạch)" if epi.get('cards59')
                    else "(luật mở đầu, Sếp chốt 2026-12-06)"))


def layer_unit_checks(plan, E):
    """Chạy thử E990 (audit trước E006): lớp PNG của minh họa (illus.layers) đo bằng PHÂN SỐ khung (x, y = tâm lớp, w, h: 0..1),
    còn phần tử SVG (illus.items) đo bằng pixel 1920x1080. Ghi pixel cho lớp thì lớp nằm ngoài khung, khung chỉ còn nền xám,
    trước đây không máy nào báo."""
    for s in plan.values():
        for ly in (s.get('illus') or {}).get('layers', []):
            bad = [k for k in ('x', 'y', 'w', 'h') if k in ly and not isinstance(ly[k], (int, float))]
            far = [f'{k}={ly[k]}' for k in ('x', 'y') if isinstance(ly.get(k), (int, float)) and not -0.5 <= ly[k] <= 1.5]
            far += [f'{k}={ly[k]}' for k in ('w', 'h') if isinstance(ly.get(k), (int, float)) and not 0 < ly[k] <= 3]
            if bad or far:
                E.append(f"{s.get('id')}: lớp {ly.get('img')} có {', '.join(bad + far)}: illus.layers đo bằng phân số khung "
                         '(x, y = tâm lớp 0..1; w, h = bề rộng/cao 0..1), không phải pixel như illus.items')


def label_under_subject(ep, plan, W):
    """Chạy thử E990: Illus.tsx vẽ lớp nền (role bg) → phần tử SVG (nhãn, mũi tên) → lớp chủ thể (role subject, mặc định).
    Nhãn đặt lên chủ thể thì bị chủ thể che, không ai thấy (ảnh ghép không có nhãn). Cảnh báo khi điểm neo của phần tử SVG nằm
    trong khung lớp chủ thể; nhãn phải đè chủ thể thì khai chủ thể "role": "bg"."""
    from PIL import Image  # noqa: PLC0415
    for s in plan.values():
        il = s.get('illus') or {}
        boxes = []
        for ly in il.get('layers', []):
            if ly.get('role', 'subject') == 'bg' or not all(isinstance(ly.get(k), (int, float)) for k in ('x', 'y', 'w')):
                continue
            f = ep / 'build' / 'public' / 'img' / f"{ly.get('img')}.png"
            try:
                with Image.open(f) as im:
                    asp = im.height / im.width
            except OSError:
                asp = 1.0
            x0 = (ly['x'] - ly['w'] / 2) * 1920
            y0 = (ly['y'] - ly.get('h', ly['w']) / 2) * 1080
            boxes.append((ly.get('img'), x0, y0, x0 + ly['w'] * 1920, y0 + ly['w'] * 1920 * asp))
        for it in il.get('items', []):
            px, py = it.get('x', it.get('x1')), it.get('y', it.get('y1'))
            if not isinstance(px, (int, float)) or not isinstance(py, (int, float)):
                continue
            hit = [b[0] for b in boxes if b[1] <= px <= b[3] and b[2] <= py <= b[4]]
            if hit:
                W.append(f"{s.get('id')}: phần tử {it.get('tag')} \"{it.get('text', '')}\" ({px}, {py}) nằm trong lớp chủ thể {hit[0]} "
                         'nên bị che (Illus vẽ SVG dưới lớp chủ thể); nhãn phải đè chủ thể thì khai lớp đó "role": "bg"')


SVG_ILLUS_KEYS = ('items', 'shapes', 'elements', 'paths', 'circles', 'lines', 'rects', 'svg')


def _no_svg_from() -> int:
    return int((rz.CFG.get('sabaan_assets') or {}).get('no_svg_from', 11))


def _subject_png_layers(il: dict, pl_il: dict | None = None) -> list:
    """Đếm riêng lớp PNG chủ thể (role != 'bg'); TUYỆT ĐỐI không tính lớp nền under hay role == 'bg'."""
    raw_layers = il.get('layers')
    if raw_layers is None and pl_il:
        raw_layers = pl_il.get('layers')
    return [ly for ly in (raw_layers or []) if isinstance(ly, dict) and ly.get('role', 'subject') != 'bg']


def sabaan_asset_checks(ep, scenes, ctx, E, W, plan=None):
    """LUẬT DỰNG SA BÀN (Sếp chốt 2026-12-06, sổ tay B.5, config sabaan_assets) & KHÓA LUẬT CẤM SVG (Sếp chốt 2026-12-13, áp từ E011+):
    - Không tính `under` / lớp `role: "bg"` là lớp chủ thể PNG; phải đếm riêng lớp chủ thể PNG (`role != "bg"`).
    - Từ E011+ (`sabaan_assets.no_svg_from`, mặc định 11): báo lỗi cứng (`E`) cho MỌI cảnh `kind == "illus"` nếu:
      (1) dùng `illus.method == "a"` thuần SVG;
      (2) có bất kỳ phần tử vẽ SVG nào (`items`, `shapes`, `elements`, `paths`, `circles`, `lines`, `rects`, `svg`);
      (3) không có ít nhất 1 lớp PNG chủ thể (`role != "bg"`).
    - Tập cũ (< E011): giữ phạm vi kiểm cũ cho cảnh `illus` có `depth`, nhưng không tính `under`/`role: "bg"` làm chủ thể PNG."""
    frm = int((rz.CFG.get('sabaan_assets') or {}).get('from', 10 ** 6))
    no_svg_from = _no_svg_from()
    ep_n = rz.ep_num(ep)
    if ep_n >= no_svg_from:
        for s in scenes:
            if s.get('kind') != 'illus':
                continue
            sid = s.get('id', '?')
            il = s.get('illus') or {}
            pl = (plan or {}).get(sid) or {}
            pl_il = pl.get('illus') or {}
            m_il = il.get('method')
            m_pl = pl_il.get('method') or pl.get('illus_method')
            if m_il == 'a' or m_pl == 'a':
                E.append(f"{sid}: CẤM SVG (từ E011+): illus.method='a' (vẽ bằng SVG/code thuần) đã bị bỏ hoàn toàn — "
                         "mọi đối tượng minh họa/sa bàn bắt buộc PNG nền trong (#1 3D Technical Studio Model qua 9router "
                         "[method='c'] + lưu kho asset_library → #2 ảnh thật NASA/ESA xóa nền [method='b'])")
            svg_found = []
            for k in SVG_ILLUS_KEYS:
                v = il.get(k) if il.get(k) else pl_il.get(k)
                if v:
                    svg_found.append(f"{k}({len(v) if isinstance(v, (list, dict)) else 1})")
            if svg_found:
                E.append(f"{sid}: CẤM SVG (từ E011+): cảnh illus chứa phần tử vẽ SVG [{', '.join(svg_found)}] — "
                         "TUYỆT ĐỐI không vẽ hình tròn/hộp/path/đường nét bằng SVG; dựng bằng PNG nền trong "
                         "(3D 9router hoặc ảnh thật NASA/ESA xóa nền) và nhãn/khung bằng callouts/brackets v5.9")
            subj = _subject_png_layers(il, pl_il)
            if not subj:
                has_bg = bool(il.get('under')) or any(
                    isinstance(ly, dict) and ly.get('role') == 'bg'
                    for ly in ((il.get('layers') or []) + (pl_il.get('layers') or []))
                )
                bg_note = ' (lớp nền under / role="bg" KHÔNG được tính là lớp chủ thể PNG)' if has_bg else ''
                E.append(f"{sid}: CẤM SVG / thiếu lớp PNG chủ thể (từ E011+): cảnh illus không có lớp PNG chủ thể nào "
                         f"(role != 'bg'){bg_note} — bắt buộc có ≥ 1 lớp PNG nền trong chủ thể "
                         "(#1 3D Technical Studio Model qua 9router → #2 ảnh thật NASA/ESA xóa nền)")
        return

    out = E if ep_n >= frm else W
    for s in scenes:
        if s.get('kind') == 'illus' and (ctx.get(s['id']) or {}).get('depth'):
            il = s.get('illus') or {}
            pl_il = ((plan or {}).get(s['id']) or {}).get('illus') or {}
            if not _subject_png_layers(il, pl_il):
                out.append(f"{s['id']}: sa bàn minh họa không có lớp PNG chủ thể nào (role != 'bg', không tính lớp nền under/bg; Remotion tự vẽ chủ thể): dựng bằng asset PNG nền trong "
                           '(3D Technical Studio Model 9router hoặc ảnh thật NASA/ESA cắt nền), Remotion chỉ lo camera/chuyển động/nhãn (luật sa bàn, sổ tay B.5)')


def v3_checks(ep, epi, tl, ctx, plan, content_end, E, W):
    """Luồng v3 (docs/decisions.md 2026-12-06; craft-playbook.md B.4), từ E003."""
    K = rz.CFG['v3']
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    # minh họa: cách làm và lý do; khối liền; nhãn chữ
    run0 = None
    for s in scenes + [{'kind': '_end', 'start': content_end, 'end': content_end, 'id': '_'}]:
        is_ill = s['kind'] in ('illus', 'sabaan')
        if is_ill and run0 is None:
            run0 = s['start']
        if not is_ill and run0 is not None:
            if s['start'] - run0 > K['illus_block_max'] + 0.05:
                E.append(f'khối minh họa liền {s["start"] - run0:.1f} s từ {run0:.1f} s (tối đa {K["illus_block_max"]} s, sổ tay B.4)')
            run0 = None
        if s['kind'] == 'illus':
            pl = plan.get(s['id'], {})
            if (pl.get('illus') or {}).get('method') not in ('a', 'b', 'c', 'd'):
                E.append(f"{s['id']}: cảnh minh họa thiếu illus.method (a/b/c/d)")
            if not pl.get('illus_reason'):
                E.append(f"{s['id']}: cảnh minh họa thiếu illus_reason (vì sao cách này, vì sao không có tư liệu đúng)")
            texts = [it.get('text', '') for it in (s.get('illus') or {}).get('items', []) if it.get('tag') == 'text']
            if len(texts) > K['illus_labels_max'] or sum(len(t.split()) for t in texts) > K['illus_words_max']:
                E.append(f"{s['id']}: {len(texts)} nhãn, {sum(len(t.split()) for t in texts)} chữ trong minh họa "
                         f"(tối đa {K['illus_labels_max']} nhãn, {K['illus_words_max']} chữ mỗi khối)")
    sabaan_asset_checks(ep, scenes, ctx, E, W, plan=plan)
    layer_unit_checks(plan, E)
    label_under_subject(ep, plan, W)
    # hình đứng thay: trần theo thời lượng tư liệu
    clip_t = sum(min(s['end'], content_end) - s['start'] for s in scenes if s['kind'] == 'clip') or 1
    st_t = sum(min(s['end'], content_end) - s['start'] for s in scenes if s['kind'] == 'clip' and (ctx.get(s['id']) or {}).get('stand_in'))
    if st_t / clip_t > K['stand_in_warn']:
        (E if K.get('stand_in_error') else W).append(
            f'hình đứng thay {st_t / clip_t:.0%} thời lượng tư liệu (trần {K["stand_in_warn"]:.0%}; câu khẳng định cụ thể dùng minh họa)')
    # hình mở (mục 2.9): cảnh 1 là hạng 1 của qa/hook_rank.json; cảnh 1 và 2 khác cú máy (nhịp cảnh ở pace_checks)
    cutsd = {c['id']: c for c in rz.load_json(ep / 'build' / 'cuts.json', [])}
    if len(scenes) >= 2:
        a, b = cutsd.get(scenes[0]['id']), cutsd.get(scenes[1]['id'])
        if a and b and a['src'] == b['src'] and -0.5 <= b['in'] - rz.src_span(a)[1] < 2.5:
            E.append(f"{scenes[0]['id']} và {scenes[1]['id']} nối tiếp cùng một cú máy ({a['src']}): người xem không thấy lần chuyển cảnh đầu")
    # danh mục cảnh (B1b, việc 0.1): mỗi đoạn cắt clip nằm trọn trong một cảnh nguồn đã mô tả; cảnh 1 và 2 khác mã cảnh
    import shots as _shots  # noqa: PLC0415
    sdb = rz.load_json(ep / 'qa' / 'shots.json', {})
    if not sdb:
        E.append('chưa có danh mục cảnh qa/shots.json (shots.py <mã> --src .. --range .., rồi --describe): kế hoạch cảnh chỉ chọn từ cảnh đã mô tả')
    else:
        sid_of = {}
        for s in scenes:
            c = cutsd.get(s['id'])
            if c:
                k = _shots.within(sdb, c['src'], *rz.src_span(c))  # khoảng nguồn in..in+dur×speed (khớp prep_assets)
                sid_of[s['id']] = k
                if not k:
                    E.append(f"{s['id']}: đoạn {c['src']} {c['in']:.1f}+{rz.src_span(c)[1] - c['in']:.1f} s nguồn không nằm trọn trong một cảnh danh mục đã mô tả "
                             '(vắt qua điểm cắt của phim gốc, hoặc chưa mô tả)')
        if len(scenes) >= 2 and sid_of.get(scenes[0]['id']) and sid_of.get(scenes[0]['id']) == sid_of.get(scenes[1]['id']):
            E.append(f"{scenes[0]['id']} và {scenes[1]['id']} cùng một cảnh danh mục: không có lần chuyển cảnh đầu thật")
    rank = rz.load_json(ep / 'qa' / 'hook_rank.json', {})
    if not rank.get('rank'):
        E.append('chưa có qa/hook_rank.json (gpt_review.py hook <mã>, ứng viên ở hook.yaml): không biết hình ấn tượng nhất')
    else:
        top = rank['rank'][:K['hook_top']]
        cand = {c['id']: c for c in rank.get('candidates', [])}
        def in_top(s):
            c = cutsd.get(s['id'])
            src = c['src'] if c else (ctx.get(s['id']) or {}).get('src')
            t = c['in'] if c else None
            for k in top:
                x = cand.get(k) or {}
                if x.get('src') == src and (t is None or x.get('in') is None or x['in'] - 1 <= t <= x['in'] + x.get('dur', 10) + 1):
                    return k
            return None
        if scenes and not in_top(scenes[0]):
            E.append(f"{scenes[0]['id']} (cảnh mở) không phải hình ấn tượng nhất: phải thuộc {K['hook_top']} hạng đầu của "
                     f"qa/hook_rank.json ({', '.join(top)}; Sếp chốt 2026-12-06)")
    hooks = [x['id'] for x in plan.values() if x.get('hook_reuse')]
    if len(hooks) > K['hook_reuse_max']:
        E.append(f'{len(hooks)} cảnh hook_reuse, tối đa {K["hook_reuse_max"]} mỗi tập')
    gok0 = rz.load_json(ep / 'qa' / 'reuse_ok.json', {})
    for i in hooks:
        if (gok0.get(i) or {}).get('verdict') != 'KHÁC CẢNH':
            E.append(f'{i}: hook_reuse chưa có GPT 6.2 sol xác nhận (gpt_review.py reuse)')
        c, h0 = cutsd.get(i), cutsd.get(scenes[0]['id']) if scenes else None
        if c and h0 and c['src'] == h0['src'] and abs(c['in'] - h0['in']) < 0.5 and not plan[i].get('source_short'):
            E.append(f'{i}: hook_reuse trùng hoàn toàn đoạn mở (cùng mốc): lấy mốc khác của cú máy hoặc khác khung; nguồn quá ngắn thì ghi source_short')
        logt = (ep / 'log.md').read_text(encoding='utf-8') if (ep / 'log.md').exists() else ''
        if f'hook_reuse {i}' not in logt:
            rz.log(ep, f'plan_lint: hook_reuse {i} (hình mở dùng lại ở cao trào, MrBeast cho 1 lần/tập)')
    reuse = [x['id'] for x in plan.values() if x.get('reuse_ok') and not x.get('hook_reuse')]
    if len(reuse) > K['reuse_ok_max']:
        E.append(f'{len(reuse)} cảnh reuse_ok ({", ".join(reuse[:8])}), trần tạm {K["reuse_ok_max"]} mỗi tập (E002 tự khai 12 cảnh, '
                 'bản cuối chê lặp đúng vùng đó)')
    gok = rz.load_json(ep / 'qa' / 'reuse_ok.json', {})
    for i in reuse:
        if (gok.get(i) or {}).get('verdict') != 'KHÁC CẢNH':
            E.append(f'{i}: reuse_ok chưa có GPT 6.2 sol xác nhận hai khung khác cảnh (qa/reuse_ok.json, gpt_review.py reuse)')
    # chữ nguồn/credit trên hình
    texts = [(s['id'], s.get('caption')) for s in scenes] + [('thẻ', c.get('text')) for c in epi['cards']] + \
        [('thẻ', c.get('sub')) for c in epi['cards']] + [('tiếng gốc', o.get('who')) for o in epi['otons']] + \
        [(s['id'], it.get('text')) for s in scenes for it in (s.get('illus') or {}).get('items', [])] + \
        [(s['id'], it.get('label')) for s in scenes for it in (s.get('sabaan') or {}).get('items', [])] + \
        [('trích', q.get('who')) for q in epi.get('quotes', [])]
    for where, t in texts:
        why = credit_problem(t or '')
        if why:
            E.append(f'{where}: chữ "{t}" là {why}: không chữ nguồn, credit, giấy phép trên hình (luật cứng 14)')
    # chú thích phải nằm trong cảnh (E002: nhãn Kennedy rơi vào cảnh kỹ thuật viên)
    for s in scenes:
        if s.get('caption') and s['end'] - s['start'] < 2.0:
            W.append(f"{s['id']}: chú thích \"{s['caption']}\" trên cảnh chỉ {s['end'] - s['start']:.1f} s: dễ lệch sang cảnh kế")
    # vùng logo góc phải trên (bộ áo): thẻ đặt góc phải trên sẽ chồng logo
    for c in epi['cards']:
        if c.get('pos') == 'tr':
            E.append(f'thẻ "{c["text"]}" đặt góc phải trên, chồng vùng logo (luật cứng 15)')
    # SFX: mật độ (sổ tay B.2: 1,5-3 điểm/phút)
    aud = rz.load_json(ep / 'build' / 'audio_plan.json', {})
    per_min = len(aud.get('sfx', [])) / max(1, content_end / 60)
    if per_min < 1:  # luồng v4 (V11): lỗi từ v4.from; tập cũ vẫn là cảnh báo
        (E if rz.v4(ep) else W).append(f'SFX {per_min:.1f} điểm/phút (sổ tay B.2: 1,5-3; E002 có 0, so kênh mẫu chê âm trường phẳng)')



YEAR_4 = re.compile(r'\b(1[89]\d{2}|20\d{2})\b')


def sfx_checks(plan_raw: dict, aud: dict, E: list[str], W: list[str]):
    """V4 (v5.4, sổ lỗi #119): chặn cứng sfx[].vol <= 0 hoặc > 1.0 (hệ số tuyến tính (0, 1.0], gợi ý 0.03-0.45);
    cấm khai đồng thời cả vol và db; nếu dùng db âm thì phải nằm trong [-60, 0]."""
    seen: set[tuple] = set()
    sources = [('edl.json', (plan_raw or {}).get('sfx') or []), ('audio_plan.json', (aud or {}).get('sfx') or [])]
    for src_name, items in sources:
        for i, x in enumerate(items):
            if not isinstance(x, dict):
                continue
            tag = f"sfx[{i}] ({x.get('name') or x.get('file') or '?'})"
            has_vol = 'vol' in x and x['vol'] is not None
            has_db = 'db' in x and x['db'] is not None
            if has_vol and has_db:
                key = ('both', i, x.get('name'), x.get('vol'), x.get('db'))
                if key not in seen:
                    seen.add(key)
                    E.append(f'{tag} ({src_name}): cấm khai đồng thời vol={x["vol"]} và db={x["db"]} (chỉ chọn vol tuyến tính trong (0, 1.0] hoặc db âm; V4 #119)')
                continue
            if has_vol:
                v = x['vol']
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not (0.0 < float(v) <= 1.0):
                    key = ('vol', i, x.get('name'), str(v))
                    if key not in seen:
                        seen.add(key)
                        E.append(f'{tag} ({src_name}): sfx[].vol={v!r} ngoài khoảng (0, 1.0] — vol là hệ số tuyến tính, KHÔNG phải dB (gợi ý 0.03–0.45; chặn cứng V4 #119)')
            elif has_db:
                d = x['db']
                if isinstance(d, bool) or not isinstance(d, (int, float)) or not (-60.0 <= float(d) <= 0.0):
                    key = ('db', i, x.get('name'), str(d))
                    if key not in seen:
                        seen.add(key)
                        E.append(f'{tag} ({src_name}): sfx[].db={d!r} ngoài khoảng [-60, 0] dB (chặn cứng V4 #119)')


def _parse_year_int(val) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, (int, float)):
        y = int(val)
        return y if 1800 <= y <= 2100 else None
    m = YEAR_4.search(str(val))
    return int(m.group(1)) if m else None


def _tags_of(f: dict | None) -> set[str]:
    if not isinstance(f, dict):
        return set()
    raw = f.get('tags')
    if isinstance(raw, list):
        return {str(t).strip() for t in raw if str(t).strip()}
    if isinstance(raw, str) and raw.strip():
        return {t.strip() for t in re.split(r'[,;\s]+', raw) if t.strip()}
    return set()


def stage_tag_and_era_checks(ep: Path, epi: dict, plan_raw: dict, ctx: dict, foot: dict, content_end: float, E: list[str], W: list[str]):
    """V5 (v5.4, sổ lỗi #120):
    1. chapter_forbid_tags trên edl.json ({ch07: [has_mtm], ...}) + tags trên footage.yaml: chặn cứng mọi cảnh dùng nguồn mang tag bị cấm trong chương đó.
    2. Khớp năm thẻ-nguồn: năm của nguồn (footage.yaml year) lệch > 2 năm so với năm hiển thị trên infocard (type: time) hoặc caption của chính cảnh đó
       (trừ khi cảnh khai stand_in hoặc era_ok: true) → lỗi chặn cứng."""
    plan_by_id = {s['id']: s for s in (plan_raw or {}).get('scenes', []) if isinstance(s, dict) and s.get('id')}
    forbid_raw = (plan_raw or {}).get('chapter_forbid_tags') or {}
    forbid = {str(ch).strip(): ({str(t).strip() for t in tags if str(t).strip()} if isinstance(tags, list) else {str(tags).strip()})
              for ch, tags in forbid_raw.items() if tags}
    max_diff = int((rz.CFG.get('v54') or {}).get('era_year_max_diff', 2))

    for s in epi.get('scenes', []):
        if float(s.get('start', 0.0)) >= content_end:
            continue
        sid = s.get('id', '?')
        pl = plan_by_id.get(sid) or {}
        c = ctx.get(sid) or {}
        ch = str(s.get('ch') or pl.get('ch') or '').strip()

        # thu thập mọi khóa nguồn footage.yaml gắn với cảnh
        src_keys: list[str] = []
        primary_src = c.get('src') or pl.get('src') or pl.get('img')
        if primary_src:
            src_keys.append(str(primary_src))
        for ly in (pl.get('illus') or {}).get('layers', []):
            if isinstance(ly, dict) and ly.get('img') and ly['img'] in (foot or {}):
                src_keys.append(str(ly['img']))
        for it in (pl.get('sabaan') or {}).get('items', []):
            if isinstance(it, dict) and it.get('img') and it['img'] in (foot or {}):
                src_keys.append(str(it['img']))

        # 1. Ràng buộc tag bị cấm theo chương (tách tầng / cấu hình)
        if ch and ch in forbid:
            ban = forbid[ch]
            for sk in dict.fromkeys(src_keys):
                tags = _tags_of((foot or {}).get(sk))
                hit = sorted(tags & ban)
                if hit:
                    E.append(f'{sid} ({ch}): nguồn {sk} mang tag bị cấm {hit} trong chương {ch} '
                             '(chapter_forbid_tags, V5 #120 — đổi sang nguồn đúng giai đoạn/cấu hình)')

        # 2. Khớp năm nguồn vs năm hiển thị trên infocard (type: time) hoặc caption
        if pl.get('stand_in') or c.get('stand_in') or pl.get('era_ok'):
            continue
        f_entry = (foot or {}).get(primary_src) if primary_src else None
        src_yr = _parse_year_int((f_entry or {}).get('year'))
        if src_yr is None:
            continue
        disp_sources: list[tuple[str, str]] = []
        ic = pl.get('infocard') if isinstance(pl.get('infocard'), dict) else (s.get('infocard') if isinstance(s.get('infocard'), dict) else None)
        if ic and str(ic.get('type') or '').strip() == 'time' and ic.get('text'):
            disp_sources.append(('infocard(time)', str(ic['text'])))
        cap = s.get('caption') or pl.get('caption')
        if cap:
            disp_sources.append(('caption', str(cap)))
        for where, txt in disp_sources:
            years = [int(y) for y in YEAR_4.findall(txt)]
            for dy in dict.fromkeys(years):
                if abs(src_yr - dy) > max_diff:
                    E.append(f'{sid}: nguồn {primary_src} (năm {src_yr}) lệch {abs(src_yr - dy)} năm (> {max_diff}) '
                             f'so với năm {dy} trên {where} "{txt[:60]}" (V5 #120; đổi nguồn đúng thời đại hoặc khai stand_in / era_ok: true)')


def oton_checks(ep, oton, foot, E, W):
    """Tiếng gốc: băng ghi lúc tổ bay tử nạn cấm phát (Điều 3 mục 5); luôn có phụ đề tiếng Đức; đã kiểm người nói (sổ lỗi 1, lỗi từ E006)."""
    for k, o in oton.items():
        f = foot.get(o.get('src'), {})
        if f.get('death_audio') or o.get('death_audio'):
            E.append(f'{k}: tiếng gốc từ băng ghi lúc tổ bay tử nạn, cấm phát (Điều 3 mục 5)')
        if not str(o.get('sub') or '').strip():  # audit trước E006: tiếng gốc luôn có phụ đề tiếng Đức (luật phụ đề O-Ton)
            E.append(f'{k}: tiếng gốc thiếu phụ đề tiếng Đức (ô sub trong oton.yaml)')
        if not o.get('speaker_checked'):  # sổ lỗi 1; từ v4.from là lỗi
            (E if rz.v4(ep) else W).append(f'{k}: chưa ghi đã kiểm người nói (speaker_checked), Whisper từng gán nhầm người nói')


TIME_PAT = re.compile(r'\b(\d{1,2}:\d{2}(?::\d{2})?(?:\s*(?:UTC|GMT|MEZ|MESZ|Uhr))?|\d{1,2}\s+Uhr(?:\s+\d{1,2})?)\b', re.I)
SUB_SPEAKER = re.compile(r'(?:^|\n|/\s*|—\s*)([A-ZÄÖÜ][A-Za-zÄÖÜäöüß\-]{1,25})\s*:')


def v52_stand_in_checks(ep, epi, tl, ctx, plan, content_end, E, W):
    """F3 & F4 v5.2 (áp từ v52.from = 8):
    - F3: cảnh báo khi stand_in > v52.stand_in_max_ratio_ch (15%) thời lượng một chương.
    - F4: lỗi khi cảnh stand_in nằm ở câu có tên riêng (thực thể trong facts.md) hoặc mốc giờ."""
    import coverage  # noqa: PLC0415
    scenes = [s for s in epi['scenes'] if s['start'] < content_end]
    limit = float((rz.CFG.get('v52') or {}).get('stand_in_max_ratio_ch', 0.15))
    stand = lambda s: (ctx.get(s['id']) or {}).get('stand_in') or plan.get(s['id'], {}).get('stand_in')  # noqa: E731
    # F3: tỉ lệ stand_in theo từng chương
    ch_tot, ch_st = {}, {}
    for s in scenes:
        ch = s.get('ch') or 'ch00'
        d = max(0.0, min(s['end'], content_end) - s['start'])
        ch_tot[ch] = ch_tot.get(ch, 0.0) + d
        if stand(s):
            ch_st[ch] = ch_st.get(ch, 0.0) + d
    for ch in sorted(ch_st):
        if ch_tot.get(ch) and ch_st[ch] / ch_tot[ch] > limit:
            W.append(f'{ch}: hình đứng thay (stand_in) chiếm {ch_st[ch] / ch_tot[ch]:.0%} thời lượng chương '
                     f'({ch_st[ch]:.0f}/{ch_tot[ch]:.0f} s, ngưỡng {limit:.0%}, F3 v5.2): săn thêm tư liệu đúng sự kiện')
    # F4: stand_in không nằm ở câu có tên riêng hoặc mốc giờ
    ent = coverage.entities(ep)
    words = sorted((w for sg in (tl or {}).get('segs', {}).values() for w in sg.get('words', [])), key=lambda w: w['s'])
    for s in scenes:
        if not stand(s):
            continue
        said = ' '.join(w['w'] for w in words if s['start'] - 0.2 <= w['s'] < s['end'])
        if not said:
            said = str((ctx.get(s['id']) or {}).get('text') or '')
        hit_ent = [n for n in ent if re.search(rf'\b{re.escape(n)}\b', said)]
        if hit_ent:
            E.append(f"{s['id']}: cảnh stand_in nằm ở câu có tên riêng \"{hit_ent[0]}\" (F4 v5.2): đổi sang tư liệu đúng sự kiện hoặc minh họa")
        hit_time = TIME_PAT.search(said)
        if hit_time:
            E.append(f"{s['id']}: cảnh stand_in nằm ở câu có mốc giờ \"{hit_time.group(0)}\" (F4 v5.2): đổi sang tư liệu đúng sự kiện hoặc minh họa")


def oton_v52_checks(ep, oton, foot, E, W):
    """F4 v5.2 (áp từ v52.from = 8):
    - Phụ đề tiếng gốc (sub) gắn người nói phải khớp speakers (hoặc who) trong oton.yaml.
    - Điểm cắt không cắt giữa từ theo mốc từng từ Whisper (checks.oton_cut_midword)."""
    import checks  # noqa: PLC0415
    for k, o in (oton or {}).items():
        sub = str(o.get('sub') or '')
        labels = SUB_SPEAKER.findall(sub)
        sp_raw = o.get('speakers')
        allowed = []
        if isinstance(sp_raw, list):
            allowed = [str(x).strip() for x in sp_raw if str(x).strip()]
        elif isinstance(sp_raw, str) and sp_raw.strip():
            allowed = [x.strip() for x in re.split(r'[,;/]', sp_raw) if x.strip()]
        if allowed:
            # chấp nhận khớp nguyên tên hoặc họ (từ cuối) không phân biệt hoa thường
            norm_ok = set()
            for a in allowed:
                norm_ok.add(a.lower())
                parts = a.split()
                if parts:
                    norm_ok.add(parts[-1].lower())
            for lbl in labels:
                if lbl.lower() not in norm_ok:
                    E.append(f'{k}: phụ đề tiếng gốc ghi người nói "{lbl}" không khớp speakers {allowed} trong oton.yaml (F4 v5.2)')
            if len(allowed) >= 2 and not labels:
                W.append(f'{k}: oton.yaml khai nhiều người nói {allowed} nhưng phụ đề sub chưa gắn tên người nói (F4 v5.2)')
        elif labels and o.get('who'):
            who = str(o.get('who')).split('·')[0].strip()
            if who and not ANON_WHO.search(who):
                who_toks = {t.lower() for t in re.findall(r'[A-Za-zÄÖÜäöüß\-]+', who)}
                for lbl in labels:
                    if lbl.lower() not in who_toks:
                        E.append(f'{k}: phụ đề tiếng gốc ghi người nói "{lbl}" lệch với who "{who}" trong oton.yaml (F4 v5.2)')
    E += checks.oton_cut_midword(ep, oton, foot)


def card_checks(epi, tl, minutes, E, W, strict=False):
    """Thẻ lớn (card-rules 3-4: ngân sách, ≤ 2 mỗi chương, khoảng cách, ≥ 2,5 s, không đè phụ đề tiếng gốc, không chép lời, không lấn
    vùng cuối; sổ lỗi 6) và tên chương (không Kapitel/số; nằm trọn một cảnh; thẻ không hiện lúc tên chương còn trên hình, sổ lỗi 42, 47).
    strict (từ E006, audit trước E006 vòng Fable 1): thẻ chép lời (luật cứng 4) và tên chương vắt qua điểm cắt (sổ lỗi 12) là lỗi chặn."""
    cards = sorted(epi['cards'], key=lambda c: c['at'])
    budget = 13 if minutes <= 20 else 18
    if minutes < 15:
        budget = max(1, int(minutes))
    if len(cards) > budget:
        E.append(f'{len(cards)} thẻ, vượt ngân sách {budget} cho video {minutes:.1f} phút (card-rules 3.1)')
    per_ch = {}
    chs = epi['chapters']
    for c in cards:
        ch = [x['id'] for x in chs if x['start'] <= c['at']]
        per_ch.setdefault(ch[-1] if ch else 'ch00', []).append(c)
        if c['dur'] < 2.5:
            E.append(f'thẻ "{c["text"]}" ở lại {c["dur"]} s, tối thiểu 2,5 s (card-rules 4)')
        for o in epi['otons']:
            if overlap(c['at'], c['at'] + c['dur'], o['start'], o['start'] + o['dur']):
                E.append(f'thẻ "{c["text"]}" đè phụ đề tiếng gốc (card-rules 3.5)')
        if c['at'] + c['dur'] > tl['sources_start']:
            E.append(f'thẻ "{c["text"]}" nằm trong màn hình nguồn hoặc vùng màn hình kết')
        near = ' '.join(w['w'] for sg in tl['segs'].values() for w in sg['words'] if abs(w['s'] - c['at']) < 6)
        nw = {rz.norm_word(x) for x in near.split()}
        cw = [rz.norm_word(x) for x in (c['text']).split() if rz.norm_word(x)]
        if cw and all(x in nw for x in cw) and len(cw) >= 3:
            (E if strict else W).append(f'thẻ "{c["text"]}" có vẻ chép lại lời đang đọc (card-rules 4)')
    for ch, lst in per_ch.items():
        if len(lst) > 2:
            E.append(f'{ch}: {len(lst)} thẻ, tối đa 2 mỗi chương (card-rules 3.2)')
    gap = 30 if minutes >= 15 else 20
    for x, y in zip(cards, cards[1:]):
        if y['at'] - x['at'] < gap:
            E.append(f'thẻ "{x["text"]}" và "{y["text"]}" cách {y["at"] - x["at"]:.0f} s (< {gap} s, card-rules 3.5)')
    for q in epi.get('quotes', []):
        if q['start'] + q['dur'] > tl['sources_start']:
            E.append(f'lời trích "{q["text"][:30]}" lấn vùng cuối')

    for c in epi['chapters']:  # tên chương nằm trọn trong một cảnh (lỗi gặp ở bản thử E900: chữ đè qua điểm cắt)
        if CH_NUM.match(c.get('title', '')):  # Sếp chốt 2026-12-06: thẻ chương chỉ ghi tên, không "Kapitel"/số chương
            E.append(f"tên chương {c['id']} \"{c['title']}\" có chữ Kapitel/số chương: trên hình chỉ ghi tên chương (Sếp chốt 2026-12-06)")
        t0, t1 = c['start'], c['start'] + c.get('titleDur', 3.2)
        sc = [s for s in epi['scenes'] if s['start'] < t1 and s['end'] > t0]
        if len(sc) > 1:
            (E if strict else W).append(f"tên chương {c['id']} ({t0:.1f}-{t1:.1f} s) vắt qua điểm cắt {sc[0]['id']}→{sc[1]['id']}: kéo dài cảnh đầu chương")
        for cd in epi['cards']:
            if overlap(cd['at'], cd['at'] + cd['dur'], t0, t1 + 1.5):
                E.append(f"thẻ \"{cd['text']}\" hiện lúc tên chương {c['id']} còn trên hình (cách tên chương ≥ 1,5 s; sổ lỗi 42)")
        if sc and sc[0]['kind'] == 'doc':
            W.append(f"tên chương {c['id']} đặt trên trang tài liệu sáng, khó đọc: mở chương bằng cảnh tư liệu")
    return cards, budget


def reuse_errors(cuts, plan):
    """Luật 1: mỗi đoạn nguồn chỉ dùng một lần. Khoảng nguồn của cảnh clip là in..in+dur×speed (rz.src_span, khớp prep_assets:
    cảnh 4 s phát 0,5× chỉ lấy 2 s nguồn). Kèm kiểm speed hợp lệ (rz.SPEED_RANGE)."""
    E, by_src = [], {}
    for c in cuts:
        by_src.setdefault(c['src'], []).append(c)
        if rz.speed_problem(c.get('speed')):
            E.append(f"{c['id']}: {rz.speed_problem(c.get('speed'))} (cảnh clip phát nhanh/chậm trong khoảng {rz.SPEED_RANGE[0]}-{rz.SPEED_RANGE[1]})")
    for k, lst in by_src.items():
        lst.sort(key=lambda c: c['in'])
        for x, y in zip(lst, lst[1:]):
            if overlap(*rz.src_span(x), *rz.src_span(y)) and not any((plan.get(z['id']) or {}).get(f) for z in (x, y) for f in ('reuse_ok', 'hook_reuse')):
                E.append(f"{x['id']} và {y['id']}: dùng chồng đoạn {k} {y['in']:.1f}s (luật 1; nếu thật cần thì ghi reuse_ok kèm lý do)")
    return E


def _shift_at(ref, delta: float):
    """Dịch mốc `at` trong edl.json thêm `delta` giây (dương = muộn hơn, âm = sớm hơn), luôn giữ phần thập phân cho timeline.py."""
    if isinstance(ref, (int, float)):
        return round(max(0.0, float(ref) + delta), 2)
    m = re.match(r'^(.*?)([+-]\d+\.\d+)?$', str(ref).strip())
    if not m:
        return ref
    base, off = m.group(1), float(m.group(2) or 0.0)
    new_off = round(off + delta, 2)
    if abs(new_off) < 0.01:
        return base
    return f'{base}{new_off:+.2f}'


def _shot_allows(sdb: dict, sc: dict, new_dur: float) -> bool:
    """True nếu không có shots.json, cảnh không phải clip, hoặc kéo dài tới new_dur vẫn nằm trọn trong cùng cảnh danh mục."""
    if not sdb or sc.get('kind') != 'clip' or not sc.get('src') or sc.get('in') is None:
        return True
    import shots as _shots  # noqa: PLC0415
    t0 = float(sc['in'])
    sp = rz.clip_speed(sc)
    return bool(_shots.within(sdb, sc['src'], t0, t0 + new_dur * sp))


def _is_special_scene(sc: dict) -> bool:
    """Cảnh mang yếu tố cấu trúc không nên xóa/gộp tự động."""
    return bool(sc.get('hero') or sc.get('infocard') or sc.get('speaker_shot') or sc.get('kind') in ('illus', 'sabaan', 'doc'))


def _png_alpha_bounds(ep: Path, img_id: str, w_px: float, amin: int) -> tuple[int, int, int, int] | None:
    """Đo (top_px, bottom_px, w_px, h_px) thực tế của điểm ảnh alpha > amin trong PNG đã co theo bề rộng w_px."""
    from PIL import Image  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    for p in (ep / 'build' / 'public' / 'img' / f'{img_id}.png', ep / 'media' / 'img' / f'{img_id}.png'):
        if p.exists():
            try:
                with Image.open(p) as im:
                    a = im.convert('RGBA').getchannel('A')
                wi = max(1, round(w_px))
                hi = max(1, round(a.height * wi / a.width))
                arr = np.asarray(a.resize((wi, hi), Image.BILINEAR)) > amin
                ys = np.where(arr.any(axis=1))[0]
                if len(ys):
                    return int(ys[0]), int(ys[-1]), wi, hi
                return None
            except OSError:
                return None
    return None


def _relocate_callout(c: dict, other_boxes: list, mask, safe: int, gap_min: float) -> dict | None:
    """Tìm vị trí mới cho chú thích kỹ thuật v5.9 (đúng 45°, ngang 40-180 px, trong khung, không chạm logo/hộp chữ khác/vật)."""
    ax, ay = float(c['ax']), float(c['ay'])
    # ưu tiên hướng góc phần tư hiện tại trước, rồi 3 góc còn lại
    cur_sx = 1 if float(c.get('ex', ax + 80)) >= ax else -1
    cur_sy = 1 if float(c.get('ey', ay - 80)) >= ay else -1
    quads = [(cur_sx, cur_sy), (-cur_sx, cur_sy), (cur_sx, -cur_sy), (-cur_sx, -cur_sy)]
    for leg in (75, 105, 135, 165):
        for hl in (60, 95, 130):
            for sx, sy in quads:
                ex = round(ax + sx * leg)
                ey = round(ay + sy * leg)
                lx = round(ex + sx * hl)
                cand = {**c, 'ex': ex, 'ey': ey, 'lx': lx}
                b = callout_box(cand)
                if b[0] < 16 or b[2] > FW - 16 or b[1] < 16 or b[3] > safe - 2:
                    continue
                if _gap(b, LOGO_BOX) < gap_min:
                    continue
                if any(_gap(b, ob) < gap_min for ob in other_boxes):
                    continue
                if mask is not None:
                    X0, Y0, X1, Y1 = (int(round(v)) for v in (b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8))
                    sub = mask[max(0, Y0):min(FH, Y1), max(0, X0):min(FW, X1)]
                    area = max(1, (X1 - X0) * (Y1 - Y0))
                    if int(sub.sum()) > 0.005 * area:
                        continue
                    y_int = int(round(ey))
                    if 0 <= y_int < FH:
                        xs = slice(max(0, int(min(ex, lx))), min(FW, int(max(ex, lx))))
                        if int(mask[y_int, xs].sum()) > 0:
                            continue
                    n = max(1, int(max(abs(ex - ax), abs(ey - ay))))
                    inside = sum(1 for k in range(1, n + 1)
                                 if 0 <= int(ay + (ey - ay) * k / n) < FH and 0 <= int(ax + (ex - ax) * k / n) < FW
                                 and mask[int(ay + (ey - ay) * k / n), int(ax + (ex - ax) * k / n)]) * math.sqrt(2)
                    if inside > 120:
                        continue
                return cand
    return None


def auto_fix_edl(ep: Path, plan: dict, epi: dict, tl: dict, foot: dict, imgs: dict) -> tuple[dict, list[str], list[str]]:
    """Tự sửa an toàn & idempotent các lỗi cơ học phổ biến trong edl.json (v5.3, Sếp duyệt 2026-12-11).
    Chỉ sửa cơ học (nhịp < 1 s, chuỗi > 3 cảnh < 2 s, đẩy vật chính khỏi vùng đáy < 180 px, chồng lấn thẻ/callout v5.9,
    thiếu/sai trường chuẩn); KHÔNG bịa dữ kiện, KHÔNG đổi lời hay ngữ nghĩa. Trả (plan_mới, đã_sửa, cần_AI)."""
    fixed = copy.deepcopy(plan)
    applied: list[str] = []
    skipped: list[str] = []
    scenes_raw = fixed.get('scenes') or []
    if not scenes_raw or not epi or not epi.get('scenes'):
        return fixed, applied, skipped

    content_end = float((tl or {}).get('sources_start', epi.get('duration', 1e9)))
    by_epi = {s['id']: s for s in epi['scenes']}
    chs_t = sorted(epi.get('chapters') or [], key=lambda c: c['start'])
    tl_chs = (tl or {}).get('chapters') or []
    sdb = rz.load_json(ep / 'qa' / 'shots.json', {}) or {}
    c6 = rz.cards6(ep)
    c59 = rz.cards59(ep)
    V = _v59()
    P = rz.CFG['pace']
    K_ic = rz.CFG['infocards']
    K_dl = rz.CFG['doc_look']
    K_cap = rz.CFG['captions']
    floor = FH - int(V.get('sabaan_min_bottom_px', 180))
    safe = FH - int(V.get('bottom_safe_px', 40))
    gap_min = float(V.get('text_gap_px', 12))
    tol = float(V.get('callout_angle_tol', 6))
    amin = int(V.get('alpha_min', 32))

    # --- 1. Trường chuẩn / nhãn cấm / khóa thừa cơ học ---
    seen_caps: dict[str, str] = {}
    for s in scenes_raw:
        sid = s.get('id', '?')
        es = by_epi.get(sid)
        if not rz.symbolbild_legacy(ep) and s.get('label') == 'symbolbild':
            s.pop('label', None)
            applied.append(f'{sid}: bỏ nhãn cấm label="symbolbild" (từ E002 chỉ dùng stand_in)')
        if not rz.ai_label_legacy(ep) and s.get('label') == 'ki':
            s.pop('label', None)
            applied.append(f'{sid}: bỏ nhãn cấm label="ki" (từ E002 không nhãn báo AI trên hình)')
        if rz.pace(ep) and 'short_ok' in s:
            s.pop('short_ok', None)
            applied.append(f'{sid}: bỏ trường cũ short_ok (đã thay bằng luật nhịp cảnh)')
        if es and es.get('start', 0) < content_end and s.get('ch'):
            exp = [c['id'] for c in chs_t if c['start'] <= es['start'] + 0.05]
            exp_id = exp[-1] if exp else (tl_chs[0]['id'] if tl_chs else 'ch00')
            if s['ch'] != exp_id and not (exp_id == 'ch00' and s['ch'] in ('', 'ch00')):
                old_ch = s.pop('ch')
                applied.append(f'{sid}: bỏ ô ch="{old_ch}" lệch chương theo thời gian ({exp_id}) để timeline.py tự gán')
        if s.get('kind') == 'clip' and s.get('push') and es:
            d = min(es['end'], content_end) - es['start']
            if d < K_dl['push_min'] - 0.01:
                s.pop('push', None)
                applied.append(f'{sid}: bỏ push trên clip {d:.1f} s (< {K_dl["push_min"]:.0f} s, M4)')
        if isinstance(s.get('caption'), str):
            norm_c = re.sub(r'\s+', ' ', s['caption']).strip()
            if norm_c != s['caption']:
                s['caption'] = norm_c
                applied.append(f'{sid}: chuẩn hóa khoảng trắng caption')
            low_c = norm_c.lower()
            if low_c and low_c in seen_caps:
                s.pop('caption', None)
                applied.append(f'{sid}: bỏ caption trùng lặp nguyên văn với {seen_caps[low_c]}')
            elif low_c:
                seen_caps[low_c] = sid
        if c6 and isinstance(s.get('infocard'), dict):
            ic = s['infocard']
            extra = sorted(set(ic) - IC_KEYS)
            if extra:
                for k in extra:
                    ic.pop(k, None)
                applied.append(f'{sid}: bỏ khóa lạ {extra} trong infocard')
            if isinstance(ic.get('text'), str):
                nt = re.sub(r'\s+', ' ', ic['text']).strip()
                if nt != ic['text']:
                    ic['text'] = nt
                    applied.append(f'{sid}: chuẩn hóa khoảng trắng infocard.text')
        if s.get('kind') == 'illus':
            il = s.setdefault('illus', {})
            if il.get('method') not in ('a', 'b', 'c', 'd'):
                lays = il.get('layers') or []
                subj_lays = [ly for ly in lays if isinstance(ly, dict) and ly.get('role', 'subject') != 'bg']
                if any((imgs or {}).get(ly.get('img'), {}).get('origin') == 'ai' for ly in subj_lays):
                    il['method'] = 'c'
                    applied.append(f'{sid}: bổ sung trường chuẩn illus.method="c"')
                elif subj_lays:
                    il['method'] = 'b'
                    applied.append(f'{sid}: bổ sung trường chuẩn illus.method="b"')
                elif rz.ep_num(ep) >= _no_svg_from():
                    skipped.append(f'{sid}: cảnh illus thiếu lớp PNG chủ thể (cấm gán illus.method="a" SVG từ E011+; cần AI bổ sung PNG 3D 9router [method="c"] hoặc ảnh thật NASA/ESA xóa nền [method="b"])')
                else:
                    il['method'] = 'a'
                    applied.append(f'{sid}: bổ sung trường chuẩn illus.method="a"')
            if not s.get('illus_reason') and rz.v3(ep):
                skipped.append(f'{sid}: thiếu illus_reason (cần AI ghi lý do nội dung)')
            # v5.9: đổi vòng tròn nét đứt sang khung 4 góc brackets
            if c59 and V.get('ban_dashed_circle', True):
                kept_items, converted = [], []
                for it in il.get('items') or []:
                    if isinstance(it, dict) and it.get('tag') == 'circle' and it.get('dashed'):
                        cx = float(it.get('x', it.get('cx', 960)))
                        cy = float(it.get('y', it.get('cy', 540)))
                        r = max(20.0, float(it.get('r', 60)))
                        br = {'x': round(cx - r), 'y': round(cy - r), 'w': round(2 * r), 'h': round(2 * r)}
                        if 'at' in it:
                            br['at'] = it['at']
                        if it.get('color') == 'red':
                            br['tone'] = 'danger'
                        il.setdefault('brackets', []).append(br)
                        converted.append(br)
                    else:
                        kept_items.append(it)
                if converted:
                    il['items'] = kept_items
                    applied.append(f'{sid}: chuyển {len(converted)} vòng tròn nét đứt (circle dashed) sang brackets 4 góc (v5.9)')

    # thẻ lớn góc phải trên (tr) đè logo → dời sang góc trái trên (tl)
    for c in fixed.get('cards') or []:
        if isinstance(c, dict) and c.get('pos') == 'tr':
            c['pos'] = 'tl'
            applied.append(f'thẻ "{c.get("text", "")}": đổi pos "tr" → "tl" tránh logo R góc phải trên')

    # --- 2. Đẩy vật chính sa bàn / minh họa khỏi vùng đáy < 180 px (v5.9) ---
    if c59:
        for s in scenes_raw:
            sid = s.get('id', '?')
            if s.get('kind') == 'illus':
                for ly in (s.get('illus') or {}).get('layers', []):
                    if ly.get('role', 'subject') == 'bg' or not all(isinstance(ly.get(k), (int, float)) for k in ('x', 'y', 'w')):
                        continue
                    img_id = ly.get('img', '')
                    bnds = _png_alpha_bounds(ep, img_id, ly['w'] * FW, amin)
                    h_frac = float(ly.get('h', ly['w']))
                    y0 = (float(ly['y']) - h_frac / 2.0) * FH
                    if bnds:
                        top_px, bot_px, _, hi = bnds
                        low = y0 + bot_px
                        top_abs = y0 + top_px
                    else:
                        low = (float(ly['y']) + h_frac / 2.0) * FH
                        top_abs = y0
                    if low > floor:
                        shift_px = (low - floor) + 12.0
                        old_y, old_w = ly['y'], ly['w']
                        if top_abs - shift_px < 40.0 and low > top_abs:
                            # vật quá cao: co nhẹ tỉ lệ + kéo lên để lọt gọn trong [40, floor - 12]
                            avail = max(120.0, (floor - 12.0) - 40.0)
                            scale = min(0.95, avail / max(1.0, low - top_abs))
                            ly['w'] = round(float(ly['w']) * scale, 4)
                            if 'h' in ly:
                                ly['h'] = round(float(ly['h']) * scale, 4)
                            new_h_frac = float(ly.get('h', ly['w']))
                            ly['y'] = round(max(0.08 + new_h_frac / 2.0, (floor - 12.0) / FH - (new_h_frac / 2.0)), 4)
                            applied.append(f'{sid}: đẩy & co lớp {img_id} khỏi vùng đáy < 180 px (y {old_y}→{ly["y"]}, w {old_w}→{ly["w"]})')
                        else:
                            ly['y'] = round(float(ly['y']) - shift_px / FH, 4)
                            applied.append(f'{sid}: đẩy lớp {img_id} lên khỏi vùng đáy < 180 px (y {old_y}→{ly["y"]}, đáy {low:.0f}→≤{floor} px)')
            elif s.get('kind') == 'sabaan':
                for it in (s.get('sabaan') or {}).get('items', []):
                    if not all(isinstance(it.get(k), (int, float)) for k in ('x', 'y', 'w')):
                        continue
                    img_id = it.get('img', '')
                    bnds = _png_alpha_bounds(ep, img_id, it['w'] * FW, amin)
                    for target_obj, lbl in [(it, 'vị trí đầu')] + ([(it['moveTo'], 'moveTo')] if isinstance(it.get('moveTo'), dict) and isinstance(it['moveTo'].get('y'), (int, float)) else []):
                        cy = float(target_obj['y']) * FH
                        if bnds:
                            top_px, bot_px, _, hi = bnds
                            low = (cy - hi / 2.0) + bot_px
                            top_abs = (cy - hi / 2.0) + top_px
                        else:
                            hi = float(it['w']) * FW
                            low = cy + hi / 2.0
                            top_abs = cy - hi / 2.0
                        if low > floor:
                            shift_px = (low - floor) + 12.0
                            old_y = target_obj['y']
                            if top_abs - shift_px < 40.0 and target_obj is it:
                                avail = max(120.0, (floor - 12.0) - 40.0)
                                scale = min(0.95, avail / max(1.0, low - top_abs))
                                it['w'] = round(float(it['w']) * scale, 4)
                            target_obj['y'] = round(max(0.12, float(target_obj['y']) - shift_px / FH), 4)
                            applied.append(f'{sid}: đẩy vật sa bàn {img_id} ({lbl}) khỏi vùng đáy < 180 px (y {old_y}→{target_obj["y"]})')

    # --- 3. Xử lý chồng lấn thẻ & chú thích v5.9 cơ học ---
    if c6 or c59:
        otons = epi.get('otons') or []
        first_id = next((x['id'] for x in epi['scenes'] if x['kind'] != 'black'), None)
        first_end = by_epi[first_id]['end'] if first_id in by_epi else 0.0
        by_raw = {s['id']: s for s in scenes_raw}

        for s in scenes_raw:
            sid = s.get('id', '?')
            es = by_epi.get(sid)
            if not es or es['start'] >= content_end:
                continue
            sdur = min(es['end'], content_end) - es['start']
            # (3a) infocard timing/dur & chapter title overlap
            if c6 and isinstance(s.get('infocard'), dict):
                ic = s['infocard']
                d0, d1 = (V['card_dur'] if c59 else (K_ic['dur_min'], K_ic['dur_max']))
                at_rel = float(ic.get('at', 0.0))
                if c59 and 'dur' in ic:
                    cur_d = float(ic['dur'])
                    eff_d = min(cur_d, sdur - at_rel)
                    if not (d0 - 0.01 <= eff_d <= d1 + 0.01):
                        if sdur >= d0:
                            ic.pop('dur', None)
                            if sdur - at_rel < d0:
                                ic['at'] = round(max(0.0, sdur - d0), 2)
                            applied.append(f'{sid}: bỏ dur cứng trên infocard để máy tự tính 3-6 s gọn trong cảnh (v5.9)')
                elif not c59 and 'dur' in ic:
                    cur_d = float(ic['dur'])
                    clamped = round(max(d0, min(d1, cur_d, sdur - at_rel)), 2)
                    if abs(clamped - cur_d) >= 0.05 and d0 - 0.01 <= clamped <= d1 + 0.01:
                        ic['dur'] = clamped
                        applied.append(f'{sid}: kẹp infocard.dur {cur_d:.1f}→{clamped:.1f} s')
                # chồng tên chương → dời sang sau tên chương nếu cảnh còn đủ >= d0
                ic_start = es['start'] + float(ic.get('at', 0.0))
                ic_dur = float(ic.get('dur', rz.v59_dur(ic.get('text', '')) if c59 else K_ic['dur']))
                for ch in chs_t:
                    t_end = ch['start'] + float(ch.get('titleDur', 3.2)) + 0.35
                    if overlap(ic_start, ic_start + ic_dur, ch['start'], t_end):
                        new_at = round(max(0.0, t_end - es['start']), 2)
                        if es['end'] - (es['start'] + new_at) >= d0:
                            ic['at'] = new_at
                            applied.append(f'{sid}: dời infocard.at={new_at} s ra sau tên chương {ch["id"]}')
                        else:
                            skipped.append(f'{sid}: infocard chồng tên chương {ch["id"]} nhưng cảnh quá ngắn để dời')
                        break

            # (3b) hero card (v5.9): hook timing, chapter overlap, dur, bl↔tl collision flip
            if c59 and isinstance(s.get('hero'), dict):
                h = s['hero']
                lo_h, hi_h = V.get('hero_dur', [3.5, 6.0])
                after = float(V.get('hook_card_after_cut', 0.3))
                by_lim = float(V.get('hook_card_by', 7.0))
                h_start = es['start'] + float(h.get('at', 0.0))
                if sid != first_id and h_start <= by_lim + 0.01 and h_start < first_end + after - 0.01:
                    new_at = round(max(0.0, first_end + after - es['start']), 2)
                    if es['start'] + new_at <= by_lim + 0.01:
                        h['at'] = new_at
                        applied.append(f'{sid}: chỉnh hero.at={new_at} s để bật từ lần chuyển cảnh đầu + {after} s (v5.9)')
                if 'dur' in h:
                    hd = float(h['dur'])
                    if not (lo_h - 0.01 <= min(hd, es['end'] - (es['start'] + float(h.get('at', 0.0)))) <= hi_h + 0.01) and sdur >= lo_h:
                        h.pop('dur', None)
                        applied.append(f'{sid}: bỏ hero.dur cứng ({hd:.1f} s) để máy tự tính {lo_h:g}-{hi_h:g} s (v5.9)')
                h_start = es['start'] + float(h.get('at', 0.0))
                h_dur = float(h.get('dur', rz.v59_dur(f"{h.get('kicker', '')}{h.get('head', '')}", 'hero')))
                for ch in chs_t:
                    t_end = ch['start'] + float(ch.get('titleDur', 3.2)) + 0.35
                    if overlap(h_start, h_start + h_dur, ch['start'], t_end):
                        new_at = round(max(0.0, t_end - es['start']), 2)
                        if es['end'] - (es['start'] + new_at) >= lo_h:
                            h['at'] = new_at
                            applied.append(f'{sid}: dời hero.at={new_at} s ra sau tên chương {ch["id"]}')
                        break
                # lật pos bl ↔ tl nếu chồng infocard/caption góc dưới trái
                has_bl_card = bool(s.get('infocard') or s.get('caption'))
                if has_bl_card and h.get('pos', 'bl') == 'bl':
                    hb = hero_box({**h, 'at': 'bl'})
                    txt2 = (s.get('infocard') or {}).get('text') or s.get('caption') or ''
                    c2b = card2_box(txt2, top=False)
                    if _gap(hb, c2b) < gap_min:
                        h['pos'] = 'tl'
                        applied.append(f'{sid}: đổi hero.pos "bl" → "tl" tránh chồng thẻ/chú thích góc dưới trái (v5.9)')

            # (3c) callouts v5.9: ép góc 45°, đoạn ngang 40-180 px, né vùng đáy 40 px / logo / hộp chữ / vật
            if c59:
                call_lists = []
                if isinstance((s.get('illus') or {}).get('callouts'), list):
                    call_lists.append(s['illus']['callouts'])
                if isinstance(s.get('callouts'), list):
                    call_lists.append(s['callouts'])
                if call_lists:
                    W_dummy: list[str] = []
                    es_eff = copy.deepcopy(es)
                    if es_eff.get('kind') == 'illus' and isinstance(s.get('illus'), dict):
                        by_img = {ly.get('img'): ly for ly in (s['illus'].get('layers') or []) if isinstance(ly, dict)}
                        for ely in (es_eff.get('illus') or {}).get('layers', []):
                            img_k = Path(str(ely.get('src', ''))).stem
                            if img_k in by_img:
                                for fk in ('x', 'y', 'w', 'h'):
                                    if fk in by_img[img_k]:
                                        ely[fk] = by_img[img_k][fk]
                    elif es_eff.get('kind') == 'sabaan' and isinstance(s.get('sabaan'), dict):
                        for eit, sit in zip((es_eff.get('sabaan') or {}).get('items', []), s['sabaan'].get('items') or []):
                            for fk in ('x', 'y', 'w'):
                                if fk in sit:
                                    eit[fk] = sit[fk]
                            if isinstance(sit.get('moveTo'), dict) and isinstance(eit.get('moveTo'), dict):
                                for fk in ('x', 'y'):
                                    if fk in sit['moveTo']:
                                        eit['moveTo'][fk] = sit['moveTo'][fk]
                    mask, _ = object_mask(ep, es_eff, s, W_dummy)
                    fixed_boxes = []
                    in_ot = lambda a, b: any(overlap(a, b, o['start'], o['start'] + o['dur']) for o in otons)  # noqa: E731
                    if s.get('infocard'):
                        ic_s = es['start'] + float(s['infocard'].get('at', 0.0))
                        ic_e = ic_s + float(s['infocard'].get('dur', 3.5))
                        fixed_boxes.append(card2_box(s['infocard'].get('text', ''), top=in_ot(ic_s, ic_e)))
                    if s.get('caption'):
                        fixed_boxes.append(card2_box(s['caption'], top=in_ot(es['start'], es['start'] + float(K_cap.get('show', 3.5)))))
                    if s.get('hero'):
                        h0 = s['hero']
                        fixed_boxes.append(hero_box({**h0, 'at': h0.get('pos', 'bl')}))
                    placed_boxes = list(fixed_boxes)
                    for clist in call_lists:
                        for c in clist:
                            if not all(isinstance(c.get(k), (int, float)) for k in ('ax', 'ay', 'ex', 'ey', 'lx')):
                                continue
                            ax, ay, ex, ey, lx = float(c['ax']), float(c['ay']), float(c['ex']), float(c['ey']), float(c['lx'])
                            dx, dy = abs(ex - ax), abs(ey - ay)
                            ang = math.degrees(math.atan2(dy, dx)) if dx or dy else 0.0
                            hl = abs(lx - ex)
                            geom_bad = not (60 - 0.5 <= math.hypot(dx, dy) <= 255) or abs(ang - 45) > tol or not (40 - 0.5 <= hl <= 180 + 0.5)
                            b = callout_box(c)
                            pos_bad = (b[3] > safe + 0.5 or _gap(b, LOGO_BOX) < 0 or any(_gap(b, ob) < gap_min - 0.01 for ob in placed_boxes))
                            mask_bad = False
                            if mask is not None and not pos_bad:
                                X0, Y0, X1, Y1 = (int(round(v)) for v in (b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8))
                                sub = mask[max(0, Y0):min(FH, Y1), max(0, X0):min(FW, X1)]
                                area = max(1, (X1 - X0) * (Y1 - Y0))
                                if int(sub.sum()) > 0.005 * area:
                                    mask_bad = True
                                else:
                                    y_int = int(round(ey))
                                    if 0 <= y_int < FH:
                                        xs = slice(max(0, int(min(ex, lx))), min(FW, int(max(ex, lx))))
                                        if int(mask[y_int, xs].sum()) > 0:
                                            mask_bad = True
                            if geom_bad or pos_bad or mask_bad:
                                reloc = _relocate_callout(c, placed_boxes, mask, safe, gap_min)
                                if reloc is not None:
                                    old_pos = f'({c["ex"]},{c["ey"]},{c["lx"]})'
                                    c['ex'], c['ey'], c['lx'] = reloc['ex'], reloc['ey'], reloc['lx']
                                    applied.append(f'{sid}: chỉnh callout "{c.get("text", "")}" {old_pos}→({c["ex"]},{c["ey"]},{c["lx"]}) (45°/né chồng lấn v5.9)')
                                else:
                                    # tối thiểu vẫn chuẩn hóa góc 45° + đoạn ngang nếu chỉ lỗi hình học
                                    if geom_bad and not pos_bad and not mask_bad:
                                        sx = 1 if ex >= ax else -1
                                        sy = 1 if ey >= ay else -1
                                        leg = min(180, max(60, round((dx + dy) / 2.0)))
                                        nhl = min(180, max(40, round(hl)))
                                        c['ex'], c['ey'] = round(ax + sx * leg), round(ay + sy * leg)
                                        c['lx'] = round(c['ex'] + sx * nhl)
                                        applied.append(f'{sid}: chuẩn hóa hình học 45°/đoạn ngang cho callout "{c.get("text", "")}"')
                                    else:
                                        skipped.append(f'{sid}: không tìm được vị trí tự động cho callout "{c.get("text", "")}" (cần chỉnh tay/AI)')
                            placed_boxes.append(callout_box(c))

        # (3d) Hai lớp chữ góc dưới trái (infocard/caption) chồng nhau < 0,3 s → đẩy at của thẻ sau hoặc thu gọn dur thẻ trước
        if c6:
            bl_layers = []
            for s in scenes_raw:
                es = by_epi.get(s.get('id', ''))
                if not es or es['start'] >= content_end:
                    continue
                if s.get('caption') and not s.get('infocard'):
                    bl_layers.append((es['start'], es['start'] + float(K_cap.get('show', 3.5)), s['id'], 'caption'))
                elif isinstance(s.get('infocard'), dict):
                    ic = s['infocard']
                    t0 = es['start'] + float(ic.get('at', 0.0))
                    d0_ic = float(ic.get('dur', rz.v59_dur(ic.get('text', '')) if c59 else K_ic['dur']))
                    bl_layers.append((t0, t0 + d0_ic, s['id'], 'infocard'))
            bl_layers.sort()
            ic_gap = float(K_ic.get('gap', 0.3))
            dmin_ic = float(V['card_dur'][0] if c59 else K_ic['dur_min'])
            for (a0, a1, ia, ka), (b0, b1, ib, kb) in zip(bl_layers, bl_layers[1:]):
                if b0 < a1 + ic_gap - 0.01:
                    need = round((a1 + ic_gap + 0.05) - b0, 2)
                    sb = by_raw.get(ib)
                    esb = by_epi.get(ib)
                    if kb == 'infocard' and sb and esb and esb['end'] - (b0 + need) >= dmin_ic:
                        sb['infocard']['at'] = round(float(sb['infocard'].get('at', 0.0)) + need, 2)
                        applied.append(f'{ib}: đẩy infocard.at thêm +{need:.2f} s để cách {ka} của {ia} ≥ {ic_gap} s')
                    else:
                        sa = by_raw.get(ia)
                        if ka == 'infocard' and sa and (a1 - a0) - need >= dmin_ic:
                            sa['infocard']['dur'] = round(max(dmin_ic, (b0 - ic_gap - 0.05) - a0), 2)
                            applied.append(f'{ia}: rút gọn infocard.dur còn {sa["infocard"]["dur"]:.2f} s để cách {kb} của {ib} ≥ {ic_gap} s')

    # --- 4. Nhịp cảnh: cảnh < 1 s và > 3 cảnh < 2 s liền nhau (luật pace, từ E002) ---
    if rz.pace(ep):
        min_sc = float(P.get('min_scene', 1.0))
        short_lt = float(P.get('short_lt', 2.0))
        run_max = int(P.get('short_run_max', 3))
        # dựng danh sách làm việc (index trong scenes_raw, start, end, ch) cho các cảnh trước content_end
        work = []
        for s in scenes_raw:
            es = by_epi.get(s.get('id', ''))
            if es:
                work.append({'s': s, 'start': float(es['start']), 'end': min(float(es['end']), content_end) if es['start'] < content_end else float(es['end']),
                             'ch': es.get('ch') or s.get('ch') or '', 'in_content': es['start'] < content_end})

        # 4a. Cảnh < 1 s: gộp an toàn vào cảnh liền trước (cùng chương, không phải cảnh đặc biệt) hoặc dịch nhẹ mốc biên
        i = 0
        while i < len(work):
            w = work[i]
            dur_w = w['end'] - w['start']
            if not w['in_content'] or w['s'].get('kind') == 'black' or dur_w >= min_sc - 0.01:
                i += 1
                continue
            sid = w['s'].get('id', '?')
            merged = False
            if i > 0 and work[i - 1]['ch'] == w['ch'] and work[i - 1]['s'].get('kind') != 'black' and not _is_special_scene(w['s']):
                prev_w = work[i - 1]
                new_prev_dur = (w['end'] - prev_w['start'])
                if _shot_allows(sdb, prev_w['s'], new_prev_dur):
                    prev_w['end'] = w['end']
                    work.pop(i)
                    applied.append(f'{sid}: gộp cảnh ngắn {dur_w:.2f} s (< {min_sc:.0f} s) vào cảnh liền trước {prev_w["s"].get("id")}')
                    merged = True
            if merged:
                continue
            # nếu không gộp được vào trước (vd cảnh đặc biệt hoặc đầu chương): thử đẩy mốc cảnh sau muộn hơn hoặc kéo mốc cảnh này sớm hơn
            need = round(min_sc + 0.08 - dur_w, 2)
            if i + 1 < len(work) and work[i + 1]['in_content'] and work[i + 1]['ch'] == w['ch'] and (work[i + 1]['end'] - work[i + 1]['start']) - need >= 1.5 and work[i + 1]['s'].get('at') is not None:
                nxt = work[i + 1]
                nxt['s']['at'] = _shift_at(nxt['s']['at'], +need)
                w['end'] = round(w['end'] + need, 3)
                nxt['start'] = w['end']
                applied.append(f'{sid}: đẩy mốc {nxt["s"].get("id")} +{need:.2f} s để {sid} đủ ≥ {min_sc:.0f} s ({dur_w:.2f}→{w["end"] - w["start"]:.2f} s)')
            elif i > 0 and work[i - 1]['ch'] == w['ch'] and (work[i - 1]['end'] - work[i - 1]['start']) - need >= 1.5 and w['s'].get('at') is not None:
                prev_w = work[i - 1]
                w['s']['at'] = _shift_at(w['s']['at'], -need)
                prev_w['end'] = round(prev_w['end'] - need, 3)
                w['start'] = prev_w['end']
                applied.append(f'{sid}: kéo mốc {sid} -{need:.2f} s để đủ ≥ {min_sc:.0f} s ({dur_w:.2f}→{w["end"] - w["start"]:.2f} s)')
            else:
                skipped.append(f'{sid}: cảnh {dur_w:.2f} s (< {min_sc:.0f} s) không thể tự gộp/dịch an toàn (cần AI sửa)')
            i += 1

        # 4b. > 3 cảnh < 2 s liền nhau (không montage_ok): gộp cặp an toàn trong chuỗi để phá chuỗi thành ≤ 3
        changed_run = True
        while changed_run:
            changed_run = False
            run_idx: list[int] = []
            for idx in range(len(work) + 1):
                w = work[idx] if idx < len(work) else None
                is_short = bool(w and w['in_content'] and w['s'].get('kind') != 'black' and (w['end'] - w['start']) < short_lt - 0.01)
                if is_short:
                    run_idx.append(idx)
                    continue
                if len(run_idx) > run_max:
                    montage_all = all(isinstance(work[k]['s'].get('montage_ok'), str) and work[k]['s']['montage_ok'].strip() for k in run_idx)
                    if not montage_all:
                        # ưu tiên gộp cặp tại điểm phá chuỗi (run_idx[2] + run_idx[3]), rồi các cặp khác cùng chương
                        cand_pos = [min(run_max, len(run_idx) - 1)] + [p for p in range(1, len(run_idx)) if p != min(run_max, len(run_idx) - 1)]
                        broke = False
                        for pos in cand_pos:
                            k_drop = run_idx[pos]
                            k_keep = run_idx[pos - 1]
                            wd, wk = work[k_drop], work[k_keep]
                            if wd['ch'] == wk['ch'] and not _is_special_scene(wd['s']) and _shot_allows(sdb, wk['s'], wd['end'] - wk['start']):
                                wk['end'] = wd['end']
                                drop_id = wd['s'].get('id', '?')
                                keep_id = wk['s'].get('id', '?')
                                work.pop(k_drop)
                                applied.append(f'{keep_id}+{drop_id}: gộp để phá chuỗi {len(run_idx)} cảnh < {short_lt:.0f} s liền nhau (tối đa {run_max})')
                                changed_run = True
                                broke = True
                                break
                        if broke:
                            break
                        skipped.append(f'{work[run_idx[0]]["s"].get("id")}..{work[run_idx[-1]]["s"].get("id")}: chuỗi {len(run_idx)} cảnh < {short_lt:.0f} s không tự gộp được (cần AI sửa hoặc khai montage_ok)')
                run_idx = []

        # giữ nguyên mọi cảnh không có trong by_epi nếu có (tránh mất cảnh ngoài timeline)
        untracked = [s for s in scenes_raw if s.get('id', '') not in by_epi]
        fixed['scenes'] = [w['s'] for w in work] + untracked

    return fixed, applied, skipped


def fallback_rejected_image_checks(plan_raw: dict, imgs: dict, E: list[str]):
    """Khóa kép X6: chặn cứng mọi cảnh trong edl.json còn tham chiếu ảnh AI đã bị gắn `fallback` hoặc `rejected` trong images.yaml."""
    if not isinstance(imgs, dict):
        return
    bad = {}
    for k, v in imgs.items():
        if isinstance(v, dict) and (v.get('fallback') or v.get('rejected')):
            ks = str(k)
            tags = [t for t in (f"fallback={v.get('fallback')}" if v.get('fallback') else '',
                                'rejected' if v.get('rejected') else '') if t]
            info = (ks, ', '.join(tags))
            bad[ks] = info
            bad[f'{ks}.png'] = info
            bad[f'img/{ks}.png'] = info
            if v.get('file'):
                fp = Path(str(v['file']))
                bad[str(v['file'])] = info
                bad[fp.name] = info
                bad[fp.stem] = info
    if not bad:
        return

    def _refs(o):
        if isinstance(o, dict):
            for kk, vv in o.items():
                if kk in ('src', 'img', 'bg', 'file', 'image') and isinstance(vv, str) and vv:
                    yield vv
                else:
                    yield from _refs(vv)
        elif isinstance(o, list):
            for vv in o:
                yield from _refs(vv)

    for s in (plan_raw or {}).get('scenes') or []:
        sid = s.get('id', '?')
        reported = set()
        for r in _refs(s):
            p = Path(r)
            hit = bad.get(r) or bad.get(p.name) or bad.get(p.stem)
            if hit and hit[0] not in reported:
                reported.add(hit[0])
                E.append(f"{sid}: cảnh còn tham chiếu ảnh '{hit[0]}' đã bị gắn {hit[1]} trong images.yaml "
                         "(phải thay sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền trong edl.json trước khi qua cổng; cấm rơi về nền đen + SVG)")


def error_signature(errors: list[str]) -> str:
    """Space Studio Core v1.2.0: chữ ký chuẩn hóa của tập lỗi plan_lint để phát hiện lỗi lặp giống hệt vòng trước."""
    norm = sorted(re.sub(r'\s+', ' ', str(x).strip()) for x in (errors or []) if str(x).strip())
    return rz.sha('\n'.join(norm))[:12] if norm else ''


def update_plan_lint_loop_state(ep: Path, errors: list[str], in_sha: str | None) -> tuple[bool, int, str, str]:
    """Cập nhật trạng thái chống vòng lặp plan_lint trong qa/plan_lint_state.json.
    Trả (repeat_aborted, streak, err_sig, reason)."""
    p = ep / 'qa' / 'plan_lint_state.json'
    st = rz.load_json(p, {}) or {}
    if not errors:
        rz.save_json(p, {'streak': 0, 'last_err_sig': '', 'last_errors': [], 'last_in_sha': in_sha,
                         'aborted_repeat': False, 'ts': rz.now()})
        return False, 0, '', ''
    lg = rz.CFG.get('loop_guards') or {}
    repeat_at = int(lg.get('plan_lint_repeat_abort', 2))
    err_sig = error_signature(errors)
    prev_sig = str(st.get('last_err_sig') or '')
    streak = int(st.get('streak') or 0) + 1
    aborted = bool(prev_sig and err_sig == prev_sig and streak >= repeat_at)
    reason = ''
    if aborted:
        reason = (f'plan-lint lặp lại cùng chữ ký lỗi {err_sig} giống vòng trước ở vòng {streak} '
                  f'(ngắt sớm tránh vòng lặp vô hạn — {len(errors)} lỗi gốc)')
    rz.save_json(p, {
        'streak': streak,
        'last_err_sig': err_sig,
        'last_errors': list(errors[:25]),
        'last_in_sha': in_sha,
        'aborted_repeat': aborted,
        'ts': rz.now(),
    })
    return aborted, streak, err_sig, reason


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--auto-fix', action='store_true', help='v5.3: tự sửa an toàn các lỗi cơ học EDL rồi chạy lại timeline + lint (idempotent)')
    ap.add_argument('--dry-run', action='store_true', help='với --auto-fix: chỉ báo các dòng sẽ tự sửa, không ghi edl.json')
    a = ap.parse_args()
    auto_fix = bool(a.auto_fix)
    dry_run = bool(a.dry_run)
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    if not dry_run:
        rz.assert_gate_allowed(ep, 'plan-lint')
        pst = rz.load_json(ep / 'qa' / 'plan_lint_state.json', {}) or {}
        if pst.get('aborted_repeat'):
            rz.set_status(ep, can_sep=True, can_sep_reason=f'plan-lint lặp lại cùng chữ ký lỗi {pst.get("last_err_sig")} (ngắt sớm)')
            raise SystemExit(
                f'DỪNG SỚM (v1.2.0): plan-lint đã bị ngắt ở vòng trước vì chữ ký lỗi {pst.get("last_err_sig")} lặp lại. '
                f'Sửa nguyên nhân gốc rồi báo Sếp mở bằng: status.py resume {rz.code_of(ep)} --gate plan-lint --by sep --reason "Sếp quyết <ngày>: <lý do>"'
            )
    b = ep / 'build'
    tl, epi, cuts, aud = (rz.load_json(b / n) for n in ('timeline.json', 'episode.json', 'cuts.json', 'audio_plan.json'))
    if not tl:
        raise SystemExit('chạy timeline.py trước')
    foot = rz.load_yaml(ep / 'footage.yaml')
    imgs = rz.load_yaml(ep / 'images.yaml')
    oton = rz.load_yaml(ep / 'oton.yaml')
    auto_applied: list[str] = []
    auto_skipped: list[str] = []
    if auto_fix:
        edl_path = ep / 'edl.json'
        plan0 = rz.load_json(edl_path, {})
        fixed_plan, auto_applied, auto_skipped = auto_fix_edl(ep, plan0, epi, tl, foot, imgs)
        if auto_applied and not dry_run:
            rz.save_json(edl_path, fixed_plan)
            rz.log(ep, f'plan_lint --auto-fix: tự sửa {len(auto_applied)} lỗi cơ học trong edl.json')
            if rz.script_path(ep).exists() and (ep / 'voice').exists():
                r_tl = subprocess.run([sys.executable, str(Path(__file__).parent / 'timeline.py'), str(ep)],
                                      capture_output=True, text=True)
                if r_tl.returncode != 0:
                    raise SystemExit(f'plan_lint --auto-fix: timeline.py lỗi sau khi tự sửa:\n{r_tl.stderr or r_tl.stdout}')
                tl, epi, cuts, aud = (rz.load_json(b / n) for n in ('timeline.json', 'episode.json', 'cuts.json', 'audio_plan.json'))
        if dry_run:
            print(f'# plan_lint --auto-fix --dry-run ({rz.code_of(ep)})')
            print(f'Đã tìm thấy {len(auto_applied)} lỗi cơ học tự sửa được, {len(auto_skipped)} mục cần AI sửa:')
            for x in auto_applied:
                print(f'  [TỰ SỬA] {x}')
            for x in auto_skipped:
                print(f'  [CẦN AI] {x}')
            return
    ctx = {s['id']: s for s in tl['scenes_ctx']}
    E, W = [], []
    content_end = tl['sources_start']
    content = content_end
    minutes = content / 60

    # 1. tỉ lệ tư liệu thật (luồng v3 từ E003: 75% cả tập và 6 phút đầu, 70% mỗi đoạn sau, trừ sàn riêng Sếp quyết theo tập ở
    #    rz.floors; E001-E002: 78/80% luật cũ). Từ 2026-12-06 (Sếp chốt, mọi tập đang làm) tư liệu thật = video tư liệu + ảnh chụp /
    #    trang tài liệu gốc đúng vật, đúng năm có chuyển động camera (rz.archive_still_problem); tỉ lệ video thuần in riêng để theo dõi.
    V3 = rz.v3(ep)
    F = rz.floors(ep, 'plan_lint.py') if V3 else {}  # sàn chung config v3, hoặc sàn riêng Sếp quyết (status.yaml floor_override)
    lo_total, lo_first, lo_win = ((F['video_min_total'], F['video_min_first6'], F['video_min_window']) if V3 else (0.78, 0.78, 0.78))
    _plan = {x['id']: x for x in rz.load_json(ep / 'edl.json', {}).get('scenes', [])}
    vid, arc = rz.real_archive_seconds(epi['scenes'], _plan, foot, imgs, content_end)
    vratio, aratio = vid / content, arc / content
    ratio = vratio + aratio
    for s in epi['scenes']:
        pl = _plan.get(s['id']) or {}
        if s['kind'] in rz.ARCHIVE_STILL_KINDS and pl.get('archival') is True and s['start'] < content_end:
            why = rz.archive_still_problem({**pl, 'kind': s['kind']}, foot, imgs)
            if why:
                W.append(f"{s['id']}: khai archival: true nhưng không cộng vào sàn tư liệu thật ({why})")
    mix = f'video {vratio:.0%} + ảnh/tài liệu gốc {aratio:.0%}'
    if ratio < lo_total:
        E.append(f'tư liệu thật chỉ {ratio:.0%} thời lượng ({mix}; luật 1: từ khoảng {lo_total + (0 if V3 else 0.02):.0%})')
    elif ratio < lo_total + 0.02:
        W.append(f'tư liệu thật {ratio:.0%} ({mix}), sát ngưỡng {lo_total:.0%}')
    # 1b. tỉ lệ theo từng đoạn 6 phút (sổ lỗi 41: E001 đạt 80% cả tập nhưng đoạn mở chỉ khoảng 65%)
    WIN = 360.0
    edges = [x * WIN for x in range(int(content_end // WIN) + 1)] + [content_end]
    if len(edges) >= 3 and edges[-1] - edges[-2] < 120:  # đoạn cuối quá ngắn: gộp vào đoạn trước
        edges.pop(-2)
    win_rows = []
    for w0, w1 in zip(edges, edges[1:]):
        if w1 - w0 <= 0:
            continue
        vw, aw = rz.real_archive_seconds(epi['scenes'], _plan, foot, imgs, content_end, w0, w1)
        rw = (vw + aw) / (w1 - w0)
        tag = f'{int(w0 // 60)}:{int(w0 % 60):02d}-{int(w1 // 60)}:{int(w1 % 60):02d}'
        win_rows.append(f'{tag} {rw:.0%} (video {vw / (w1 - w0):.0%})')
        lo = lo_first if w0 == 0 else lo_win
        mixw = f'video {vw / (w1 - w0):.0%} + ảnh/tài liệu gốc {aw / (w1 - w0):.0%}'
        if rw < lo:
            E.append(f'đoạn {tag}: tư liệu thật chỉ {rw:.0%} ({mixw}; đoạn {"đầu" if w0 == 0 else "6 phút"} phải từ khoảng {lo:.0%}; sổ lỗi 41)')
        elif rw < lo + 0.02:
            W.append(f'đoạn {tag}: tư liệu thật {rw:.0%} ({mixw}), sát ngưỡng {lo:.0%}')
    # V4 (#119) + V5 (#120) + X6: chặn cứng sfx[].vol ngoài (0, 1.0], chapter_forbid_tags, khớp năm nguồn, ảnh AI fallback/rejected
    _plan_raw = rz.load_json(ep / 'edl.json', {})
    fallback_rejected_image_checks(_plan_raw, imgs, E)
    sfx_checks(_plan_raw, aud, E, W)
    stage_tag_and_era_checks(ep, epi, _plan_raw, ctx, foot, content_end, E, W)
    if V3:
        v3_checks(ep, epi, tl, ctx, _plan, content_end, E, W)
    if rz.pace(ep):
        pace_checks(epi, _plan, content_end, E, W)
        depth_check(ctx, [s for s in epi['scenes'] if s['start'] < content_end], E)
        if epi.get('sources'):
            E.append('còn màn hình nguồn QUELLEN (từ E002 bản dựng lại bỏ; chạy lại timeline.py)')
    L3 = rz.labels3(ep)  # từ E003: chú thích hình khó hiểu + vai trò người nói vô danh (Sếp chốt 2026-12-06)
    if rz.ep_num(ep) >= int(rz.CFG.get('labels', {}).get('from', 2)):
        label_checks(epi, tl, ctx, _plan, content_end, E, W, l3=L3)
    if rz.ep_num(ep) >= int(rz.CFG.get('labels', {}).get('from', 2)):
        key_oton_checks(rz.load_json(ep / 'edl.json', {}), oton, E, roles=L3)
    if rz.ep_num(ep) >= int(rz.CFG.get('doc_look', {}).get('from', 10 ** 6)):
        doc_look_checks(epi, ctx, _plan, oton, content_end, E, W, roles=L3)
    if L3:
        caption_checks(epi, ctx, _plan, foot, content_end, E, W)
    infocard_decl_checks(rz.load_json(ep / 'edl.json', {}), epi, rz.cards6(ep), E)
    drawn_text_facts(epi, (ep / 'facts.md').read_text(encoding='utf-8') if (ep / 'facts.md').exists() else '', E, W, rz.v4(ep))
    if rz.cards6(ep):  # thẻ thông tin + thanh dòng thời gian chương (Sếp chốt 2026-12-07, từ E006)
        _facts = (ep / 'facts.md').read_text(encoding='utf-8') if (ep / 'facts.md').exists() else ''
        infocard_checks(epi, content_end, _facts, E, W)
    v59_decl_checks(rz.load_json(ep / 'edl.json', {}), rz.cards59(ep), E)
    if rz.cards59(ep):  # đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09, từ E008; card-rules mục 8)
        v59_checks(ep, epi, _plan, content_end, (ep / 'facts.md').read_text(encoding='utf-8') if (ep / 'facts.md').exists() else '', E, W)
    # 1c. mỗi ảnh tĩnh, tài liệu hay sa bàn chỉ dùng 1 lần cả tập (sổ lỗi 41: E001 lặp LM-3, Lovell 3 lần)
    seen = {}
    for s in epi['scenes']:
        if s['kind'] in ('still', 'doc', 'ai', 'sabaan') and s['start'] < content_end:
            key = ctx[s['id']].get('src') or (s.get('sabaan') and 'sa bàn ' + ', '.join(sorted(str(i.get('img') or i.get('src') or '') for i in s['sabaan'].get('items', []))))
            if key:
                seen.setdefault(key, []).append(s['id'])
    for key, ids in seen.items():
        if len(ids) > 1 and not any(_plan.get(i, {}).get('reuse_ok') for i in ids):
            E.append(f'ảnh {key} dùng {len(ids)} lần ({", ".join(ids)}): mỗi ảnh tĩnh hoặc sa bàn chỉ 1 lần cả tập (sổ lỗi 41; thật cần thì ghi reuse_ok)')

    # 2. giấy phép, năm, nhãn
    used_src = {c['src'] for c in cuts} | {ctx[s['id']]['src'] for s in epi['scenes'] if s['kind'] in ('still', 'doc')}
    for k in sorted(used_src):
        f = foot.get(k)
        if f is None:
            continue
        lic = str(f.get('license', '')).strip().lower()
        if not lic or lic in ('?', 'unknown', 'unklar', 'chưa rõ'):
            E.append(f'{k}: thiếu giấy phép (luật 2)')
        if not f.get('year'):
            W.append(f'{k}: thiếu năm của tư liệu, máy không so được sai thời đại')
    for s in epi['scenes']:
        c = ctx[s['id']]
        src = foot.get(c['src']) if c['src'] else None
        yr = c.get('year')
        if rz.symbolbild_legacy(ep):  # E001: luật cũ, nhãn trên hình
            if src and yr and src.get('year') and int(src['year']) != int(yr) and s.get('label') != 'symbolbild' and not s.get('caption'):
                E.append(f"{s['id']}: tư liệu năm {src['year']} cho sự kiện năm {yr} mà không có nhãn Symbolbild hay nhãn thời điểm (Điều 3 mục 3)")
        else:  # từ E002: không nhãn ảnh minh họa trên hình; tư liệu đứng thay khai stand_in (Sếp chốt 2026-12-05)
            if _plan.get(s['id'], {}).get('label') == 'symbolbild':
                E.append(f"{s['id']}: từ E002 không có nhãn Symbolbild trên hình; bỏ label, khai stand_in (năm/vật thật của hình)")
            if src and yr and src.get('year') and int(src['year']) != int(yr) and not c.get('stand_in'):
                E.append(f"{s['id']}: tư liệu năm {src['year']} cho sự kiện năm {yr}: khai stand_in trong edl.json (năm/vật thật của hình) "
                         "và giữ lời đoạn đó không khẳng định hình là chính sự kiện (luật cứng 3)")
        if s.get('label') == 'ki' and not rz.ai_label_legacy(ep):
            E.append(f"{s['id']}: từ E002 không có nhãn KI-Illustration hay nhãn báo AI trên hình (hiến pháp 4.8 Điều 3 mục 9)")
        if s['kind'] == 'ai':
            i = imgs.get(c['src'])
            if not i:
                E.append(f"{s['id']}: cảnh ai nhưng {c['src']} không khai trong images.yaml")
            elif i.get('kind') == 'photoreal':
                if rz.ai_label_legacy(ep) and s.get('label') != 'ki':
                    E.append(f"{s['id']}: ảnh AI trông như thật phải có nhãn KI-Illustration (luật E001)")
                if not i.get('refs'):
                    E.append(f"{c['src']}: ảnh AI trông như thật phải có ảnh tham chiếu thật (refs), Sếp chốt 2026-12-05")
        d = min(s['end'], content_end) - s['start']
        if s['start'] < content_end:
            if not rz.pace(ep) and d < 1.5 and s['kind'] != 'black' and not _plan.get(s['id'], {}).get('short_ok'):
                E.append(f"{s['id']}: cảnh chỉ {d:.1f} s, dưới 1,5 s (người chấm E001 bắt là chớp hình; cố ý thì ghi short_ok)")
            if s['kind'] == 'clip' and d > 12:
                W.append(f"{s['id']}: clip dài {d:.1f} s (sổ tay B.1: 3-10 giây; tờ luật: trên 12 giây là dài)")
            if s['kind'] in ('still', 'ai') and d > 10:
                W.append(f"{s['id']}: ảnh tĩnh {d:.1f} s, trên 10 giây (E001: chân dung 13 giây bị chê chùng)")

    # 3. tư liệu dùng hai lần trong tập; trùng tập khác trong kho
    plan = {s['id']: s for s in rz.load_json(ep / 'edl.json')['scenes']}
    E += reuse_errors(cuts, plan)
    idx = rz.ledger_path('footage_used', 'docs/footage-used.tsv')
    if idx.exists():
        rows = list(csv.DictReader(idx.open(encoding='utf-8'), delimiter='\t'))
        me = rz.code_of(ep)
        for c in cuts:
            f = foot[c['src']]
            key = f.get('url') or Path(f['file']).name
            for r in rows:
                if r['episode'] != me and r['source'] == key and overlap(*rz.src_span(c), float(r['in']), float(r['out'])):
                    W.append(f"{c['id']}: trùng đoạn tư liệu đã dùng ở {r['episode']} ({key} {r['in']}-{r['out']} s); "
                             'được dùng nếu cần, nhưng tránh để hai tập trông giống nhau (luật 8)')
                    break

    # 3b. máy bắt lỗi vặt (bộ máy bản 5): mặt bị cắt, trùng bản sao phim
    import checks  # noqa: PLC0415
    stills = []
    for s in epi['scenes']:
        if s['kind'] in ('still', 'ai') and s['start'] < content_end:
            k = ctx[s['id']].get('src')
            f = (ep / 'media' / 'img' / f'{k}.png') if k in imgs else (ep / foot[k]['file']) if k in foot else None
            if f is not None:
                stills.append((s, f))
    have = [f for _, f in stills if f.is_file()]
    if len(have) < len(stills):
        W.append(f'{len(stills) - len(have)} ảnh tĩnh chưa có trên máy: chưa kiểm mặt người bị cắt')
    fr = checks.faces(ep, have) if have else {}
    if have and not fr:
        W.append('không dò được mặt người (thiếu swiftc/Vision): chưa kiểm khung ảnh tĩnh')
    for s, f in stills:
        rec = fr.get(str(f))
        pl = _plan.get(s['id'], {})
        hard, soft, sug = checks.cut_faces(rec, (pl.get('motion') if pl.get('motion') not in (None, 'auto') else s.get('motion')) or 'in', pl.get('anchor'))
        cur = pl.get('anchor') or {'x': 0.5, 'y': 0.5}
        hint = (f'ghi "anchor": {{"x": {sug["x"]}, "y": {sug["y"]}}}' if sug and sug != cur
                else 'dùng ảnh cắt rộng hơn hoặc motion "none" (anchor không cứu được)')
        if hard:
            E.append(f"{s['id']}: khung ảnh tĩnh {f.name} cắt {hard} khuôn mặt (lỗi nặng E001 ch01, đầu Anders bị xén): {hint}")
        elif soft:
            W.append(f"{s['id']}: khung ảnh tĩnh {f.name} xén đỉnh đầu {soft} người: {hint}")
    miss = [c['id'] for c in cuts if not (ep / foot.get(c['src'], {}).get('file', '_')).is_file()]
    if miss:
        W.append(f'{len(miss)} clip chưa có nguồn trên máy: chưa kiểm trùng giữa các bản sao phim')
    _hashes = checks.dhashes(ep, cuts, foot)
    for x, y, r in checks.copies(cuts, _hashes, same_src=V3):
        if not any(plan.get(z, {}).get(k) for z in (x, y) for k in ('reuse_ok', 'hook_reuse')):
            E.append(f"{x} và {y}: hình gần như trùng ({r:.0%} khung): hai bản sao của cùng cuộn phim, hoặc phim gốc tự lặp cú máy ở "
                     'mốc khác (luật 1; E001 Mặt Trăng F01/F02, E002 vòng khói F01 3 lần); đổi một cảnh hoặc ghi reuse_ok (có GPT xác nhận)')

    # 3b. tiếng gốc phải nghe ra lời đã kiểm (A2 2026-12-07, E005 ch07 lượt đầu: o05/o07 chỉ còn tiếng rè + bíp); E006 trở đi chặn
    for e in checks.oton_heard(ep, oton, foot):
        (E if rz.v4(ep) else W).append(e)
    # 3c. cùng một cảnh danh mục cắt ra hai lần cách nhau ≤ 120 s mà không liền nhau (A-B-A, "lặp góc máy"; sổ lỗi 41, 45, 55, 64:
    #     dhash không bắt vì khác giây nguồn); E006 trở đi chặn, cần reuse_ok/montage_ok có lý do
    import shots as _shots  # noqa: PLC0415
    if True:
        _sdb = rz.load_json(ep / 'qa' / 'shots.json', {})
        _pos = {s['id']: (k, s['start']) for k, s in enumerate(epi['scenes'])}
        _rows = sorted((_pos[c['id']][1], _pos[c['id']][0], c['id'], _shots.within(_sdb, c['src'], *rz.src_span(c)))
                       for c in cuts if c['id'] in _pos)
        for i, (t, k, _a, sh) in enumerate(_rows):
            for t2, k2, b2, sh2 in _rows[i + 1:]:
                if t2 - t > 120:
                    break
                # hai mảnh ~8 s khác nhau của cùng một cú máy dài (shot_root) chỉ tính là lặp khi hình trông giống nhau: camera
                # đứng yên thì lặp (chạy thử E990: s018/s011 lọt, trung vị dHash 20), phim hạ cánh qua cửa sổ đổi cảnh liên tục thì không (≥ 53)
                same = sh and (sh == sh2 or (_shots.shot_root(_sdb, sh) == _shots.shot_root(_sdb, sh2)
                                             and checks.look_alike(_hashes.get(_a), _hashes.get(b2), rz.CFG['v3'].get('same_shot_dhash', 32))))
                if same and abs(k2 - k) > 1 and not any((plan.get(z) or {}).get(f) for z in (_a, b2)
                                                                    for f in ('reuse_ok', 'montage_ok', 'hook_reuse')):
                    (E if rz.v4(ep) else W).append(
                        f'{_a} và {b2}: cắt cùng cảnh danh mục {sh} hai lần cách {t2 - t:.0f} s, xen cảnh khác (người chấm thấy lặp góc máy / '
                        'cắt A-B-A): gộp thành một cảnh liền, đổi một cảnh, hoặc ghi reuse_ok/montage_ok kèm lý do')
    # 4. tiếng gốc: băng tử nạn, phụ đề, đã kiểm người nói (tách hàm để test hồi quy sổ lỗi 1, luật phụ đề O-Ton)
    oton_checks(ep, oton, foot, E, W)
    if rz.v52(ep):  # F3 + F4 v5.2 (áp từ E008)
        v52_stand_in_checks(ep, epi, tl, ctx, _plan, content_end, E, W)
        oton_v52_checks(ep, oton, foot, E, W)

    # 5. thẻ + tên chương (tách hàm để test hồi quy sổ lỗi 6, 42, 47)
    cards, budget = card_checks(epi, tl, minutes, E, W, strict=rz.v4(ep))
    endscreen = epi['duration'] - epi['endscreen']['start']
    if endscreen < 15:
        E.append(f'vùng màn hình kết chỉ {endscreen:.0f} s (cần 15-20 s, sổ tay B.1); chỉ bản thử mới được rút')

    # cảnh gán đúng chương theo thời gian (render ghép chương theo ô ch)
    chs_t = sorted(epi['chapters'], key=lambda c: c['start'])
    for s in epi['scenes']:
        if s['start'] >= content_end:
            continue
        exp = [c['id'] for c in chs_t if c['start'] <= s['start'] + 0.05]
        exp = exp[-1] if exp else (tl['chapters'][0]['id'] if tl['chapters'] else 'ch00')  # cảnh trước lời đầu thuộc chương đầu
        if s['ch'] != exp and not (exp == 'ch00' and s['ch'] in ('', 'ch00')):
            E.append(f"{s['id']}: ghi chương {s['ch']} nhưng nằm trong {exp} theo thời gian (bỏ trống ô ch để máy tự gán)")

    # 6. ảnh AI, sa bàn, nhạc
    ki = sum(1 for s in epi['scenes'] if s.get('label') == 'ki')
    ill = sum(1 for s in epi['scenes'] if s['kind'] == 'ai' and s.get('label') != 'ki')
    sab = [s for s in epi['scenes'] if s['kind'] == 'sabaan']
    if len(sab) > 3:
        W.append(f'{len(sab)} khối sa bàn (sổ tay B.3: 1-3 khối mỗi tập)')
    for s in sab:
        d = s['end'] - s['start']
        if not 6 <= d <= 18:
            W.append(f"{s['id']}: sa bàn dài {d:.1f} s (B.3: 8-15 giây)")
    if not aud['music']:
        W.append('chưa có nhạc (sổ tay B.2: không bỏ nhạc)')
    lib = rz.HUB / rz.CFG['paths']['music_library']
    mu = rz.ledger_path('music_used', 'docs/music-used.tsv')
    if mu.exists():  # một bài không quá 2 lần trong 5 tập gần nhất cùng bộ áo (docs/music-library.md)
        skin = rz.status(ep).get('skin') or rz.default_skin()
        rows = [l.split('\t') for l in mu.read_text(encoding='utf-8').splitlines()[1:] if l.count('\t') == 2]
        eps = [e for e in dict.fromkeys(r[0] for r in rows if r[1] == skin) if e != rz.code_of(ep)][-5:]
        for m in aud['music']:
            n = len({r[0] for r in rows if r[0] in eps and r[2] == m['file']})
            if n >= 2:
                W.append(f'bài {m["file"]} đã dùng {n} lần trong 5 tập gần nhất của bộ áo {skin}')
    for m in aud['music']:
        if not ((ep / m['file']).exists() or (lib / m['file']).exists()):
            E.append(f'không thấy file nhạc {m["file"]} (trong tập hoặc thư viện nhạc)')
        if m['to'] - m['from'] > 330:
            W.append(f'bài {m["file"]} chạy {(m["to"] - m["from"]) / 60:.1f} phút (B.2: đổi bài ở cú rẽ, khoảng 2,5-3 phút)')

    out = ep / 'qa' / 'plan_lint.md'
    auto_block = ''
    if auto_fix:
        auto_block = ('\n## Tự sửa cơ học (--auto-fix)\n'
                      + (''.join(f'- [ĐÃ TỰ SỬA] {x}\n' for x in auto_applied) if auto_applied else '- Không có lỗi cơ học nào cần tự sửa (idempotent).\n')
                      + (''.join(f'- [KHÔNG TỰ SỬA, CẦN AI] {x}\n' for x in auto_skipped) if auto_skipped else '')
                      + f'- Tổng kết --auto-fix: đã tự sửa **{len(auto_applied)}** mục, còn **{len(E)}** lỗi cần AI/người sửa.\n')
    err_hdr = '## Lỗi (còn cần AI/người sửa)\n' if auto_fix else '## Lỗi\n'
    out.write_text('# Lớp chặn 1: kiểm kế hoạch cảnh\n\n'
                   f'Kết luận: **{"ĐẠT" if not E else "KHÔNG ĐẠT"}** ({len(E)} lỗi, {len(W)} cảnh báo)\n\n'
                   f'- Nội dung {minutes:.1f} phút, {len(epi["scenes"])} cảnh, tư liệu thật {ratio:.1%} (video thuần {vratio:.1%}, '
                   f'ảnh/tài liệu gốc có chuyển động {aratio:.1%}; sàn {lo_total:.0%}/{lo_first:.0%}/{lo_win:.0%}{", sàn riêng" if F.get("by") else ""})\n'
                   f'- Từng đoạn 6 phút: {"; ".join(win_rows)}\n'
                   f'- Thẻ {len(cards)}/{budget}; ảnh AI trông như thật {ki} cảnh, minh họa {ill} cảnh; sa bàn {len(sab)} khối\n'
                   + auto_block + '\n' + err_hdr + ''.join(f'- {x}\n' for x in E) + '\n## Cảnh báo\n' + ''.join(f'- {x}\n' for x in W), encoding='utf-8')
    cur_sha = sigs.current(ep, 'plan-lint')
    rep_abort, streak, err_sig, rep_reason = update_plan_lint_loop_state(ep, E, cur_sha)
    note = f'{len(E)} lỗi' + (f' [NGẮT SỚM vòng {streak}: lặp chữ ký {err_sig}]' if rep_abort else f' [vòng lỗi {streak}/{rz.gate_cap(ep, "plan-lint") or 3}, sig={err_sig}]' if E else '')
    rz.gate_log(ep, 'plan-lint', 'ĐẠT' if not E else 'KHÔNG ĐẠT', 'plan_lint.py', out, note=note, in_sha=cur_sha)
    if rep_abort:
        rz.set_status(ep, can_sep=True, can_sep_reason=rep_reason)
        print(f'\nDỪNG SỚM plan-lint (v1.2.0): {rep_reason}\nLỗi gốc lặp lại:')
        for x in E[:20]:
            print(f'  - {x}')
    rz.set_status(ep, real_ratio=round(ratio, 3), video_ratio=round(vratio, 3), still_ratio=round(aratio, 3), cards=len(cards), ai_images={'ki': ki, 'illustration': ill}, step='4b-ke-hoach')
    print(out.read_text(encoding='utf-8'))
    raise SystemExit(0 if not E else 1)


if __name__ == '__main__':
    main()
