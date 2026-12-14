"""Dọn ngay media bị loại của một tập (luật cứng 13 trong AGENTS.md, Sếp duyệt 2026-12-05), để không tràn ổ.

  .venv/bin/python core/scripts/prune.py E001            # chạy thử: in danh sách sẽ xóa và tổng dung lượng, không xóa gì
  .venv/bin/python core/scripts/prune.py E001 --apply    # xóa thật; ghi từng file vào episodes/<mã>/log.md TRƯỚC khi xóa

Chỉ xóa thứ đã bị loại VÀ đã có bản thay, không còn được kế hoạch hiện tại dùng:
1. `chunk-cu`: đoạn render cũ build/chunks/<cảnh>__<mode>_<băm>.mp4 khi cảnh đó đã có đoạn đúng băm hiện tại
   (bản thay đã render). Đoạn đúng băm hiện tại (cache cảnh đang dùng) không bao giờ bị xóa.
2. `clip-bo`: clip đã cắt build/public/clips/<cảnh>.* của cảnh không còn trong kế hoạch (build/episode.json).
3. `tu-lieu-loai`: tư liệu trong footage.yaml có ô `rejected:` (lý do loại) và không còn ai dùng
   (edl.json, oton.yaml, images.yaml refs). Dòng trong footage.yaml GIỮ NGUYÊN, máy ghi thêm `deleted:` để không tải lại.
4. `anh-ai-loai`: ảnh AI trong images.yaml có ô `rejected:` và không còn trong edl.json. Dòng giữ, ghi `deleted:`.
   Sổ lỗi 87: file khớp ĐÚNG tên (ô `file` hoặc media/img/<mã>.<đuôi>), không theo tiền tố; trước khi xóa kiểm
   file không còn được edl.json hay mục chưa loại trong images.yaml tham chiếu.
5. `giong-thua`: voice/<đoạn>.mp3 của đoạn không còn trong script.de.md. Chỉ khi cổng giọng ĐẠT ở bản hiện tại.
7. `thumb-nhap` (MrBeast chốt 2026-12-06, title-thumbnail-rules v4.9): ảnh nháp thumbnail trong goi-dang/thumb-nhap/ có ô
   `rejected:` trong goi-dang/thumb-nhap/nhap.yaml (khóa = tên file; ô `nguon:` = ảnh nền/id footage/link mẫu/prompt+model),
   chỉ khi bộ thumbnail chốt ở goi-dang/thumb/ đã qua đủ cổng (thumbnail, thumbnail-gpt, thumbnail-vidiq hoặc cờ chưa chấm
   vidIQ). Tờ kiểm <tên>-check.jpg đi cùng bị xóa theo. Dòng nhap.yaml GIỮ, máy ghi `deleted:`. Nháp chưa khai chỉ liệt kê.
   Ảnh thumbnail mẫu tải về episodes/<mã>/research/thumb-mau/ (ảnh kênh khác, đã ghi thư viện mẫu) xóa cùng lúc.
   Luật v5.4 (Sếp chốt 2026-12-06, tập từ config thumb_choice.from; thay v5.0): không chờ Sếp chọn. Điều kiện đủ để dọn
   nháp và ảnh mẫu là đã thumb-offer đúng 2 phương án đạt cổng (sigs.thumb_offer_ready: Carbon, GPT ĐẠT, điểm vidIQ trong
   tên); chưa trình thì không xóa gì của mục 7. 2 bản đã trình ở goi-dang/thumb/ không bao giờ bị xóa, trừ khi Sếp có ghi
   pick (status.py thumb-choice, không bắt buộc): khi đó xóa thêm `thumb-khong-chon` = phương án không được chọn (ghi log.md
   trước: tên file, nguồn ảnh nền, lý do), ghi `deleted:` vào qa/thumb_choice.json. Bản Sếp chọn không bao giờ bị xóa.
6. `ban-sao-cham`: bản sao hình/tiếng gửi người chấm trong qa/runs/ (kết quả chấm đã ghi ở qa/ và gates.jsonl;
   bản gốc vẫn còn). File chữ trong qa/runs giữ nguyên. Đang có lượt chấm chạy (khóa rz.review_lock ở qa/.cham-dang-chay/,
   sổ lỗi 77) thì bỏ qua cả mục này, in cảnh báo, không lỗi.

Không bao giờ đụng: cache cảnh đang dùng, qa/chapters (bản đang chấm), build/audio, media/raw đang dùng hoặc chưa có
ô `rejected`, thư viện nhạc chung, file của tập khác, thứ ngoài thư mục tập. Tư liệu tải về nhưng chưa khai trong
footage.yaml chỉ được liệt kê để Opus quyết (khai rồi đánh `rejected` thì lần sau mới xóa).
Luật xóa 12 giờ sau giao kho (`deliver.py --purge-due`) giữ nguyên.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import rz
import sigs

MEDIA = {'.mp4', '.mov', '.webm', '.mp3', '.wav', '.m4a', '.png', '.jpg', '.jpeg', '.webp', '.f32'}


def size(p: Path) -> int:
    return p.stat().st_size if p.exists() else 0


def used_ids(ep: Path) -> set:
    """Mọi mã nguồn (F01, I03, A02, ai01...) còn được edl.json, oton.yaml, images.yaml (refs) dùng."""
    txt = (ep / 'edl.json').read_text(encoding='utf-8') if (ep / 'edl.json').exists() else ''
    # sổ lỗi 87: mã asset có gạch nối (ai-bankett-stil, sab-papier-notiz-weich) cũng là mã nguồn, không chỉ F01/I03
    ids = set(re.findall(r'"(?:src|img)"\s*:\s*"([^"]+)"', txt))
    o = rz.load_yaml(ep / 'oton.yaml')
    ids |= set(re.findall(r'\b([AF]\d{2})\b', json.dumps(o, ensure_ascii=False)))
    return ids


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def img_refs(ep: Path, imgs: dict) -> set:
    """Sổ lỗi 87: mọi tên còn tham chiếu tới ảnh trong edl.json (mọi chuỗi) và images.yaml (file, refs của mục
    chưa loại). Trả về tập gồm chuỗi gốc, tên file và stem, để so ĐÚNG tên đầy đủ (không so tiền tố)."""
    raw = list(_strings(rz.load_json(ep / 'edl.json') or {}))
    for v in imgs.values():
        if isinstance(v, dict) and not v.get('rejected'):
            raw += [v.get('file') or ''] + list(v.get('refs') or [])
    out = set()
    for s in raw:
        if s:
            out |= {s, Path(s).name, Path(s).stem}
    return out


def ai_files(ep: Path, k: str, v: dict) -> list:
    """File của một mục images.yaml: ô `file` (nếu có) và media/img/<k>.<đuôi> khớp ĐÚNG stem (sổ lỗi 87:
    glob '<k>*' cũ bắt nhầm ai-bankett-stil khi dọn ai-bankett)."""
    fs = {ep / v['file']} if v.get('file') else set()
    d = ep / 'media' / 'img'
    if d.exists():
        fs |= {p for p in d.iterdir() if p.is_file() and p.stem == k and p.suffix.lower() in MEDIA}
    return sorted(p for p in fs if p.is_file())


def candidates(ep: Path):
    out, notes = [], []
    # 1-2. chunk cũ và clip của cảnh đã bỏ
    epi = rz.load_json(ep / 'build' / 'episode.json')
    if epi:
        import render  # noqa: PLC0415  (chỉ đọc kế hoạch, không render)
        keep = set()
        for mode in ('final', 'draft'):
            plan, _ = render.plan_chunks(ep, epi, mode)
            keep |= {Path(c['out']).name for c in plan}
        have = {p.name for p in (ep / 'build' / 'chunks').glob('*.mp4')}
        cur_ok = {n.split('__')[0] + '__' + n.split('__')[1].split('_')[0] for n in keep & have}
        for p in sorted((ep / 'build' / 'chunks').glob('*.mp4')):
            if p.name in keep:
                continue
            sid, rest = p.name.split('__', 1)
            mode = rest.split('_')[0]
            if f'{sid}__{mode}' in cur_ok:
                out.append(('chunk-cu', p, f'cảnh {sid} đã có đoạn {mode} đúng băm hiện tại'))
            elif sid not in {s['id'] for s in epi['scenes']}:
                out.append(('chunk-cu', p, f'cảnh {sid} không còn trong kế hoạch'))
        scene_ids = {s['id'] for s in epi['scenes']}
        for p in sorted((ep / 'build' / 'public' / 'clips').glob('*')):
            if p.stem not in scene_ids and p.suffix.lower() in MEDIA | {'.json'}:
                out.append(('clip-bo', p, f'cảnh {p.stem} không còn trong kế hoạch'))
    else:
        notes.append('chưa có build/episode.json: bỏ qua chunk và clip')

    used = used_ids(ep)
    # 3. tư liệu bị loại
    foot = rz.load_yaml(ep / 'footage.yaml')
    imgs = rz.load_yaml(ep / 'images.yaml')
    refs = {r for v in imgs.values() if isinstance(v, dict) for r in (v.get('refs') or [])}
    for k, f in foot.items():
        if not isinstance(f, dict) or not f.get('rejected') or f.get('deleted'):
            continue
        p = ep / f.get('file', '')
        if k in used or f.get('file') in refs:
            notes.append(f'{k} có ô rejected nhưng vẫn đang được dùng: KHÔNG xóa, kiểm lại')
            continue
        if p.is_file():
            out.append(('tu-lieu-loai', p, f"{k}: {f['rejected']} | nguồn {f.get('url', '?')}"))
    declared = {Path(f.get('file', '')).name for f in foot.values() if isinstance(f, dict)}
    for p in sorted((ep / 'media' / 'raw').glob('*')):
        if p.is_file() and p.name not in declared:
            notes.append(f'chưa khai trong footage.yaml, không xóa: {p.name} ({size(p) / 1e9:.2f} GB)')
    # 4. ảnh AI bị loại
    live_refs = img_refs(ep, imgs)
    for k, v in imgs.items():
        if not isinstance(v, dict) or not v.get('rejected') or v.get('deleted'):
            continue
        if k in used:
            notes.append(f'{k} có ô rejected nhưng vẫn trong edl: KHÔNG xóa')
            continue
        for p in ai_files(ep, k, v):
            if {p.name, p.stem, str(p.relative_to(ep))} & live_refs:
                notes.append(f'{k}: {p.name} vẫn được edl.json/images.yaml tham chiếu: KHÔNG xóa, kiểm lại')
                continue
            out.append(('anh-ai-loai', p, f"{k}: {v['rejected']}"))
    # 5. giọng thừa
    sp = rz.script_path(ep)
    sc = rz.parse_script(sp.read_text(encoding='utf-8')) if sp.exists() else None
    if sc:
        segs = {it['id'] for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg'}
        extra = [p for p in sorted((ep / 'voice').glob('*.mp3')) if p.stem not in segs]
        if extra:
            ok, why = sigs.state(ep, 'voice')
            if ok:
                out += [('giong-thua', p, f'đoạn {p.stem} không còn trong {sp.name}') for p in extra]
            else:
                notes.append(f'{len(extra)} đoạn giọng thừa, chờ cổng giọng ĐẠT mới xóa ({why})')
    # 6. bản sao gửi người chấm
    live = rz.active_reviews(ep)  # sổ lỗi 77: đang có lượt chấm thì không đụng qa/runs (người chấm đang xem/nghe các bản sao)
    if live:
        notes.append(f"ban-sao-cham: CẢNH BÁO có {len(live)} lượt chấm đang chạy "
                     f"({', '.join(x.get('who', '?') for x in live)}): bỏ qua dọn qa/runs lần này")
    for p in [] if live else sorted((ep / 'qa' / 'runs').glob('*/*')):
        if p.is_file() and p.suffix.lower() in MEDIA:
            out.append(('ban-sao-cham', p, f'bản sao gửi người chấm ({p.parent.name}); bản gốc còn'))
    # 7. nháp thumbnail bị loại (skill tao-thumbnail mục 8)
    tn = ep / 'goi-dang' / 'thumb-nhap'
    drafts = sorted(p for p in tn.glob('*') if p.is_file() and p.suffix.lower() in MEDIA) if tn.exists() else []
    samples = sorted(p for p in (ep / 'research' / 'thumb-mau').glob('*') if p.is_file() and p.suffix.lower() in MEDIA)
    active = sigs.thumb_choice_active(ep)
    tc = sigs.thumb_choice(ep) if active else {}
    picked = set(tc.get('pick') or [])
    offered = {sigs.thumb_base(o['file']) for o in (tc.get('offer') or {}).values()}
    drafts = [p for p in drafts if sigs.thumb_base(p.name) not in offered]  # 2 bản đã trình không bao giờ là nháp
    if drafts or samples or tc.get('offer'):
        done, why = sigs.thumb_offer_ready(ep) if active else sigs.thumbs_done(ep)
        if not done and active:
            notes.append(f'thumb-nhap: chưa xóa nháp, ảnh mẫu hay phương án nào (luật v5.4 cần thumb-offer đủ 2 phương án đạt cổng: {why})')
        elif not done:
            notes.append(f'thumb-nhap: chờ bộ thumbnail chốt qua đủ cổng mới xóa ({why})')
        else:
            meta = rz.load_yaml(tn / 'nhap.yaml') if (tn / 'nhap.yaml').exists() else {}
            for p in drafts:
                base = p.stem[:-6] if p.stem.endswith('-check') else p.stem
                m = meta.get(p.name) or next((v for k, v in meta.items() if Path(k).stem == base), None)
                if not isinstance(m, dict) or not m.get('rejected'):
                    notes.append(f'thumb-nhap: {p.name} chưa có ô rejected trong nhap.yaml, không xóa')
                    continue
                if m.get('deleted'):
                    continue
                out.append(('thumb-nhap', p, f"{p.name}: {m['rejected']} | nguồn {m.get('nguon', '?')}"))
            out += [('thumb-nhap', p, f'{p.name}: ảnh thumbnail mẫu của kênh khác, đã ghi thư viện mẫu | nguồn https://www.youtube.com/watch?v={p.stem}')
                    for p in samples]
            for k, o in (tc.get('offer') or {}).items() if picked else ():  # Sếp có ghi pick: phương án không chọn
                p = ep / 'goi-dang' / 'thumb' / o['file']
                if o['file'] in picked or o.get('deleted') or not p.exists():
                    continue
                out.append(('thumb-khong-chon', p, f"{o['file']}: {o.get('rejected') or 'Sếp không chọn'} | nguồn {o.get('nguon') or 'xem goi-dang/thumb-phieu.md'}"))
                chk = p.with_name(p.stem + '-check' + p.suffix)
                if chk.exists():
                    out.append(('thumb-khong-chon', chk, f'{chk.name}: tờ kiểm của {o["file"]} (Sếp không chọn)'))
    return out, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--apply', action='store_true', help='xóa thật (mặc định chỉ in danh sách)')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    items, notes = candidates(ep)
    for p in items:
        assert ep in p[1].resolve().parents, p  # không bao giờ ra ngoài thư mục tập
    tot = sum(size(p) for _, p, _ in items)
    by = {}
    for kind, p, _ in items:
        n, s = by.get(kind, (0, 0))
        by[kind] = (n + 1, s + size(p))
    print(f"{'XÓA' if a.apply else 'CHẠY THỬ'} {ep.name}: {len(items)} file, {tot / 1e9:.2f} GB")
    for k, (n, s) in by.items():
        print(f'  {k}: {n} file, {s / 1e9:.2f} GB')
    for x in notes:
        print(f'  ghi chú: {x}')
    if not a.apply:
        for kind, p, why in items[:40]:
            print(f'  - [{kind}] {p.relative_to(ep)} ({size(p) / 1e6:.1f} MB): {why}')
        if len(items) > 40:
            print(f'  … và {len(items) - 40} file nữa')
        return
    apply(ep, items)


def apply(ep: Path, items) -> tuple[int, int]:
    """Xóa danh sách đã lọc: ghi log.md TRƯỚC từng file, chỉ trong thư mục tập; đánh deleted: trong footage/images."""
    for _, p, _ in items:
        assert ep in p.resolve().parents, p  # không bao giờ ra ngoài thư mục tập
    runs = (ep / 'qa' / 'runs').resolve()
    if any(runs in p.resolve().parents for _, p, _ in items) and rz.active_reviews(ep):  # lượt chấm bắt đầu sau lúc lập danh sách
        print('prune: CẢNH BÁO có lượt chấm đang chạy: bỏ qua các file trong qa/runs')
        items = [x for x in items if runs not in x[1].resolve().parents]
    # sổ lỗi 87: kiểm lại tham chiếu ngay trước khi xóa (edl.json/images.yaml có thể đổi sau lúc lập danh sách)
    live_refs = img_refs(ep, rz.load_yaml(ep / 'images.yaml'))
    hit = [x for x in items if x[0] == 'anh-ai-loai' and {x[1].name, x[1].stem, str(x[1].relative_to(ep))} & live_refs]
    for _, p, _ in hit:
        print(f'prune: CẢNH BÁO {p.name} vẫn được edl.json/images.yaml tham chiếu: KHÔNG xóa')
    items = [x for x in items if x not in hit]
    tot = sum(size(p) for _, p, _ in items)
    if not items:
        return 0, 0
    today = dt.date.today().isoformat()
    foot = rz.load_yaml(ep / 'footage.yaml')
    imgs = rz.load_yaml(ep / 'images.yaml')
    tmeta_p = ep / 'goi-dang' / 'thumb-nhap' / 'nhap.yaml'
    tmeta = rz.load_yaml(tmeta_p) if tmeta_p.exists() else {}
    tc = sigs.thumb_choice(ep)
    for kind, p, why in items:
        if kind == 'thumb-khong-chon':
            assert tc.get('pick') and p.name not in tc['pick'], p  # không bao giờ xóa bản Sếp chọn, hay khi Sếp chưa chọn
        if kind == 'thumb-nhap':  # nháp/ảnh mẫu: không bao giờ là một trong 2 bản đã trình (goi-dang/thumb/)
            assert sigs.thumb_base(p.name) not in {sigs.thumb_base(o['file']) for o in (tc.get('offer') or {}).values()}, p
            assert (ep / 'goi-dang' / 'thumb').resolve() not in p.resolve().parents, p
        rz.log(ep, f'dọn media bị loại [{kind}] {p.relative_to(ep)} ({size(p) / 1e6:.1f} MB): {why}')
        p.unlink(missing_ok=True)
        if kind == 'tu-lieu-loai':
            k = why.split(':')[0]
            foot[k]['deleted'] = today
        if kind == 'anh-ai-loai':
            k = why.split(':')[0]
            imgs[k]['deleted'] = today
        if kind == 'thumb-nhap' and isinstance(tmeta.get(p.name), dict):
            tmeta[p.name]['deleted'] = today
        if kind == 'thumb-khong-chon':
            for o in (tc.get('offer') or {}).values():
                if o['file'] == p.name:
                    o['deleted'] = today
    if any(k == 'thumb-khong-chon' for k, _, _ in items):
        rz.save_json(ep / 'qa' / 'thumb_choice.json', tc)
    if any(k == 'thumb-nhap' for k, _, _ in items) and tmeta:
        rz.save_yaml(tmeta_p, tmeta)
    if any(k == 'tu-lieu-loai' for k, _, _ in items):
        rz.save_yaml(ep / 'footage.yaml', foot)
    if any(k == 'anh-ai-loai' for k, _, _ in items):
        rz.save_yaml(ep / 'images.yaml', imgs)
    rz.log(ep, f'prune.py: đã dọn {len(items)} file, giải phóng {tot / 1e9:.2f} GB')
    print(f'đã xóa {len(items)} file, giải phóng {tot / 1e9:.2f} GB')
    return len(items), tot


def auto(ep: Path, step: str) -> None:
    """Tự dọn ở cuối bước tu-lieu, giong, dung-tap (luật cứng 13, sổ lỗi 41). Không bao giờ làm hỏng bước chính."""
    try:
        items, notes = candidates(ep)
        for x in notes:
            if 'CẢNH BÁO' in x:  # sổ lỗi 77: lượt chấm đang chạy, đã bỏ qua qa/runs
                print(f'prune (tự động, cuối bước {step}): {x}')
        if items:
            n, tot = apply(ep, items)
            print(f'prune (tự động, cuối bước {step}): {n} file, {tot / 1e9:.2f} GB')
    except Exception as e:  # noqa: BLE001
        print(f'prune (tự động, cuối bước {step}) bỏ qua: {e}')


if __name__ == '__main__':
    sys.exit(main())
