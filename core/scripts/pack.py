"""Gói đầu vào cho từng phiên làm việc (luồng v5 / v5.3, Sếp duyệt 2026-12-11; áp từ E010+). Người điều phối/người chạy máy
chạy lệnh này, đưa Opus 5.5 Medium (11 vai sáng tạo cố định) đúng một file gói (qa/packs/<phiên>[_chNN].md) thay vì tự mở file lớn.
Luật cứng chống nổ ngữ cảnh (v5.3): mỗi phiên ≤ 35 lượt, chỉ 1 chương hoặc nhóm tối đa 2 chương (--chapter ch01,ch02);
cấm gom 8-10 chương hay toàn bộ ảnh ghép vào 1 phiên dài. Sửa lỗi cơ học (plan_lint, căn đáy ≥ 180 px, YAML/JSON):
chạy plan_lint.py --auto-fix trước, còn sót mới gọi Gemini 4 Neon Medium, cấm gọi Opus.

  .venv/bin/python core/scripts/pack.py E006 --session viet-kich-ban
  .venv/bin/python core/scripts/pack.py E006 --session ke-hoach-chuong --chapter ch03     # cần candidates.py --chapter ch03 trước
  .venv/bin/python core/scripts/pack.py E006 --session sua-noi-dung --chapter ch03        # dòng lỗi + tờ thay thế (candidates.py --replace)
  .venv/bin/python core/scripts/pack.py E006 --session chot
  .venv/bin/python core/scripts/pack.py --session loc-de --add research/runs/topic-scout_v1.md --add <bảng vidIQ>
  .venv/bin/python core/scripts/pack.py E006 --list                                         # các phiên và đầu vào

Mỗi gói ≤ roles_v5.pack_max_tokens (60 nghìn) kể cả ảnh; quá thì bỏ phần ưu tiên thấp, rồi cắt ngắn, rồi (riêng phiên chương) chia
trang ảnh thành phần 1/2 nạp lần lượt trong cùng phiên. Không bao giờ đưa nguyên file: edl.json cả tập, qa/gates.jsonl, log.md, phiếu
chấm (qc-*, vs-reference, sheet_review): chỉ trích (edl theo chương, dòng lỗi phiếu, trạng thái cổng qua status.py).
Đầu gói ghi model + mức (roles_v5.opus_sessions / neon_sessions), ước token từng phần. Ghi một dòng log.md (phiên, ước token) để đo theo bước.
Ước token: chữ ~2,8 ký tự/token (tiếng Đức/Việt có dấu, ước dè dặt); ảnh theo candidates.tokens_of (~1.700 mỗi trang).
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

import roles
import rz

R = rz.CFG.get('roles_v5') or {}
V53 = rz.CFG.get('v53') or {}
V54 = rz.CFG.get('v54') or {}
PB = V54.get('pack_batch') or {}
MAX = int(PB.get('max_tokens', R.get('pack_max_tokens', 60000)))
MAX_CH = int(PB.get('max_chapters', V53.get('max_chapters_per_session', 2)))
MAX_TURNS = int((V54.get('claude_runner') or {}).get('max_turns', V53.get('max_turns_per_session', 35)))
BATCH_MAX_SCENES = int(PB.get('max_scenes', 35))
BATCH_MAX_ERR_SCENES = int(PB.get('max_error_scenes', 12))
MIN_ERR_SINGLE = int(PB.get('min_error_scenes_single', 4))
CPT = 2.8
FORBID = [re.compile(p) for p in (r'(^|/)edl\.json$', r'(^|/)qa/gates\.jsonl$', r'(^|/)log\.md$', r'(^|/)qa/qc-[^/]+\.md$',
                                  r'(^|/)qa/vs-reference[^/]*\.md$', r'(^|/)qa/sheet_review\.md$', r'(^|/)qa/gemini_runs\.jsonl$',
                                  r'(^|/)qa/gpt_review\.jsonl$')]


def tok(text: str) -> int:
    return round(len(text) / CPT)


def forbidden(path: str) -> bool:
    return any(p.search(path) for p in FORBID)


# ---------- trích ----------
def read(ep, path, head='', cap=0):
    """File chữ (tương đối tập nếu bắt đầu '@', ngược lại giải qua rz.doc_path), tùy chọn chỉ một mục '## head'; cap ký tự."""
    if forbidden(path.lstrip('@')):
        raise SystemExit(f'pack: không đưa nguyên file {path} vào gói (4.3); dùng phần trích')
    if path == '@script.de.md':
        p = rz.script_path(ep)
    elif path.startswith('@'):
        p = ep / path[1:]
    else:
        p = rz.doc_path(path)
    if not p.exists():
        return ''
    t = p.read_text(encoding='utf-8')
    if head:
        i = t.find('\n## ' + head) if not t.startswith('## ' + head) else 0
        if i < 0:
            return ''
        j = t.find('\n## ', i + 4)
        t = t[i:j if j > 0 else None].strip()
    if cap and len(t) > cap:
        t = t[:cap] + f'\n… (cắt, còn {len(t) - cap} ký tự)'
    return t


def last(ep, pattern):
    fs = sorted(ep.glob(pattern), key=lambda p: int((re.search(r'_v(\d+)\.md$', p.name) or [0, 0])[1]))
    return fs[-1] if fs else None


def error_lines(p: Path | None, chapter='', cap=80) -> str:
    """Dòng lỗi của một phiếu chấm (không đưa nguyên phiếu): dòng bảng/gạch đầu dòng có mức nặng/vừa/lỗi/SAI/SỬA, kèm dòng KẾT LUẬN."""
    if not p or not p.exists():
        return ''
    keep = []
    for l in p.read_text(encoding='utf-8').splitlines():
        s = l.strip()
        if re.search(r'KẾT LUẬN', s) or (re.match(r'^(\||[-*]|\d+\.)', s) and re.search(r'\b(nặng|vừa|nhẹ|lỗi|SAI|SỬA|NGHI)\b', s, re.I)
                                           and not re.match(r'^\|\s*-+', s)):
            if chapter and re.search(r'\bch\d\d\b', s) and chapter not in s:
                continue
            keep.append(s[:600])
    return f'(trích {len(keep[:cap])} dòng từ {p.name})\n' + '\n'.join(keep[:cap]) if keep else ''


def retention_map(p: Path | None) -> str:
    """Mục "Bản đồ rủi ro tụt retention theo phút" của phiếu qc-script (từ E010): error_lines bỏ sót dòng không có chữ nặng/nhẹ."""
    if not p or not p.exists():
        return ''
    m = re.search(r'^#{1,4}[^\n]*Bản đồ rủi ro tụt retention.*?(?=^#{1,4} |^\**KẾT LUẬN|\Z)', p.read_text(encoding='utf-8'), re.M | re.S)
    return m.group(0).strip()[:6000] if m else ''


def status_summary(ep) -> str:
    import status  # noqa: PLC0415
    buf = io.StringIO()
    with redirect_stdout(buf):
        status.cmd_show(argparse.Namespace(episode=str(ep)))
    return buf.getvalue().strip()


def ep_head(ep) -> str:
    """Đề, góc, nhóm độ dài, tiêu đề Sếp đã duyệt (status.yaml), không đưa cả status."""
    st = rz.status(ep)
    keys = ('topic', 'angle', 'length_group', 'skin', 'title_approved', 'title_approved_by', 'phan_vai', 'dieu_phoi')
    return '\n'.join(f'- {k}: {st.get(k)}' for k in keys if st.get(k))


def footage_summary(ep) -> str:
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    rows = [f"| {k} | {str(v.get('title', ''))[:60]} | {v.get('year', '')} | {v.get('kind', 'video')} | "
            f"{str(v.get('license', ''))[:40]} |" for k, v in foot.items() if isinstance(v, dict) and not v.get('deleted')]
    return '| Mã | Tên | Năm | Loại | Giấy phép |\n|---|---|---|---|---|\n' + '\n'.join(rows) if rows else ''


def shots_summary(ep, win=60.0, per=3) -> str:
    """Danh mục cảnh tóm tắt theo nguồn: mỗi khung 60 s nguồn một dòng, tối đa 3 vật khác nhau (không đưa shots.json)."""
    db = rz.load_json(ep / 'qa' / 'shots.json', {})
    by = {}
    for v in db.values():
        if 'vat' in v:
            by.setdefault(v['src'], []).append(v)
    L = []
    for src in sorted(by, key=lambda s: (re.sub(r'\d', '', s), int((re.search(r'\d+', s) or [0])[0]))):
        vs = sorted(by[src], key=lambda v: v['start'])
        cur, seen = None, []
        for v in vs:
            w = int(v['start'] // win)
            if w != cur:
                if seen:
                    L.append(f"{src} {int(cur * win) // 60}:{int(cur * win) % 60:02d}: " + '; '.join(seen))
                cur, seen = w, []
            d = str(v.get('vat', ''))[:45] + (f" ({v['nam']})" if v.get('nam') else '')
            if len(seen) < per and d not in seen and not v.get('hong'):
                seen.append(d)
        if seen:
            L.append(f"{src} {int(cur * win) // 60}:{int(cur * win) % 60:02d}: " + '; '.join(seen))
    return '\n'.join(L)


def raw_summary(ep, cap=24000) -> str:
    """raw.md tóm tắt: tiêu đề mục + câu đầu mỗi đoạn (số liệu thô đầy đủ ở raw.md, Opus mở đúng mục khi cần)."""
    p = ep / 'raw.md'
    if not p.exists():
        return ''
    out = []
    for para in re.split(r'\n\s*\n', p.read_text(encoding='utf-8')):
        s = para.strip()
        if not s:
            continue
        first = s.splitlines()[0]
        out.append(first if first.startswith('#') else first[:240])
    t = '\n'.join(out)
    return t[:cap] + ('\n… (cắt)' if len(t) > cap else '')


def script_chapter(ep, chapter) -> str:
    """Đoạn kịch bản của chương kèm mốc giọng: giây đầu mỗi đoạn lời, mốc từng câu (theo candidates.mocs)."""
    import candidates  # noqa: PLC0415
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    ch = next((c for c in sc['chapters'] if c['id'] == chapter), None)
    if not ch:
        return ''
    L = [f"### {chapter} {ch.get('title', '')}"]
    mm = {}
    for m in candidates.mocs(ep, chapter):
        mm.setdefault(m[1], []).append(m)
    for it in ch['items']:
        if it['type'] == 'seg':
            L.append(f"[{it['id']}] " + ' '.join(f"{{{m[0]} @{m[5]:.1f}s ~{m[6]:.1f}s `{m[4]}`}} {m[3]}" for m in mm.get(it['id'], [])))
        elif it['type'] == 'oton':
            L.append(f"[O-TON {it['id']}]")
        else:
            L.append(f"[PAUSE {it['sec']}s]")
    return '\n'.join(L)


def _chapter_scene_ids(ep: Path, chapter: str) -> set[str]:
    """Tập id cảnh thuộc `chapter`: ưu tiên ánh xạ chính xác `id -> ch` từ `build/episode.json` (giữ đủ cảnh
    `at: o01` [O-TON] và cảnh bỏ trống `ch`); chưa có `episode.json` thì lui về `edl.json` (`ch` / `at.startswith`)."""
    epi = rz.load_json(ep / 'build' / 'episode.json', {}) or {}
    if epi.get('scenes'):
        ids = {s['id'] for s in epi['scenes'] if str(s.get('ch') or '').strip() == chapter and s.get('id')}
        epi_ids = {s.get('id') for s in epi['scenes'] if s.get('id')}
        edl = rz.load_json(ep / 'edl.json', {}) or {}
        for s in edl.get('scenes') or []:
            sid = s.get('id')
            if sid and sid not in epi_ids and (str(s.get('ch') or '').strip() == chapter or str(s.get('at', '')).startswith(chapter)):
                ids.add(sid)
        return ids
    edl = rz.load_json(ep / 'edl.json', {}) or {}
    return {s['id'] for s in edl.get('scenes') or []
            if s.get('id') and (str(s.get('ch') or '').strip() == chapter or str(s.get('at', '')).startswith(chapter))}


def _extract_sections(path: Path, prefixes: tuple[str, ...]) -> str:
    """Trích chọn lọc các mục (## / ###) có tiêu đề bắt đầu bằng tiền tố trong `prefixes` (không cắt cụt giữa mục)."""
    if not path.exists():
        return ''
    t = path.read_text(encoding='utf-8')
    parts = re.split(r'(?m)^(?=##+ )', t)
    return '\n\n'.join(p.strip() for p in parts
                       if p.splitlines() and any(p.splitlines()[0].startswith(pr) for pr in prefixes))


def title_thumb_rules_core() -> str:
    """Trích đúng các mục hiện hành cốt lõi của title-thumbnail-rules.md qua profile (2.1 luật cứng tiêu đề,
    2.3 ghép tiêu đề với thumbnail/hook text, 3.8 chuẩn bố cục E008) để tránh cắt mất phần E008."""
    return _extract_sections(rz.doc_path('docs/title-thumbnail-rules.md'), ('### 2.1 ', '### 2.3 ', '### 3.8 '))


def edl_chapter(ep, chapter) -> str:
    """Cảnh của một chương trong edl.json (không đưa cả tập; giữ đủ cảnh neo [O-TON] theo episode.json)."""
    edl = rz.load_json(ep / 'edl.json', {})
    ids = _chapter_scene_ids(ep, chapter)
    sc = [s for s in edl.get('scenes', []) if s.get('id') in ids]
    return '\n'.join(json.dumps({k: v for k, v in s.items() if k != 'illus'} | ({'illus': '(code minh họa, xem edl)'} if 'illus' in s else {}),
                                ensure_ascii=False) for s in sc)


def chapter_intent(ep, chapter) -> str:
    """Ý đồ hình của chương: mục '## chNN' trong y_do.md (Opus viết ở phiên bảng phủ); chưa có thì dòng bảng phủ của chương."""
    t = read(ep, '@y_do.md', chapter)
    if t:
        return t
    rows = [l for l in read(ep, '@coverage.md').splitlines() if l.startswith(f'| {chapter}_')]
    return ('(chưa có y_do.md; dòng bảng phủ của chương)\n' + '\n'.join(rows)) if rows else ''


def lint_lines(ep, chapter='') -> str:
    t = read(ep, '@qa/plan_lint.md')
    L = [l for l in t.splitlines() if re.search(r'LỖI|lỗi|Kết luận|KẾT LUẬN', l) and (not chapter or chapter in l or 'Kết luận' in l)]
    return '\n'.join(L[:60])


def sheet_rows(ep, chapter='') -> str:
    import gpt_review  # noqa: PLC0415
    edl = rz.load_json(ep / 'edl.json', {})
    ids = _chapter_scene_ids(ep, chapter) if chapter else {s['id'] for s in edl.get('scenes', []) if s.get('id')}
    rows = gpt_review.open_sheet_rows(ep, ids)  # mọi lượt soi (sheet_review.md chỉ giữ lượt cuối)
    L = [f'| {sid} | {iss} | {fix} | {pg} |' for sid, lst in sorted(rows.items()) for iss, fix, pg in lst]
    return ('(cảnh có lượt soi ảnh ghép mới nhất là SỬA, từ qa/gpt_review.jsonl)\n| Cảnh | Lỗi | Cách sửa | Trang |\n|---|---|---|---|\n'
            + '\n'.join(L)) if L else ''


def facts_for(ep, refs: str) -> str:
    ids = set(re.findall(r'\bF\d+[a-z]?\b', refs))
    t = read(ep, '@facts.md')
    return '\n'.join(l for l in t.splitlines() if any(re.match(rf'^\|\s*{re.escape(i)}\s*\|', l) for i in ids))


def illus_rows(ep, chapter) -> str:
    rows = [l for l in read(ep, '@coverage.md').splitlines() if l.startswith(f'| {chapter}_') and 'minh họa' in l]
    return '\n'.join(rows) + ('\n\nDữ kiện dẫn:\n' + facts_for(ep, '\n'.join(rows)) if rows else '')


def cand_pages(ep, sub) -> list[tuple[Path, int]]:
    d = ep / 'qa' / 'candidates' / sub
    idx = rz.load_json(d / 'index.json', {})
    uniq = {p['page']: p for p in idx.get('pages', [])}  # nhiều mốc có thể dùng chung một trang (candidates.py gộp)
    return [(d / p['page'], int(p['tokens'])) for p in uniq.values()]


def images_of(paths, each=1700):
    return [(p, each) for p in paths if p.exists()]


def parse_chapters(ch_arg: str) -> list[str]:
    """Tách danh sách chương từ --chapter (vd 'ch01' hoặc 'ch01,ch02'). Chặn khi > v53.max_chapters_per_session (2 chương/phiên)."""
    chs = [c.strip() for c in str(ch_arg or '').split(',') if c.strip()]
    if len(chs) > MAX_CH:
        sys.exit(f'CHẶN chống nổ ngữ cảnh (v5.3): một phiên chỉ nhận tối đa {MAX_CH} chương (đang truyền {len(chs)}: {", ".join(chs)}). '
                 f'Chia thành nhiều phiên ngắn (≤ {MAX_TURNS} lượt/phiên), có thể chạy song song 3-4 chương bằng nhiều phiên độc lập.')
    return chs


def _join_ch(fn, ep, chs: list[str]) -> str:
    parts = [fn(ep, c) for c in chs]
    return '\n\n'.join(p for p in parts if p)


def _join_cand_pages(ep, chs: list[str]) -> list[tuple[Path, int]]:
    out = []
    for c in chs:
        out += cand_pages(ep, c)
    return out


def count_scenes_for_chapters(ep: Path, chs: list[str]) -> int:
    """Đếm số cảnh xử lý cho các chương (V1 v5.4): lấy max(số cảnh chương từ episode.json/edl.json, số mốc candidates.mocs/index.json)."""
    total = 0
    for c in chs:
        n_edl = len(_chapter_scene_ids(ep, c))
        n_moc = 0
        try:
            import candidates  # noqa: PLC0415
            if rz.script_path(ep).exists() and (ep / 'voice').is_dir():
                n_moc = len(candidates.mocs(ep, c))
        except Exception:  # noqa: BLE001
            n_moc = 0
        if not n_moc:
            idx = rz.load_json(ep / 'qa' / 'candidates' / c / 'index.json', {}) or {}
            n_moc = len(idx.get('pages') or [])
        total += max(n_edl, n_moc)
    return total


def count_error_scenes_for_chapters(ep: Path, chs: list[str]) -> int:
    """Đếm số cảnh lỗi riêng biệt trong các chương (V1 v5.4: từ sheet_rows + dòng lỗi qc-chapter)."""
    ids: set[str] = set()
    by_ch = {c: _chapter_scene_ids(ep, c) for c in chs}
    try:
        import gpt_review  # noqa: PLC0415
        for c in chs:
            if by_ch[c]:
                ids |= set(gpt_review.open_sheet_rows(ep, by_ch[c]).keys())
    except Exception:  # noqa: BLE001
        pass
    for c in chs:
        txt = error_lines(last(ep, f'qa/qc-chapter_{c}_v*.md'), c)
        for m in re.finditer(r'\b([sp]\d{2,4})\b', txt):
            ids.add(m.group(1))
    return len(ids)


def check_batch_guardrails(ep: Path, session: str, chs: list[str], raw_tokens: int) -> tuple[bool, str]:
    """Chốt chặn V1 (v5.4) bảo vệ chất lượng Opus khi gom 2 chương/phiên:
    Chỉ gom 2 chương khi ĐỒNG THỜI thỏa:
    - tổng gói đầu vào <= 60.000 token (pack_batch.max_tokens)
    - ke-hoach-chuong: tổng số cảnh xử lý <= 35 cảnh (pack_batch.max_scenes)
    - sua-noi-dung: tổng số cảnh lỗi <= 12 cảnh lỗi (pack_batch.max_error_scenes)
    Vượt bất kỳ ngưỡng nào -> trả (True, lý do) để pack.py tự động tách về 1 chương/phiên."""
    if len(chs) <= 1 or session not in ('ke-hoach-chuong', 'sua-noi-dung'):
        return False, ''
    reasons = []
    if raw_tokens > MAX:
        reasons.append(f'tổng gói ~{raw_tokens:,} token > {MAX:,}')
    if session == 'ke-hoach-chuong':
        n_sc = count_scenes_for_chapters(ep, chs)
        if n_sc > BATCH_MAX_SCENES:
            reasons.append(f'tổng {n_sc} cảnh > {BATCH_MAX_SCENES}')
    elif session == 'sua-noi-dung':
        n_err = count_error_scenes_for_chapters(ep, chs)
        if n_err > BATCH_MAX_ERR_SCENES:
            reasons.append(f'tổng {n_err} cảnh lỗi > {BATCH_MAX_ERR_SCENES}')
    return (True, '; '.join(reasons)) if reasons else (False, '')


def check_small_error_batch(ep: Path, session: str, chs: list[str], allow_small: bool = False) -> str:
    """V1 (v5.4): cấm mở phiên Opus lẻ (1 chương) cho sua-noi-dung khi chỉ có 1..3 cảnh lỗi nếu còn chương khác lỗi hoặc chưa --allow-small."""
    if session != 'sua-noi-dung' or len(chs) != 1 or allow_small:
        return ''
    n_err = count_error_scenes_for_chapters(ep, chs)
    if 0 < n_err < MIN_ERR_SINGLE:
        return (f'CHẶN V1 (v5.4): {chs[0]} chỉ có {n_err} cảnh lỗi (≤ {MIN_ERR_SINGLE - 1}); '
                f'cấm mở phiên Opus lẻ cho ≤ {MIN_ERR_SINGLE - 1} cảnh lỗi — hãy gom lô 2 chương (--chapter {chs[0]},chXX) '
                'để tiết kiệm thuế cache_creation (hoặc truyền --allow-small nếu là chương lỗi cuối cùng của tập).')
    return ''


def no_svg_guidance(ep) -> str:
    """Luật cứng CẤM SVG (Sếp chốt 2026-12-13, áp từ E011+): đưa vào gói ke-hoach-chuong, minh-hoa, sua-noi-dung."""
    frm = int((rz.CFG.get('sabaan_assets') or {}).get('no_svg_from', 11))
    if ep is not None and rz.ep_num(ep) < frm:
        return ''
    return (
        'LUẬT CỨNG CẤM SVG TRONG VIDEO (Sếp chốt 2026-12-13, áp từ E011+):\n'
        '- TUYỆT ĐỐI KHÔNG tạo cảnh `illus.method: "a"` thuần SVG và KHÔNG dùng `illus.items` (`path`/`line`/`circle`/`rect`/`text`/shapes) để vẽ hình tròn, hộp, đường nét hay vật thể phẳng.\n'
        '- Mọi cảnh minh họa (`kind: "illus"`) BẮT BUỘC có ≥ 1 lớp PNG nền trong chủ thể (`role: "subject"`, mặc định) — KHÔNG tính lớp nền `role: "bg"` / `under`.\n'
        '- Thứ tự ưu tiên tạo đối tượng PNG nền trong:\n'
        '  1. Ưu tiên #1 (Tốt nhất): Dựng **3D Technical Studio Model** (`method: "c"`, `kind: "sabaan"`, có `materials` + `refs` cho tàu/thiết bị có tên, rim-light `#8fd3ff`, không giả ảnh chụp) qua 9router; tra và lưu tái sử dụng cho vật thể dùng nhiều tập trong kho chung `asset_library` (`config.yaml paths.asset_library`, `check_cutout.py lib-add`).\n'
        '  2. Ưu tiên #2: Dùng **ảnh thật NASA/ESA đã xóa nền** (PNG nền trong, `method: "b"`, `origin: real_cutout`).\n'
        '- Nhãn/khung chỉ dùng `callouts` và `brackets` v5.9 (HTML/CSS thuần, 0 `<svg>`).\n'
        '- Khi ảnh AI vượt trần `asset=2` (`qa/asset_fallback.json`): **CẤM rơi về nền đen + hình vẽ SVG/vòng tròn trống** — bắt buộc chuyển sang **ảnh thật PD/CC/Wikimedia** (tư liệu thật) hoặc **ảnh thật NASA/ESA xóa nền**.'
    )


# ---------- phiên (bảng 4.3) ----------
# (nhãn, hàm → chữ | ('img', [(đường dẫn, token)]), ưu tiên 1 = giữ nhất)
def S(ep, a):
    chs = parse_chapters(a.chapter) if a.chapter else []
    ch = '+'.join(chs)
    playbook = ('Sổ tay đạo diễn (craft-playbook H)', lambda: read(ep, 'docs/craft-playbook.md', 'H. Sổ tay đạo diễn'), 1)
    no_svg_rule = ('Luật cứng CẤM SVG & thứ tự tạo PNG (từ E011+)', lambda: no_svg_guidance(ep), 1)
    adds = [(f'Thêm: {x}', (lambda x=x: read(ep, x, cap=40000)), 2) for x in a.add]
    return {
        'loc-de': adds + [('Đã làm (docs/kho.md)', lambda: read(ep, 'docs/kho.md', cap=8000), 3),
                          ('La bàn đề tài (mục xếp hạng)', lambda: read(ep, 'docs/topic-compass.md', cap=12000), 4)],
        'dong-goi': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('Trạng thái', lambda: status_summary(ep), 3),
                            ('Brief', lambda: read(ep, '@brief.md'), 1),
                            ('Tư liệu (footage.yaml tóm tắt)', lambda: footage_summary(ep), 2),
                            ('Luật tiêu đề/thumbnail (2.1 + 2.3 + 3.8 E008)', lambda: title_thumb_rules_core(), 3)],
        'brief': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('raw.md tóm tắt', lambda: raw_summary(ep), 1),
                         ('Danh sách nghi gộp (Neon + GPT)', lambda: read(ep, '@qa/facts_nghi.md'), 1),
                         ('brief.md hiện tại', lambda: read(ep, '@brief.md'), 2), ('facts.md hiện tại', lambda: read(ep, '@facts.md'), 2)],
        'viet-kich-ban': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('Lời hứa', lambda: read(ep, '@promise.md'), 1), ('Brief', lambda: read(ep, '@brief.md'), 1),
                                 ('facts.md', lambda: read(ep, '@facts.md'), 1), playbook,
                                 ('Sổ tay A (kịch bản)', lambda: read(ep, 'docs/craft-playbook.md', 'A. Kịch bản', cap=60000), 2),
                                 ('Tư liệu tóm tắt', lambda: footage_summary(ep), 2), ('Tiếng gốc', lambda: read(ep, '@oton.yaml'), 2)],
        'sua-kich-ban': adds + [('Máy A.9', lambda: read(ep, '@qa/script_check.md', cap=8000), 1),
                                ('Phiếu Neon High (dòng lỗi)', lambda: error_lines(last(ep, 'qa/qc-script_v*.md')), 1),
                                ('Bản đồ rủi ro retention', lambda: retention_map(last(ep, 'qa/qc-script_v*.md')), 2),
                                ('Kịch bản', lambda: read(ep, '@script.de.md'), 1), ('facts.md', lambda: read(ep, '@facts.md'), 2)],
        'bang-phu': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('Kịch bản', lambda: read(ep, '@script.de.md'), 1),
                            ('Danh mục cảnh tóm tắt theo nguồn', lambda: shots_summary(ep), 1),
                            ('Tư liệu tóm tắt', lambda: footage_summary(ep), 2), ('Ứng viên hình mở', lambda: read(ep, '@hook.yaml'), 2),
                            ('Bảng phủ hiện tại', lambda: read(ep, '@coverage.md'), 2),
                            ('Thực thể (facts.md)', lambda: read(ep, '@facts.md', 'Thực thể'), 2)],
        'ke-hoach-chuong': adds + [no_svg_rule, (f'Kịch bản {ch} + mốc giọng', lambda: _join_ch(script_chapter, ep, chs), 1),
                                   (f'Ý đồ hình {ch}', lambda: _join_ch(chapter_intent, ep, chs), 1), playbook,
                                   (f'Tờ ứng viên {ch} (chỉ mục)', lambda: '\n\n'.join(read(ep, f'@qa/candidates/{c}/index.md') for c in chs if read(ep, f'@qa/candidates/{c}/index.md')), 1),
                                   (f'Lỗi lint mang nghĩa {ch}', lambda: _join_ch(lint_lines, ep, chs), 2),
                                   (f'Cảnh hiện có {ch} (edl theo chương)', lambda: _join_ch(edl_chapter, ep, chs), 3),
                                   (f'Trang tờ ứng viên {ch}', lambda: ('img', _join_cand_pages(ep, chs)), 1)],
        'minh-hoa': adds + [no_svg_rule, (f'Đoạn minh họa {ch} + dữ kiện', lambda: _join_ch(illus_rows, ep, chs), 1),
                            ('Ảnh/asset đã khai (images.yaml)', lambda: read(ep, '@images.yaml'), 2),
                            ('Luật sa bàn (sổ tay B.5)', lambda: read(ep, 'docs/craft-playbook.md', 'B. Hình và âm thanh', cap=30000), 2),
                            (f'Kịch bản {ch} + mốc giọng', lambda: _join_ch(script_chapter, ep, chs), 2)],
        'sua-noi-dung': adds + [no_svg_rule, (f'GPT soi ảnh ghép {ch} (dòng cần sửa)', lambda: _join_ch(sheet_rows, ep, chs), 1),
                                (f'Phiếu chương {ch} (dòng lỗi)', lambda: '\n\n'.join(error_lines(last(ep, f'qa/qc-chapter_{c}_v*.md'), c) for c in chs if error_lines(last(ep, f'qa/qc-chapter_{c}_v*.md'), c)), 1),
                                ('Tờ thay thế (chỉ mục)', lambda: read(ep, '@qa/candidates/thay/index.md'), 1),
                                (f'Cảnh {ch} (edl theo chương)', lambda: _join_ch(edl_chapter, ep, chs), 2),
                                ('Trang tờ thay thế', lambda: ('img', cand_pages(ep, 'thay')), 1)],
        'thumbnail': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('Tờ mẫu tao-thumbnail', lambda: read(ep, '@goi-dang/thumb-phieu.md', cap=12000), 1),
                             ('Máy kiểm metadata', lambda: read(ep, '@qa/meta_check.md', cap=6000), 1), ('Lời hứa', lambda: read(ep, '@promise.md'), 1),
                             ('metadata.md hiện tại', lambda: read(ep, '@goi-dang/metadata.md', cap=12000), 2),
                             ('Khung nguồn ứng viên', lambda: ('img', images_of(sorted((ep / 'goi-dang' / 'thumb-nhap').glob('*.jpg'))[:6])), 2)],
        'chot': adds + [('Đề đã duyệt', lambda: ep_head(ep), 1), ('Trạng thái cổng', lambda: status_summary(ep), 1),
                        ('Bản cuối Neon High (dòng lỗi)', lambda: error_lines(last(ep, 'qa/qc-final_v*.md')), 1),
                        ('So kênh mẫu (dòng lỗi)', lambda: error_lines(last(ep, 'qa/vs-reference_v*.md')), 2),
                        ('Điều 9 (phần máy điền)', lambda: read(ep, '@qa/dieu9.md'), 1),
                        ('Ảnh xem trước + khung', lambda: ('img', images_of([ep / 'goi-dang' / 'preview.png']
                                                                           + sorted((ep / 'qa' / 'preview').glob('*.jpg'))[:8])), 1)],
    }


NEED_CH = {'ke-hoach-chuong', 'minh-hoa', 'sua-noi-dung'}


def build(ep, a):
    sess = S(ep, a)
    if a.session not in sess:
        sys.exit(f'phiên "{a.session}" không có ({", ".join(sess)})')
    if a.session in NEED_CH and not a.chapter:
        sys.exit(f'phiên {a.session} cần --chapter chNN')
    parts = []
    for label, fn, pri in sess[a.session]:
        v = fn()
        if isinstance(v, tuple) and v and v[0] == 'img':
            parts.append({'label': label, 'pri': pri, 'imgs': v[1], 'text': '', 'tokens': sum(t for _, t in v[1])})
        elif v:
            parts.append({'label': label, 'pri': pri, 'text': v, 'imgs': [], 'tokens': tok(v)})
        else:
            parts.append({'label': label, 'pri': pri, 'text': '', 'imgs': [], 'tokens': 0, 'missing': True})
    return parts


def fit(parts, budget):
    """Bỏ phần ưu tiên thấp (3 → 2), rồi cắt chữ phần lớn nhất; ảnh không cắt (chia phần ở split_images)."""
    dropped = []
    total = lambda: sum(p['tokens'] for p in parts)  # noqa: E731
    for pri in (4, 3, 2):
        for p in sorted([p for p in parts if p['pri'] == pri and p['text']], key=lambda p: -p['tokens']):
            if total() <= budget:
                break
            dropped.append(f"{p['label']} (~{p['tokens']:,})")
            p.update(text='', tokens=0, dropped=True)
    while total() > budget:
        big = max((p for p in parts if p['text']), key=lambda p: p['tokens'], default=None)
        img = sum(p['tokens'] for p in parts if p['imgs'])
        if not big or big['tokens'] < 2000 or img > budget:
            break
        keep = max(1000, int((big['tokens'] - (total() - budget)) * CPT))
        big['text'] = big['text'][:keep] + '\n… (cắt cho vừa gói)'
        big['tokens'] = tok(big['text'])
        dropped.append(f"cắt {big['label']}")
    return dropped


def write(ep, a, parts, dropped, part_no=0, n_parts=1):
    ch_tag = a.chapter.replace(',', '-') if a.chapter else ''
    name = a.session + (f'_{ch_tag}' if ch_tag else '') + (f'_p{part_no}' if n_parts > 1 else '')
    out_dir = (ep / 'qa' / 'packs') if ep else (rz.ROOT / 'research' / 'runs' / 'packs')
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f'{name}.md'
    total = sum(p['tokens'] for p in parts)
    spec = roles.session_spec(a.session)
    who = 'Opus' if spec['model'] == rz.CFG['models']['claude_opus'] else spec['model']
    L = [f"# Gói phiên {who}: {a.session}{' ' + a.chapter if a.chapter else ''}{f' (phần {part_no}/{n_parts})' if n_parts > 1 else ''}"
         f"{' · ' + rz.code_of(ep) if ep else ''}",
         f"Model {spec['model']}, mức **{spec['effort']}** ({spec['source']}). Ước **{total:,} token** / trần {MAX:,}.",
         f"Luật cứng chống nổ ngữ cảnh (v5.3): tối đa **{MAX_TURNS} lượt/phiên** (1 chương hoặc tối đa {MAX_CH} chương/phiên); cấm gom 8-10 chương hay toàn bộ ảnh ghép vào 1 phiên dài. Lỗi cơ học (plan_lint, căn đáy ≥ 180 px, YAML/JSON): chạy `plan_lint.py --auto-fix` trước, còn sót mới gọi `gemini-4-neon-medium`, cấm gọi Opus.",
         'Không mở edl.json cả tập, qa/gates.jsonl, log.md, phiếu chấm nguyên file (4.3, 4.5); cần thêm thì xin người chạy máy trích.', '',
         '| Phần | Ước token | Ghi chú |', '|---|---|---|']
    L += [f"| {p['label']} | {p['tokens']:,} | {'bỏ (ưu tiên thấp)' if p.get('dropped') else 'chưa có' if p.get('missing') else ''} |"
          for p in parts]
    if dropped:
        L.append(f"\nĐã bỏ/cắt để vừa trần: {'; '.join(dropped)}")
    for p in parts:
        if p['text']:
            L += ['', f"## {p['label']}", p['text']]
        if p['imgs']:
            L += ['', f"## {p['label']} (đọc từng ảnh bằng công cụ đọc ảnh)"] + [f'- `{x}` (~{t:,} token)' for x, t in p['imgs']]
    out.write_text('\n'.join(L) + '\n', encoding='utf-8')
    return out, total


def split_images(parts, budget):
    """Phiên chương có ảnh quá trần: chia trang ảnh thành nhiều phần, mỗi phần giữ toàn bộ chữ (phiên giữ mở, nạp lần lượt)."""
    text = sum(p['tokens'] for p in parts if not p['imgs'])
    imgs = [x for p in parts if p['imgs'] for x in p['imgs']]
    room = budget - text
    if room <= 0 or not imgs:
        return [parts]
    chunks, cur, s = [], [], 0
    for x in imgs:
        if cur and s + x[1] > room:
            chunks.append(cur)
            cur, s = [], 0
        cur.append(x)
        s += x[1]
    chunks.append(cur)
    out = []
    for k, ch in enumerate(chunks):
        ps = []
        for p in parts:
            if p['imgs']:
                ps.append({**p, 'imgs': ch, 'tokens': sum(t for _, t in ch)})
            else:
                ps.append(p if k == 0 else {**p, 'text': '(như phần 1)' if p['text'] else '', 'tokens': 4 if p['text'] else 0})
        out.append(ps)
    return out


def check_coverage_floor_before_edl(ep: Path, session: str) -> str:
    """Space Studio Core v1.2.0: tiền kiểm sàn tư liệu thật tại coverage TRƯỚC KHI cho Opus mở phiên EDL (`ke-hoach-chuong`).
    Trả '' nếu đạt hoặc không áp dụng; ngược lại trả thông báo chặn rõ sàn khả thi & chương thiếu tư liệu."""
    if session != 'ke-hoach-chuong' or ep is None:
        return ''
    if not (rz.CFG.get('loop_guards') or {}).get('coverage_floor_precheck', True) or not rz.v3(ep):
        return ''
    cf_path = ep / 'qa' / 'coverage_floor.json'
    cf = rz.load_json(cf_path, None) if cf_path.exists() else None
    if cf is None and (ep / 'coverage.md').exists() and rz.script_path(ep).exists():
        import coverage  # noqa: PLC0415
        ss = coverage.segs(ep)
        rows = coverage.parse_table(ep)
        if ss and rows:
            cf = coverage.real_footage_audit(ep, ss, rows)
    if not isinstance(cf, dict):
        return ''
    F = rz.floors(ep)
    tot = float(cf.get('total_ratio', 1.0))
    f6 = float(cf.get('first6_ratio', 1.0))
    mw = float(cf.get('min_window_ratio', 1.0))
    still_bad = (tot + 1e-9 < F['video_min_total']) or (f6 + 1e-9 < F['video_min_first6']) or (mw + 1e-9 < F['video_min_window'])
    if not still_bad:
        return ''
    short = ', '.join(f"{c['ch']} ({c['ratio']:.0%})" for c in (cf.get('short_chapters') or [])) or 'không rõ'
    ach = cf.get('achievable') or {}
    cmd = cf.get('recommended_cmd') or f'status.py floor {rz.code_of(ep)} --total ... --reason "Sếp quyết ..."'
    return (f'CHẶN TRƯỚC EDL (v1.2.0): tiền kiểm sàn tư liệu thật tại coverage chưa đạt '
            f'(thực tế {tot:.0%}/{f6:.0%}/{mw:.0%} < sàn {F["video_min_total"]:.0%}/{F["video_min_first6"]:.0%}/{F["video_min_window"]:.0%}). '
            f'Chương thiếu tư liệu: {short}. '
            f'Sàn khả thi: {ach.get("total", tot):.0%}/{ach.get("first6", f6):.0%}/{ach.get("window", mw):.0%}. '
            f'Bổ sung tư liệu hoặc xin Sếp duyệt sàn 1 lần duy nhất trước khi mở EDL: {cmd}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode', nargs='?')
    ap.add_argument('--session', default='')
    ap.add_argument('--chapter', default='')
    ap.add_argument('--add', action='append', default=[], help='file chữ thêm vào gói (đường dẫn repo, hoặc @đường dẫn trong tập)')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--no-log', action='store_true', help='không ghi dòng log.md (chạy khô)')
    ap.add_argument('--allow-small', action='store_true', help='cho phép mở phiên sua-noi-dung lẻ 1 chương có ≤ 3 cảnh lỗi (chỉ khi là chương lỗi cuối)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode) if a.episode else None
    if ep:
        rz.guard(ep)
    if a.list:
        for k, v in S(ep or rz.ROOT, a).items():
            sp = roles.session_spec(k)
            print(f"{k:<16} {sp['model']:<22} {sp['effort']:<7} " + '; '.join(x[0] for x in v))
        return
    if not a.session:
        sys.exit('cần --session (xem --list)')
    if a.session != 'loc-de' and not ep:
        sys.exit(f'phiên {a.session} cần mã tập')
    chs = parse_chapters(a.chapter) if a.chapter else []
    if ep:
        floor_err = check_coverage_floor_before_edl(ep, a.session)
        if floor_err:
            sys.exit(floor_err)
        small_err = check_small_error_batch(ep, a.session, chs, allow_small=a.allow_small)
        if small_err:
            sys.exit(small_err)
    parts = build(ep or rz.ROOT, a)
    raw_tokens = sum(p['tokens'] for p in parts)
    if ep and len(chs) == 2:
        split, why = check_batch_guardrails(ep, a.session, chs, raw_tokens)
        if split:
            print(f'TỰ ĐỘNG TÁCH 2 → 1 chương/phiên (V1 v5.4): {why}')
            all_res = []
            for c in chs:
                sub_a = argparse.Namespace(**{**vars(a), 'chapter': c})
                sub_parts = build(ep, sub_a)
                sub_dropped = fit(sub_parts, MAX)
                sub_groups = split_images(sub_parts, MAX) if sum(p['tokens'] for p in sub_parts) > MAX else [sub_parts]
                sub_res = [write(ep, sub_a, g, sub_dropped, k + 1, len(sub_groups)) for k, g in enumerate(sub_groups)]
                all_res.extend(sub_res)
            over = [str(o) for o, t in all_res if t > MAX]
            for o, t in all_res:
                print(f'{o} (~{t:,} token)')
            if not a.no_log:
                rz.log(ep, f'pack {a.session} {a.chapter} → tách 1 chương/phiên ({why}): {len(all_res)} gói, ~{sum(t for _, t in all_res):,} token')
            if over:
                sys.exit(f'quá trần {MAX:,} token sau khi bỏ/cắt: {", ".join(over)}')
            return
    dropped = fit(parts, MAX)
    groups = split_images(parts, MAX) if sum(p['tokens'] for p in parts) > MAX else [parts]
    res = [write(ep, a, g, dropped, k + 1, len(groups)) for k, g in enumerate(groups)]
    over = [str(o) for o, t in res if t > MAX]
    for o, t in res:
        print(f'{o} (~{t:,} token)')
    if ep and not a.no_log:
        rz.log(ep, f"pack {a.session}{' ' + a.chapter if a.chapter else ''}: {len(res)} gói, ~{sum(t for _, t in res):,} token")
    if over:
        sys.exit(f'quá trần {MAX:,} token sau khi bỏ/cắt: {", ".join(over)}')


if __name__ == '__main__':
    main()
