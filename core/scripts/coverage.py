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
import math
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


def _segment_is_real(seg_id: str, r: dict, foot: dict, rev_rows: list[dict] | None = None) -> tuple[bool, bool, bool]:
    """Trả (is_real, has_vid, is_stand_in) cho một đoạn lời trong bảng phủ.
    - Trước GPT soi (rev_rows=None): khớp rz.real_archive_seconds():
      * `đúng`: cộng sàn (trừ khi mọi nguồn khai trong footage.yaml đều gắn cờ không phải ảnh gốc như simulation/artwork/cutout).
      * `đứng thay`: chỉ cộng khi có video (`kind == 'video'`); ảnh/tài liệu đứng thay KHÔNG cộng sàn.
      * `minh họa` / `thiếu`: không cộng.
    - Sau GPT soi (rev_rows có kết quả): nếu GPT phán SAI mọi mốc, hoặc hạ đoạn chỉ có ảnh/tài liệu từ `đúng` xuống `ĐỨNG THAY`
      thì KHÔNG còn được tính vào sàn tư liệu thật."""
    k = r.get('kind')
    valid_refs = [x for x in refs_of(r.get('refs', '')) if x.get('key') in foot]
    fk = [(foot.get(x['key']) or {}).get('kind', 'video') for x in valid_refs]
    has_vid = 'video' in fk
    if rev_rows is not None and rev_rows:
        good_real = False
        good_vid = False
        any_stand_in = (k == 'đứng thay')
        for rr in rev_rows:
            v = str(rr.get('verdict') or '').upper()
            if v == 'ĐỨNG THAY':
                any_stand_in = True
            if v == 'SAI':
                continue
            ref_objs = [x for x in refs_of(rr.get('ref', '')) if x.get('key') in foot]
            r_vid = any((foot.get(x['key']) or {}).get('kind', 'video') == 'video' for x in ref_objs)
            r_not_arc = bool(ref_objs) and all(
                (foot.get(x['key']) or {}).get('kind') != 'video'
                and any((foot.get(x['key']) or {}).get(bad) for bad in rz.ARCHIVE_FOOT_NOT)
                for x in ref_objs
            )
            if v == 'ĐÚNG' and not r_not_arc:
                good_real = True
                if r_vid:
                    good_vid = True
            elif v == 'ĐỨNG THAY' and r_vid:
                good_real = True
                good_vid = True
        return good_real, good_vid, any_stand_in
    all_non_archival_img = bool(valid_refs) and all(
        (foot.get(x['key']) or {}).get('kind') != 'video'
        and any((foot.get(x['key']) or {}).get(bad) for bad in rz.ARCHIVE_FOOT_NOT)
        for x in valid_refs
    )
    if k == 'đúng':
        return (not all_non_archival_img), has_vid, False
    if k == 'đứng thay':
        return has_vid, has_vid, True
    return False, False, False


def real_footage_audit(ep, ss, rows, review_results: list[dict] | None = None, who: str = '') -> dict:
    """Space Studio Core v1.2.0: tiền kiểm sàn tư liệu thật tại coverage (trước khi mở 4b-ke-hoach / EDL).
    Tính tỷ lệ tư liệu thật khả dụng theo: toàn tập, 6 phút đầu, từng đoạn 6 phút (khớp plan_lint.py), và từng chương.
    Trả dict đầy đủ gồm `ok`, `achievable`, `short_chapters`, `windows`, `chapters`, `recommended_cmd`."""
    foot = rz.load_yaml(ep / 'footage.yaml') if (Path(ep) / 'footage.yaml').exists() else {}
    foot = foot or {}
    wpm = rz.CFG['voice'].get('words_per_min', WPM)
    F = rz.floors(ep, who) if (Path(ep) / 'status.yaml').exists() else {**rz.floor_default(), 'by': ''}
    rev_by_seg: dict[str, list[dict]] | None = None
    if review_results is not None:
        rev_by_seg = {}
        for rr in review_results:
            rev_by_seg.setdefault(rr.get('seg', ''), []).append(rr)
    t = 0.0
    segs_info = []
    ch_map: dict[str, dict] = {}
    for seg_id, text in ss:
        r = rows.get(seg_id) or {}
        dur = max(1.0, len(text.split()) / wpm * 60)
        rev_rows = rev_by_seg.get(seg_id) if rev_by_seg is not None else None
        is_real, has_vid, is_st = _segment_is_real(seg_id, r, foot, rev_rows)
        ch = seg_id.split('_')[0]
        segs_info.append({'id': seg_id, 'ch': ch, 's': t, 'e': t + dur, 'dur': dur,
                          'real': is_real, 'vid': has_vid, 'kind': r.get('kind') or '', 'stand_in': is_st})
        cm = ch_map.setdefault(ch, {'ch': ch, 'start': t, 'dur_s': 0.0, 'real_s': 0.0, 'vid_s': 0.0,
                                    'stand_in_s': 0.0, 'illus_s': 0.0, 'missing_s': 0.0, 'non_real_segs': []})
        cm['dur_s'] += dur
        if is_real:
            cm['real_s'] += dur
            if has_vid:
                cm['vid_s'] += dur
        else:
            cm['non_real_segs'].append(f"{seg_id}({r.get('kind') or 'trống'})")
        if is_st:
            cm['stand_in_s'] += dur
        if r.get('kind') == 'minh họa':
            cm['illus_s'] += dur
        if r.get('kind') in ('thiếu', '', None):
            cm['missing_s'] += dur
        t += dur

    total_s = t or 1.0
    total_real_s = sum(x['dur'] for x in segs_info if x['real'])
    total_vid_s = sum(x['dur'] for x in segs_info if x['real'] and x['vid'])
    total_ratio = total_real_s / total_s

    # đoạn 6 phút (đồng bộ công thức plan_lint.py 1b)
    WIN = 360.0
    edges = [x * WIN for x in range(int(total_s // WIN) + 1)] + [total_s]
    if len(edges) >= 3 and edges[-1] - edges[-2] < 120:
        edges.pop(-2)
    windows = []
    for w0, w1 in zip(edges, edges[1:]):
        if w1 - w0 <= 0:
            continue
        w_real = w_vid = 0.0
        w_chs = []
        for x in segs_info:
            ov = max(0.0, min(x['e'], w1) - max(x['s'], w0))
            if ov <= 0:
                continue
            if x['ch'] not in w_chs:
                w_chs.append(x['ch'])
            if x['real']:
                w_real += ov
                if x['vid']:
                    w_vid += ov
        rw = w_real / (w1 - w0)
        fl = F['video_min_first6'] if w0 == 0 else F['video_min_window']
        tag = f'{int(w0 // 60)}:{int(w0 % 60):02d}-{int(w1 // 60)}:{int(w1 % 60):02d}'
        windows.append({'w0': round(w0, 1), 'w1': round(w1, 1), 'tag': tag, 'ratio': round(rw, 4),
                        'vid_ratio': round(w_vid / (w1 - w0), 4), 'floor': fl, 'ok': rw + 1e-9 >= fl, 'chapters': w_chs})
    first6_ratio = windows[0]['ratio'] if windows else total_ratio
    sub_wins = [w['ratio'] for w in windows if w['w0'] > 0]
    min_window_ratio = min(sub_wins) if sub_wins else first6_ratio

    chapters = []
    for cm in ch_map.values():
        d = cm['dur_s'] or 1.0
        rt = cm['real_s'] / d
        cfloor = F['video_min_first6'] if cm['start'] < WIN else F['video_min_window']
        chapters.append({
            'ch': cm['ch'],
            'dur_s': round(cm['dur_s'], 1),
            'real_s': round(cm['real_s'], 1),
            'ratio': round(rt, 4),
            'vid_ratio': round(cm['vid_s'] / d, 4),
            'stand_in_ratio': round(cm['stand_in_s'] / d, 4),
            'illus_ratio': round(cm['illus_s'] / d, 4),
            'floor': cfloor,
            'short': rt + 1e-9 < cfloor,
            'non_real_segs': cm['non_real_segs'],
        })
    short_chapters = [c for c in chapters if c['short']]
    failed_windows = [w for w in windows if not w['ok']]
    ok = (total_ratio + 1e-9 >= F['video_min_total']) and (first6_ratio + 1e-9 >= F['video_min_first6']) and not failed_windows

    def _floor5(x: float) -> float:
        return round(max(0.0, math.floor((x + 1e-9) * 20) / 20), 2)

    ach_total = _floor5(total_ratio)
    ach_first6 = _floor5(first6_ratio)
    ach_window = _floor5(min_window_ratio)
    rec_total = max(rz.FLOOR_MIN, ach_total)
    rec_first6 = max(rz.FLOOR_MIN, ach_first6)
    rec_window = max(rz.FLOOR_MIN, ach_window)
    code = rz.code_of(ep) if ep else 'E0xx'
    recommended_cmd = (f'.venv/bin/python core/scripts/status.py floor {code} '
                       f'--total {rec_total:.2f} --first6 {rec_first6:.2f} --window {rec_window:.2f} '
                       '--reason "Sếp quyết <ngày>: ngoại lệ sàn tư liệu thật 1 lần từ tiền kiểm coverage"')
    return {
        'ok': ok,
        'total_s': round(total_s, 1),
        'total_ratio': round(total_ratio, 4),
        'total_vid_ratio': round(total_vid_s / total_s, 4),
        'first6_ratio': round(first6_ratio, 4),
        'min_window_ratio': round(min_window_ratio, 4),
        'floors': {'video_min_total': F['video_min_total'], 'video_min_first6': F['video_min_first6'],
                   'video_min_window': F['video_min_window'], 'by': F.get('by', '')},
        'windows': windows,
        'failed_windows': failed_windows,
        'chapters': chapters,
        'short_chapters': short_chapters,
        'achievable': {'total': ach_total, 'first6': ach_first6, 'window': ach_window,
                       'below_hard_min': min(ach_total, ach_first6, ach_window) < rz.FLOOR_MIN},
        'recommended_cmd': recommended_cmd,
        'source': 'gpt-review' if review_results is not None else 'coverage-machine',
    }


def format_floor_audit(audit: dict) -> str:
    """Định dạng báo cáo tiền kiểm sàn tư liệu thật tại coverage (v1.2.0)."""
    F = audit['floors']
    ach = audit['achievable']
    lines = [
        '\n## Tiền kiểm sàn tư liệu thật trước EDL (v1.2.0)',
        f"- Kết luận sàn: **{'ĐẠT' if audit['ok'] else 'THIẾU SÀN — DỪNG TRƯỚC EDL'}** "
        f"(cả tập {audit['total_ratio']:.0%} / sàn {F['video_min_total']:.0%}; "
        f"6 phút đầu {audit['first6_ratio']:.0%} / sàn {F['video_min_first6']:.0%}; "
        f"đoạn 6 phút thấp nhất {audit['min_window_ratio']:.0%} / sàn {F['video_min_window']:.0%})",
        '- Từng đoạn 6 phút: ' + '; '.join(
            f"{w['tag']} {w['ratio']:.0%}{' [THIẾU]' if not w['ok'] else ''}" for w in audit['windows']
        ),
        '\n| Chương | Thời lượng ước | Tư liệu thật | Video thuần | Đứng thay | Minh họa | Trạng thái | Đoạn không tính sàn |',
        '|---|---:|---:|---:|---:|---:|---|---|',
    ]
    for c in audit['chapters']:
        st = f"THIẾU (<{c['floor']:.0%})" if c['short'] else 'ĐẠT'
        segs_str = ', '.join(c['non_real_segs'][:6]) + ('…' if len(c['non_real_segs']) > 6 else '')
        lines.append(f"| {c['ch']} | {c['dur_s']:.0f}s | {c['ratio']:.0%} | {c['vid_ratio']:.0%} | "
                     f"{c['stand_in_ratio']:.0%} | {c['illus_ratio']:.0%} | {st} | {segs_str or '-'} |")
    if not audit['ok']:
        short_list = ', '.join(f"{c['ch']} ({c['ratio']:.0%})" for c in audit['short_chapters']) or 'không rõ'
        lines += [
            f"\n- **Danh sách chương thiếu tư liệu thật**: {short_list}",
            f"- **Mức sàn thực tế khả thi**: cả tập **{ach['total']:.0%}**, 6 phút đầu **{ach['first6']:.0%}**, "
            f"mỗi đoạn 6 phút sau **{ach['window']:.0%}**",
        ]
        if ach['below_hard_min']:
            lines.append(f"- **LƯU Ý**: có vùng dưới sàn cứng tối thiểu {rz.FLOOR_MIN:.0%} — cần bổ sung thêm tư liệu thật "
                         "hoặc rút/viết lại đoạn thiếu tư liệu trước khi xin ngoại lệ!")
        lines.append(f"- **Lệnh xin Sếp duyệt ngoại lệ 1 lần duy nhất trước khi mở EDL**: `{audit['recommended_cmd']}`")
    return '\n'.join(lines) + '\n'


def v3_check(ep, ss, rows, E, W):
    """Luồng v3 (MrBeast chốt 2026-12-06) + tiền kiểm sàn tư liệu thật v1.2.0: câu khẳng định cụ thể không dùng hình đứng thay;
    sàn tư liệu dự kiến 75% cả tập, 75% 6 phút đầu, 70% mỗi đoạn 6 phút sau (hoặc sàn riêng Sếp quyết, rz.floors);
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
        real, _, _ = _segment_is_real(i, r, foot)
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
    # v1.2.0: tiền kiểm từng đoạn 6 phút sau (w0 > 0) & danh sách chương thiếu tư liệu trước khi mở EDL
    if (rz.CFG.get('loop_guards') or {}).get('coverage_floor_precheck', True):
        audit = real_footage_audit(ep, ss, rows)
        for w in audit['failed_windows']:
            if w['w0'] > 0:
                E.append(f"tiền kiểm sàn tư liệu thật đoạn {w['tag']}: chỉ {w['ratio']:.0%} < sàn {w['floor']:.0%}{tag} "
                         f"(chương liên quan: {', '.join(w['chapters'])}; xin Sếp duyệt sàn 1 lần trước khi mở EDL)")
        if audit['short_chapters']:
            sh = ', '.join(f"{c['ch']} ({c['ratio']:.0%})" for c in audit['short_chapters'])
            W.append(f"tiền kiểm chương thiếu tư liệu thật (v1.2.0): {sh}; sàn khả thi ước {audit['achievable']['total']:.0%}/"
                     f"{audit['achievable']['first6']:.0%}/{audit['achievable']['window']:.0%}")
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
    precheck_on = bool((rz.CFG.get('loop_guards') or {}).get('coverage_floor_precheck', True)) and rz.v3(ep)
    audit_rev = real_footage_audit(ep, ss, rows, review_results=results) if precheck_on else None
    if audit_rev is not None:
        rz.save_json(ep / 'qa' / 'coverage_floor.json', audit_rev)
    floor_block = format_floor_audit(audit_rev) if audit_rev is not None else ''
    out.write_text(f'# {gate_model}{" [dự phòng F2]" if any_fb else ""} soi bảng phủ tư liệu\n\n'
                   + (('Loại lỗi (ĐỨNG THAY + SAI): ' + ', '.join(f'{k} {n}' for k, n in by.most_common()) + '\n\n') if by else '')
                   + '| Đoạn | Mốc | Người lập khai | Kết luận | Loại lỗi | Ghi chú |\n|---|---|---|---|---|---|\n'
                   + ''.join(f"| {r['seg']} | {r['ref']} | {r['decl']} | {r['verdict']} | {r.get('etype', '-')} | {r['note']} |\n" for r in results)
                   + (f'\n{miss} mốc không có kết quả (chấm lại sau khi sửa bảng).\n' if miss else '')
                   + floor_block, encoding='utf-8')
    floor_ok = (audit_rev['ok'] if audit_rev is not None else True)
    ok = not bad and results and not miss and floor_ok
    floor_note = '' if floor_ok else (
        f"; THIẾU SÀN tư liệu thật ({audit_rev['total_ratio']:.0%}/{audit_rev['first6_ratio']:.0%}/{audit_rev['min_window_ratio']:.0%}, "
        f"chương thiếu: {', '.join(c['ch'] for c in audit_rev['short_chapters']) or 'n/a'})"
    )
    rz.gate_log(ep, 'coverage', 'ĐẠT' if ok else 'KHÔNG ĐẠT', gate_model, out,
                note=f'{len(results)} mốc ({kept} giữ từ lượt trước), {len(bad)} SAI{floor_note}', in_sha=sigs.current(ep, 'coverage'), fallback=any_fb)
    if not floor_ok and audit_rev is not None:
        short_s = ', '.join(f"{c['ch']}({c['ratio']:.0%})" for c in audit_rev['short_chapters']) or 'n/a'
        F = audit_rev['floors']
        rz.set_status(ep, can_sep=True, can_sep_reason=(
            f"coverage thiếu sàn tư liệu thật sau GPT soi ({audit_rev['total_ratio']:.0%}/{audit_rev['first6_ratio']:.0%}/"
            f"{audit_rev['min_window_ratio']:.0%} < {F['video_min_total']:.0%}/{F['video_min_first6']:.0%}/{F['video_min_window']:.0%}; "
            f"chương thiếu: {short_s}) — dừng trước EDL xin Sếp duyệt sàn 1 lần"
        ))
        print(floor_block)
    import shutil  # noqa: PLC0415  ảnh khung tạm gửi người chấm: xóa ngay sau lượt chấm (luật cứng 13), báo cáo đã lưu
    shutil.rmtree(run, ignore_errors=True)
    print(f'coverage: {"ĐẠT" if ok else "KHÔNG ĐẠT"} ({len(results)} mốc, {len(bad)} SAI{floor_note}) → {out}')
    return ok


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
    rz.assert_gate_allowed(ep, 'coverage-machine')
    if a.review:
        rz.assert_gate_allowed(ep, 'coverage')
    ss, rows, E, W = check(ep)
    precheck_on = bool((rz.CFG.get('loop_guards') or {}).get('coverage_floor_precheck', True)) and rz.v3(ep)
    audit = real_footage_audit(ep, ss, rows) if precheck_on else None
    if audit is not None:
        rz.save_json(ep / 'qa' / 'coverage_floor.json', audit)
    floor_block = format_floor_audit(audit) if audit is not None else ''
    out = ep / 'qa' / 'coverage_check.md'
    out.write_text('# Máy kiểm bảng phủ tư liệu (B4)\n\n'
                   f'Kết luận: **{"ĐẠT" if not E else "KHÔNG ĐẠT"}** ({len(E)} lỗi, {len(W)} cảnh báo); '
                   f'{sum(1 for r in rows.values() if r["kind"] == "đúng")} đoạn đúng, '
                   f'{sum(1 for r in rows.values() if r["kind"] == "đứng thay")} đứng thay / {len(ss)} đoạn\n\n'
                   '## Lỗi\n' + ''.join(f'- {x}\n' for x in E) + '\n## Cảnh báo\n' + ''.join(f'- {x}\n' for x in W)
                   + floor_block, encoding='utf-8')
    rz.gate_log(ep, 'coverage-machine', 'ĐẠT' if not E else 'KHÔNG ĐẠT', 'coverage.py', out, note=f'{len(E)} lỗi',
                in_sha=sigs.current(ep, 'coverage-machine'))
    print(out.read_text(encoding='utf-8'))
    if audit is not None and not audit['ok']:
        short_s = ', '.join(f"{c['ch']}({c['ratio']:.0%})" for c in audit['short_chapters']) or 'n/a'
        F = audit['floors']
        rz.set_status(ep, can_sep=True, can_sep_reason=(
            f"coverage thiếu sàn tư liệu thật ({audit['total_ratio']:.0%}/{audit['first6_ratio']:.0%}/"
            f"{audit['min_window_ratio']:.0%} < {F['video_min_total']:.0%}/{F['video_min_first6']:.0%}/{F['video_min_window']:.0%}; "
            f"chương thiếu: {short_s}) — dừng sạch trước EDL xin Sếp duyệt sàn 1 lần"
        ))
    if E:
        raise SystemExit(1)
    if a.review:
        with rz.review_lock(ep, 'coverage'):  # sổ lỗi 77: ảnh khung gửi GPT nằm ở qa/runs; bước dọn không đụng khi đang chấm
            rev_ok = review(ep, ss, rows, full=a.full)
        if not rev_ok:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
