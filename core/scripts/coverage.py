"""Bảng phủ tư liệu theo đoạn lời (bộ máy bản 5, bước B4): đoạn lời nào đã có hình đúng vật, đúng thời điểm, trước cổng kịch bản.

  .venv/bin/python core/scripts/coverage.py E003 --init      # tạo coverage.md từ kịch bản (mỗi đoạn lời một dòng) để Opus điền
  .venv/bin/python core/scripts/coverage.py E003             # máy kiểm bảng (cổng coverage-machine)
  .venv/bin/python core/scripts/coverage.py E003 --review    # GPT 6.2 sol soi khung hình của từng dòng (cổng coverage)
  .venv/bin/python core/scripts/coverage.py E003 --review --full   # luồng v4: lượt sau mặc định chỉ soi dòng mới/đổi; --full soi lại cả bảng

Bảng (coverage.md), mỗi đoạn lời (id như ch03_2) một dòng:
  | Đoạn | Lời (đầu đoạn) | Tư liệu | Loại | Ghi chú |
  - Tư liệu: một hay nhiều mốc, cách nhau dấu ";", dạng `F05 7:15-7:45` (khóa footage.yaml, phút:giây), hoặc `I02` cho ảnh tĩnh.
  - Loại: `đúng` (đúng vật, đúng thời điểm), `đứng thay` (đúng loại, khác vật/ngày; lời không được gán ngày cho hình),
    `thiếu` (chưa có hình hợp lệ).
Luồng v5 (E006+): cảnh báo nguồn tập trung (một nguồn > roles_v5.concentration_max = 40% thời lượng dự kiến của chương);
  `coverage.py <mã> --concentration` chỉ in cảnh báo này (đọc, không ghi), dùng được cho tập cũ.
Máy: LỖI khi thiếu dòng cho một đoạn, ô tư liệu trống, loại "thiếu" (rút hoặc viết lại đoạn lời trước cổng kịch bản), khóa nguồn
không có trong footage.yaml; cảnh báo khi đoạn "đứng thay" có năm/ngày cụ thể trong lời.
GPT 6.2 sol (--review): xem 3 khung của mỗi mốc kèm lời đoạn đó, phán ĐÚNG / ĐỨNG THAY / SAI. ĐẠT khi không dòng nào SAI và
không dòng "đúng" nào bị phán chỉ là đứng thay mà lời lại gán ngày. Từ E003 (script.v5_from) cổng kịch bản (qc-script) đòi
cổng coverage ĐẠT ở đúng bản kịch bản và bảng hiện tại.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import rz
import sigs

DATE = re.compile(r'\b(1[89]\d\d|20\d\d)\b|\b\d{1,2}\.\s*(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b')
KINDS = {'đúng', 'đứng thay', 'thiếu', 'minh họa'}
WPM = 130  # chữ/phút (config voice.words_per_min); ước độ dài đoạn để tính sàn tư liệu dự kiến


def entities(ep):
    """Khối thực thể trong facts.md (luồng v3): tên đúng như trong kịch bản Đức, loại người/nơi/tàu/tổ chức. Dạng:
    ## Thực thể
    - Neuseeland | nơi
    - Samuel Neff | người"""
    p = ep / 'facts.md'
    out = {}
    if not p.exists():
        return out
    t = p.read_text(encoding='utf-8')
    m = re.search(r'^##\s*Thực thể.*?$(.*?)(?=^##\s|\Z)', t, re.M | re.S)
    for l in (m.group(1).splitlines() if m else []):
        mm = re.match(r'^\s*[-*]\s*([^|]+?)\s*\|\s*(\S+)', l)
        if mm:
            out[mm.group(1).strip()] = mm.group(2).strip()
    return out


def sentences(text):
    return [x.strip() for x in re.split(r'(?<=[.!?…])\s+', text) if x.strip()]


def segs(ep):
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    return [(it['id'], rz.seg_text(it)) for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg']


def parse_table(ep):
    p = ep / 'coverage.md'
    rows = {}
    if not p.exists():
        return rows
    for l in p.read_text(encoding='utf-8').splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) >= 4 and re.fullmatch(r'ch\d\d_\d+', c[0]):
            rows[c[0]] = {'line': c[1], 'refs': c[2], 'kind': c[3].lower().strip('* '), 'note': c[4] if len(c) > 4 else ''}
    return rows


def refs_of(cell):
    out = []
    for part in [x.strip() for x in cell.split(';') if x.strip()]:
        # sổ lỗi #116 (V6 v5.4): hỗ trợ mã nguồn có đuôi chữ như F12a, I14b
        m = re.match(r'^([A-Za-z]+\d+[A-Za-z]*)\s*(?:(\d+):(\d+(?:[.,]\d+)?)\s*[-–]\s*(\d+):(\d+(?:[.,]\d+)?))?', part)
        if not m:
            out.append({'raw': part, 'key': None})
            continue
        r = {'raw': part, 'key': m.group(1)}
        if m.group(2):
            r['t0'] = int(m.group(2)) * 60 + float(m.group(3).replace(',', '.'))
            r['t1'] = int(m.group(4)) * 60 + float(m.group(5).replace(',', '.'))
        out.append(r)
    return out


PORTRAIT_KEY = re.compile(r'^P\d+[A-Za-z]*$', re.I)
PERSON_TYPES = {'người', 'nguoi', 'nhân vật', 'nhan vat', 'person'}


def missing_person_portraits(ep, ss=None) -> list[str]:
    """V9 (v5.4): tiền kiểm ảnh nhân vật thật ở coverage. Mọi nhân vật có tên trong khối `## Thực thể` (loại người/person)
    và được nhắc trong kịch bản phải có mã ảnh chân dung xác minh `P0x` (P\\d+[a-z]?) hợp lệ trong footage.yaml."""
    ent = entities(ep)
    if not ent:
        return []
    people = [name for name, kind in ent.items() if str(kind).strip().lower() in PERSON_TYPES]
    if not people:
        return []
    ss = segs(ep) if ss is None else ss
    script_blob = '\n'.join(text for _, text in ss)
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    portraits = []
    for k, v in foot.items():
        if not isinstance(v, dict) or v.get('deleted') or v.get('rejected'):
            continue
        if not PORTRAIT_KEY.match(str(k)):
            continue
        lic = str(v.get('license', '')).strip().lower()
        if not lic or lic in ('?', 'unknown', 'unklar', 'chưa rõ'):
            continue
        blob = ' '.join(str(v.get(f) or '') for f in ('person', 'title', 'who', 'note', 'credit')).lower()
        portraits.append((str(k), blob))
    miss = []
    for name in people:
        if not re.search(rf'\b{re.escape(name)}\b', script_blob):
            continue
        parts = [p.lower() for p in re.findall(r'[A-Za-zÄÖÜäöüß\-]+', name) if len(p) >= 3]
        last_name = parts[-1] if parts else name.lower()
        ok = any((name.lower() in blob) or (len(last_name) >= 3 and re.search(rf'\b{re.escape(last_name)}\b', blob))
                 for _, blob in portraits)
        if not ok:
            miss.append(name)
    return miss


def cmd_init(ep):
    p = ep / 'coverage.md'
    if p.exists():
        sys.exit(f'{p} đã có')
    ss = segs(ep)
    rows = ''.join(f'| {i} | {t[:70]}… |  |  |  |\n' for i, t in ss)
    miss_p = missing_person_portraits(ep, ss)
    warn_hdr = ''
    if miss_p:
        msg = (f'CẢNH BÁO tiền kiểm nhân vật (V9 v5.4): nhân vật thật có tên trong kịch bản chưa có mã ảnh P0x xác minh trong footage.yaml: '
               f'{", ".join(miss_p)} — tải & khai P01, P02... trước cổng coverage!')
        print(msg)
        warn_hdr = f'> {msg}\n\n'
    p.write_text(f'# Bảng phủ tư liệu theo đoạn lời ({rz.code_of(ep)})\n'
                 + warn_hdr
                 + 'Tư liệu: `F05 7:15-7:45; F01 1:02-1:10` hoặc `I02`. Loại: đúng / đứng thay / thiếu. Cách điền: đầu file '
                 '`core/scripts/coverage.py`.\n\n| Đoạn | Lời (đầu đoạn) | Tư liệu | Loại | Ghi chú |\n|---|---|---|---|---|\n' + rows,
                 encoding='utf-8')
    print(p)


def refresh_lines(ep) -> list[str]:
    """Chạy thử E990 (audit trước E006): cột "Lời (đầu đoạn)" chỉ ghi lúc --init, kịch bản sửa sau đó thì cột vẫn chữ cũ và
    GPT soi theo chữ cũ ("ein einzelner Mann … sechsundz…" sau khi câu đã bỏ). Máy ghi lại cột này theo kịch bản hiện tại
    mỗi lần kiểm; trả danh sách đoạn đã đổi chữ (đoạn đổi chữ thì phải soi lại tư liệu của đoạn đó)."""
    p = ep / 'coverage.md'
    if not p.exists():
        return []
    cur = {i: f'{t[:70]}…' for i, t in segs(ep)}
    changed, out = [], []
    for l in p.read_text(encoding='utf-8').splitlines():
        c = l.strip().strip('|').split('|')
        k = c[0].strip() if c else ''
        if len(c) >= 4 and re.fullmatch(r'ch\d\d_\d+', k) and k in cur and c[1].strip() != cur[k].replace('|', '/'):
            c[1] = ' ' + cur[k].replace('|', '/') + ' '
            changed.append(k)
            l = '|' + '|'.join(c) + '|'
        out.append(l)
    if changed:
        p.write_text('\n'.join(out) + '\n', encoding='utf-8')
    return changed


def check(ep):
    foot = rz.load_yaml(ep / 'footage.yaml')
    rows = parse_table(ep)
    E, W = [], []
    ss = segs(ep)
    for i, text in ss:
        r = rows.get(i)
        if not r:
            E.append(f'{i}: chưa có dòng trong coverage.md')
            continue
        if r['kind'] not in KINDS:
            E.append(f'{i}: loại "{r["kind"]}" không hợp lệ (đúng / đứng thay / thiếu)')
        if r['kind'] == 'thiếu':
            E.append(f'{i}: chưa có hình hợp lệ: rút hoặc viết lại đoạn lời trước cổng kịch bản (sổ lỗi 39, chương 8 E001)')
            continue
        if r['kind'] == 'minh họa':  # luồng v3: ô tư liệu ghi cách làm a-d và dữ liệu; ghi chú dẫn dòng facts (F12…)
            if not re.match(r'^\s*[abcd]\s*:', r['refs']):
                E.append(f'{i}: dòng minh họa phải ghi cách làm ở ô tư liệu, dạng "a: bản đồ Johnston→Christchurch" (sổ tay B.4)')
            if r['refs'].strip().startswith('a') and not re.search(r'\bF\d+\b', r['note'] + ' ' + r['refs']):
                W.append(f'{i}: minh họa cách a chưa dẫn dòng facts (F..) cho dữ liệu trên hình')
            continue
        if not r['refs']:
            E.append(f'{i}: ô tư liệu trống')
        for x in refs_of(r['refs']):
            if not x['key'] or x['key'] not in foot:  # (dòng minh họa đã bỏ qua ở trên)
                E.append(f'{i}: mốc "{x["raw"]}" không khớp khóa nào trong footage.yaml')
        if r['kind'] == 'đứng thay' and DATE.search(text):
            W.append(f'{i}: đoạn đứng thay có năm/ngày trong lời ("{DATE.search(text).group(0)}"): lời không được gán ngày cho hình')
    if rz.v3(ep):
        v3_check(ep, ss, rows, E, W)
    import roles  # noqa: PLC0415
    if roles.applies(ep):  # luồng v5 (E006+): cảnh báo nguồn tập trung; tập cũ: xem bằng --concentration (không đổi kết quả cổng)
        W += concentration_warnings(ep, ss, rows)
    if rz.v52(ep):  # F3 v5.2 (E008+): cảnh báo khi stand_in > 15% thời lượng một chương
        W += stand_in_chapter_warnings(ep, ss, rows)
    miss_p = missing_person_portraits(ep, ss)
    if miss_p:  # V9 v5.4 (E011+ chặn; trước E011 cảnh báo): nhân vật thật trong kịch bản phải có mã ảnh P0x xác minh trong footage.yaml
        target = E if rz.v54(ep) else W
        target.append(f'tiền kiểm nhân vật (V9 v5.4): thiếu ảnh chân dung xác minh mã P0x trong footage.yaml cho nhân vật thật: '
                      f'{", ".join(miss_p)} (tải ảnh hợp pháp đúng người và khai P01, P02... kèm tên trong title/person)')
    return ss, rows, E, W


def v3_check(ep, ss, rows, E, W):
    """Luồng v3 (MrBeast chốt 2026-12-06): câu khẳng định cụ thể không dùng hình đứng thay; sàn tư liệu dự kiến 75% cả tập và 6 phút đầu
    (hoặc sàn riêng Sếp quyết, rz.floors);
    có minh họa sa bàn/chiều sâu trước 2:00; trần đứng thay (cảnh báo)."""
    K = rz.CFG['v3']
    ent = entities(ep)
    if not ent:
        E.append('facts.md chưa có khối "## Thực thể" (tên như trong kịch bản Đức | loại): máy không tìm được câu khẳng định cụ thể')
    foot = rz.load_yaml(ep / 'footage.yaml')
    t = 0.0
    tot = {'tl': 0.0, 'st': 0.0, 'mh': 0.0, 'xx': 0.0, 'vid': 0.0}
    first = {'tl': 0.0, 'all': 0.0}
    deep_early = False
    for i, text in ss:
        r = rows.get(i) or {}
        dur = max(1.0, len(text.split()) / rz.CFG['voice'].get('words_per_min', WPM) * 60)
        k = r.get('kind')
        # sàn tư liệu thật (Sếp chốt 2026-12-06): video tư liệu + ảnh/tài liệu gốc đúng vật, đúng năm có chuyển động camera.
        # Đoạn "đứng thay" chỉ có ảnh/tài liệu (không mốc video nào) không cộng: ảnh đứng thay không tính sàn (rz.archive_still_problem).
        fk = [(foot.get(x['key']) or {}).get('kind', 'video') for x in refs_of(r.get('refs', '')) if x.get('key') in foot]
        has_vid = 'video' in fk
        real = k == 'đúng' or (k == 'đứng thay' and has_vid)
        if k == 'đứng thay' and not has_vid:
            tot['xx'] += dur
        if k == 'đứng thay':
            tot['st'] += dur
        if real:
            tot['tl'] += dur
            if has_vid:
                tot['vid'] += dur
        elif k == 'minh họa':
            tot['mh'] += dur
            if t < K['depth_before'] and re.search(r'sa bàn|chiều sâu|3d|parallax|nghiêng', (r.get('refs', '') + ' ' + r.get('note', '')).lower()):
                deep_early = True
        if t < 360:
            part = min(dur, 360 - t)
            first['all'] += part
            if real:
                first['tl'] += part
        if k == 'đứng thay':
            hit = [(snt, n) for snt in sentences(text) for n in ent if re.search(rf'\b{re.escape(n)}', snt)]
            if hit:
                snt, n = hit[0]
                E.append(f'{i}: câu "{snt[:80]}" nêu {ent[n]} "{n}" mà đoạn chỉ có hình đứng thay: dùng minh họa (loại "minh họa") '
                         'hoặc viết lại câu (luật câu khẳng định cụ thể, MrBeast chốt 2026-12-06; GPT phán ở --review)')
        t += dur
    allt = (tot['tl'] + tot['xx'] + tot['mh']) or 1  # (trước 2026-12-06 cộng nhầm cả tot['st'], phần đứng thay bị tính hai lần ở mẫu)
    F = rz.floors(ep, 'coverage.py')  # sàn chung config v3, hoặc sàn riêng Sếp quyết cho tập (status.yaml floor_override)
    tag = ', sàn riêng Sếp quyết' if F['by'] else ''
    mix = f'đoạn có video {tot["vid"] / allt:.0%}; ảnh/tài liệu gốc tính sàn từ 2026-12-06'
    print(f'tư liệu thật dự kiến {tot["tl"] / allt:.0%} cả tập ({mix})')
    if tot['tl'] / allt < F['video_min_total']:
        E.append(f'tư liệu thật dự kiến {tot["tl"] / allt:.0%} cả tập ({mix}; sàn {F["video_min_total"]:.0%}{tag})')
    if first['all'] and first['tl'] / first['all'] < F['video_min_first6']:
        E.append(f'tư liệu thật dự kiến {first["tl"] / first["all"]:.0%} trong 6 phút đầu (sàn {F["video_min_first6"]:.0%}{tag})')
    shown = tot['tl'] + tot['xx']  # mọi đoạn có hình tư liệu (kể cả ảnh đứng thay không tính sàn)
    if shown and tot['st'] / shown > K['stand_in_warn']:
        (E if K.get('stand_in_error') else W).append(f'đứng thay dự kiến {tot["st"] / shown:.0%} thời lượng tư liệu (trần {K["stand_in_warn"]:.0%})')
    rank = rz.load_json(ep / 'qa' / 'hook_rank.json', {})
    if not rank.get('rank'):
        E.append('chưa xếp hạng hình mở: lập hook.yaml (8-12 ứng viên) rồi gpt_review.py hook <mã> (mục 2.9, Sếp chốt 2026-12-06)')
    elif ss:
        top = rank['rank'][:K['hook_top']]
        cand = {c['id']: c for c in rank.get('candidates', [])}
        r0 = rows.get(ss[0][0]) or {}
        keys = {x['key'] for x in refs_of(r0.get('refs', '')) if x.get('key')}
        if not any((cand.get(k) or {}).get('src') in keys or k in r0.get('refs', '') for k in top):
            E.append(f'{ss[0][0]}: đoạn lời đầu chưa gán hình mở thuộc {K["hook_top"]} hạng đầu ({", ".join(top)}): hình ấn tượng nhất mở tập, chuyển cảnh đầu trong giây 5-8')
    if not deep_early:
        E.append(f'chưa gán sa bàn/minh họa có chiều sâu cho một đoạn trước {K["depth_before"] // 60}:{K["depth_before"] % 60:02d} '
                 '(loại "minh họa", ghi chú có "sa bàn" hoặc "chiều sâu")')


def concentration(ep, ss, rows, limit=None):
    """Luồng v5 (model-roles-v5 4.2 bước 3d): một nguồn chiếm quá roles_v5.concentration_max (40%) thời lượng dự kiến của một chương
    thì cảnh báo (chỉ cảnh báo, không chặn): người chạy máy + Neon Low tìm thêm nguồn trước kế hoạch cảnh (4b).
    Thời lượng mỗi đoạn lời ước theo số chữ; đoạn có nhiều mốc chia đều cho các mốc; đoạn minh họa/thiếu tính vào mẫu, không vào nguồn.
    Trả [(chương, nguồn, tỉ lệ, giây nguồn, giây chương)]."""
    limit = float(limit if limit is not None else (rz.CFG.get('roles_v5') or {}).get('concentration_max', 0.40))
    wpm = rz.CFG['voice'].get('words_per_min', WPM)
    per, tot = {}, {}
    for i, text in ss:
        ch = i.split('_')[0]
        dur = max(1.0, len(text.split()) / wpm * 60)
        tot[ch] = tot.get(ch, 0.0) + dur
        r = rows.get(i) or {}
        if r.get('kind') not in ('đúng', 'đứng thay'):
            continue
        keys = [x['key'] for x in refs_of(r.get('refs', '')) if x.get('key')]
        for k in keys:
            per.setdefault(ch, {})[k] = per.get(ch, {}).get(k, 0.0) + dur / len(keys)
    out = []
    for ch, d in per.items():
        for k, s in d.items():
            if tot[ch] and s / tot[ch] > limit:
                out.append((ch, k, s / tot[ch], s, tot[ch]))
    return sorted(out)


def concentration_warnings(ep, ss, rows):
    return [f'{ch}: nguồn {k} chiếm {r:.0%} thời lượng dự kiến của chương ({s:.0f}/{c:.0f} s, ngưỡng '
            f"{float((rz.CFG.get('roles_v5') or {}).get('concentration_max', 0.40)):.0%}): người chạy máy + Neon Low tìm thêm nguồn "
            'trước kế hoạch cảnh (luồng v5, chỉ cảnh báo)' for ch, k, r, s, c in concentration(ep, ss, rows)]


def stand_in_chapter(ep, ss, rows, limit=None):
    """F3 v5.2 (E008+): cảnh báo khi đoạn đứng thay (stand_in) chiếm > v52.stand_in_max_ratio_ch (15%) thời lượng dự kiến của
    một chương. Trả [(chương, tỉ lệ, giây đứng thay, giây chương)]."""
    limit = float(limit if limit is not None else (rz.CFG.get('v52') or {}).get('stand_in_max_ratio_ch', 0.15))
    wpm = rz.CFG['voice'].get('words_per_min', WPM)
    st, tot = {}, {}
    for i, text in ss:
        ch = i.split('_')[0]
        dur = max(1.0, len(text.split()) / wpm * 60)
        tot[ch] = tot.get(ch, 0.0) + dur
        if (rows.get(i) or {}).get('kind') == 'đứng thay':
            st[ch] = st.get(ch, 0.0) + dur
    return [(ch, st[ch] / tot[ch], st[ch], tot[ch]) for ch in sorted(st) if tot.get(ch) and st[ch] / tot[ch] > limit]


def stand_in_chapter_warnings(ep, ss, rows, limit=None):
    lim = float(limit if limit is not None else (rz.CFG.get('v52') or {}).get('stand_in_max_ratio_ch', 0.15))
    return [f'{ch}: đứng thay (stand_in) dự kiến {r:.0%} thời lượng chương ({s:.0f}/{c:.0f} s, ngưỡng {lim:.0%}, F3 v5.2): '
            'săn thêm ảnh NASA PD đúng sự kiện / trang báo cáo gốc trước khi lập kế hoạch'
            for ch, r, s, c in stand_in_chapter(ep, ss, rows, limit=lim)]


def frames_strip(ep, foot, ref, out):
    """3 khung đều nhau trong mốc (hoặc ảnh tĩnh thu nhỏ) ghép ngang thành một ảnh."""
    f = foot[ref['key']]
    src = ep / f['file']
    if not src.is_file():
        return False
    if src.suffix.lower() in ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp'):
        rz.ff('-i', src, '-vf', 'scale=480:-2', '-frames:v', 1, out)
        return True
    t0 = ref.get('t0', 0.0)
    t1 = ref.get('t1', t0 + 10)
    with tempfile.TemporaryDirectory() as td:
        ims = []
        for k, t in enumerate([t0 + (t1 - t0) * q for q in (0.15, 0.5, 0.85)]):
            p = Path(td) / f'{k}.jpg'
            subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(src), '-frames:v', '1',
                            '-vf', 'scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2', str(p)])
            if p.exists():
                ims.append(p)
        if not ims:
            return False
        args = []
        for p in ims:
            args += ['-i', p]
        rz.ff(*args, '-filter_complex', f'hstack=inputs={len(ims)}' if len(ims) > 1 else 'null', out)
    return True


# A11 (tổng kết E001-E005): loại lỗi từng dòng, để đếm lỗi bảng phủ theo nhóm qua các tập (sai người, sai thời đại...)
ERROR_TYPES = ['-', 'sai người', 'sai sứ mệnh/vật', 'sai thời đại/vật hiện đại', 'đứng thay bị gán ngày/nơi', 'thiếu chính nơi/người có tên',
               'khác cảnh lời kể', 'khác']
SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['rows'], 'properties': {'rows': {'type': 'array', 'items': {
    'type': 'object', 'additionalProperties': False, 'required': ['img', 'verdict', 'error_type', 'note'],
    'properties': {'img': {'type': 'integer'}, 'verdict': {'type': 'string', 'enum': ['ĐÚNG', 'ĐỨNG THAY', 'SAI']},
                   'error_type': {'type': 'string', 'enum': ERROR_TYPES}, 'note': {'type': 'string'}}}}}}


def review(ep, ss, rows, full=False):
    """Luồng v4 (V9): chấm có phạm vi. Kết quả lưu theo dòng (đoạn, mốc, loại, mã băm lời) ở qa/coverage_cache.json; lượt sau chỉ
    gửi GPT dòng mới hoặc đã đổi. Dòng không đổi giữ kết luận cũ, KỂ CẢ SAI: không chấm lại cùng bản để chọn kết quả (sổ lỗi 28).
    full=True (--full) soi lại cả bảng."""
    import gpt_review  # noqa: PLC0415
    foot = rz.load_yaml(ep / 'footage.yaml')
    run = ep / 'qa' / 'runs' / f'coverage_{rz.now().replace(":", "")}'
    run.mkdir(parents=True, exist_ok=True)
    cache_p = ep / 'qa' / 'coverage_cache.json'
    cache = {} if full else rz.load_json(cache_p, {})
    items, results = [], []
    for i, text in ss:
        r = rows.get(i)
        if not r or r['kind'] in ('thiếu', 'minh họa'):
            continue
        for k, ref in enumerate(x for x in refs_of(r['refs']) if x['key'] in foot):
            key = f"{i}|{ref['raw']}|{r['kind']}|{rz.sha(text)}"
            if key in cache:
                c = cache[key]
                results.append({'seg': i, 'ref': ref['raw'], 'decl': r['kind'], 'verdict': c['verdict'], 'etype': c.get('etype', '-'),
                                'note': '(giữ từ lượt trước) ' + c['note']})
                continue
            p = run / f'{i}_{k}.jpg'
            if frames_strip(ep, foot, ref, p):
                items.append((i, text, r, ref, p))
    kept = len(results)
    ent = entities(ep) if rz.v3(ep) else {}
    PAGE = 8
    any_fb, gate_model = False, rz.CFG['models']['gpt_review']
    for n in range(0, len(items), PAGE):
        page = items[n:n + PAGE]
        desc = '\n'.join(f'Ảnh {k + 1} = đoạn {i}, mốc {ref["raw"]} ({foot[ref["key"]].get("title", "")}, năm tư liệu '
                         f'{foot[ref["key"]].get("year", "?")}), người lập khai "{r["kind"]}". LỜI: {text[:400]}'
                         + (f' | TÊN RIÊNG trong lời: {", ".join(n for n in ent if n in text)}' if ent and any(n in text for n in ent) else '')
                         for k, (i, text, r, ref, _) in enumerate(page))
        prompt = ('Bạn là người soi hình độc lập cho phim tài liệu lịch sử vũ trụ tiếng Đức (tư liệu thật). Mỗi ảnh là 3 khung của một '
                  'mốc tư liệu dự kiến làm hình nền cho một đoạn lời (người xem nghe lời, thấy hình). Câu hỏi: hình có làm người xem hiểu '
                  'sai điều lời đang kể không? Phán mỗi ảnh (trường img = số thứ tự ảnh):\n'
                  '- ĐÚNG: đúng sứ mệnh/sự kiện, đúng nơi, đúng giai đoạn lời đang kể. Không đòi bằng chứng khớp từng giờ phút: '
                  'phòng điều khiển, tổ bay, tàu của CHÍNH sứ mệnh đó trong cùng giai đoạn là ĐÚNG.\n'
                  '- ĐỨNG THAY: đúng loại cảnh nhưng khác vật, khác ngày hoặc là mô phỏng/đồ họa; dùng được khi lời không khẳng định hình '
                  'là chính khoảnh khắc đó (ghi điều người dựng cần tránh trong lời).\n'
                  '- SAI: hình khác hẳn sự kiện/vật lời đang kể (vd cảnh vớt tàu cho đoạn kể cuộc họp lên kế hoạch), sai sứ mệnh/tên lửa '
                  'dễ nhận ra, sai thời đại, có vật hiện đại, hoặc hình đứng thay mà lời gán ngày/giờ cụ thể cho chính hình đó.\n'
                  '- Luồng v3: nếu lời có câu KHẲNG ĐỊNH một sự việc cụ thể xảy ra ở nơi/người có TÊN RIÊNG (vd "300 đèn đường ở Honolulu '
                  'tắt", "Liên Xô thử trên Kazakhstan") mà hình chỉ là đứng thay (không phải chính nơi/người đó) thì phán SAI.\n'
                  'error_type: ĐÚNG ghi "-"; ĐỨNG THAY/SAI chọn đúng một loại: sai người (người trong hình không phải người lời nhắc), '
                  'sai sứ mệnh/vật, sai thời đại/vật hiện đại, đứng thay bị gán ngày/nơi, thiếu chính nơi/người có tên, '
                  'khác cảnh lời kể (đúng sứ mệnh nhưng khác việc đang kể), khác.\n'
                  'Ghi chú một câu tiếng Việt. Không đoán điều không thấy.\n\n' + desc)
        if hasattr(gpt_review, 'call_with_fallback'):
            res_obj, used_m, used_fb = gpt_review.call_with_fallback(prompt, [x[4] for x in page], SCHEMA, ep=ep, mode='coverage')
        else:
            res_obj, used_m, used_fb = gpt_review.codex(prompt, [x[4] for x in page], SCHEMA), rz.CFG['models']['gpt_review'], False
        if used_fb:
            any_fb, gate_model = True, used_m
        res = res_obj.get('rows', [])
        gpt_review.jlog(ep, {'mode': 'coverage', 'n': len(page), 'model': used_m, **({'fallback': True} if used_fb else {})})
        for r in res:
            k = int(r.get('img', 0)) - 1
            if 0 <= k < len(page):
                i, text, decl, ref, _ = page[k]
                et = r.get('error_type', '-') if r['verdict'] != 'ĐÚNG' else '-'
                results.append({'seg': i, 'ref': ref['raw'], 'decl': decl['kind'], 'verdict': r['verdict'], 'etype': et, 'note': r['note']})
                cache[f"{i}|{ref['raw']}|{decl['kind']}|{rz.sha(text)}"] = {'verdict': r['verdict'], 'etype': et, 'note': r['note']}
    rz.save_json(cache_p, cache)
    bad = [r for r in results if r['verdict'] == 'SAI']
    out = ep / 'qa' / 'coverage_review.md'
    miss = len(items) - (len(results) - kept)
    from collections import Counter  # noqa: PLC0415
    by = Counter(r.get('etype', '-') for r in results if r['verdict'] != 'ĐÚNG')
    out.write_text(f'# {gate_model}{" [dự phòng F2]" if any_fb else ""} soi bảng phủ tư liệu\n\n'
                   + (('Loại lỗi (ĐỨNG THAY + SAI): ' + ', '.join(f'{k} {n}' for k, n in by.most_common()) + '\n\n') if by else '')
                   + '| Đoạn | Mốc | Người lập khai | Kết luận | Loại lỗi | Ghi chú |\n|---|---|---|---|---|---|\n'
                   + ''.join(f"| {r['seg']} | {r['ref']} | {r['decl']} | {r['verdict']} | {r.get('etype', '-')} | {r['note']} |\n" for r in results)
                   + (f'\n{miss} mốc không có kết quả (chấm lại sau khi sửa bảng).\n' if miss else ''), encoding='utf-8')
    ok = not bad and results and not miss
    rz.gate_log(ep, 'coverage', 'ĐẠT' if ok else 'KHÔNG ĐẠT', gate_model, out,
                note=f'{len(results)} mốc ({kept} giữ từ lượt trước), {len(bad)} SAI', in_sha=sigs.current(ep, 'coverage'), fallback=any_fb)
    import shutil  # noqa: PLC0415  ảnh khung tạm gửi người chấm: xóa ngay sau lượt chấm (luật cứng 13), báo cáo đã lưu
    shutil.rmtree(run, ignore_errors=True)
    print(f'coverage: {"ĐẠT" if ok else "KHÔNG ĐẠT"} ({len(results)} mốc, {len(bad)} SAI) → {out}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--init', action='store_true')
    ap.add_argument('--review', action='store_true')
    ap.add_argument('--full', action='store_true', help='--review soi lại cả bảng, bỏ kết quả giữ từ lượt trước (luồng v4)')
    ap.add_argument('--concentration', action='store_true', help='chỉ in cảnh báo nguồn tập trung (luồng v5), không ghi gì')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    if a.init:
        return cmd_init(ep)
    if a.concentration:
        W = concentration_warnings(ep, segs(ep), parse_table(ep))
        print('\n'.join(W) or 'không có nguồn nào vượt ngưỡng')
        return
    moved = refresh_lines(ep)
    if moved:
        print(f'cột lời ghi lại theo kịch bản hiện tại: {", ".join(moved)} (đoạn đổi chữ: rà lại tư liệu của đoạn)')
    ss, rows, E, W = check(ep)
    out = ep / 'qa' / 'coverage_check.md'
    out.write_text('# Máy kiểm bảng phủ tư liệu (B4)\n\n'
                   f'Kết luận: **{"ĐẠT" if not E else "KHÔNG ĐẠT"}** ({len(E)} lỗi, {len(W)} cảnh báo); '
                   f'{sum(1 for r in rows.values() if r["kind"] == "đúng")} đoạn đúng, '
                   f'{sum(1 for r in rows.values() if r["kind"] == "đứng thay")} đứng thay / {len(ss)} đoạn\n\n'
                   '## Lỗi\n' + ''.join(f'- {x}\n' for x in E) + '\n## Cảnh báo\n' + ''.join(f'- {x}\n' for x in W), encoding='utf-8')
    rz.gate_log(ep, 'coverage-machine', 'ĐẠT' if not E else 'KHÔNG ĐẠT', 'coverage.py', out, note=f'{len(E)} lỗi',
                in_sha=sigs.current(ep, 'coverage-machine'))
    print(out.read_text(encoding='utf-8'))
    if E:
        raise SystemExit(1)
    if a.review:
        with rz.review_lock(ep, 'coverage'):  # sổ lỗi 77: ảnh khung gửi GPT nằm ở qa/runs; bước dọn không đụng khi đang chấm
            review(ep, ss, rows, full=a.full)


if __name__ == '__main__':
    main()
