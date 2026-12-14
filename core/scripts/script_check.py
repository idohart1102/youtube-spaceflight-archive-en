"""Kiểm kịch bản tiếng Đức trước TTS (sổ tay A.1, A.9, A.11; hiến pháp Điều 3 mục 8, 9).

  .venv/bin/python core/scripts/script_check.py E001
Ghi qa/script_check.md và một dòng cổng 'script-machine' vào qa/gates.jsonl.
LỖI chặn (phải sửa trước khi gửi Neon High): khuôn câu đối thủ, câu sáo cấm, xưng "Sie", đơn vị Mỹ, thiếu câu nói rõ
câu báo AI (E001: thiếu câu nói rõ giọng tổng hợp/ảnh AI trong 90 giây đầu; từ E002: CÓ câu báo AI trong lời), xin đăng ký trong 2 phút đầu, mở bằng lời chào, [O-TON] chưa khai, độ dài lệch nhóm.
Số đo (độ dài câu, câu hỏi, từ rẽ) chỉ để soát, không chấm điểm.
Luật v5.8 (sổ tay A.12, từ config pack_v58.script_from = E008): LỖI khi hơn 1 câu mời đăng ký hoặc 8-10 s cuối có lời chào;
cảnh báo khi chưa có câu mời đăng ký, câu mời dài hơn 3-5 s, chương cuối chưa có câu hỏi gợi tranh luận.
Bộ máy bản 5 (từ E003, config script.v5_from): LỖI khi 6 phút đầu không có [O-TON] nào (sổ lỗi 43, cần 1-2 tiếng gốc
hoặc lời nhân chứng sớm); so độ giống với kịch bản các tập khác trong episodes/ (luật 8, chống "nội dung hàng loạt"):
LỖI khi trùng nguyên câu dài (≥ 8 chữ) từ 3 câu trở lên hoặc chuỗi 5 chữ trùng trên 6%; cảnh báo từ 3%.
"""
import argparse
import re
from pathlib import Path

import rz
import sigs

RIVAL = [  # A.1 mục 7 + title-thumbnail-rules 2.1 mục 9
    r'damit h[äa]tte die geschichte enden k[öo]nnen',
    r'und damit sind wir wieder bei der szene vom anfang',
    r'\bund ganz ehrlich\b',
    r'\bist nicht hier,? weil\b.*\bist hier,? weil\b',
    r'ein name,? den in deutschland kaum jemand kennt',
    r'die eigentliche frage war also nicht mehr\b.*\bsondern\b',
    r'ergab keinen sinn', r'hier ist der haken', r'hier ist der grund', r'die gespenstischen letzten bilder',
    r'gebaut f[üu]r \d+ jahre', r'geplant f[üu]r \d+ jahre', r'echte aufnahmen',
]
CLICHE = [  # A.1 mục 8
    r'doch dann geschah etwas unglaubliches', r'was dann passierte,? ist unfassbar',
    r'die antwort wird euch schockieren', r'bleibt bis zum ende dran',
]
US_UNITS = r'\b(Meilen?|Fu[ßs]|Zoll|Fahrenheit|Pfund)\b'
SIE = r'(?<![.!?„"]\s)(?<!^)\b(Sie|Ihnen|Ihr(e[mnrs]?)?)\b'
SUBSCRIBE = r'\b(abonnier|Abo\b|Glocke|liked?\b|Daumen hoch|Kanal abonnieren)'
GREETING = r'^(hallo|willkommen|herzlich willkommen|hi\b|servus|grüß)'
DISCLOSE_VOICE = r'(synthetisch|künstlich erzeugt|KI-Stimme|computergeneriert|von einer KI gesprochen)'
DISCLOSE_AI = r'(KI-Bild|KI-Illustration|mit KI erzeugt|KI-generiert|künstliche Intelligenz|KI erstellt)'
FAREWELL = r"(tschüss|tschau|bis zum nächsten mal|bis bald|danke fürs (zu)?schauen|danke für(s| das) zuhören|macht'?s gut|wir sehen uns)"


def load_rules() -> dict:
    """Nạp bộ luật kiểm kịch bản từ profile/validators/script_rules.yaml (mặc định là bộ luật DE gốc)."""
    defaults = {
        'rival': RIVAL,
        'cliche': CLICHE,
        'us_units': US_UNITS,
        'formal_address': SIE,
        'formal_address_quote_re': r'„[^“]*\b(Sie|Ihnen)\b[^“]*“',
        'formal_address_label': 'Sie',
        'subscribe': SUBSCRIBE,
        'greeting': GREETING,
        'disclose_voice': DISCLOSE_VOICE,
        'disclose_ai': DISCLOSE_AI,
        'farewell': FAREWELL,
        'turn': TURN,
        'direct_address': r'\b(ihr|euch|euer|eure[mnrs]?)\b',
        'direct_address_label': 'ihr/euch',
        'direct_address_warn_max': 6,
        'subscribe_max_words': 16,
        'min_minutes': None,
        'max_minutes': None,
    }
    vp = rz.validator_path('script_rules')
    if vp:
        data = rz.load_yaml(vp) or {}
        if isinstance(data, dict):
            defaults.update(data)
    return defaults


def groups_map() -> dict[str, tuple[int, int]]:
    return rz.length_groups()


def v58(ep) -> bool:
    m = re.match(r'E(\d{3})', ep.name)
    return bool(m) and int(m.group(1)) >= int((rz.CFG.get('pack_v58') or {}).get('script_from', 8))


TURN = r'\b(doch|aber|allerdings|jedoch|sondern)\b'
GROUPS = rz.length_groups()  # hiến pháp Điều 7 (DE: 15-20/22-26/27-30; EN: 12-18/15-20/22-26)


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?…])\s+(?=[A-ZÄÖÜ„"0-9])', text) if s.strip()]


def grams(sents, n=5):
    toks = [rz.norm_word(w) for s in sents for w in s.split()]
    toks = [w for w in toks if w]
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def other_scripts(ep, roots=None, refs=True) -> dict:
    """{mã: chữ script.de.md} của MỌI tập khác (luật cứng 8): episodes/ của repo này, của mọi worktree, và của nhánh tập
    (ep/E###-…, */ep-e###-…) qua `git show`. Audit trước E006 (chạy thử E990): trước đây chỉ đọc episodes/ của nhánh đang
    chạy, nên tập mới mở từ main không so được với E004/E005 còn nằm trên nhánh tập. Bỏ tập thử E9xx và chính tập này."""
    import subprocess  # noqa: PLC0415
    mine = rz.code_of(ep)
    out = {}

    def keep(code, txt):
        if code != mine and code not in out and not code.startswith('E9') and txt:
            out[code] = txt
    if roots is None:
        roots = [rz.ROOT]
        try:
            wt = subprocess.run(['git', '-C', str(rz.ROOT), 'worktree', 'list', '--porcelain'], capture_output=True, text=True, timeout=10).stdout
            roots += [Path(l[9:]) for l in wt.splitlines() if l.startswith('worktree ')]
        except (OSError, subprocess.SubprocessError):
            pass
    sname = rz.script_name()
    for r in roots:
        for p in sorted((Path(r) / 'episodes').glob(f'E[0-9][0-9][0-9]_*/{sname}')):
            try:
                keep(p.parent.name[:4], p.read_text(encoding='utf-8'))
            except OSError:
                continue
    if refs:
        try:
            br = subprocess.run(['git', '-C', str(rz.ROOT), 'for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes'],
                                capture_output=True, text=True, timeout=10).stdout.split()
        except (OSError, subprocess.SubprocessError):
            br = []
        pat_file = re.compile(rf'episodes/(E\d{{3}})_[^/]+/{re.escape(sname)}')
        for ref in br:
            if not re.search(r'(^|/)ep[/-][Ee]\d{3}', ref):
                continue
            ls = subprocess.run(['git', '-C', str(rz.ROOT), 'ls-tree', '-r', '--name-only', ref, 'episodes/'],
                                capture_output=True, text=True, timeout=10).stdout.split('\n')
            for f in ls:
                m = pat_file.fullmatch(f)
                if m and m.group(1) not in out:
                    txt = subprocess.run(['git', '-C', str(rz.ROOT), 'show', f'{ref}:{f}'], capture_output=True, text=True, timeout=10).stdout
                    keep(m.group(1), txt)
    return out


def similarity(ep, allsent, others=None):
    """[(mã tập, tỉ lệ chuỗi 5 chữ của tập này có ở tập kia, các câu dài trùng nguyên văn)], giảm dần."""
    mine = grams(allsent)
    long_ = {rz.norm_word(s) and ' '.join(rz.norm_word(w) for w in s.split()) for s in allsent if len(s.split()) >= 8}
    out = []
    for code, txt in sorted((other_scripts(ep) if others is None else others).items()):
        try:
            osc = rz.parse_script(txt)
        except Exception:  # noqa: BLE001
            continue
        osent = [x for ch in osc['chapters'] for it in ch['items'] if it['type'] == 'seg' for l in it['lines'] for x in sentences(rz.spoken(l))]
        og = grams(osent)
        olong = {' '.join(rz.norm_word(w) for w in s.split()) for s in osent if len(s.split()) >= 8}
        share = len(mine & og) / max(len(mine), 1)
        same = sorted(long_ & olong)
        out.append((code, share, same))
    return sorted(out, key=lambda x: -x[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    rules = load_rules()
    src = rz.script_path(ep).read_text(encoding='utf-8')
    sc = rz.parse_script(src)
    oton = rz.load_yaml(ep / 'oton.yaml')
    wpm = rz.CFG['voice']['words_per_min']
    errs, warns, rows = [], [], []

    # thời gian ước theo số chữ (trước khi có giọng)
    t, first90, first120 = 0.0, [], []
    oton_times = []
    allsent, chap_words = [], {}
    for ch in sc['chapters']:
        for it in ch['items']:
            if it['type'] == 'seg':
                seg_spoken = ' '.join(rz.spoken(line) for line in it['lines']).strip()
                if any(line.strip() for line in it['lines']) and not seg_spoken:
                    errs.append(f"đoạn {it['id']} rỗng sau khi gỡ [BEAT_XX]/thẻ (không có lời đọc cho TTS)")
                for line in it['lines']:
                    s = rz.spoken(line)
                    n = len(s.split())
                    if t < 90:
                        first90.append(s)
                    if t < 120:
                        first120.append(s)
                    t += n / wpm * 60
                    allsent += sentences(s)
                    chap_words[ch['id']] = chap_words.get(ch['id'], 0) + n
            elif it['type'] == 'oton':
                oton_times.append(t)
                if it['id'] not in oton:
                    errs.append(f"[O-TON {it['id']}] chưa khai trong oton.yaml")
                else:
                    t += float(oton[it['id']].get('dur', 0))
            else:
                t += it['sec']
    minutes = t / 60
    full = ' '.join(allsent)
    low = full.lower()

    for pat in (rules.get('rival') or []):
        for m in re.finditer(pat, low):
            errs.append(f'khuôn câu đối thủ (A.1 mục 7): "{full[m.start():m.end()]}"')
    for pat in (rules.get('cliche') or []):
        for m in re.finditer(pat, low):
            errs.append(f'câu sáo cấm (A.1 mục 8): "{full[m.start():m.end()]}"')
    us_units = rules.get('us_units')
    formal_re = rules.get('formal_address')
    formal_q = rules.get('formal_address_quote_re')
    formal_lab = rules.get('formal_address_label') or 'Sie'
    for s in allsent:
        if us_units and re.search(us_units, s):
            errs.append(f'đơn vị Mỹ, đổi sang hệ mét: "{s[:90]}"')
        if formal_re and re.search(formal_re, s) and not (formal_q and re.search(formal_q, s)):
            warns.append(f'nghi xưng "{formal_lab}" (A.1 mục 2), xem lại nếu không phải đại từ: "{s[:90]}"')
    head = ' '.join(first90)
    disc_voice = rules.get('disclose_voice') or DISCLOSE_VOICE
    disc_ai = rules.get('disclose_ai') or DISCLOSE_AI
    sub_re = rules.get('subscribe') or SUBSCRIBE
    greet_re = rules.get('greeting') or GREETING
    fare_re = rules.get('farewell') or FAREWELL
    if rz.ai_label_legacy(ep):  # E001 DE: luật cũ, phải nói rõ trong 90 giây đầu
        if not re.search(disc_voice, head, re.I):
            errs.append('thiếu câu nói rõ giọng tổng hợp trong khoảng 90 giây đầu (hiến pháp Điều 3 mục 9, luật E001)')
        if not re.search(disc_ai, head, re.I) and rz.ai_images(ep):  # chỉ ảnh AI (origin, sổ lỗi 80)
            errs.append('tập có ảnh AI nhưng 90 giây đầu chưa nói rõ có dùng ảnh AI (luật E001)')
    else:  # từ E002 (và E001 kênh mới): không câu nào báo AI trong lời đọc (hiến pháp 4.8 Điều 3 mục 9)
        for s in allsent:
            if re.search(disc_voice, s, re.I) or re.search(disc_ai, s, re.I):
                errs.append(f'lời đọc có câu báo AI, chỉ ghi ở mô tả (hiến pháp 4.8 Điều 3 mục 9): "{s[:90]}"')
    if sub_re and re.search(sub_re, ' '.join(first120), re.I):
        errs.append('xin đăng ký/like trong 2 phút đầu (A.1 mục 1)')
    if allsent and greet_re and re.search(greet_re, allsent[0], re.I):
        errs.append(f'câu đầu là lời chào (A.1 mục 6): "{allsent[0][:60]}"')
    if v58(ep):  # sổ tay A.12 (luật v5.8, từ config pack_v58.script_from)
        subs = [x for x in allsent if sub_re and re.search(sub_re, x, re.I)]
        sub_max_w = int(rules.get('subscribe_max_words') or 16)
        if len(subs) > 1:
            errs.append(f'{len(subs)} câu mời đăng ký; đúng 1 câu 3-5 s sau một điểm giải tỏa (A.12 mục 3): "{subs[1][:70]}"')
        elif not subs:
            warns.append('chưa có câu mời đăng ký (A.12 mục 3: 1 câu 3-5 s, sau một điểm giải tỏa, không giữa cao trào, không trong 60 s đầu)')
        elif len(subs[0].split()) > sub_max_w:
            warns.append(f'câu mời đăng ký {len(subs[0].split())} chữ, dài hơn 3-5 s (A.12 mục 3)')
        tail_n = int(wpm / 6)  # khoảng 10 giây cuối
        tail = ' '.join(' '.join(allsent).split()[-tail_n:])
        if fare_re and re.search(fare_re, tail, re.I):
            errs.append(f'8-10 s cuối có lời chào (A.12 mục 5: là cầu nối sang video kế tiếp, không chào): "{tail[-90:]}"')
        last = [c for c in sc['chapters'] if c['num'] > 0][-1:] or sc['chapters'][-1:]
        last_txt = ' '.join(rz.spoken(line) for c in last for it in c['items'] if it['type'] == 'seg' for line in it['lines'])
        if '?' not in last_txt:
            warns.append('chương cuối chưa có câu hỏi gợi tranh luận (A.12 mục 4; đưa vào bình luận ghim goi-dang/sau-dang.md)')
    da_re = rules.get('direct_address')
    da_lab = rules.get('direct_address_label') or 'ihr/euch'
    da_max = int(rules.get('direct_address_warn_max') or 6)
    ihr = len(re.findall(da_re, low)) if da_re else 0
    if da_re and ihr > da_max:
        warns.append(f'gọi "{da_lab}" {ihr} lần; sổ tay khuyên 1-3 lần mỗi tập ')

    # bộ máy bản 5: tiếng gốc trong 6 phút đầu; so độ giống với kịch bản các tập khác
    m_ep = re.match(r'E(\d{3})', ep.name)
    v5 = bool(m_ep) and int(m_ep.group(1)) >= int((rz.CFG.get('script') or {}).get('v5_from', 3))
    early = [x for x in oton_times if x < 360]
    if not early:
        (errs if v5 else warns).append(f'6 phút đầu không có tiếng gốc [O-TON] nào (sổ lỗi 43: cần 1-2 tiếng gốc hoặc lời nhân chứng sớm); '
                                       f'tiếng gốc đầu tiên ở {"phút " + format(oton_times[0] / 60, ".1f") if oton_times else "không có"}')
    sim = similarity(ep, allsent)
    for code, share, same in sim:
        msg = f'giống kịch bản {code}: {share:.1%} chuỗi 5 chữ trùng, {len(same)} câu dài trùng nguyên văn' + (f' (vd "{same[0][:70]}")' if same else '')
        if share > 0.06 or len(same) >= 3:
            (errs if v5 else warns).append(msg + ' (luật 8: mỗi tập khác tập trước)')
        elif share > 0.03 or same:
            warns.append(msg)
    rows.append('| Giống tập khác (5 chữ) | ' + (', '.join(f'{c} {sh:.1%}' for c, sh, _ in sim[:4]) or 'chưa có tập khác') + ' |')
    rows.append(f'| Tiếng gốc trong 6 phút đầu | {len(early)} (mốc ước: {", ".join(format(x / 60, ".1f") for x in oton_times[:4]) or "không"} phút) |')

    st = rz.status(ep)
    grp = st.get('length_group') or ''
    gmap = groups_map()
    min_m = rules.get('min_minutes') if rules.get('min_minutes') is not None else min(lo for lo, _ in gmap.values())
    max_m = rules.get('max_minutes') if rules.get('max_minutes') is not None else max(hi for _, hi in gmap.values())
    if grp in gmap:
        lo, hi = gmap[grp]
        if not (lo - 0.5 <= minutes <= hi + 0.5):
            (warns if rz.probe(ep) else errs).append(f'độ dài ước {minutes:.1f} phút lệch nhóm {grp} (đo theo {wpm} chữ/phút)'
                                                     + (' [tập thử E9xx: chỉ cảnh báo]' if rz.probe(ep) else ''))
    elif minutes < min_m or minutes > max_m:
        (warns if rz.probe(ep) else errs).append(f'độ dài ước {minutes:.1f} phút ngoài khung {min_m}-{max_m} phút (hiến pháp Điều 7)'
                                                 + (' [tập thử E9xx: chỉ cảnh báo]' if rz.probe(ep) else ''))
    if len([c for c in sc['chapters'] if c['num'] > 0]) < 3:
        errs.append('ít hơn 3 chương [KAPITEL: …] (YouTube cần từ 3 chương)')

    lens = [len(s.split()) for s in allsent] or [0]
    q = full.count('?')
    turn_re = rules.get('turn') or TURN
    turns = len(re.findall(turn_re, low)) + src.count('[RẼ]')
    rows += [
        f'| Độ dài ước | {minutes:.1f} phút ({sum(lens)} chữ, {wpm} chữ/phút) |',
        f'| Số câu | {len(lens)}; trung bình {sum(lens) / len(lens):.1f} chữ; ≤5 chữ {sum(1 for x in lens if x <= 5) / len(lens):.0%}; ≥20 chữ {sum(1 for x in lens if x >= 20)} |',
        f'| Câu hỏi | {q} ({q / max(minutes, 1):.1f}/phút) |',
        f'| Từ rẽ + [RẼ] | {turns} ({turns / max(minutes, 1):.1f}/phút) |',
        f'| Gọi {da_lab} | {ihr} |',
        '| Chương | ' + ', '.join(f'{c["id"]} {c["title"] or "(mở đầu)"}: {chap_words.get(c["id"], 0)} chữ' for c in sc['chapters']) + ' |',
    ]
    out = ep / 'qa' / 'script_check.md'
    out.write_text('# Kiểm kịch bản bằng máy (A.9)\n\n'
                   f'Kết luận: **{"ĐẠT" if not errs else "KHÔNG ĐẠT"}** ({len(errs)} lỗi chặn, {len(warns)} cảnh báo)\n\n'
                   '## Lỗi chặn\n' + ''.join(f'- {e}\n' for e in errs) +
                   '\n## Cảnh báo\n' + ''.join(f'- {w}\n' for w in warns) +
                   '\n## Số đo (để soát)\n| Mục | Giá trị |\n|---|---|\n' + '\n'.join(rows) + '\n'
                   '\nMáy không kiểm: lặp chương, lời hứa trả trước 75%, tôn trọng người chết, phê phán khi dính Quốc xã, '
                   'điều mới so với video cùng đề. Neon High chấm các mục này ở cổng kịch bản.\n', encoding='utf-8')
    rz.gate_log(ep, 'script-machine', 'ĐẠT' if not errs else 'KHÔNG ĐẠT', 'script_check.py', out, note=f'{len(errs)} lỗi',
                in_sha=sigs.current(ep, 'script-machine'))
    rz.set_status(ep, est_minutes=round(minutes, 1))
    print(out.read_text(encoding='utf-8'))
    raise SystemExit(0 if not errs else 1)


if __name__ == '__main__':
    main()
