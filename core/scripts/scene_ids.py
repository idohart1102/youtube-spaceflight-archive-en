"""Id cảnh ổn định giữa các lần dựng lại kế hoạch cảnh (sổ lỗi 74, MrBeast giao 2026-12-06; áp từ tập nhận core này).

Lỗi cũ: mỗi lần sinh lại edl.json, cảnh bị đánh số lại theo thứ tự. h0 (băm cảnh của ảnh ghép, contact_sheet.scene_h0) chứa id
và tên clip theo id, nên cả tập mất duyệt (E004: 213/246 cảnh soi lại), GPT bắt lỗi mới ở cảnh đã ĐẠT, chạm trần can_sep.

Cách làm (timeline.py gọi, sau khi tính xong cảnh, trước khi ghi build/):
  cảnh mới được ghép với cảnh của lần dựng trước (build/episode.json + cuts.json + timeline.json cũ) theo 3 bậc:
    1. băm nội dung không chứa id (sig): cùng hình, cùng nguồn + điểm vào, cùng độ dài khung, cùng lời, cùng năm → giữ id cũ;
    2. nguồn + điểm vào (clip) hoặc nguồn (ảnh), duy nhất ở cả hai phía → giữ id cũ (nội dung đổi nên h0 đổi, soi lại,
       lượt trượt đi theo cảnh);
    3. cùng chương, cùng loại, mốc đầu lệch ≤ 1 giây (cảnh sửa tại chỗ) → giữ id cũ.
  Cảnh không ghép được giữ id ghi trong edl.json nếu id đó chưa từng dùng, không thì nhận id mới (tiền tố phổ biến nhất, số kế
  tiếp). Id đã dùng (build cũ, build/scene_ids.json, qa/sheet_ok.json, qa/sheet_rounds.json) không cấp lại cho cảnh khác,
  để cảnh mới không thừa hưởng duyệt hay lượt trượt của cảnh cũ.
  Id đổi thì edl.json được ghi lại với id ổn định (plan_lint, gpt_review đọc edl.json theo id), danh sách đổi in ra màn hình.
Công thức h0 KHÔNG đổi: cảnh không đổi giữ id thì giữ nguyên duyệt trong qa/sheet_ok.json, lượt ở qa/sheet_rounds.json.

Bản đồ id của edl CHÍNH (sổ lỗi 78, E004: timeline chạy trên edl nháp rồi trả edl chính → 15 cảnh nhận id mới, 9 bộ đếm lượt về 0):
  - qa/scene_map.json: bản đã SOI gần nhất (gpt_review sheet ghi sau mỗi lượt soi): 'scenes' = mô tả cảnh của build lúc soi,
    'sig_ids' = {sig: [id đã mang sig đó]} cộng dồn. Ghép id ưu tiên bản này (mỗi bậc: bản đã soi trước, lần dựng chính sau).
  - build/scene_ids.json 'main': mô tả cảnh của lần timeline chạy trên edl chính gần nhất. Chạy nháp (timeline.py --draft hoặc
    --plan <edl nháp>) không ghi 'main', không ghi 'seen', không ghi lại edl.json; lần sau ghép theo 'main', không theo build nháp.
    Nháp chép đè edl.json (không cờ) vẫn không cướp được id của cảnh đã soi, vì bản đã soi được ghép trước.
  - Lượt trượt theo dấu vân tay (sig): gpt_review tính lượt của cảnh = max(lượt của id, lượt của mọi id từng mang cùng sig), nên
    cảnh cùng nội dung đổi id vẫn giữ số lượt; cảnh đổi nội dung giữ id theo nguồn/vị trí (bậc 2-3) thì tính tiếp như cũ.
  - Khôi phục id đã lỡ cấp lại: scene_ids.py restore <mã> <id hiện tại>=<id cũ> ... (ghi edl.json + bản đồ, rồi chạy timeline.py).
  - Cảnh mới thay cảnh cũ cùng vị trí (nội dung đổi thật, id mới): scene_ids.py carry <mã> <id mới>=<id cũ> ... tính tiếp lượt.
"""
import re
from collections import Counter

import rz

FPS = rz.CFG['render']['fps']
NEAR = 1.0  # giây: bậc 3, cảnh sửa tại chỗ


def _rel(x, f0):
    import render  # noqa: PLC0415
    return render.rel(x, f0)


def sig(scene: dict, cut: dict | None, line: str, year) -> str:
    """Băm nội dung cảnh không chứa id (và không chứa tên clip theo id)."""
    s = {k: v for k, v in scene.items() if k not in ('id', 'start', 'end') and not k.startswith('_')}
    if scene.get('kind') == 'clip':
        s.pop('src', None)
    f0 = round(scene['start'] * FPS)
    nf = round(scene['end'] * FPS) - f0
    c = {k: (cut or {}).get(k) for k in ('src', 'in', 'speed')} if cut else None
    return rz.sha(_rel(s, f0), nf, c, year, line)


def foot_key(scene: dict, cut: dict | None, ref):
    if scene.get('kind') == 'clip' and cut:
        return ('clip', cut.get('src'), round(float(cut.get('in') or 0), 2))
    if scene.get('kind') in ('still', 'doc', 'ai') and ref:
        return (scene['kind'], ref)
    return None


def describe(scenes, cuts, ctx):
    """scenes: cảnh dạng episode.json; cuts: {id: cut}; ctx: {id: {'line','year','src'}} → danh sách mô tả để ghép."""
    out = []
    for s in scenes:
        c = cuts.get(s['id'])
        x = ctx.get(s['id']) or {}
        out.append({'id': s['id'], 'ch': s.get('ch'), 'kind': s.get('kind'), 'start': s['start'],
                    'sig': sig(s, c, x.get('line', ''), x.get('year')), 'foot': foot_key(s, c, x.get('src'))})
    return out


def previous(ep):
    """Mô tả cảnh của lần dựng trước, đọc từ build/ cũ (không cần tệp trạng thái riêng)."""
    b = ep / 'build'
    epi = rz.load_json(b / 'episode.json', {}) or {}
    tl = rz.load_json(b / 'timeline.json', {}) or {}
    if not epi.get('scenes') or not tl.get('scenes_ctx'):
        return []
    cuts = {c['id']: c for c in rz.load_json(b / 'cuts.json', []) or []}
    ctx = {c['id']: c for c in tl['scenes_ctx']}
    return describe(epi['scenes'], cuts, ctx)


def reviewed(ep):
    """Bản đã soi gần nhất của edl chính (qa/scene_map.json), {} nếu chưa có."""
    return rz.load_json(ep / 'qa' / 'scene_map.json', {}) or {}


def main_run(ep):
    """Mô tả cảnh của lần timeline chạy trên edl chính gần nhất; tập chưa có sổ thì đọc build/ (như cũ)."""
    st = rz.load_json(ep / 'build' / 'scene_ids.json', {}) or {}
    return st['main'] if st.get('main') is not None else previous(ep)


def used_ids(ep, old) -> set:
    st = rz.load_json(ep / 'build' / 'scene_ids.json', {}) or {}
    out = set(st.get('seen') or []) | {o['id'] for o in old}
    out |= {o['id'] for o in (reviewed(ep).get('scenes') or [])}
    for f in ('sheet_ok.json', 'sheet_rounds.json'):
        out |= set((rz.load_json(ep / 'qa' / f, {}) or {}).keys())
    return out


def match(old, new):
    """Trả {chỉ số cảnh mới: id cũ}. Ghép 1-1, theo bậc 1 → 2 → 3.
    old: danh sách mô tả, hoặc danh sách các bản (ưu tiên theo thứ tự): mỗi bậc thử bản đầu trước (sổ lỗi 78)."""
    bases = old if old and isinstance(old[0], list) else [old]

    def norm(o):  # mô tả đọc lại từ JSON: foot là list → tuple
        return {**o, 'foot': tuple(o['foot']) if o.get('foot') else None}
    bases = [[norm(o) for o in b] for b in bases if b]
    new = [norm(n) for n in new]
    got, taken = {}, set()
    # bậc 1: sig (cảnh trùng sig thì ghép theo thứ tự)
    for base in bases:
        pool = {}
        for o in base:
            pool.setdefault(o['sig'], []).append(o['id'])
        for i, n in enumerate(new):
            if i in got:
                continue
            lst = pool.get(n['sig'])
            while lst:
                oid = lst.pop(0)
                if oid not in taken:
                    got[i] = oid
                    taken.add(oid)
                    break
    # bậc 2: nguồn + điểm vào, duy nhất ở cả hai phía
    nc = Counter(n['foot'] for n in new if n['foot'])
    for base in bases:
        oc = Counter(o['foot'] for o in base if o['foot'])
        by_foot = {o['foot']: o['id'] for o in base if o['foot'] and oc[o['foot']] == 1}
        for i, n in enumerate(new):
            if i in got or not n['foot'] or nc[n['foot']] != 1:
                continue
            oid = by_foot.get(n['foot'])
            if oid and oid not in taken:
                got[i] = oid
                taken.add(oid)
    # bậc 3: cùng chương, cùng loại, mốc đầu gần nhất trong NEAR giây
    for base in bases:
        for i, n in enumerate(new):
            if i in got:
                continue
            cand = [o for o in base if o['id'] not in taken and o['ch'] == n['ch'] and o['kind'] == n['kind']
                    and abs(o['start'] - n['start']) <= NEAR]
            if cand:
                oid = min(cand, key=lambda o: abs(o['start'] - n['start']))['id']
                got[i] = oid
                taken.add(oid)
    return got


def _split(i):
    m = re.match(r'^([A-Za-z_]*)(\d+)$', str(i))
    return (m.group(1), m.group(2)) if m else (None, None)


def assign(old, new, edl_ids, used):
    """Id ổn định cho từng cảnh mới. edl_ids: id ghi trong edl.json (theo thứ tự cảnh)."""
    got = match(old, new)
    ids = [None] * len(new)
    taken = set(got.values())
    for i, oid in got.items():
        ids[i] = oid
    pref = Counter(_split(x)[0] for x in (list(used) + list(edl_ids)) if _split(x)[0] is not None)
    prefix = pref.most_common(1)[0][0] if pref else 's'
    nums = [int(_split(x)[1]) for x in (set(used) | set(edl_ids) | taken) if _split(x)[0] == prefix]
    nxt = max(nums, default=0) + 1
    width = max([3] + [len(_split(x)[1]) for x in edl_ids if _split(x)[0] == prefix])
    for i, eid in enumerate(edl_ids):
        if ids[i] is not None:
            continue
        if eid not in used and eid not in taken and eid not in ids:
            ids[i] = eid
        else:
            ids[i] = f'{prefix}{nxt:0{width}d}'
            nxt += 1
        taken.add(ids[i])
    return ids, got


def describe_new(scenes, cuts):
    cmap = {c['id']: c for c in cuts}
    return describe(scenes, cmap, {s['id']: {'line': s.get('_line', ''), 'year': s.get('_year'), 'src': s.get('_src')}
                                   for s in scenes})


def stabilize(ep, plan, scenes, cuts, keep_raw=False):
    """Đổi id trong scenes/cuts (và plan['scenes']) sang id ổn định. Trả (ids_đổi {cũ_edl: mới}, số giữ, số mới).
    Ghép theo bản đã soi của edl chính trước, rồi lần dựng chính gần nhất (không theo build của lần chạy nháp; sổ lỗi 78)."""
    rev = reviewed(ep).get('scenes') or []
    last = main_run(ep)
    if keep_raw or not (rev or last):
        return {}, 0, len(scenes)
    cmap = {c['id']: c for c in cuts}
    new = describe_new(scenes, cuts)
    edl_ids = [s['id'] for s in scenes]
    ids, got = assign([rev, last], new, edl_ids, used_ids(ep, rev + last))
    ren = {a: b for a, b in zip(edl_ids, ids) if a != b}
    if ren:
        by_old = {s['id']: s for s in plan['scenes']}
        for s, nid in zip(scenes, ids):
            raw = by_old.get(s['id'])
            if s['kind'] == 'clip':
                s['src'] = f'clips/{nid}.mp4'
                if s['id'] in cmap:
                    cmap[s['id']]['id'] = nid
            if raw is not None:
                raw['id'] = nid
            s['id'] = nid
    return ren, len(got), len(scenes) - len(got)


def save_seen(ep, scenes, cuts=None):
    """Ghi id đã dùng và bản đồ id của edl chính ('main'). Chỉ gọi cho lần chạy trên edl chính, không gọi khi nháp."""
    p = ep / 'build' / 'scene_ids.json'
    st = rz.load_json(p, {}) or {}
    st['seen'] = sorted(set(st.get('seen') or []) | {s['id'] for s in scenes})
    if cuts is not None:
        st['main'] = describe_new(scenes, cuts)
    rz.save_json(p, st)


def snapshot(ep):
    """Sau mỗi lượt soi ảnh ghép (gpt_review sheet): ghi bản đã soi của edl chính vào qa/scene_map.json."""
    cur = previous(ep)
    if not cur:
        return
    m = reviewed(ep)
    sig_ids = m.get('sig_ids') or {}
    for o in cur:
        lst = sig_ids.setdefault(o['sig'], [])
        if o['id'] not in lst:
            lst.append(o['id'])
    rz.save_json(ep / 'qa' / 'scene_map.json', {'scenes': cur, 'sig_ids': sig_ids, 'ts': rz.now()})


def carried_rounds(rounds, sig_ids, desc_by_id, sid) -> int:
    """Lượt trượt của cảnh sid theo dấu vân tay: max(lượt của sid, lượt của mọi id từng mang cùng sig). Đổi id không về 0."""
    n = int(rounds.get(sid, 0) or 0)
    d = desc_by_id.get(sid)
    if d:
        n = max([n] + [int(rounds.get(o, 0) or 0) for o in sig_ids.get(d['sig'], []) if o != sid])
    return n


def restore(ep, pairs, dry=False):
    """Đưa cảnh đang mang id hiện tại về id cũ (id bị cấp lại nhầm). pairs: {id hiện tại: id cũ}.
    Ghi edl.json, bản đồ đã soi (qa/scene_map.json) và sổ 'main' để timeline.py lần sau giữ id cũ; không đụng sheet_ok/sheet_rounds."""
    plan = rz.load_json(ep / 'edl.json')
    ids = [s['id'] for s in plan['scenes']]
    errs = [f'{c}: không có trong edl.json' for c in pairs if c not in ids]
    keep = set(ids) - set(pairs)
    errs += [f'{o}: đang là id của cảnh khác trong edl.json' for o in pairs.values() if o in keep]
    if len(set(pairs.values())) != len(pairs):
        errs.append('id cũ bị trùng trong danh sách')
    if errs:
        raise SystemExit('không khôi phục được:\n- ' + '\n- '.join(errs))
    cur = previous(ep)
    bids = {o['id'] for o in cur}
    miss = [c for c in pairs if c not in bids]
    if miss:
        raise SystemExit(f'build/ không có {", ".join(miss)}: chạy timeline.py trên edl chính trước rồi khôi phục')
    if dry:
        return
    for s in plan['scenes']:
        s['id'] = pairs.get(s['id'], s['id'])
    rz.save_json(ep / 'edl.json', plan)
    ren = [{**o, 'id': pairs.get(o['id'], o['id'])} for o in cur]
    m = reviewed(ep)
    sig_ids = m.get('sig_ids') or {}
    for o in ren:
        lst = sig_ids.setdefault(o['sig'], [])
        if o['id'] not in lst:
            lst.insert(0, o['id'])
    rz.save_json(ep / 'qa' / 'scene_map.json', {'scenes': ren, 'sig_ids': sig_ids, 'ts': rz.now(), 'restored': pairs})
    p = ep / 'build' / 'scene_ids.json'
    st = rz.load_json(p, {}) or {}
    st['main'] = ren
    st['seen'] = sorted(set(st.get('seen') or []) | set(pairs.values()) | set(pairs))
    rz.save_json(p, st)
    rz.log(ep, 'scene_ids restore: ' + ', '.join(f'{c}→{o}' for c, o in pairs.items())
           + ' (id cấp lại nhầm sau lần chạy nháp; lượt và duyệt theo id cũ; chạy timeline.py rồi prep_assets, contact_sheet --stale)')


def carry(ep, pairs, dry=False):
    """Cảnh mới thay cảnh cũ ở cùng vị trí (nội dung đổi thật, id mới) tính tiếp lượt của vị trí: lượt[id mới] = max(lượt[id mới],
    lượt[id cũ]). pairs: {id hiện tại: id cũ}. Chỉ tăng, không giảm; id cũ giữ dòng của nó. Trả {id: (trước, sau)}."""
    plan = rz.load_json(ep / 'edl.json')
    ids = {s['id'] for s in plan['scenes']}
    miss = [c for c in pairs if c not in ids]
    if miss:
        raise SystemExit(f'không có trong edl.json: {", ".join(miss)}')
    p = ep / 'qa' / 'sheet_rounds.json'
    rounds = rz.load_json(p, {}) or {}
    out = {}
    for c, o in pairs.items():
        before = int(rounds.get(c, 0) or 0)
        after = max(before, int(rounds.get(o, 0) or 0))
        out[c] = (before, after)
        if after != before:
            rounds[c] = after
    if not dry:
        rz.save_json(p, rounds)
        rz.log(ep, 'scene_ids carry (lượt theo vị trí): ' + ', '.join(f'{c}←{o} {out[c][0]}→{out[c][1]}' for c, o in pairs.items()))
        cap = rz.CFG['caps']['sheet'] + int((rz.status(ep).get('cap_bonus') or {}).get('sheet', 0))
        over = [c for c, (_, n) in out.items() if n >= cap]
        if over:
            print(f'chú ý: {", ".join(over)} đã ở trần {cap} lượt: trượt lượt tới là can_sep')
    return out


def main():
    import argparse  # noqa: PLC0415
    ap = argparse.ArgumentParser(description='Id cảnh ổn định: khôi phục id cấp lại nhầm (sổ lỗi 78)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('restore', help='<mã> <id hiện tại>=<id cũ> ...')
    r.add_argument('episode')
    r.add_argument('pairs', nargs='+')
    r.add_argument('--dry-run', action='store_true')
    c = sub.add_parser('carry', help='<mã> <id hiện tại>=<id cũ cùng vị trí> ...: tính tiếp lượt trượt của vị trí')
    c.add_argument('episode')
    c.add_argument('pairs', nargs='+')
    c.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    pairs = {}
    for x in a.pairs:
        c, _, o = x.partition('=')
        if not c or not o:
            raise SystemExit(f'sai cú pháp {x!r}: cần <id hiện tại>=<id cũ>')
        pairs[c.strip()] = o.strip()
    if a.cmd == 'carry':
        out = carry(ep, pairs, dry=a.dry_run)
        print(('thử: ' if a.dry_run else '') + 'lượt theo vị trí: '
              + ', '.join(f'{c}←{pairs[c]} {b}→{n}' for c, (b, n) in out.items()))
        return
    restore(ep, pairs, dry=a.dry_run)
    print(('thử: ' if a.dry_run else '') + f'khôi phục {len(pairs)} id: ' + ', '.join(f'{c}→{o}' for c, o in pairs.items())
          + ('' if a.dry_run else '\ntiếp: timeline.py <mã> → prep_assets.py <mã> → contact_sheet.py <mã> --stale'))


if __name__ == '__main__':
    main()
