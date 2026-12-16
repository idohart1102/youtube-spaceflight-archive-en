"""Trạng thái tập, trần vòng, ngoại lệ của Opus và chốt cuối (bộ máy bản 4, bước 6c).

  .venv/bin/python core/scripts/status.py list                       # mọi tập: bước, cờ dừng, cổng còn thiếu
  .venv/bin/python core/scripts/status.py show E001                  # chi tiết cổng, số vòng/trần, chi phí
  .venv/bin/python core/scripts/status.py override E001 --gate sheet --reason "..."   # chỉ Opus: ngoại lệ có lý do
  .venv/bin/python core/scripts/status.py override E001 --gate chapter:ch08 --by sep --reason "Sếp quyết ..."  # cổng Neon: chỉ khi Sếp quyết
  .venv/bin/python core/scripts/status.py dieu9 E001                 # tạo qa/dieu9.md (bảng kiểm hiến pháp Điều 9) để Opus điền
  .venv/bin/python core/scripts/status.py vidiq E001 --score 86 --thumb A.jpg            # ghi điểm vidiq_score_thumbnail (từ E006: PA1 ≥ 80, PA2 ≥ 70; E001-E005 ≥ 80); đổi tên A.jpg → A-vidiq86.jpg
  .venv/bin/python core/scripts/status.py vidiq E001 --pending --reason "hết credit vidIQ"  # cờ chưa chấm vidIQ (v4.9 mục 5.6)
  .venv/bin/python core/scripts/status.py thumb-offer E006 --p1 P1.jpg --p2 P2.jpg --bien1 C --bien2 B --why1 "..." --why2 "..."  # trình 2 phương án (v5.4: giao kho cả 2, Sếp chọn khi đăng)
  .venv/bin/python core/scripts/status.py thumb-choice E006 --pick 1 --note "Sếp chọn trên item E006, 2026-12-07"  # không bắt buộc: Sếp có chọn thì ghi lại
  .venv/bin/python core/scripts/status.py signoff E001               # chỉ Opus: kiểm đủ cổng + Điều 9, khóa sha bản cuối → bật cờ giao
  .venv/bin/python core/scripts/status.py resume E001 --reason "Sếp cho chạy tiếp"     # gỡ can_sep sau khi Sếp quyết
  .venv/bin/python core/scripts/status.py metrics E001               # đo thời gian từng bước, lượt, lần dừng, chờ người, TTS, lượt model, tiền
  .venv/bin/python core/scripts/status.py policy E002                # tập đang dừng: mục nào của bảng soạn sẵn áp được
  .venv/bin/python core/scripts/status.py resume E002 --policy chuong-loi-nhe --reason "đã sửa ..."   # áp bảng, không hỏi MrBeast
"""
import argparse
import re
import sys
from pathlib import Path

import frame_check
import rz
import sigs

REQUIRED = ['promise', 'facts', 'script-machine', 'script', 'voice-machine', 'voice', 'plan-lint', 'sheet', 'audio-master',
            'render-check', 'final', 'meta', 'package', 'thumbnail', 'thumbnail-gpt', 'thumbnail-vidiq']


def chapter_gates(ep):
    epi = rz.load_json(ep / 'build' / 'episode.json', {})
    chs = {s['ch'] for s in epi.get('scenes', [])}
    return [f'chapter:{c}' for c in sorted(chs)]


def last(ep):
    out = {}
    for g in rz.gates(ep):
        if g['verdict'] == 'LỖI':
            continue
        out[g['gate']] = g
    for g in rz.gates(ep):
        if g['gate'].startswith('override:'):
            out[g['gate'][9:]] = {**g, 'verdict': 'ĐẠT (ngoại lệ)'}
    return out


def first_three(ep):
    """Tập nằm trong 3 tập đầu của kênh (bộ áo) theo thứ tự mã: bắt buộc so kênh mẫu (bộ máy bản 4, bước 6b)."""
    skin = rz.status(ep).get('skin') or rz.default_skin()
    same = sorted(p.name.split('_')[0] for p in rz.EPISODES.glob('E*') if (rz.status(p).get('skin') or rz.default_skin()) == skin)
    return rz.code_of(ep) in same[:3] or not same


def needed(ep):
    need = REQUIRED + chapter_gates(ep) + ([f'frame-check:{c[8:]}' for c in chapter_gates(ep)] if frame_check.applies(ep) else []) \
        + (['vs-reference'] if first_three(ep) else [])
    if rz.load_yaml(ep / 'images.yaml'):
        need.append('asset')
    return need


def missing(ep):
    """Cổng chưa ĐẠT ở BẢN HIỆN TẠI (sigs.state: so mã băm đầu vào, sheet/asset tính theo từng phần tử)."""
    return [g for g in needed(ep) if not (sigs.vidiq_state(ep) if g == 'thumbnail-vidiq' else sigs.state(ep, g))[0]]


def cmd_list(a):
    rows = []
    for ep in sorted(rz.EPISODES.glob('E*')):
        st = rz.status(ep)
        rows.append(f"| {ep.name} | {st.get('step')} | {'DỪNG: ' + st.get('can_sep_reason', '') if st.get('can_sep') else ''} | "
                    f"{', '.join(missing(ep)[:6])} |")
    print('| Tập | Bước | Cờ dừng | Cổng còn thiếu |\n|---|---|---|---|\n' + '\n'.join(rows))


def cmd_show(a):
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    L = last(ep)
    print(f"{ep.name}: bước {st.get('step')}, bộ áo {st.get('skin')}, can_sep={st.get('can_sep')} {st.get('can_sep_reason', '')}")
    caps = rz.CFG['caps']
    print('| Cổng | Kết quả | Vòng/trần | Điểm | Người chấm | Ghi chú |\n|---|---|---|---|---|---|')
    for g in needed(ep):
        ok, why = sigs.vidiq_state(ep) if g == 'thumbnail-vidiq' else sigs.state(ep, g)
        x = L.get(g) or {}
        print(f"| {g} | {'ĐẠT' if ok else 'CHƯA'}: {why} | {x.get('round', '')}/{caps.get(g.split(':')[0], '-')} | "
              f"{x.get('score') or ''} | {x.get('by', '')} | {x.get('note', '')} |")
    print(f"\ntư liệu thật {st.get('real_ratio')} (video thuần {st.get('video_ratio')}, ảnh/tài liệu gốc {st.get('still_ratio')}), "
          f"{st.get('scenes')} cảnh, thẻ {st.get('cards')}, ảnh AI {st.get('ai_images')}, "
          f"điểm cuối {st.get('final_score')}, chi phí {st.get('cost')}")
    ob = opus_turn_budget(ep)
    print(f"Quỹ lượt Opus (v1.2.0): [{ob['level']}] {ob['turns']} lượt (cảnh báo ≥ {ob['warn']}, dừng cứng ≥ {ob['hard_stop']})")
    print('Còn thiếu để chốt:', ', '.join(missing(ep)) or 'không')
    if sigs.thumb_choice_active(ep):
        tc = sigs.thumb_choice(ep)
        print('Thumbnail (v5.4, 2 phương án):', 'chưa thumb-offer' if not tc.get('offer') else
              (f"Sếp chọn {tc['pick']}" if tc.get('pick') else 'đã trình 2 phương án: giao kho cả 2, Sếp chọn khi đăng'))


def cmd_override(a):
    ep = rz.episode_dir(a.episode)
    if len(a.reason) < 15:
        sys.exit('ngoại lệ phải có lý do cụ thể')
    neon = a.gate.split(':')[0] in rz.NO_OVERRIDE
    if a.by in ('sep', 'mrbeast'):
        return override_sep(a, ep, neon)
    if neon:
        sys.exit(f'cổng {a.gate} là cổng Neon High: không có ngoại lệ. Quá trần thì can_sep → Sếp quyết (docs/pipeline.md mục 6).')
    if a.gate in ('sheet', 'asset'):
        sys.exit('ngoại lệ ảnh ghép/ảnh AI ghi từng dòng ở qa/asset_override.md, không ghi cả cổng: '
                 'cảnh `| cảnh | h0 | lý do |`; ảnh AI `| tên.png | mã băm 10 ký tự | lý do |`')
    rz.gate_log(ep, f'override:{a.gate}', 'ĐẠT', 'opus (ngoại lệ)', note=a.reason, in_sha=sigs.current(ep, a.gate))
    rz.log(ep, f'Opus cho ngoại lệ cổng {a.gate}: {a.reason}')
    print('đã ghi ngoại lệ')


def cmd_carry(a):
    """Mang kết quả chấm chương sang bản chỉ khác mã bộ mẫu (sổ lỗi 63). Chỉ cổng chapter:chNN; MrBeast/Sếp duyệt.
    Máy kiểm: tính lại chữ ký chương với mã bộ mẫu ở --code-commit phải ra đúng bản đã ĐẠT (--from-sig, mặc định bản ĐẠT
    gần nhất); có số đo khung trong qa/chapter_carry.json; lý do ghi người quyết. Thiếu một điều kiện thì từ chối."""
    ep = rz.episode_dir(a.episode)
    who = 'Sếp quyết' if a.by == 'sep' else 'MrBeast quyết'
    if who not in a.reason or len(a.reason) < 25:
        sys.exit(f'carry phải ghi rõ "{who} <ngày>: ..." và lý do cụ thể')
    ch = a.chapter
    if not re.fullmatch(r'ch\d\d', ch):
        sys.exit('carry chỉ áp cho cổng chapter:chNN')
    frm = a.from_sig
    if a.mode == 'overlay':
        cur_rec = (rz.load_json(ep / sigs.CARRY_FILE, {}).get('carried') or {}).get(ch) or {}
        if not frm:  # bản đang được chấp nhận: carry cũ còn hiệu lực, hoặc lượt ĐẠT/ngoại lệ gần nhất
            G = [g for g in rz.gates(ep) if g['gate'] in (f'chapter:{ch}', f'override:chapter:{ch}') and g['verdict'] == 'ĐẠT']
            frm = cur_rec.get('from_sig') or (G[-1]['in_sha'] if G else '')
        clips = {}
        for l in open(a.base_clips, encoding='utf-8'):
            p_ = l.split()
            if len(p_) == 2:
                clips[p_[0].removesuffix('.json')] = p_[1]
        rec = {'mode': 'overlay', 'from_sig': frm, 'to_sig': sigs.chapter_sig(ep, ch), 'base_commit': a.base_commit,
               'base_clips': clips, 'gpt': a.gpt, 'neon': a.neon, 'by': who, 'reason': a.reason, 'ts': rz.now(),
               'allow_scenes': [x for x in a.allow_scene.split(',') if x]}
        got, why = sigs.chapter_carry_check(ep, ch, rec)
        if not got:
            sys.exit(f'từ chối carry {ch}: {why}')
        d = rz.load_json(ep / sigs.CARRY_FILE, {})
        d.setdefault('carried', {})[ch] = rec
        rz.save_json(ep / sigs.CARRY_FILE, d)
        rz.log(ep, f'carry overlay chapter:{ch}: {why} (bản hiện tại {rec["to_sig"]})')
        print(f'đã carry chapter:{ch}: {why}')
        return
    if not frm:
        G = [g for g in rz.gates(ep) if g['gate'] in (f'chapter:{ch}', f'override:chapter:{ch}') and g['verdict'] == 'ĐẠT']
        if not G:
            sys.exit(f'chapter:{ch} chưa có bản nào ĐẠT')
        frm = G[-1]['in_sha']
    rec = {'from_sig': frm, 'to_sig': sigs.chapter_sig(ep, ch), 'code_commit': a.code_commit, 'by': who, 'reason': a.reason, 'ts': rz.now()}
    got, why = sigs.chapter_carry_check(ep, ch, rec)
    if not got:
        sys.exit(f'từ chối carry {ch}: {why}')
    d = rz.load_json(ep / sigs.CARRY_FILE, {})
    d.setdefault('carried', {})[ch] = rec
    rz.save_json(ep / sigs.CARRY_FILE, d)
    rz.log(ep, f'carry chapter:{ch}: {why} (bản hiện tại {rec["to_sig"]})')
    print(f'đã carry chapter:{ch}: {why}')


def override_sep(a, ep, neon):
    """Ngoại lệ cổng Neon High do Sếp quyết (MrBeast chuyển lời). Hẹp: một cổng, đúng bản đã chấm ở lượt cuối
    (in_sha của lượt đó phải khớp bản hiện tại), lý do phải ghi "Sếp quyết". Sửa bản sau đó thì ngoại lệ mất hiệu lực."""
    if not neon:
        sys.exit(f'--by {a.by} chỉ dùng cho cổng Neon High; cổng khác dùng ngoại lệ Opus thường')
    who = 'Sếp quyết' if a.by == 'sep' else 'MrBeast quyết'
    if who not in a.reason:
        sys.exit(f'ngoại lệ --by {a.by} phải ghi rõ "{who} <ngày>: ..." trong lý do (sổ ghi đúng người quyết)')
    if rz.v3(ep):  # ngoại lệ tính vào trần gỡ cờ/ngoại lệ cả tập (luồng v3)
        n = unflag_count(ep)
        if n >= rz.CFG['v3']['unflag_max']:
            print(f'lưu ý: tập đã {n} lần gỡ cờ/ngoại lệ (trần {rz.CFG["v3"]["unflag_max"]}): "tập có vấn đề", ghi sổ lỗi')
    G = [g for g in rz.gates(ep) if g['gate'] == a.gate and g['verdict'] != 'LỖI' and not rz._record_valid(ep, g)]
    if not G:
        sys.exit(f'cổng {a.gate} chưa có lượt chấm hợp lệ: không có bản nào để Sếp cho qua')
    last, cur = G[-1], sigs.current(ep, a.gate)
    if last.get('in_sha') != cur:
        sys.exit(f'bản hiện tại ({cur}) khác bản đã chấm ở lượt {last["round"]} ({last.get("in_sha")}): '
                 'đưa về đúng bản đã chấm hoặc chấm lại')
    # ghi chú chép nguyên kết luận của cổng (không viết lại thành "người chấm kết luận ĐẠT")
    note = f'{a.reason} | kết luận cổng lượt {last["round"]}: {last["verdict"]}, {last.get("score")} điểm, {last.get("note") or ""}'
    rz.gate_log(ep, f'override:{a.gate}', 'ĐẠT', rz.BY_SEP if a.by == 'sep' else rz.BY_MRBEAST, note=note, in_sha=cur)
    rz.log(ep, f'{who} ngoại lệ cổng {a.gate} (in_sha {cur}): {note}')
    print(f'đã ghi ngoại lệ {who} cho {a.gate}, gắn bản {cur}')


def cmd_dieu9(a):
    ep = rz.episode_dir(a.episode)
    dna = (rz.ROOT / 'docs' / 'channel-dna.md').read_text(encoding='utf-8')
    m = re.search(r'## Điều 9\..*?\n(\| # \|.*?)(?=\n\n|\n## )', dna, re.S)
    table = m.group(1).replace('| Có/Không |', '| Có/Không | Căn cứ |').replace('|---|---|---|', '|---|---|---|---|')
    table = re.sub(r'\| \|$', '|  |  |', table, flags=re.M)
    p = ep / 'qa' / 'dieu9.md'
    if p.exists():
        sys.exit(f'{p} đã có')
    p.write_text(f'# Bảng kiểm hiến pháp Điều 9 ({rz.code_of(ep)})\nOpus điền "Có", "Không" hoặc "Không áp dụng", kèm căn cứ '
                 '(file, cổng, mốc giây).\n\n' + table + '\n', encoding='utf-8')
    print(p)


SRC_KEY = re.compile(r'\b([FI]\d{2,3})\b')


def thumb_source_warn(ep, tc) -> list[str]:
    """Luồng v4 (V5): mỗi phương án thumbnail đã trình ghi nguồn ảnh nền (ô nguon, vd "I21 NASA sl4-143-4706"); mã nguồn đó phải còn
    trong edl.json (src, img, lớp minh họa). Trả danh sách cảnh báo; rỗng khi khớp hoặc không đọc được mã nguồn."""
    edl = ep / 'edl.json'
    if not edl.exists():
        return []
    used = set(re.findall(r'"([FI]\d{2,3})"', edl.read_text(encoding='utf-8')))
    out = []
    for k, o in sorted((tc or {}).get('offer', {}).items()):
        m = SRC_KEY.search(str(o.get('nguon') or ''))
        if m and m.group(1) not in used:
            out.append(f'phương án {k} ({o.get("file")}): ảnh nền {m.group(1)} không còn trong edl.json')
    return out


def cmd_signoff(a):
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    if st.get('can_sep'):
        sys.exit(f"tập đang dừng (can_sep): {st.get('can_sep_reason')}")
    miss = missing(ep)
    if miss:
        sys.exit('chưa đủ cổng: ' + ', '.join(miss))
    rot = sigs.pack_rotation(ep)  # audit trước E006: xoay vòng khuôn tiêu đề / biến thể thumbnail (từ E006)
    if rot:
        sys.exit('luật xoay vòng đóng gói chưa đạt: ' + '; '.join(rot))
    d9 = ep / 'qa' / 'dieu9.md'
    if not d9.exists():
        sys.exit('chưa có qa/dieu9.md: chạy status.py dieu9 rồi điền')
    rows = [r for r in d9.read_text(encoding='utf-8').splitlines() if re.match(r'^\|\s*\d+\s*\|', r)]
    bad = []
    for r in rows:
        cells = [c.strip() for c in r.strip('|').split('|')]
        ans = cells[2].lower() if len(cells) > 2 else ''
        if cells[0] == '11' and ans.startswith('chờ giao'):  # sổ kho do deliver.py ghi sau khi chốt
            continue
        if not (ans.startswith('có') or ans.startswith('không áp dụng')):
            bad.append(cells[0])
    if len(rows) < 11 or bad:
        sys.exit(f'Điều 9 chưa đạt: dòng {", ".join(bad) or "thiếu dòng"} (một ô "không" là chưa được vào kho)')
    preview = ep / 'goi-dang' / 'preview.png'
    if not preview.exists():
        sys.exit('thiếu goi-dang/preview.png (Opus chốt mắt, bộ máy bản 4 bước 6c)')
    final = ep / 'render' / 'final.mp4'
    sig = {'ts': rz.now(), 'by': 'opus', 'final_sha': rz.file_sha(final, 16), 'metadata_sha': rz.file_sha(ep / 'goi-dang' / 'metadata.md', 16),
           'srt_sha': rz.file_sha(rz.srt_path(ep), 16),
           'thumbs': {p.name: rz.file_sha(p, 16) for p in rz.thumbs(ep)}}
    if not sig['thumbs']:
        sys.exit('thiếu thumbnail trong goi-dang/thumb/')
    if sigs.thumb_choice_on(ep):  # luật thumbnail v5.0: khóa cặp đã trình Sếp; lựa chọn của Sếp ghi ở thumb_choice
        tc = sigs.thumb_choice(ep)
        why = offer_drift(ep, tc)
        if why:
            sys.exit(f'thumbnail (v5.0): {why}')
        sig['thumbs'] = {o['file']: o['sha'] for o in tc['offer'].values()}
        tw = thumb_source_warn(ep, tc)  # luồng v4 (V5): thumbnail làm sớm, ảnh nền phải còn trong video
        if tw:
            if rz.v4(ep) and (rz.CFG.get('v4') or {}).get('thumb_source_block', True):
                sys.exit('thumbnail (v4): ' + '; '.join(tw) + '. Làm lại phương án đó, qua đủ cổng, trình Sếp lại (thumb-offer)')
            rz.log(ep, 'CẢNH BÁO thumbnail: ' + '; '.join(tw) + ' (Opus đối chiếu ở bước chốt mắt)')
            print('CẢNH BÁO thumbnail: ' + '; '.join(tw))
        sig['thumb_choice'] = tc.get('pick')
        if not tc.get('pick'):
            rz.log(ep, 'chốt với 2 phương án thumbnail (luật v5.4): giao kho cả 2, Sếp chọn khi đăng')
    vok, vwhy = sigs.state(ep, 'thumbnail-vidiq')
    if not vok:  # vào kho bằng cờ "chưa chấm vidIQ" (v4.9 mục 5.6 / v2.0): ghi vào chốt, sổ kho và nhật ký
        sig['vidiq_pending'] = (rz.status(ep).get('vidiq_pending') or {}).get('reason', 'chưa chấm vidIQ')
        if sigs.thumb_v2_on(ep):
            rz.log(ep, f"chốt với cờ vidiq: SKIPPED ({sig['vidiq_pending']}): bắt buộc chấm bù trước khi đăng "
                       '(v2.0: ≥80 Tốt, 70-79 Đạt, 65-69 cần Hook Sếp chốt + tối ưu hình ≥1 vòng, <65 làm lại hình giữ nguyên Hook)')
        else:
            rz.log(ep, f"chốt với cờ chưa chấm vidIQ ({sig['vidiq_pending']}): bắt buộc chấm bù trước khi đăng, dưới 80 thì làm lại thumbnail")
    vw = rz.vi_stale(ep)  # bản lược tiếng Việt không chặn, nhưng không được lặng lẽ cũ (chạy thử E990)
    if vw:
        sig['vi_stale'] = vw
        rz.log(ep, f'CẢNH BÁO bản lược: {vw}')
        print(f'CẢNH BÁO bản lược: {vw}')
    rz.save_json(ep / 'qa' / 'signoff.json', sig)
    rz.set_status(ep, step='6c-chot')
    rz.log(ep, f"Opus chốt: đủ cổng, Điều 9 đạt, khóa bản cuối {sig['final_sha']}")
    print('đã chốt; giao kho: core/scripts/deliver.py', rz.code_of(ep))


def offer_drift(ep, tc, allow_missing=False):
    """'' nếu goi-dang/thumb/ khớp cặp đã trình Sếp (đủ 2 file, hoặc sau khi Sếp chọn chỉ còn bản được chọn), ngược lại lý do.
    allow_missing: thumbnail đã giao kho (máy có thể đã dọn 12 giờ), chỉ kiểm file còn ở máy không lệch cặp đã trình."""
    offer = tc.get('offer') or {}
    if len(offer) != 2:
        return 'chưa trình Sếp 2 phương án (status.py thumb-offer)'
    B = sigs.thumb_base  # so theo tên gốc: đổi tên theo điểm vidIQ không phải là đổi ảnh
    cur = {B(p.name): rz.file_sha(p, 16) for p in rz.thumbs(ep)}
    want = {B(o['file']): o['sha'] for o in offer.values()}
    extra = [n for n in cur if n not in want]
    changed = [n for n in cur if n in want and cur[n] != want[n]]
    if extra or changed:
        return (f"goi-dang/thumb/ khác cặp đã trình Sếp (thêm: {', '.join(extra) or '-'}; đổi sau khi trình: {', '.join(changed) or '-'}); "
                'trình lại bằng thumb-offer')
    keep = [B(n) for n in tc.get('pick') or []] or list(want)
    lost = [n for n in keep if n not in cur]
    if lost and not allow_missing:
        return f"thiếu {', '.join(lost)} trong goi-dang/thumb/ (bản {'Sếp chọn' if tc.get('pick') else 'đang chờ Sếp chọn'})"
    return ''


def vidiq_scores(ep):
    """Điểm vidIQ mới nhất của từng thumbnail ở bản hiện tại (sigs.vidiq_scores: so theo tên gốc, bỏ đuôi -vidiq<điểm>)."""
    return sigs.vidiq_scores(ep)


def cmd_thumb_offer(a):
    """Trình Sếp đúng 2 phương án thumbnail (luật v5.0 mục 3.5, Sếp chốt 2026-12-06). Cả 2 đã qua bước đối chiếu nguyên tắc
    kênh và đủ cổng (Carbon, GPT, vidIQ theo sigs.vidiq_min hoặc cờ chưa chấm vidIQ). Ghi qa/thumb_choice.json, goi-dang/thumb-chon.md
    (nội dung ask "Sếp chọn thumbnail nào?") và ảnh ghép goi-dang/thumb-chon.jpg để MrBeast trình trên item của tập."""
    ep = rz.episode_dir(a.episode)
    if not sigs.thumb_choice_on(ep):
        sys.exit(f'{ep.name} trước mốc thumb_choice.from: thumbnail theo luật cũ')
    # tên phương án mang điểm vidIQ và nghĩa tiếng Việt (Sếp chốt 2026-12-06): PA1-x.jpg → PA1-x-vidiq94-vi-bom-nguyen-tu.jpg
    vi1 = sigs.vi_slug(getattr(a, 'vi1', '')) or sigs.vi_of_text(a.text1)
    vi2 = sigs.vi_slug(getattr(a, 'vi2', '')) or sigs.vi_of_text(a.text2)
    if not (vi1 and vi2):
        sys.exit('thiếu nghĩa tiếng Việt của chữ trên ảnh: --text1/--text2 dạng "CHỮ (nghĩa tiếng Việt)" hoặc --vi1/--vi2 "nghĩa" '
                 '(tên file phải có -vi-<nghĩa không dấu>, Sếp chốt 2026-12-06)')
    long_ = [f'P{k} "{t}" {sigs.thumb_words(t)} từ' for k, t in (('1', a.text1), ('2', a.text2)) if sigs.thumb_words(t) > sigs.THUMB_WORDS_MAX]
    if long_:  # audit trước E006: luật v5.2 (≤ 6 từ) trước chỉ kiểm bằng check_title.py tay trong skill
        sys.exit(f'chữ trên thumbnail quá {sigs.THUMB_WORDS_MAX} từ (luật v5.2 mục 3.1 điểm 3): ' + '; '.join(long_))
    bare = [f'P{k} "{c}"' for k, t in (('1', a.text1), ('2', a.text2)) for c in sigs.bare_codes(t)]
    if bare and rz.ep_num(ep) >= sigs.code_text_from():
        sys.exit('chữ thumbnail có mã/số kỹ thuật đứng một mình, phải kèm chữ giải thích (vd "ALARM 1202", không để "1202"; '
                 'Sếp chốt 2026-12-07, title-thumbnail-rules mục 3.1 điểm 3b): ' + '; '.join(bare))
    if rz.v4(ep) and not (a.text1.strip() and a.text2.strip()):
        sys.exit('thiếu --text1/--text2 (chữ trên ảnh kèm nghĩa tiếng Việt): máy cần chữ để kiểm ≤ 6 từ và ghi bản dịch kho (từ E006)')
    if sigs.rotation_on(ep):  # mục 3.4: cả 2 phương án khác biến thể tập ngay trước cùng kênh (máy kiểm từ E006)
        b = {str(getattr(a, 'bien1', '') or '').upper(), str(getattr(a, 'bien2', '') or '').upper()}
        if not b <= {'A', 'B', 'C'} or '' in b:
            sys.exit('cần --bien1/--bien2 (biến thể thumbnail A/B/C, title-thumbnail-rules mục 3.4) để máy kiểm xoay vòng')
        rot = sigs.pack_rotation(ep, bocuc=b)
        if rot:
            sys.exit('luật xoay vòng đóng gói chưa đạt: ' + '; '.join(rot))
    sigs.tag_thumbs(ep, {a.p1: vi1, a.p2: vi2})
    th = {p.name: p for p in rz.thumbs(ep)}
    byb = {sigs.thumb_base(n): n for n in th}
    a.p1, a.p2 = byb.get(sigs.thumb_base(a.p1), a.p1), byb.get(sigs.thumb_base(a.p2), a.p2)
    if a.p1 == a.p2 or set(th) != {a.p1, a.p2}:
        sys.exit(f'goi-dang/thumb/ phải chứa đúng 2 phương án --p1 {a.p1} --p2 {a.p2} (đang có: {", ".join(th) or "trống"}); '
                 'nháp để ở goi-dang/thumb-nhap/')
    done, why = sigs.thumbs_done(ep)
    if not done:
        sys.exit(f'cả 2 phương án phải qua đủ cổng trước khi trình Sếp: {why}')
    if not (a.why1 and a.why2):
        sys.exit('cần --why1 và --why2 (lý do; phương án 2 khác hướng gì so với phương án 1)')
    khac2 = str(getattr(a, 'khac2', '') or '').strip()
    if sigs.thumb_layers_on(ep):  # luật ghép layer AI (title-thumbnail-rules v5.7 mục 3.6, Sếp duyệt 2026-12-08)
        import thumb_layers  # noqa: PLC0415
        lp = thumb_layers.offer_problems(ep, [th[a.p1], th[a.p2]])
        if lp:
            sys.exit('thumbnail ghép layer (luật v5.7 mục 3.6) chưa đạt: ' + '; '.join(lp))
        s2 = vidiq_scores(ep).get(a.p2)
        hi = int((rz.CFG.get('thumb_layers') or {}).get('vidiq_min_pa1', 80))
        if s2 is not None and s2 < hi and not re.match(r'(chủ thể|bố cục|cảm xúc|đồ họa|câu hỏi|chu-the|bo-cuc|cam-xuc|do-hoa|cau-hoi)\s*:\s*\S', khac2, re.I):
            sys.exit(f'PA2 vidIQ {s2} < {hi}: chỉ được ≥ 70 khi khác hướng rõ (luật v5.7 mục 3.6); khai --khac2 '
                     '"<chủ thể|bố cục|cảm xúc>: <khác gì so với PA1>" (chỉ đổi màu, chữ, cỡ, vị trí chữ không tính)')
    tc0 = sigs.thumb_choice(ep)
    if tc0.get('pick'):
        sys.exit(f"Sếp đã chọn {tc0['pick']} ({tc0.get('ts')}); trình lại chỉ khi Sếp yêu cầu làm lại: xóa qa/thumb_choice.json "
                 'kèm một dòng log.md lý do')
    sc = vidiq_scores(ep)
    offer = {}
    for k, f, why_, txt, src, v in (('1', a.p1, a.why1, a.text1, a.nguon1, vi1), ('2', a.p2, a.why2, a.text2, a.nguon2, vi2)):
        offer[k] = {'file': f, 'sha': rz.file_sha(th[f], 16), 'vidiq': sc.get(f), 'ly_do': why_, 'chu_tren_anh': txt, 'nguon': src,
                    'vi': v}
    if khac2:
        offer['2']['khac_huong'] = khac2
    tc = {'offer': offer, 'recommended': '1', 'offered_ts': rz.now(), 'pick': None}
    rz.save_json(ep / 'qa' / 'thumb_choice.json', tc)
    sheet = ep / 'goi-dang' / 'thumb-chon.jpg'
    try:
        from PIL import Image, ImageDraw  # noqa: PLC0415
        ims = [Image.open(th[offer[k]['file']]).convert('RGB').resize((640, 360)) for k in ('1', '2')]
        out = Image.new('RGB', (1300, 400), '#05080f')
        d = ImageDraw.Draw(out)
        for i, im in enumerate(ims):
            out.paste(im, (10 + i * 650, 30))
            d.text((14 + i * 650, 8), f"Phuong an {i + 1}{' (khuyen)' if i == 0 else ''}: {sigs.pa_name(offer[str(i + 1)]['file'], i + 1)}",
                   fill='#e9eef5')  # tên theo kho (Fable vòng 3)
        out.save(sheet, quality=88)
    except Exception as e:  # noqa: BLE001
        sheet = None
        print('không ghép được ảnh xem nhanh:', e)
    st_ep = rz.status(ep)
    skip_why = (st_ep.get('thumb_hold_vidiq_reason') or (st_ep.get('vidiq_pending') or {}).get('reason') or '').strip()
    vi = lambda o: o['vidiq'] if o['vidiq'] is not None else (f'vidiq: SKIPPED ({skip_why})' if skip_why else 'chưa chấm vidIQ')  # noqa: E731
    md = [f'# {rz.code_of(ep)}: Sếp chọn thumbnail nào?', '',
          'Trình trên item của tập. Phương án 1 là bản MrBeast khuyên. Luật v5.4: không chờ Sếp chọn, giao kho cả 2 '
          '(tên mang điểm vidIQ và nghĩa tiếng Việt), Sếp chọn khi đăng.', '']
    for k in ('1', '2'):
        o = offer[k]
        md += [f"## Phương án {k}{' (khuyên)' if k == '1' else ''}: `{sigs.pa_name(o['file'], k)}` (trên kho, có mã tập và điểm vidIQ)",
               f"- Ảnh ở máy: `goi-dang/thumb/{o['file']}`",
               f"- Chữ trên ảnh (nghĩa tiếng Việt): {o['chu_tren_anh'] or '(xem phiếu thumb-phieu.md)'}",
               f"- Điểm vidIQ: {vi(o)}", f"- Lý do: {o['ly_do']}"] + ([f"- Khác hướng (PA2 ≥ 70, luật v5.7 mục 3.6): {o['khac_huong']}"]
                                                                      if o.get('khac_huong') else []) + ['']
    if sheet:
        md += [f'Ảnh ghép 2 phương án: `goi-dang/{sheet.name}`', '']
    (ep / 'goi-dang' / 'thumb-chon.md').write_text('\n'.join(md), encoding='utf-8')
    rz.set_status(ep, thumb_choice='2 phương án, Sếp chọn khi đăng')
    rz.log(ep, f"thumbnail: trình 2 phương án (P1 {a.p1} vidIQ {vi(offer['1'])}, khuyên; P2 {a.p2} vidIQ {vi(offer['2'])}); "
               'luật v5.4: giao kho cả 2, Sếp chọn khi đăng')
    print((ep / 'goi-dang' / 'thumb-chon.md').read_text(encoding='utf-8'))


def cmd_thumb_choice(a):
    """Ghi lựa chọn của Sếp nếu Sếp có chọn (không bắt buộc từ luật v5.4: giao kho cả 2, Sếp chọn khi đăng). Ghi
    qa/thumb_choice.json, phiếu goi-dang/thumb-phieu.md, log.md, status.yaml, và trường thumb_choice của qa/signoff.json nếu
    tập đã chốt. Chưa giao kho thì deliver.py chỉ giao bản được chọn; bản không được chọn để prune.py dọn ở máy."""
    ep = rz.episode_dir(a.episode)
    tc = sigs.thumb_choice(ep)
    if len(tc.get('offer') or {}) != 2:
        sys.exit('chưa trình Sếp 2 phương án (status.py thumb-offer)')
    if len(a.note) < 10:
        sys.exit('--note phải ghi Sếp chọn ở đâu, lúc nào (vd "Sếp chọn trên item E006, 2026-12-07 14:20")')
    keys = ['1', '2'] if a.pick == 'both' else [a.pick]
    pick = [tc['offer'][k]['file'] for k in keys]
    tc0 = dict(tc, pick=pick)
    why = offer_drift(ep, tc0, allow_missing=bool(rz.status(ep).get('thumb_delivered')))
    if why:
        sys.exit(f'không ghi được lựa chọn: {why}')
    tc.update(pick=pick, pick_keys=keys, by='sep', ts=rz.now(), note=a.note)
    for k, o in tc['offer'].items():
        if k not in keys:
            o['rejected'] = f"Sếp chọn phương án {'+'.join(keys)} ({tc['ts'][:10]}), không chọn phương án {k}"
    rz.save_json(ep / 'qa' / 'thumb_choice.json', tc)
    so = ep / 'qa' / 'signoff.json'
    if so.exists():
        sig = rz.load_json(so)
        sig['thumb_choice'] = pick
        rz.save_json(so, sig)
    label = 'cả 2 (Test & Compare)' if a.pick == 'both' else f'phương án {a.pick}'
    rec = '' if a.pick == '1' else (' (khác bản khuyên)' if a.pick == '2' else '')
    ph = ep / 'goi-dang' / 'thumb-phieu.md'
    with ph.open('a', encoding='utf-8') as f:
        f.write(f"\n## Sếp chọn ({tc['ts'][:16]})\n- Chọn: {label}{rec}: {', '.join(pick)}\n- Người quyết: Sếp. Căn cứ: {a.note}\n"
                + ''.join(f"- Không chọn: {o['file']}: dọn theo luật cứng 13 (prune.py)\n" for k, o in tc['offer'].items() if k not in keys))
    rz.set_status(ep, thumb_choice=label)
    rz.log(ep, f'thumbnail: Sếp chọn {label} ({", ".join(pick)}). {a.note}')
    st = rz.status(ep)
    nxt = ('kho đã có cả 2 phương án, không giao lại' if st.get('thumb_delivered')
           else f"rồi {'deliver.py thumb' if st.get('drive_link') else 'deliver.py'} {rz.code_of(ep)} (chỉ giao bản được chọn)")
    print(f'đã ghi: Sếp chọn {label}. Tiếp: prune.py {rz.code_of(ep)} (dọn bản không chọn và nháp ở máy), {nxt}')


VIDIQ_QUOTA_PAT = re.compile(
    r'insufficient\s+credit|out\s+of\s+credit|no\s+credit|0\s+credit|credit[s]?\s*(exhausted|depleted|limit|exceeded|insufficient|required)'
    r'|quota\s*(exceeded|exhausted|limit|reached)|rate\s*limit|payment\s*required|\b402\b|\b429\b'
    r'|hết\s*(credit|quota|hạn\s*mức)|thiếu\s*(credit|quota)',
    re.I,
)


def is_vidiq_quota_exhausted(text: str) -> bool:
    """v5.3: nhận diện thông báo lỗi/hết credit hoặc quota của vidIQ."""
    return bool(VIDIQ_QUOTA_PAT.search(str(text or '')))


def auto_hold_vidiq(ep: Path, reason: str) -> dict:
    """v5.3 + v2.0: tự động bỏ qua vidIQ khi hết credit/quota — gắn thumb_hold_vidiq=true + vidiq_status='SKIPPED (...)'
    vào status.yaml, không dựng cờ can_sep, cho phép tiếp tục chốt và giao kho (chấm bù trước khi đăng)."""
    if not rz.thumbs(ep):
        sys.exit('chưa có thumbnail chốt trong goi-dang/thumb/')
    why = (reason or 'hết credit/quota vidIQ (tự động bỏ qua, chấm bù trước khi đăng)').strip()
    pend = {'reason': why, 'thumbs_sha': sigs.thumbs_sig(ep), 'ts': rz.now(), 'status': f'SKIPPED ({why})'}
    rz.set_status(ep, vidiq_pending=pend, thumb_hold_vidiq=True, thumb_hold_vidiq_reason=why,
                  thumb_hold_vidiq_sha=pend['thumbs_sha'], vidiq_status=f'SKIPPED ({why})')
    rec = ep / 'qa' / 'vidiq_thumb.md'
    with rec.open('a', encoding='utf-8') as f:
        for p in rz.thumbs(ep):
            f.write(f'| {p.name}@{rz.file_sha(p, 10)} | vidiq: SKIPPED ({why}) | {rz.now()} | {why} |\n')
    rz.log(ep, f'thumbnail: vidiq: SKIPPED ({why}) — gắn thumb_hold_vidiq=true; không dựng can_sep, tiếp tục giao kho và chấm bù trước khi đăng (v5.3/v2.0)')
    return pend


def _norm_hook(lines) -> str:
    if isinstance(lines, (list, tuple)):
        txt = ' '.join(str(x) for x in lines)
    else:
        txt = str(lines or '').replace('/', ' ')
    return re.sub(r'\s+', ' ', txt).strip().upper()


def _locked_hook(ep: Path) -> str:
    """Đọc Hook text Sếp đã chốt (status.yaml approved_hook hoặc promise.md). Trả '' nếu tập chưa khóa Hook."""
    st = rz.status(ep) or {}
    if st.get('approved_hook'):
        return _norm_hook(st['approved_hook'])
    pm = ep / 'promise.md'
    if pm.exists():
        txt = pm.read_text(encoding='utf-8')
        m = re.search(r'(?:hook\s*text(?:\s*đã\s*chốt|\s*sếp\s*chốt)?|approved_hook)\s*[:：]\s*[`„"“]?([^\n`”"]+)', txt, re.I)
        if m:
            return _norm_hook(m.group(1))
    return ''


def cmd_vidiq(a):
    """Ghi điểm vidiq_score_thumbnail (Sonnet chạy lệnh vidIQ), mỗi thumbnail một dòng.
    - v2.0 (từ thumb_v2.from: DE E011+, EN/JA/ES E001+): ≥ 80 Tốt, 70-79 Đạt, 65-69 chỉ ĐẠT khi là đúng Hook Sếp chốt
      (--hook-approved) VÀ đã tối ưu tương phản/bố cục ≥ 1 vòng (--opt-round ≥ 1 hoặc lượt chấm ≥ 2), < 65 Trượt (giữ nguyên
      Hook Sếp chốt, làm lại hình). Cấm tự đổi Hook Sếp chốt để chạy điểm vidIQ.
    - Luật cũ (E006-E010): PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ; E001-E005 mọi bản ≥ 80.
    - Hết credit/quota (--pending / --error / --balance): ghi rõ vidiq: SKIPPED (<lý do>), không dựng can_sep."""
    ep = rz.episode_dir(a.episode)
    err_txt = getattr(a, 'error', '') or ''
    bal = getattr(a, 'balance', None)
    need = int(getattr(a, 'need', 10) or 10)
    if err_txt:
        if is_vidiq_quota_exhausted(err_txt):
            why = a.reason or f'hết credit/quota vidIQ ({err_txt[:160]})'
            auto_hold_vidiq(ep, why)
            print(f'vidiq: SKIPPED ({why}) — tự động gắn thumb_hold_vidiq=true; không dựng can_sep, tiếp tục giao kho (chấm bù trước khi đăng)')
            return
        sys.exit(f'lỗi vidIQ không phải hết credit/quota: {err_txt}')
    if bal is not None:
        if bal < need:
            why = a.reason or f'hết credit vidIQ (còn {bal} < cần {need})'
            auto_hold_vidiq(ep, why)
            print(f'vidiq: SKIPPED ({why}) — credit {bal} < {need} → gắn thumb_hold_vidiq=true; không dựng can_sep, tiếp tục giao kho (chấm bù trước khi đăng)')
            return
        print(f'vidIQ đủ credit ({bal} ≥ {need}): tiếp tục chấm bình thường')
        if a.score is None and not a.pending:
            return
    if a.pending:
        if not a.reason:
            sys.exit('--pending cần --reason (vd "hết credit vidIQ, đã báo MrBeast")')
        approval = str(getattr(a, 'approval', '') or '').strip()
        has_bal_proof = (bal is not None and bal < need)
        has_err_proof = bool(err_txt and is_vidiq_quota_exhausted(err_txt))
        has_app_proof = bool(approval and len(approval) >= 6 and re.search(r'(mrbeast|sếp|sep|duyệt|approved|item|mgr|admin)', approval, re.I))
        if not (has_bal_proof or has_err_proof or has_app_proof):
            sys.exit('--pending bắt buộc kèm bằng chứng rõ ràng: --balance <số dưới sàn> HOẶC --error "<thông báo lỗi hết credit/quota>" '
                     'HOẶC --approval "<mã/ghi chú duyệt của MrBeast/Sếp>" (cấm --pending --reason suông không bằng chứng)')
        why = a.reason if (approval in a.reason or not has_app_proof) else f'{a.reason} [{approval}]'
        auto_hold_vidiq(ep, why)
        print(f'vidiq: SKIPPED ({why}) — đã ghi cờ thumb_hold_vidiq=true; không dựng can_sep, tập được chốt và vào kho, chấm bù bắt buộc trước khi đăng')
        return
    if a.score is None or not a.thumb:
        sys.exit('cần --score và --thumb (hoặc --pending --reason / --error / --balance)')
    th = next((p for p in rz.thumbs(ep) if sigs.thumb_base(p.name) == sigs.thumb_base(a.thumb)), None)  # nhận tên gốc hoặc tên có điểm
    if not th:
        sys.exit(f"không có goi-dang/thumb/{a.thumb}")
    rec = ep / 'qa' / 'vidiq_thumb.md'
    pa = sigs.thumb_pa(th.name)
    is_v2 = sigs.thumb_v2_on(ep)
    prior_pa_rounds = 0
    if rec.exists() and pa:
        txt = rec.read_text(encoding='utf-8')
        prior_pa_rounds = sum(1 for m in re.finditer(r'^\| (.+?)@[0-9a-f]+ \| \d', txt, re.M) if sigs.thumb_pa(m.group(1)) == pa)
    if sigs.thumb_layers_on(ep) and pa:  # luật v5.7 mục 3.6 + v1.2.0 khóa cứng ≤ 3 vòng mỗi phương án
        mx = int((rz.CFG.get('thumb_layers') or {}).get('qc_rounds_max', 2))
        hard_mx = rz.hard_max_rounds()
        sep_ov = int((rz.status(ep).get('sep_cap_override') or {}).get(f'thumbnail-vidiq:PA{pa}', 0))
        eff_hard = hard_mx + max(0, sep_ov)
        if prior_pa_rounds >= eff_hard:
            v3_txt = str(getattr(a, 'vong3', '') or '')
            if not (getattr(a, 'by', '') == 'sep' and 'Sếp quyết' in v3_txt):
                rz.set_status(ep, can_sep=True, can_sep_reason=f'thumbnail-vidiq:PA{pa} quá trần {eff_hard} lượt chấm')
                sys.exit(f'DỪNG CỨNG (v1.2.0): PA{pa} đã chấm vidIQ {prior_pa_rounds}/{eff_hard} lượt (trần cứng ≤ {hard_mx}). '
                         f'Vượt trần chỉ Sếp mở ngoại lệ: status.py resume {rz.code_of(ep)} --gate thumbnail-vidiq:PA{pa} '
                         '--by sep --reason "Sếp quyết <ngày>: <lý do>"')
        if prior_pa_rounds >= mx and not getattr(a, 'vong3', ''):
            sys.exit(f'PA{pa} đã chấm vidIQ {prior_pa_rounds} lượt (tối đa {mx}, title-thumbnail-rules v5.7 mục 3.6): đổi hướng phương án hoặc '
                     'báo MrBeast; MrBeast duyệt lượt 3 thì --vong3 "<MrBeast duyệt ..., lý do>" (tối đa cứng 3 vòng)')
        if prior_pa_rounds >= mx:
            rz.log(ep, f'thumbnail: PA{pa} chấm vidIQ lượt {prior_pa_rounds + 1} vượt trần {mx}: {a.vong3}')
    # v2.0: cấm tự đổi Hook Sếp chốt trên PA1 chỉ để chạy theo điểm vidIQ
    if is_v2 and pa in (0, 1):
        locked = _locked_hook(ep)
        if locked and not getattr(a, 'sep_hook_change', ''):
            import thumb_layers  # noqa: PLC0415
            rep = thumb_layers.report_for(ep, th)
            if rep and rep.get('lines'):
                got_hook = _norm_hook(rep['lines'])
                if got_hook and got_hook != locked:
                    sys.exit(f'v2.0 CẤM TỰ ĐỔI HOOK SẾP CHỐT: ảnh {th.name} dùng "{got_hook}", khác Hook Sếp đã chốt "{locked}". '
                             'Không được đổi Hook để chạy theo điểm vidIQ; nếu Sếp duyệt đổi Hook thì khai --sep-hook-change "<Sếp duyệt ngày ...>"')
    hook_approved = bool(getattr(a, 'hook_approved', False))
    opt_round = max(int(getattr(a, 'opt_round', 0) or 0), prior_pa_rounds)
    if is_v2 and not hook_approved and pa in (0, 1):
        # tự nhận diện nếu ảnh khớp đúng Hook Sếp đã chốt
        locked = _locked_hook(ep)
        if locked:
            import thumb_layers  # noqa: PLC0415
            rep = thumb_layers.report_for(ep, th)
            if rep and rep.get('lines') and _norm_hook(rep['lines']) == locked:
                hook_approved = True
    with rec.open('a', encoding='utf-8') as f:
        tag_v2 = f' | hook_approved={int(hook_approved)} opt_round={opt_round}' if is_v2 else ''
        f.write(f'| {th.name}@{rz.file_sha(th, 10)} | {a.score:g} | {rz.now()}{tag_v2} |\n')
    st0 = rz.status(ep)  # lưu metadata v2 per-thumb + cập nhật bộ đếm vidIQ
    c0 = st0.get('cost') or {}
    c0['vidiq_calls'] = int(c0.get('vidiq_calls') or 0) + 1
    v2_meta = dict(st0.get('vidiq_v2_meta') or {})
    if is_v2:
        v2_meta[sigs.thumb_base(th.name)] = {'hook_approved': hook_approved, 'opt_round': opt_round}
    rz.set_status(ep, cost=c0, **({'vidiq_v2_meta': v2_meta} if is_v2 else {}))
    scores = sigs.vidiq_scores(ep)
    if is_v2:
        grades = {}
        ok = bool(scores)
        for n_, v in scores.items():
            if v is None:
                ok = False
                grades[n_] = 'chưa chấm'
                continue
            m_ = v2_meta.get(sigs.thumb_base(n_)) or {}
            g_ok, g_lbl = sigs.vidiq_grade_v2(v, hook_approved=bool(m_.get('hook_approved')), opt_rounds=int(m_.get('opt_round') or 0))
            grades[n_] = f'{v} ({g_lbl})'
            if not g_ok:
                ok = False
    else:
        grades = {}
        ok = all(v is not None and v >= sigs.vidiq_min(ep, n_) for n_, v in scores.items()) and bool(scores)
    by = getattr(a, 'by', '') or 'vidIQ (Sonnet)'
    rz.gate_log(ep, 'thumbnail-vidiq', 'ĐẠT' if ok else 'KHÔNG ĐẠT', by, rec, score=min([v for v in scores.values() if v] or [0]),
                note=str(grades or scores), in_sha=sigs.current(ep, 'thumbnail-vidiq'))
    if ok and (rz.status(ep).get('vidiq_pending') or rz.status(ep).get('thumb_hold_vidiq')):
        rz.set_status(ep, vidiq_pending=None, thumb_hold_vidiq=False, thumb_hold_vidiq_reason='', thumb_hold_vidiq_sha='', vidiq_status='')
        rz.log(ep, f'thumbnail: đã chấm bù vidIQ {scores}, gỡ cờ thumb_hold_vidiq / chưa chấm vidIQ')
    moved = sigs.tag_thumbs(ep)  # tên file mang điểm vidIQ (Sếp chốt 2026-12-06)
    if is_v2:
        print(grades, 'ĐẠT' if ok else 'KHÔNG ĐẠT (v2.0: ≥80 Tốt, 70-79 Đạt, 65-69 chỉ ĐẠT khi Hook Sếp chốt + tối ưu hình ≥1 vòng, <65 Trượt)')
    else:
        print(scores, 'ĐẠT' if ok else 'chưa đạt (ngưỡng: ' + ', '.join(f'{n_} ≥ {sigs.vidiq_min(ep, n_)}' for n_ in scores) + ')')
    for o, n in moved:
        print(f'đổi tên: {o} → {n}')


def unflag_events(ep) -> list[str]:
    """Giờ các lần gỡ cờ dừng (log.md) và ngoại lệ Sếp/MrBeast (sổ cổng), theo thời gian."""
    logt = (ep / 'log.md').read_text(encoding='utf-8') if (ep / 'log.md').exists() else ''
    ts = re.findall(r'^- ([\dT:-]+) gỡ cờ dừng', logt, re.M)
    ts += [g['ts'] for g in rz.gates(ep) if g['gate'].startswith('override:') and g.get('by') in (rz.BY_SEP, rz.BY_MRBEAST)]
    return sorted(ts)


def cause_review_after_cap(ep, cap) -> bool:
    """A15 + v1.2.0: có dòng 'rà nguyên nhân cả tập' ghi SAU lần gỡ cờ/ngoại lệ gần nhất khi tập đã chạm/vượt trần (không cho
    1 lần ghi ở mốc 6 mở khóa vô hạn cho các lần 7..24 như E011)."""
    ev = unflag_events(ep)
    if len(ev) < cap:
        return True
    logt = (ep / 'log.md').read_text(encoding='utf-8') if (ep / 'log.md').exists() else ''
    return any(t >= ev[-1][:19] for t in re.findall(r'^- ([\dT:-]+) rà nguyên nhân cả tập:', logt, re.M))


def cmd_ra_nguyen_nhan(a):
    ep = rz.episode_dir(a.episode)
    if len(a.text) < 80:
        sys.exit('--text quá ngắn: ghi nhóm lỗi lặp lại, nguyên nhân gốc và cách chặn cho phần còn lại của tập (≥ 80 ký tự)')
    rz.log(ep, f'rà nguyên nhân cả tập: {a.text}')
    print('đã ghi log.md; gỡ cờ tiếp bằng status.py resume (lý do "MrBeast quyết ...")')


def unflag_count(ep):
    """Số lần gỡ cờ dừng và ngoại lệ cổng Neon cả tập (luồng v3: trần cứng cả tập, MrBeast chốt 2026-12-06)."""
    logt = (ep / 'log.md').read_text(encoding='utf-8') if (ep / 'log.md').exists() else ''
    n = len(re.findall(r'^- [\dT:-]+ gỡ cờ dừng', logt, re.M))
    n += sum(1 for g in rz.gates(ep) if g['gate'].startswith('override:') and g.get('by') in (rz.BY_SEP, rz.BY_MRBEAST))
    return n


SEP_EXPLICIT = re.compile(r'Sếp\s+(ghi rõ|chốt rõ|nói rõ|cho áp|yêu cầu áp)|áp (luôn |cả )?cho (tập )?E\d{3}', re.I)


def _at_or_past_4b(ep) -> bool:
    """True nếu tập đã vào hoặc qua bước 4b (có edl.json với scenes, step từ 4b trở đi, hoặc đã có cổng từ plan-lint trở đi)."""
    if rz.past_4b(ep):
        return True
    st = str((rz.status(ep) or {}).get('step') or '')
    if re.match(r'^(4[b-e]|5|6|trong-kho)', st):
        return True
    return any(g['gate'].startswith(('plan-lint', 'prep-assets', 'sheet', 'audio-master', 'chapter:', 'render-check', 'final'))
               for g in rz.gates(ep))


def cmd_upgrade_core(a):
    """Luật cứng 16: tập chạy trên bản core/ lúc mở. Đổi bản giữa tập chỉ khi MrBeast duyệt; ghi log, cổng bị ảnh hưởng tự mất ĐẠT
    theo mã băm (sigs)."""
    ep = rz.episode_dir(a.episode)
    if 'MrBeast quyết' not in a.reason:
        sys.exit('upgrade-core cần lý do ghi "MrBeast quyết <ngày>: ..."')
    # A4 (tổng kết E001-E005): phân loại lần nâng; "cai-tien" (không phải luật Sếp, không phải lỗi chặn) chỉ trước bước 4b
    # (chưa có edl.json), vì sau đó mỗi lần nâng có thể kéo theo render lại và chấm lại chương (V14 mục 11)
    # B2 (Sếp duyệt 2026-12-08): luật Sếp chốt mới mặc định áp từ tập mở sau; chỉ đưa vào tập đang làm khi Sếp ghi rõ tập đó
    # F1 v5.2 (Sếp duyệt 2026-12-09, từ E008): tập đã vào/qua bước 4b bị chặn --kind sep trừ khi lý do có cụm "chấp nhận dừng tập"
    if a.kind == 'sep' and not ('Sếp' in a.reason and rz.code_of(ep) in a.reason and SEP_EXPLICIT.search(a.reason)):
        sys.exit(f'upgrade-core --kind sep bị từ chối: luật Sếp chốt mới mặc định áp từ tập mở sau. Chỉ nâng {rz.code_of(ep)} khi Sếp '
                 f'ghi rõ áp cho tập này; lý do phải chép lời đó, vd "MrBeast quyết 2026-12-08: Sếp ghi rõ áp cho {rz.code_of(ep)} ..."')
    if a.kind == 'sep' and rz.v52(ep) and _at_or_past_4b(ep) and 'chấp nhận dừng tập' not in a.reason.lower():
        sys.exit(f'upgrade-core --kind sep bị từ chối (F1 v5.2): {rz.code_of(ep)} đã vào/qua bước 4b. Tập đang chạy không chờ luật mới '
                 '(chỉ --kind chan cho lỗi chặn). Muốn áp luật Sếp sau 4b, lý do phải có cụm "chấp nhận dừng tập" (Sếp duyệt 2026-12-09)')
    if a.kind == 'cai-tien' and rz.past_4b(ep):
        sys.exit('upgrade-core --kind cai-tien bị từ chối: tập đã qua bước 4b (có edl.json). Cải tiến chờ tập sau; '
                 'luật Sếp chốt dùng --kind sep, lỗi máy chặn tập dùng --kind chan')
    old, new = rz.status(ep).get('core_ver'), rz.core_ver()
    after_render = (ep / 'build' / 'episode.json').exists()
    rz.set_status(ep, core_ver=new)
    rz.log(ep, f'upgrade-core [{a.kind}{", sau render" if after_render else ""}] {old} → {new}: {a.reason}')
    import json  # noqa: PLC0415
    (ep / 'qa').mkdir(exist_ok=True)
    with (ep / 'qa' / 'upgrade_core.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'ts': rz.now(), 'kind': a.kind, 'from': old, 'to': new, 'after_render': after_render,
                            'reason': a.reason}, ensure_ascii=False) + '\n')
    print(f'core_ver {old} → {new}')
    r = sigs.auto_carry_scan(ep, a.reason)  # A0: chương chỉ đổi mã bộ mẫu thì chờ carry tự động sau render, khỏi chấm lại
    if r['ready']:
        print('chương chỉ đổi mã bộ mẫu (render lại là máy tự đo khung và carry): ' + ', '.join(f'{c} ({k})' for c, k in r['ready'].items()))
    if r['recheck']:
        print('chương đổi nội dung, phải chấm lại: ' + ', '.join(r['recheck']))
    if r['ready'] or r['recheck']:
        rz.log(ep, f'upgrade-core: chờ carry tự động {", ".join(r["ready"]) or "-"}; chấm lại {", ".join(r["recheck"]) or "-"}')


def cmd_phan_vai(a):
    """Ngoại lệ phân vai v5 theo tập (tập số nhỏ hơn roles_v5.from vẫn chạy v5 từ bước còn lại). Lý do phải ghi "Sếp quyết" hoặc
    "MrBeast quyết"; ghi status.yaml phan_vai=v5 + log.md. Tập đã khai thì không đổi gì thêm."""
    ep = rz.episode_dir(a.episode)
    if 'Sếp quyết' not in a.reason and 'MrBeast quyết' not in a.reason:
        sys.exit('phan-vai cần lý do ghi "Sếp quyết <ngày>: ..." hoặc "MrBeast quyết <ngày>: ..."')
    if rz.status(ep).get('phan_vai') == 'v5':
        print('tập đã khai phan_vai: v5')
        return
    rz.set_status(ep, phan_vai='v5')
    rz.log(ep, f'phan-vai: bật phân vai v5 cho tập này (ngoại lệ theo tập): {a.reason}')
    print('phan_vai: v5')


def cmd_floor(a):
    """Sàn tư liệu thật riêng theo tập (luật cứng 1): ghi ô floor_override của status.yaml. Sàn là luật của Sếp: lý do phải ghi
    "Sếp quyết <ngày>: ...", không sàn nào dưới rz.FLOOR_MIN. coverage.py, plan_lint.py và người chấm Gemini đọc qua rz.floors().
    --clear trả tập về sàn chung (config v3)."""
    ep = rz.episode_dir(a.episode)
    if a.clear:
        with rz.ep_lock(ep):
            st = rz.status(ep)
            old = st.pop('floor_override', None)
            st['updated'] = rz.now()
            rz.save_yaml(ep / 'status.yaml', st)
        rz.log(ep, f'bỏ sàn tư liệu thật riêng {old}, về sàn chung: {a.reason}')
        print('đã bỏ floor_override, tập dùng sàn chung')
        return
    ov = {k: v for k, v in (('video_min_total', a.total), ('video_min_first6', a.first6), ('video_min_window', a.window))
          if v is not None}
    ov['by'] = a.reason
    bad = rz.floor_problem(ov)
    if bad:
        sys.exit(bad)
    ov['set'] = rz.now()
    rz.set_status(ep, floor_override=ov)
    F = rz.floors(ep)
    rz.log(ep, f'đặt sàn tư liệu thật riêng: cả tập {F["video_min_total"]:.0%}, 6 phút đầu {F["video_min_first6"]:.0%}, '
               f'mỗi đoạn 6 phút sau {F["video_min_window"]:.0%}; {a.reason}')
    print(f'floor_override {rz.code_of(ep)}: cả tập {F["video_min_total"]:.0%}, 6 phút đầu {F["video_min_first6"]:.0%}, '
          f'mỗi đoạn 6 phút sau {F["video_min_window"]:.0%}')


def stop_gate(st):
    reason = st.get('can_sep_reason') or ''
    m = re.match(r'^(\S+)\s+(?:quá trần|lặp lại|thiếu sàn)', reason)
    return m.group(1) if m else ('sheet' if reason.startswith('ảnh ghép') else '')


def policy_check(ep, key, gate):
    """'' nếu mục bảng soạn sẵn áp được cho lần dừng hiện tại; ngược lại lý do phải hỏi MrBeast/Sếp."""
    P = rz.load_yaml(rz.CORE / 'policy.yaml')
    m = (P.get('muc') or {}).get(key)
    st = rz.status(ep)
    reason = st.get('can_sep_reason') or ''
    if not st.get('can_sep'):
        return 'tập không dừng'
    if m is None:
        return f'không có mục {key} trong core/policy.yaml'
    if 'lỗi 2 lần' in reason:
        return 'cổng Neon High lỗi kỹ thuật: hỏi MrBeast'
    if not gate or gate.split(':')[0] != m['cong']:
        return f'mục {key} cho cổng {m["cong"]}, tập đang dừng ở {gate or "?"}'
    them = int(m.get('them', 0))
    if them > 0:
        cur_cap = rz.gate_cap(ep, gate)
        hard_mx = rz.hard_max_rounds()
        if cur_cap is not None and cur_cap + them > hard_mx:
            return (f'cổng {gate} đã ở trần cứng {cur_cap}/{hard_mx} vòng (v1.2.0): bảng soạn sẵn không được bơm quá tổng '
                    f'{hard_mx} vòng; báo Sếp mở ngoại lệ --by sep')
    used = len(re.findall(rf'áp bảng mục {re.escape(key)} cho {re.escape(gate)}:', (ep / 'log.md').read_text(encoding='utf-8')))
    if used >= int(m.get('toi_da', 1)):
        return f'mục {key} đã áp {used}/{m.get("toi_da", 1)} lần cho {gate}: hỏi MrBeast'
    G = [g for g in rz.gates(ep) if g['gate'] == gate and g['verdict'] in ('ĐẠT', 'KHÔNG ĐẠT')]
    sev = [int(x) for x in re.findall(r'lỗi nặng (\d+)', G[-1].get('note') or '')] if G else []
    if key == 'chuong-loi-nhe' and (not sev or sev[0] != 0):
        return 'lượt chấm cuối còn lỗi nặng: không phải tình huống "chỉ lỗi nhẹ"'
    if key == 'chuong-xac-nhan-diem':
        if not sev or sev[0] != 0:
            return 'lượt chấm cuối còn lỗi nặng: không phải tình huống "chỉ thiếu điểm"'
        if 'có phạm vi' in (G[-1].get('note') or ''):
            return 'lượt cuối là lượt có phạm vi, không phải lượt xác nhận toàn chương'
    if key in ('chuong-loi-nang-moi', 'chuong-thieu-tu-lieu') and (not sev or sev[0] == 0):
        return 'lượt chấm cuối không có lỗi nặng: dùng chuong-loi-nhe'
    return ''


STEPS = [  # (bước, tiền tố cổng)
    ('kich-ban', ('promise', 'facts', 'script-machine', 'script', 'coverage-machine', 'coverage')),
    ('thu-ten-giong', ('lexicon', 'voice-machine', 'voice')),
    ('ke-hoach-canh-anh-ghep', ('plan-lint', 'prep-assets', 'sheet-run', 'asset')),
    ('thumbnail-metadata', ('thumbnail', 'thumbnail-gpt', 'thumbnail-vidiq', 'meta')),
    ('cham-chuong', ('frame-check:', 'chapter:')),
    ('ban-cuoi-chot', ('audio-master', 'render-check', 'final', 'vs-reference', 'package')),
]


def _step_from_gates(ep, G: list[dict], st: dict) -> str:
    """F9 v5.2: suy ra bước thực tế của tập từ cổng thật (tránh ô step trong status.yaml bị kẹt ở 4b-ke-hoach)."""
    if str(st.get('step', '')).startswith('trong-kho') or st.get('published'):
        return str(st.get('step') or 'trong-kho')
    if (ep / 'qa' / 'signoff.json').exists():
        return '6c-chot'
    stages = [
        (('promise', 'facts', 'script', 'coverage', 'hook'), '3-kich-ban'),
        (('lexicon', 'voice'), '4a-giong'),
        (('plan-lint', 'reuse'), '4b-ke-hoach'),
        (('prep-assets', 'asset', 'sheet'), '4c-4d-dung'),
        (('audio-master', 'frame-check:', 'chapter:'), '4e-chuong'),
        (('render-check', 'final', 'vs-reference', 'package', 'meta'), '6-ban-cuoi'),
    ]
    best = -1
    for g in G:
        for i, (pre, _) in enumerate(stages):
            if any(g['gate'].startswith(x) for x in pre):
                best = max(best, i)
    return stages[best][1] if best >= 0 else str(st.get('step') or '2-tu-lieu')


def _dead_time(ep, G_all: list[dict], lt: list) -> dict:
    """F9 v5.2: tách thời gian chết (chet_phut) theo 3 lý do: cho_luat, cho_nguoi, cho_hang_doi_nang (+ khac, tong).
    - cho_hang_doi_nang: tổng phút ghi bởi rz.heavy_slot trong log.md + các khoảng lặng >= 15p trước dòng heavy_slot.
    - cho_luat: các khoảng lặng >= 15p kết thúc tại upgrade-core / chờ luật.
    - cho_nguoi: các khoảng lặng >= 15p kết thúc tại gỡ cờ dừng / ngoại lệ / duyệt.
    - khac: khoảng lặng >= 15p không rõ nhóm trên."""
    logged_heavy = 0.0
    for _, x in lt:
        m = re.search(r'chờ hàng đợi nặng\s+([\d.]+)\s*phút', x)
        if m:
            logged_heavy += float(m.group(1))
    # gom nhãn sự kiện theo timestamp
    by_ts: dict = {}
    for g in G_all:
        t = _ts(g['ts'])
        lbl = f"override:{g['gate']}" if g['gate'].startswith('override:') else g['gate']
        by_ts.setdefault(t, []).append(lbl)
    for t, x in lt:
        by_ts.setdefault(t, []).append(x)
    ev = sorted(by_ts.items())
    cho_luat = cho_nguoi = gap_heavy = khac = 0.0
    for (ta, _), (tb, labels_b) in zip(ev, ev[1:]):
        dt_min = (tb - ta).total_seconds() / 60
        if dt_min < 15:
            continue
        blob = ' | '.join(labels_b).lower()
        if 'upgrade-core' in blob or 'chờ luật' in blob or 'luật mới' in blob:
            cho_luat += dt_min
        elif 'heavy_slot' in blob or 'hàng đợi nặng' in blob:
            gap_heavy += dt_min
        elif 'gỡ cờ dừng' in blob or 'ngoại lệ' in blob or 'override:' in blob or 'duyệt' in blob:
            cho_nguoi += dt_min
        else:
            khac += dt_min
    cho_hang_doi = max(logged_heavy, gap_heavy)
    return {
        'cho_luat': round(cho_luat),
        'cho_nguoi': round(cho_nguoi),
        'cho_hang_doi_nang': round(cho_hang_doi),
        'khac': round(khac),
        'tong': round(cho_luat + cho_nguoi + cho_hang_doi + khac),
    }


def _ts(x):
    import datetime as dt  # noqa: PLC0415
    return dt.datetime.fromisoformat(x)


def _cluster_minutes(timestamps: list, gap_min: float | None = None) -> int:
    """V10 (v5.4): tổng thời lượng các cụm sự kiện liền kề, ngắt cụm khi khoảng nghỉ > gap_min (mặc định 30 phút)
    để time_min từng bước không bị phình giả khi sửa muộn."""
    if len(timestamps) < 2:
        return 0
    if gap_min is None:
        gap_min = float((rz.CFG.get('v54') or {}).get('metrics_cluster_gap_min', 30.0))
    ts = sorted(timestamps)
    total_s = 0.0
    c0 = prev = ts[0]
    for cur in ts[1:]:
        if (cur - prev).total_seconds() / 60.0 > gap_min:
            total_s += (prev - c0).total_seconds()
            c0 = cur
        prev = cur
    total_s += (prev - c0).total_seconds()
    return round(total_s / 60.0)


def metrics(ep):
    """Số đo một tập từ sổ cổng, nhật ký và lượt chạy model (bộ máy bản 5, đợt 1 phần 3; F9 v5.2; V10 v5.4). Không cần ghi tay."""
    import json  # noqa: PLC0415
    G_all = rz.gates(ep)
    G = [g for g in G_all if not g['gate'].startswith('override:')]
    logl = (ep / 'log.md').read_text(encoding='utf-8').splitlines() if (ep / 'log.md').exists() else []
    lt = [(_ts(m.group(1)), m.group(2)) for l in logl if (m := re.match(r'^- (\d{4}-\d\d-\d\dT[\d:]+) (.*)', l))]
    out = {'step': _step_from_gates(ep, G_all, rz.status(ep)), 'steps': {}, 'time_min': {}, 'gates': {}}
    gap_min = float((rz.CFG.get('v54') or {}).get('metrics_cluster_gap_min', 30.0))
    for name, pre in STEPS:
        gs = [g for g in G if any(g['gate'] == p or (p.endswith(':') and g['gate'].startswith(p)) for p in pre)]
        if gs:
            tss = [_ts(g['ts']) for g in gs]
            phut = _cluster_minutes(tss, gap_min=gap_min)
            wall_phut = round((max(tss) - min(tss)).total_seconds() / 60)
            out['steps'][name] = {'tu': gs[0]['ts'][11:16], 'den': gs[-1]['ts'][11:16], 'phut': phut,
                                  'wall_clock_phut': wall_phut,
                                  'luot': len(gs), 'truot': sum(g['verdict'] == 'KHÔNG ĐẠT' for g in gs)}
            out['time_min'][name] = phut
    for g in G:
        k = 'chapter' if g['gate'].startswith('chapter:') else g['gate']
        d = out['gates'].setdefault(k, {'luot': 0, 'truot': 0})
        d['luot'] += 1
        d['truot'] += g['verdict'] == 'KHÔNG ĐẠT'
    chs = {}
    for g in G:
        if g['gate'].startswith('chapter:'):
            c = chs.setdefault(g['gate'][8:], {'luot': 0, 'truot_luot_dau': None})
            c['luot'] += 1
            if c['truot_luot_dau'] is None:
                c['truot_luot_dau'] = g['verdict'] == 'KHÔNG ĐẠT'
    if chs:
        out['chuong'] = {'so_chuong': len(chs), 'luot': sum(c['luot'] for c in chs.values()),
                         'truot_luot_dau': sum(1 for c in chs.values() if c['truot_luot_dau']),
                         'nhieu_nhat': max(chs.items(), key=lambda kv: kv[1]['luot'])[0]}
    opened = next((t for t, x in lt if x.startswith('mở tập')), _ts(G[0]['ts']) if G else None)
    done = next((t for t, x in lt if x.startswith('giao kho')), None)
    if opened:
        end = done or (_ts(G[-1]['ts']) if G else opened)
        out['tong_phut'] = round((end - opened).total_seconds() / 60)
        out['wall_clock_phut'] = out['tong_phut']
        out['da_giao_kho'] = bool(done)
    # dừng: mỗi lần gỡ cờ, thời gian chờ = từ lượt chấm KHÔNG ĐẠT/LỖI gần nhất trước đó tới lúc gỡ
    stops = [(t, x) for t, x in lt if x.startswith('gỡ cờ dừng')]
    waits = []
    for t, x in stops:
        prev = [_ts(g['ts']) for g in rz.gates(ep) if g['verdict'] in ('KHÔNG ĐẠT', 'LỖI') and _ts(g['ts']) <= t]
        waits.append(round((t - max(prev)).total_seconds() / 60, 1) if prev else 0)
    sep = [g for g in rz.gates(ep) if g['gate'].startswith('override:') and g.get('by') in (rz.BY_SEP, rz.BY_MRBEAST)]
    out['dung'] = {'go_co': len(stops), 'ap_bang': sum('áp bảng mục' in x for _, x in stops),
                   'cho_nguoi': sum(1 for w in waits if w >= 5) + len(sep), 'phut_cho': round(sum(w for w in waits if w >= 5)),
                   'ngoai_le_sep': len(sep)}
    # thời gian làm thật và thời gian chờ (luồng v3, việc 0.10): xếp mọi sự kiện (lượt cổng, dòng nhật ký có giờ) theo thời gian;
    # khoảng trống < 15 phút tính là làm, >= 15 phút tính là chờ/dừng (đồng hồ = làm + chờ)
    ev = sorted({_ts(g['ts']) for g in rz.gates(ep)} | {t for t, _ in lt})
    gaps = [(b - a).total_seconds() / 60 for a, b in zip(ev, ev[1:])]
    out['lam_that_phut'] = round(sum(g for g in gaps if g < 15))
    out['cho_phut'] = round(sum(g for g in gaps if g >= 15))
    out['chet_phut'] = _dead_time(ep, G_all, lt)
    tts = sum(int(m.group(1)) for _, x in lt for m in [re.search(r'\((\d+) ký tự(?: TTS)?\)|(\d+) ký tự TTS', x)] if m and m.group(1))
    tts += sum(int(m.group(1)) for _, x in lt for m in [re.search(r', (\d+) ký tự TTS', x)] if m)
    led = ep / 'qa' / 'tts_ledger.jsonl'
    if led.exists():
        tts = max(tts, sum(json.loads(l).get('chars', 0) for l in led.read_text(encoding='utf-8').splitlines() if l.strip()))
    runs = [json.loads(l) for l in (ep / 'qa' / 'gemini_runs.jsonl').read_text(encoding='utf-8').splitlines()] \
        if (ep / 'qa' / 'gemini_runs.jsonl').exists() else []
    gpt = (ep / 'qa' / 'gpt_review.jsonl').read_text(encoding='utf-8').splitlines() if (ep / 'qa' / 'gpt_review.jsonl').exists() else []
    script_chars = 0
    sp = rz.script_path(ep)
    if sp.exists():
        sc = rz.parse_script(sp.read_text(encoding='utf-8'))
        lex = rz.load_lexicon()
        script_chars = sum(len(rz.tts_text(rz.seg_text(it), lex)) for ch in sc['chapters'] for it in ch['items'] if it['type'] == 'seg')
    neon = sum(1 for r in runs if r.get('model') == rz.CFG['models']['gemini_high'])
    if script_chars and (ep / 'voice').is_dir() and any((ep / 'voice').glob('*.mp3')) and tts < script_chars:
        out['tts_ghi_chu'] = f'bộ đếm {tts} ký tự < kịch bản {script_chars}: giọng lượt đầu tạo ở phiên khác hoặc từ cache; tính tối thiểu = kịch bản'
        tts = script_chars
    out['dung_luong'] = {'tts_ky_tu': tts, 'tts_ky_tu_kich_ban': script_chars, 'tts_gap': round(tts / script_chars, 2) if script_chars else None,
                         'gemini_luot': len(runs), 'gemini_phut': round(sum(r.get('secs') or 0 for r in runs) / 60),
                         'neon_high_luot': neon, 'gpt_ban_ghi': len(gpt),
                         'vidiq_luot': sum(1 for g in rz.gates(ep) if g['gate'] == 'thumbnail-vidiq'),
                         'anh_ai': len(rz.ai_images(ep))}  # chỉ ảnh AI (origin, sổ lỗi 80)
    price = rz.CFG.get('cost_unit') or {}
    d = out['dung_luong']
    parts = {'tts': (price.get('tts_usd_per_1k_chars'), d['tts_ky_tu'] / 1000), 'gemini': (price.get('gemini_usd_per_call'), d['gemini_luot']),
             'gpt': (price.get('gpt_usd_per_record'), d['gpt_ban_ghi']), 'anh_ai': (price.get('image_usd'), d['anh_ai']),
             'vidiq': (price.get('vidiq_usd_per_call'), d['vidiq_luot'])}
    out['tien_usd'] = {k: (round(p * n, 2) if p is not None else None) for k, (p, n) in parts.items()}
    known = [v for v in out['tien_usd'].values() if v is not None]
    out['tien_usd']['tong_da_biet_gia'] = round(sum(known), 2) if known else None
    up = ep / 'qa' / 'upgrade_core.jsonl'  # A4: số lần nâng core theo loại, tách trước/sau lần render đầu
    if up.exists():
        U = [json.loads(l) for l in up.read_text(encoding='utf-8').splitlines() if l.strip()]
        out['nang_core'] = {k: {'truoc_render': sum(1 for u in U if u['kind'] == k and not u.get('after_render')),
                                'sau_render': sum(1 for u in U if u['kind'] == k and u.get('after_render'))}
                            for k in ('sep', 'chan', 'cai-tien') if any(u['kind'] == k for u in U)}
    if opened:
        out['token_claude'] = claude_tokens(opened, done or (_ts(G[-1]['ts']) if G else opened))
    out['opus_budget'] = opus_turn_budget(ep, turns_override=(out.get('token_claude') or {}).get('luot'))
    return out


def opus_logged_turns(ep: Path) -> int:
    """Đọc tổng lượt Opus đã ghi nhận trong qa/opus_turns.jsonl (nếu có)."""
    p = ep / 'qa' / 'opus_turns.jsonl'
    if not p.exists():
        return 0
    import json  # noqa: PLC0415
    tot = 0
    for line in p.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        tot += int(r.get('turns') or 0)
    return tot


def opus_turn_budget(ep: Path, turns_override: int | None = None) -> dict:
    """Space Studio Core v1.2.0: kiểm quỹ lượt gọi Opus của 1 tập (cảnh báo sớm >= 400, dừng cứng >= 600)."""
    lg = rz.CFG.get('loop_guards') or {}
    warn_lim = int(lg.get('opus_turns_warn', 400))
    base_hard = int(lg.get('opus_turns_hard_stop', 600))
    st = rz.status(ep) if (Path(ep) / 'status.yaml').exists() else {}
    sep_bonus = max(0, int(st.get('sep_opus_budget_bonus') or 0))
    hard_lim = base_hard + sep_bonus
    if turns_override is not None:
        turns = int(turns_override)
    else:
        import datetime as dt  # noqa: PLC0415
        G = rz.gates(ep)
        opened = None
        if st.get('created'):
            try:
                opened = dt.datetime.fromisoformat(str(st['created'])[:19])
            except ValueError:
                opened = None
        if opened is None and G:
            opened = _ts(G[0]['ts'])
        jsonl_turns = 0
        if opened is not None:
            jsonl_turns = int((claude_tokens(opened, dt.datetime.now()) or {}).get('luot') or 0)
        turns = max(jsonl_turns, opus_logged_turns(ep), int(st.get('opus_turns_used') or 0))
    level = 'STOP' if turns >= hard_lim else ('WARN' if turns >= warn_lim else 'OK')
    detail = (f'{turns}/{hard_lim} lượt Opus (cảnh báo ≥ {warn_lim}, dừng cứng ≥ {hard_lim}'
              + (f', Sếp cộng +{sep_bonus}' if sep_bonus else '') + ')')
    return {
        'turns': turns,
        'warn': warn_lim,
        'hard_stop': hard_lim,
        'base_hard_stop': base_hard,
        'sep_bonus': sep_bonus,
        'level': level,
        'ok': turns < hard_lim,
        'detail': detail,
    }


def cmd_opus_budget(a):
    ep = rz.episode_dir(a.episode)
    ob = opus_turn_budget(ep)
    print(f"Quỹ lượt Opus {rz.code_of(ep)}: [{ob['level']}] {ob['detail']}")
    if not ob['ok']:
        sys.exit(76)


def claude_tokens(t0, t1) -> dict:
    """Luồng v4: token Claude của worktree tập trong khoảng mở tập → giao kho, đọc nhật ký phiên ~/.claude/projects/<thư mục>/.
    Giờ nhật ký là UTC; giờ tập là giờ máy. Chỉ đếm khi một worktree chạy một tập (luật cứng 16: một tập một nhánh)."""
    import datetime as dt  # noqa: PLC0415
    import json  # noqa: PLC0415
    d = Path.home() / '.claude' / 'projects' / re.sub(r'[^A-Za-z0-9]', '-', str(rz.ROOT))
    tot = {'luot': 0, 'doc_ngu_canh': 0, 'ghi_ngu_canh': 0, 'dau_ra': 0}
    if not d.exists():
        return tot
    a, b = (t.astimezone(dt.timezone.utc) if t.tzinfo else t.astimezone().astimezone(dt.timezone.utc) for t in (t0, t1))
    seen: dict[str, tuple[int, int, int, int]] = {}  # mid -> (rank, doc_ngu_canh, ghi_ngu_canh, dau_ra)
    anon_idx = 0
    for f in list(d.glob('*.jsonl')) + list(d.glob('*/subagents/*.jsonl')):
        for line in f.open(encoding='utf-8', errors='ignore'):
            if '"usage"' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            m = r.get('message') or {}
            u = m.get('usage') if isinstance(m, dict) else None
            ts = r.get('timestamp')
            if not u or not ts:
                continue
            t = dt.datetime.fromisoformat(ts.replace('Z', '+00:00'))
            if not a <= t <= b:
                continue
            mid = str(m.get('id') or '')
            if not mid:
                anon_idx += 1
                mid = f'_anon_{f.name}_{anon_idx}'
            doc_in = int(u.get('cache_read_input_tokens') or 0)
            ghi_in = int(u.get('cache_creation_input_tokens') or 0) + int(u.get('input_tokens') or 0)
            out_tok = int(u.get('output_tokens') or 0)
            rank = out_tok * 10**9 + int(u.get('cache_creation_input_tokens') or 0) + doc_in
            prev = seen.get(mid)
            if prev is None or rank >= prev[0]:
                seen[mid] = (rank, doc_in, ghi_in, out_tok)
    tot['luot'] = len(seen)
    for _, doc_in, ghi_in, out_tok in seen.values():
        tot['doc_ngu_canh'] += doc_in
        tot['ghi_ngu_canh'] += ghi_in
        tot['dau_ra'] += out_tok
    return tot


def cmd_metrics(a):
    ep = rz.episode_dir(a.episode)
    m = metrics(ep)
    if a.save:
        rz.set_status(ep, metrics=m, time_min=m['time_min'], step=m['step'])
    import yaml  # noqa: PLC0415
    print(yaml.safe_dump(m, allow_unicode=True, sort_keys=False, width=140))
    miss = [k for k, v in m.get('tien_usd', {}).items() if v is None and k != 'tong_da_biet_gia']
    if miss:
        print(f'chưa có giá đơn vị cho: {", ".join(miss)} (core/config.yaml cost_unit; MrBeast điền)')


def cmd_policy(a):
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    if not st.get('can_sep'):
        print('tập không dừng')
        return
    gate = stop_gate(st)
    P = rz.load_yaml(rz.CORE / 'policy.yaml')
    print(f"dừng ở {gate or '?'}: {st.get('can_sep_reason')}")
    for k, m in (P.get('muc') or {}).items():
        why = policy_check(ep, k, gate)
        if not why:
            print(f'- ÁP ĐƯỢC {k}: {m["dieu_kien"]} → {m["lam"]}')
        elif m['cong'] == (gate or '').split(':')[0]:
            print(f'- không áp {k}: {why}')
    print('Ngoài bảng thì hỏi MrBeast:', '; '.join(P.get('hoi_mrbeast') or []))


def cmd_resume(a):
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    bonus = dict(st.get('cap_bonus') or {})
    sep_ov = dict(st.get('sep_cap_override') or {})
    by = str(getattr(a, 'by', 'mrbeast') or 'mrbeast').strip().lower()
    g = a.gate or stop_gate(st)
    if a.policy:
        why = policy_check(ep, a.policy, g)
        if why:
            sys.exit(f'không áp được bảng mục {a.policy}: {why}. Báo MrBeast/Sếp.')
        if len(a.reason) < 15:
            sys.exit('--reason phải ghi đã sửa gì')
    # Space Studio Core v1.2.0 (item 79): chốt chặn cứng quỹ lượt Opus & trần ≤ 3 vòng
    hard_mx = rz.hard_max_rounds()
    extra_updates: dict = {}
    if g == 'opus-budget':
        if by != 'sep' or 'Sếp quyết' not in a.reason or len(a.reason.strip()) < 15:
            sys.exit(f'CHẶN (v1.2.0): quỹ lượt Opus đã chạm trần dừng cứng — chỉ Sếp mở thêm bằng: '
                     f'status.py resume {rz.code_of(ep)} --gate opus-budget --by sep --reason "Sếp quyết <ngày>: <lý do>"')
        step_add = int((rz.CFG.get('loop_guards') or {}).get('opus_sep_bonus_step', 200))
        extra_updates['sep_opus_budget_bonus'] = max(0, int(st.get('sep_opus_budget_bonus') or 0)) + step_add
    elif g:
        g_is_vidiq_pa = g.startswith('thumbnail-vidiq:PA')
        cur_cap = rz.gate_cap(ep, g)
        used = rz.gate_used_rounds(ep, g) if cur_cap is not None else 0
        # kiểm tra có đang bơm vượt trần cứng hard_mx (=3) hay không
        over_hard = g_is_vidiq_pa or (cur_cap is not None and (cur_cap >= hard_mx or used >= hard_mx))
        if over_hard:
            if by != 'sep' or 'Sếp quyết' not in a.reason or len(a.reason.strip()) < 15:
                sys.exit(f'CHẶN CỨNG (v1.2.0): cổng {g} đã chạm trần cứng {hard_mx} vòng (hiện {used}/{cur_cap or hard_mx}). '
                         'Cấm tự động hoặc điều phối viên (MrBeast) bơm cap_bonus vượt tổng 3 vòng! '
                         f'Chỉ Sếp mở ngoại lệ tường minh bằng: status.py resume {rz.code_of(ep)} --gate {g} --by sep '
                         '--reason "Sếp quyết <ngày>: <lý do>"')
            sep_ov[g] = max(0, int(sep_ov.get(g, 0))) + 1
            extra_updates['sep_cap_override'] = sep_ov
            if g == 'plan-lint':
                pst = ep / 'qa' / 'plan_lint_state.json'
                if pst.exists():
                    s0 = rz.load_json(pst, {}) or {}
                    s0['aborted_repeat'] = False
                    s0['last_err_sig'] = ''
                    rz.save_json(pst, s0)
        elif cur_cap is not None:
            # cổng có trần nền < 3 (vd sheet=2): cho phép bơm tối đa lên đúng hard_mx (=3), không bao giờ quá 3
            if cur_cap + 1 > hard_mx:
                sys.exit(f'CHẶN CỨNG (v1.2.0): không được bơm cap_bonus cổng {g} vượt quá {hard_mx} vòng.')
            bonus[g] = max(0, int(bonus.get(g, 0))) + 1
        elif g not in ('coverage',):
            bonus[g] = max(0, int(bonus.get(g, 0))) + 1
    if rz.v3(ep):  # trần cứng cả tập (luồng v3): quá trần thì chỉ MrBeast/Sếp gỡ, phải rà nguyên nhân trước mỗi lần gỡ vượt trần
        n = unflag_count(ep)
        cap = rz.CFG['v3']['unflag_max']
        has_auth = ('MrBeast quyết' in a.reason) or (by == 'sep' and 'Sếp quyết' in a.reason)
        if n >= cap and not has_auth:
            sys.exit(f'tập đã gỡ cờ/ngoại lệ {n} lần, trần cả tập {cap} ("tập có vấn đề"): chỉ MrBeast/Sếp gỡ tiếp, lý do ghi '
                     '"MrBeast quyết <ngày>: ..." (hoặc --by sep "Sếp quyết <ngày>: ..."), và ghi một dòng sổ lỗi cho nguyên nhân')
        if n >= cap and rz.v4(ep) and not cause_review_after_cap(ep, cap):
            sys.exit(f'tập đã gỡ cờ/ngoại lệ {n} lần (trần {cap}): từ lần thứ {cap + 1} phải rà nguyên nhân CẢ TẬP trước '
                     '(A15 tổng kết E001-E005): status.py ra-nguyen-nhan <mã> --text "<nhóm lỗi lặp lại, nguyên nhân gốc, cách chặn '
                     'cho phần còn lại của tập>"')
    rz.set_status(ep, can_sep=False, can_sep_reason='', cap_bonus=bonus, **extra_updates)
    if a.policy:
        rz.log(ep, f'gỡ cờ dừng: áp bảng mục {a.policy} cho {g}: {a.reason} (core/policy.yaml, bộ máy bản 5)')
    elif by == 'sep':
        rz.log(ep, f'gỡ cờ dừng [NGOẠI LỆ SẾP --by sep cho {g or "tập"}]: {a.reason}')
    else:
        rz.log(ep, f'gỡ cờ dừng (thêm 1 lượt cho {g or "không cổng nào"}): {a.reason}')
    print('đã gỡ can_sep')


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list')
    for n in ('show', 'dieu9', 'signoff', 'policy', 'opus-budget'):
        sub.add_parser(n).add_argument('episode')
    p = sub.add_parser('metrics')
    p.add_argument('episode')
    p.add_argument('--save', action='store_true', help='ghi vào status.yaml (metrics, time_min)')
    p = sub.add_parser('override')
    p.add_argument('episode')
    p.add_argument('--gate', required=True)
    p.add_argument('--reason', required=True)
    p.add_argument('--by', choices=['opus', 'sep', 'mrbeast'], default='opus',
                   help='sep: Sếp quyết; mrbeast: MrBeast quyết thay Sếp; cho qua cổng Neon High ở đúng bản đã chấm')
    p = sub.add_parser('carry', help='mang kết quả chấm chương sang bản chỉ khác mã bộ mẫu (sổ lỗi 63)')
    p.add_argument('episode')
    p.add_argument('--chapter', required=True)
    p.add_argument('--code-commit', default='', help='commit git của core/remotion lúc chấm chương (chế độ code)')
    p.add_argument('--mode', choices=['code', 'overlay'], default='code',
                   help='code: chỉ mã bộ mẫu đổi (sổ lỗi 63); overlay: chỉ lớp chữ phủ đổi (sổ lỗi 68)')
    p.add_argument('--base-commit', default='', help='overlay: commit có edl.json/oton.yaml của bản đã được chấp nhận')
    p.add_argument('--base-clips', default='', help='overlay: file "<cảnh>.json <hash>" chụp mã băm clip bản đã chấp nhận')
    p.add_argument('--gpt', default='', help='overlay: file bằng chứng GPT soi khung đổi (trong thư mục tập)')
    p.add_argument('--neon', default='', help='overlay: file bằng chứng Neon High xem nhanh (trong thư mục tập)')
    p.add_argument('--allow-scene', default='', help='overlay: cảnh đổi hình thật theo quyết định người duyệt (vd s202), phải được GPT '
                   'duyệt ảnh ghép ở bản hiện tại; giữ id và mốc')
    p.add_argument('--from-sig', default='', help='chữ ký đã chấm ĐẠT (mặc định: bản ĐẠT gần nhất)')
    p.add_argument('--by', choices=['sep', 'mrbeast'], default='mrbeast')
    p.add_argument('--reason', required=True)
    p = sub.add_parser('ra-nguyen-nhan', help='A15: rà nguyên nhân cả tập khi đã chạm trần gỡ cờ (bắt buộc từ lần gỡ thứ 7, E006+)')
    p.add_argument('episode')
    p.add_argument('--text', required=True)
    p = sub.add_parser('upgrade-core')
    p.add_argument('episode')
    p.add_argument('--kind', required=True, choices=['sep', 'chan', 'cai-tien'],
                   help='sep = luật Sếp chốt; chan = lỗi máy chặn tập; cai-tien = cải tiến khác (bị từ chối khi tập đã qua 4b)')
    p.add_argument('--reason', required=True)
    p = sub.add_parser('phan-vai', help='bật phân vai v5 cho một tập số nhỏ (Sếp/MrBeast quyết)')
    p.add_argument('episode')
    p.add_argument('--reason', required=True)
    p = sub.add_parser('floor', help='sàn tư liệu thật riêng của tập (chỉ Sếp quyết; luật cứng 1)')
    p.add_argument('episode')
    p.add_argument('--total', type=float, help='sàn cả tập (vd 0.65)')
    p.add_argument('--first6', type=float, help='sàn 6 phút đầu')
    p.add_argument('--window', type=float, help='sàn mỗi đoạn 6 phút sau')
    p.add_argument('--clear', action='store_true', help='bỏ sàn riêng, về sàn chung')
    p.add_argument('--reason', required=True, help='"Sếp quyết <ngày>: ..."')
    p = sub.add_parser('vidiq')
    p.add_argument('episode')
    p.add_argument('--score', type=float)
    p.add_argument('--thumb', help='tên file trong goi-dang/thumb/')
    p.add_argument('--pending', action='store_true', help='thiếu credit: tự gắn thumb_hold_vidiq=true (v4.9/v5.3/v2.0), bắt buộc kèm --balance < --need, --error, hoặc --approval')
    p.add_argument('--error', default='', help='v5.3: chuỗi lỗi trả về từ vidIQ; nếu là hết credit/quota thì tự gắn thumb_hold_vidiq=true không dựng can_sep')
    p.add_argument('--balance', type=int, default=None, help='v5.3: số dư credit vidIQ; nếu < --need thì tự gắn thumb_hold_vidiq=true không dựng can_sep')
    p.add_argument('--need', type=int, default=10, help='v5.3: số credit tối thiểu cần cho lượt chấm thumbnail (mặc định 10)')
    p.add_argument('--approval', default='', help='v2.0: mã/ghi chú duyệt của MrBeast/Sếp khi dùng --pending bỏ qua vidIQ')
    p.add_argument('--reason', default='')
    p.add_argument('--vong3', default='', help='lượt chấm thứ 3 trở đi của một phương án (luật v5.7 mục 3.6): "<MrBeast duyệt ..., lý do>"')
    p.add_argument('--hook-approved', action='store_true', help='v2.0: xác nhận ảnh dùng đúng Hook Sếp đã chốt (cho phép ngưỡng 65-69 khi đã tối ưu hình ≥ 1 vòng)')
    p.add_argument('--opt-round', type=int, default=0, help='v2.0: số vòng đã tối ưu tương phản/bố cục của ảnh này (≥ 1 để áp ngưỡng 65-69 cho Hook Sếp chốt)')
    p.add_argument('--sep-hook-change', default='', help='v2.0: lý do Sếp duyệt đổi Hook text đã chốt (cấm tự đổi Hook để chạy điểm vidIQ)')
    p.add_argument('--by', default='', help='người gọi vidIQ MCP (vd "vidIQ (Neon Medium)", "agy mcp", mặc định "vidIQ (Sonnet)")')
    p = sub.add_parser('thumb-offer', help='trình đúng 2 phương án thumbnail (luật v5.4: giao kho cả 2, Sếp chọn khi đăng)')
    p.add_argument('episode')
    p.add_argument('--p1', required=True, help='phương án 1 (bản MrBeast khuyên), tên file trong goi-dang/thumb/')
    p.add_argument('--p2', required=True, help='phương án 2 (khác hướng rõ), tên file trong goi-dang/thumb/')
    p.add_argument('--why1', default='')
    p.add_argument('--why2', default='')
    p.add_argument('--text1', default='', help='chữ trên ảnh P1 kèm nghĩa tiếng Việt')
    p.add_argument('--bien1', default='', help='biến thể P1: A (vật thể) / B (con người) / C (dữ liệu), mục 3.4; bắt buộc từ E006')
    p.add_argument('--bien2', default='', help='biến thể P2 (A/B/C)')
    p.add_argument('--vi1', default='', help='nghĩa tiếng Việt chữ trên ảnh P1 cho tên file (mặc định lấy phần ngoặc của --text1)')
    p.add_argument('--vi2', default='', help='như --vi1 cho P2')
    p.add_argument('--text2', default='', help='chữ trên ảnh P2 kèm nghĩa tiếng Việt')
    p.add_argument('--nguon1', default='', help='ảnh nền P1 (id footage/ảnh + giấy phép), để ghi log khi dọn')
    p.add_argument('--nguon2', default='')
    p.add_argument('--khac2', default='', help='luật v5.7 mục 3.6: PA2 dưới 80 (≥ 70) phải khác hướng rõ: "<chủ thể|bố cục|cảm xúc>: <khác gì PA1>"')
    p = sub.add_parser('thumb-choice', help='ghi lựa chọn thumbnail nếu Sếp có chọn (không bắt buộc, luật v5.4)')
    p.add_argument('episode')
    p.add_argument('--pick', required=True, choices=['1', '2', 'both'], help='both: Sếp chọn chạy Test & Compare cả 2')
    p.add_argument('--note', required=True, help='Sếp chọn ở đâu, lúc nào')
    p = sub.add_parser('resume')
    p.add_argument('episode')
    p.add_argument('--gate', default='', help='cổng được mở tiếp (mặc định đọc từ lý do dừng)')
    p.add_argument('--policy', default='', help='mục trong core/policy.yaml (bảng soạn sẵn; không được bơm vượt tổng 3 vòng)')
    p.add_argument('--by', choices=['mrbeast', 'sep'], default='mrbeast',
                   help='v1.2.0: mở vượt trần cứng 3 vòng hoặc nới quỹ lượt Opus BẮT BUỘC --by sep kèm "Sếp quyết" trong --reason')
    p.add_argument('--reason', required=True)
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd.replace('-', '_')}"](a)


if __name__ == '__main__':
    main()
