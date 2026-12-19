"""Bản dịch tiếng Việt của tập, đi cùng gói đăng trong kho (Sếp chốt 2026-12-07, mọi tập).

  .venv/bin/python core/scripts/ban_dich.py E011            # máy lập goi-dang/ban-dich-vi.md: đủ chữ tiếng Đức, dòng VI để trống
  .venv/bin/python core/scripts/ban_dich.py E011 --translate # lập khung + gọi Gemini 4 Neon Low ("Neon Light", v5.4) dịch tự động + kiểm
  .venv/bin/python core/scripts/ban_dich.py E011 --check    # đủ dòng VI và tiếng Đức đúng bản hiện tại (deliver.py kiểm y vậy)

Từ E011+ (luật v5.4, Sếp chốt 2026-12-13): chuyển khâu dịch goi-dang/ban-dich-vi.md (chỉ lưu Drive cho Sếp đọc, không vào video)
sang Gemini 4 Neon Low ("Neon Light": gemini-4-neon-low) qua `gemini_run.py --role ban-dich <mã>` hoặc `ban_dich.py <mã> --translate`.
Lập lại sau khi file gốc đổi thì giữ bản dịch của những câu không đổi. Không sửa file gốc tiếng Đức.
Trên kho: `<Tiêu đề chính> - ban dich tieng Viet.md` (deliver.py <mã>; tập đã vào kho: deliver.py dich <mã>).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import rz

REL = Path('goi-dang') / 'ban-dich-vi.md'
SUFFIX = ' - ban dich tieng Viet.md'


def lang_tag() -> str:
    return str((rz.CFG.get('ban_dich') or {}).get('lang_tag') or rz.lang().upper())


def desc_heading() -> str:
    return str((rz.CFG.get('ban_dich') or {}).get('desc_heading')
               or (rz.CFG.get('meta') or {}).get('desc_heading') or 'Beschreibung')


def pair_re() -> re.Pattern:
    return re.compile(rf'^- {re.escape(lang_tag())}: (.*)\n  - VI:[ \t]*(.*)$', re.M)


PAIR = pair_re()


def _block(md, head):
    m = re.search(rf'^## {head}[^\n]*\n+```[^\n]*\n(.*?)^```', md, re.M | re.S)
    return [l.strip() for l in m.group(1).splitlines() if l.strip()] if m else []


def _thumbs(ep):
    """[(nhãn, chữ trên ảnh)]: phương án đã trình (qa/thumb_choice.json), tập cũ lấy từ goi-dang/thumb/spec-*.json."""
    offer = rz.load_json(ep / 'qa' / 'thumb_choice.json', {}).get('offer') or {}
    out = [(f'PA{k}', re.sub(r'[„“]', '', re.sub(r'\s*\([^()]*\)\s*$', '', offer[k].get('chu_tren_anh', '')))) for k in sorted(offer)]
    if out:
        return out
    for i, p in enumerate(sorted((ep / 'goi-dang' / 'thumb').glob('spec-*.json')), 1):
        spec = rz.load_json(p, {})
        words = []

        def walk(x, key=''):
            if isinstance(x, dict):
                for k, v in x.items():
                    walk(v, k)
            elif isinstance(x, list):
                for v in x:
                    walk(v, key)
            elif isinstance(x, str) and key in ('text', 'lines', 'words', 'sub', 'title', 'kicker', 'label'):
                words.append(x)

        walk(spec)
        out.append((f'PA{i}', ' / '.join(words)))
    return out


def _screen_texts(plan):
    """Chữ hiện trên hình khai trong edl.json: thẻ hook HeroCard, thẻ, chú thích hình, callouts v5.9, chữ trên sa bàn/minh họa, nhãn cũ (E001)."""
    cards = [' · '.join(str(c[k]) for k in ('text', 'sub') if c.get(k)) for c in plan.get('cards', [])]
    heroes, caps, callouts, graph, labels = [], [], [], [], []
    for s in plan.get('scenes', []):
        h = s.get('hero')
        if isinstance(h, dict):
            heroes.append(' · '.join(str(h[k]) for k in ('kicker', 'head', 'sub') if h.get(k)))
        caps.append(s.get('caption'))
        for co in list(s.get('callouts') or []) + list((s.get('illus') or {}).get('callouts') or []):
            if isinstance(co, dict):
                callouts.append(' · '.join(str(co[k]) for k in ('text', 'sub') if co.get(k)))
        graph += [i.get('text') for i in (s.get('illus') or {}).get('items', [])]
        graph += [i.get('label') for i in (s.get('sabaan') or {}).get('items', [])]
        labels.append({'ki': 'KI-Illustration', 'symbolbild': 'Symbolbild'}.get(s.get('label'), s.get('label')))
    uniq = lambda xs: list(dict.fromkeys(str(x).strip() for x in xs if x and str(x).strip()))
    # thẻ thông tin + thanh dòng thời gian chương (Sếp chốt 2026-12-07, từ E006): bản dịch có thêm phần dịch các thẻ
    info = [(s.get('infocard') or {}).get('text') for s in plan.get('scenes', []) if isinstance(s.get('infocard'), dict)]
    bars = [' → '.join(str(b.get(k) or '') for k in ('left', 'right')) for b in (plan.get('chapter_bars') or {}).values() if isinstance(b, dict)]
    return [('Thẻ hook / Cấp 1 (HeroCard)', uniq(heroes)), ('Thẻ trên hình', uniq(cards)),
            ('Thẻ thông tin (nhân vật / mốc / tàu-thiết bị)', uniq(info)),
            ('Thanh dòng thời gian chương', uniq(bars)), ('Chú thích hình', uniq(caps)),
            ('Chú thích kỹ thuật (Callouts v5.9)', uniq(callouts)), ('Chữ trên sa bàn / đồ họa', uniq(graph)),
            ('Nhãn trên hình', uniq(labels))]


def sections(ep):
    """[(tiêu đề mục, [câu tiếng Đức])] lấy từ hồ sơ tập."""
    md = (ep / 'goi-dang' / 'metadata.md').read_text(encoding='utf-8')
    m = re.search(r'^\|\s*1\s*\|\s*([^|]+?)\s*\|', md, re.M)
    if not m:
        sys.exit('metadata.md thiếu tiêu đề số 1')
    out = [('## 1. Tiêu đề video', [m.group(1)]), ('## 2. Chữ trên thumbnail', [])]
    out += [(f'### {k}', [t]) for k, t in _thumbs(ep)]
    d_head = desc_heading()
    desc_lines = _block(md, d_head) or (_block(md, 'Description') if d_head == 'Beschreibung' else _block(md, 'Beschreibung'))
    out += [('## 3. Mô tả video và tag', []), ('### Mô tả (cả danh sách chương)', desc_lines),
            ('### Tag', _block(md, 'Tags')), ('### Từ khóa chính', [' · '.join(_block(md, 'Keywords'))])]
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    oton = rz.load_yaml(ep / 'oton.yaml')
    times = [l.split(' ', 1) for l in (ep / 'goi-dang' / 'chapters.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    stamp = {t.strip(): s for s, t in times}
    out.append(('## 4. Lời đọc theo chương (kèm tiếng gốc trong video)', []))
    for ch in sc['chapters']:
        title = ch['title'] or (times[0][1] if times else 'Prolog')
        at = stamp.get(title.strip()) or ('0:00' if ch['num'] == 0 else (times[ch['num']][0] if len(times) == len(sc['chapters']) and ch['num'] < len(times) else ''))
        if not at:
            sys.exit(f'chapters.txt không có mốc cho chương "{title}"')
        items = [f'[Tên chương] {title}'] if ch['title'] else []
        for it in ch['items']:
            if it['type'] == 'seg':
                items.append(rz.seg_text(it))
            elif it['type'] == 'oton':
                o = oton[it['id']]
                items.append(f"[Tiếng gốc, phụ đề] {o['sub']} ({o.get('who', '')})")
        out.append((f'### {at} · {title}', items))
    out.append(('## 5. Chữ trên hình', []))
    out += [(f'### {h}', xs) for h, xs in _screen_texts(rz.load_json(ep / 'edl.json', {})) if xs]
    return [(h, [' '.join(str(x).split()) for x in xs if str(x).strip()]) for h, xs in out]


def render(ep, old=''):
    tag = lang_tag()
    pre = pair_re()
    done = {src: vi for src, vi in pre.findall(old) if vi.strip()}
    secs = sections(ep)
    out = [f'# {rz.code_of(ep)} · Bản dịch tiếng Việt', '', f'Mỗi mục: câu gốc ({tag}), ngay dưới là bản dịch (VI).']
    for head, items in secs:
        if head == '### Từ khóa chính' and not items:  # tập cũ chưa có mục Keywords
            continue
        out += ['', head] + ([''] if items else [])
        out += [f'- {tag}: {src}\n  - VI: {done.get(src, "")}'.rstrip() for src in items]
    return '\n'.join(out) + '\n'


def translator_model(ep=None) -> str:
    """Model dịch ban-dich-vi.md (v5.4, Sếp chốt 2026-12-13, từ E011+): Gemini 4 Neon Low ("Neon Light")."""
    v54 = rz.CFG.get('v54') or {}
    return str(v54.get('ban_dich_model') or rz.CFG['models']['gemini_low'])


def merge_translation(ep, translated_text: str, path=None) -> list[str]:
    """Ghép các cặp DE/VI từ bản dịch của Gemini 4 Neon Low vào goi-dang/ban-dich-vi.md mà không bao giờ đổi chữ tiếng Đức gốc."""
    ep = Path(ep)
    p = Path(path or ep / REL)
    old = p.read_text(encoding='utf-8') if p.exists() else ''
    # ưu tiên bản dịch mới cho các câu mới có VI, giữ nguyên câu đã dịch trước đó nếu bản mới bỏ trống
    combined = old + '\n' + (translated_text or '')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render(ep, combined), encoding='utf-8')
    return problems(ep, p)


def problems(ep, path=None):
    """[] khi file dịch đủ và khớp nguyên bản hiện tại."""
    p = Path(path or Path(ep) / REL)
    if not p.exists():
        return [f'thiếu {REL}: ban_dich.py {rz.code_of(Path(ep))} rồi dịch bằng {translator_model(ep)} (--translate hoặc gemini_run.py --role ban-dich)']
    got = pair_re().findall(p.read_text(encoding='utf-8'))
    want = [src for _, items in sections(Path(ep)) for src in items]
    out = []
    if [src for src, _ in got] != want:
        out.append(f'chữ gốc ({lang_tag()}) trong file dịch khác bản hiện tại của tập: chạy lại ban_dich.py (giữ câu không đổi), dịch phần mới')
    empty = sum(1 for _, vi in got if not vi.strip())
    if empty:
        out.append(f'còn {empty} dòng VI trống')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode', help='mã tập hoặc đường dẫn thư mục tập')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--translate', action='store_true', help='lập khung rồi gọi Gemini 4 Neon Low ("Neon Light", v5.4) dịch tự động')
    ap.add_argument('--out', help='ghi/kiểm ở đường dẫn khác (hồ sơ tập nằm ở nhánh khác)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    p = Path(a.out) if a.out else ep / REL
    if a.check:
        bad = problems(ep, p)
        sys.exit('\n'.join(bad)) if bad else print('bản dịch tiếng Việt: ĐẠT')
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render(ep, p.read_text(encoding='utf-8') if p.exists() else ''), encoding='utf-8')
    n_items = sum(len(i) for _, i in sections(ep))
    model = translator_model(ep)
    if a.translate:
        r = subprocess.run([sys.executable, str(rz.CORE / 'scripts' / 'gemini_run.py'), '--role', 'ban-dich', str(ep)],
                           capture_output=False)
        if r.returncode != 0:
            sys.exit(r.returncode)
        bad = problems(ep, p)
        sys.exit('\n'.join(bad)) if bad else print(f'bản dịch tiếng Việt ({model}): ĐẠT')
        return
    print(f'{p}: {n_items} câu; chạy `gemini_run.py --role ban-dich {rz.code_of(ep)}` ({model}, Neon Light) hoặc `--translate` rồi --check')


if __name__ == '__main__':
    main()
