"""Giao tập vào kho trên Drive, dọn máy, ghi sổ kho (bộ máy bản 4, bước 6d; GPT 6.2 sol Low chạy, chỉ sau khi Opus chốt).

  .venv/bin/python core/scripts/deliver.py E001 [--dry-run]       # lên Drive, đối chiếu dung lượng, ghi docs/kho.md, hẹn xóa sau 12 giờ
  .venv/bin/python core/scripts/deliver.py --purge-due [--dry-run] # xóa media trên máy của các tập đã quá hạn giữ (Drive còn khớp)
  .venv/bin/python core/scripts/deliver.py published E001 --channel Raumzeugen --date 2026-12-20 --video-id <11 ký tự>   # Sếp đăng xong: chuyển thư mục, ghi sổ
  .venv/bin/python core/scripts/deliver.py restore E001        # lấy lại nguyên liệu từ Drive + tải lại tư liệu (sửa sau khi đã dọn máy)
  .venv/bin/python core/scripts/deliver.py thumb E006 [--dry-run]   # giao thumbnail còn treo (vào kho khi chưa có điểm vidIQ)
  .venv/bin/python core/scripts/deliver.py dich E006 [--dry-run]    # đưa/cập nhật riêng bản dịch tiếng Việt cho tập đã vào kho

- Chỉ chạy khi qa/signoff.json có và sha khớp bản cuối, metadata, phụ đề, thumbnail hiện tại (chống giao bản chưa chốt).
- Đích: rclone `<drive.remote>:<drive.kho>/<Mã> - <Tiêu đề chính>/` (config.yaml). Không tạo link công khai.
- Tên video: `<Tiêu đề chính>.mp4`, giống tiêu đề (Sếp yêu cầu 2026-12-05): dấu ":" đổi thành " –", bỏ ký tự cấm \\ / * ? " < > |.
  Tên thật ghi vào cột Ghi chú của docs/kho.md.
- Bản dịch tiếng Việt (Sếp chốt 2026-12-07, mọi tập): thiếu goi-dang/ban-dich-vi.md hoặc dịch chưa đủ/lệch bản gốc
  (ban_dich.py --check) là chưa đủ kho, không giao. Tên trên kho: `<Tiêu đề chính> - ban dich tieng Viet.md`.
- Gói sau đăng (luật v5.8, từ E008, config pack_v58.kho_from): goi-dang/sau-dang.md có 4 mục `## Angepinnter Kommentar`,
  `## Bình luận ghim (dịch Việt)`, `## End screen`, `## Playlist` (một trong pack_v58.playlists); thiếu là chưa đủ kho.
- Sau khi giao: ghi đoạn tư liệu đã dùng vào docs/footage-used.tsv (máy lọc trùng cho tập sau), purge_at = giờ giao + 12 giờ.
- Xóa media: mọi file mp4/mov/mp3/wav/png/jpg/webp + build/ + media/ của tập; giữ file chữ (md, yaml, json, srt) để còn sổ sách.
- Thumbnail (luật tiêu đề/thumbnail v5.4, Sếp chốt 2026-12-06, thay v5.0): KHÔNG chờ Sếp chọn. Đã thumb-offer đúng 2 phương án
  (đúng mã băm lúc trình, đủ cổng, điểm vidIQ trong tên) là giao kho cả 2, tên v5.3 `<mã>_thumb_PA<n>-<mô tả>-vidiq<điểm>-vi-<nghĩa
  không dấu>.jpg`; Sếp tự chọn khi đăng. Sếp có ghi pick (status.py thumb-choice, không bắt buộc) trước khi giao thì chỉ giao bản
  được chọn. Thiếu điểm vidIQ thì phần thumbnail chưa giao (giữ ở máy, `deliver.py thumb` sau khi chấm), `published` bị chặn.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import ban_dich
import rz
import sigs

D = rz.CFG['drive']
P58 = rz.CFG.get('pack_v58') or {}
SAU_DANG = 'goi-dang/sau-dang.md'


def _sau_dang_parts() -> dict[str, str]:
    p58 = rz.CFG.get('pack_v58') or {}
    pinned = str(p58.get('pinned_heading') or '## Angepinnter Kommentar')
    return {
        pinned: 'bình luận ghim ngôn ngữ chính (câu hỏi gợi tranh luận gần cuối video)',
        '## Bình luận ghim (dịch Việt)': 'bản dịch tiếng Việt của bình luận ghim',
        '## End screen': 'gợi ý video end screen cùng mạch chủ đề',
        '## Playlist': 'danh sách phát',
    }


SAU_DANG_PARTS = _sau_dang_parts()


def sau_dang_problems(ep) -> list[str]:
    """Gói sau đăng (từ pack_v58.kho_from): bình luận ghim + Việt, gợi ý end screen, danh sách phát hợp lệ."""
    p58 = rz.CFG.get('pack_v58') or {}
    if rz.ep_num(ep) < int(p58.get('kho_from', 8)):
        return []
    p = ep / SAU_DANG
    if not p.exists():
        return [f'thiếu {SAU_DANG} (bình luận ghim + Việt, gợi ý end screen, danh sách phát; sổ tay C.5)']
    txt = p.read_text(encoding='utf-8')
    out = []
    for h, why in _sau_dang_parts().items():
        i = txt.find(h)
        body = txt[i + len(h):].split('\n## ')[0].strip() if i >= 0 else ''
        if not body:
            out.append(f'{SAU_DANG}: thiếu hoặc trống mục "{h}" ({why})')
        elif h == '## Playlist' and not any(pl in body for pl in p58.get('playlists', [])):
            out.append(f'{SAU_DANG}: danh sách phát phải là một trong {p58.get("playlists")}')
    return out
MEDIA = {'.mp4', '.mov', '.mp3', '.wav', '.png', '.jpg', '.jpeg', '.webp', '.m4a', '.f32'}


def title_of(ep):
    md = (ep / 'goi-dang' / 'metadata.md').read_text(encoding='utf-8')
    m = re.search(r'^\|\s*1\s*\|\s*([^|]+?)\s*\|', md, re.M)
    if not m:
        return rz.code_of(ep)
    t = re.sub(r'\s*:\s*', ' – ', m.group(1).strip())
    return re.sub(r'[\\/*?"<>|]', '', t).strip()


def _guard_rclone(dest: str) -> None:
    if os.environ.get('RZ_TEST_NO_REAL_DRIVE') == '1' and not str(dest).startswith(':local:'):
        sys.exit(f'CHẶN AN TOÀN TEST: cấm gọi rclone tới Drive thật ({dest}) khi RZ_TEST_NO_REAL_DRIVE=1')


def lsjson(dest):
    _guard_rclone(dest)
    r = subprocess.run(['rclone', 'lsjson', dest], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return {x['Name']: x['Size'] for x in json.loads(r.stdout)}


def drive_md5(dest) -> dict:
    """{tên file: md5} trên Drive (rclone lsjson --hash). Rỗng khi lỗi hoặc remote không trả md5."""
    _guard_rclone(dest)
    r = subprocess.run(['rclone', 'lsjson', '--hash', '--hash-type', 'MD5', dest], capture_output=True, text=True)
    try:
        return {x['Name']: (x.get('Hashes') or {}).get('md5', '').lower() for x in json.loads(r.stdout)}
    except Exception:  # noqa: BLE001
        return {}


def local_md5(path: Path) -> str:
    import hashlib  # noqa: PLC0415
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()


def md5_verify(ep, dest, video) -> str:
    """'' nếu video trên Drive khớp md5 bản ở máy; ngược lại lý do. B7 (Sếp duyệt 2026-12-08): điều kiện xóa media sớm hơn 12 giờ."""
    src = ep / 'render' / 'final.mp4'
    if not src.exists():
        return 'không còn render/final.mp4 ở máy để đối chiếu md5'
    remote = drive_md5(dest).get(video)
    if not remote:
        return f'Drive không trả md5 của {video}'
    return '' if remote == local_md5(src) else f'md5 {video} trên Drive khác bản ở máy'


def file_ids(dest):
    _guard_rclone(dest)
    r = subprocess.run(['rclone', 'lsjson', dest], capture_output=True, text=True)
    try:
        return {x['Name']: x.get('ID') for x in json.loads(r.stdout)}
    except Exception:  # noqa: BLE001
        return {}


def kho_update(code, **cells):
    p = rz.ledger_path('kho', 'docs/kho.md')
    lines = p.read_text(encoding='utf-8').splitlines()
    head = next(i for i, l in enumerate(lines) if l.startswith('| Mã |'))
    cols = [c.strip() for c in lines[head].strip('|').split('|')]
    for i, l in enumerate(lines):
        if re.match(rf'^\|\s*{code}\s*\|', l):
            vals = [c.strip() for c in l.strip('|').split('|')]
            vals += [''] * (len(cols) - len(vals))
            for k, v in cells.items():
                vals[cols.index(k)] = v
            lines[i] = '| ' + ' | '.join(vals) + ' |'
            break
    else:
        sys.exit(f'không thấy dòng {code} trong docs/kho.md')
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def drive_url(dest):
    """Link Drive thật của thư mục tập (chỉ người có quyền mở được; không tạo link công khai)."""
    _guard_rclone(dest)
    parent, name = dest.rsplit('/', 1)
    r = subprocess.run(['rclone', 'lsjson', '--dirs-only', parent], capture_output=True, text=True)
    try:
        hit = next(x for x in json.loads(r.stdout) if x['Name'] == name)
        return f"https://drive.google.com/drive/folders/{hit['ID']}"
    except Exception:  # noqa: BLE001
        return ''


def record_music(ep):
    """Ghi bài nhạc đã dùng theo tập và bộ áo vào docs/music-used.tsv (plan_lint cảnh báo bài lặp trong 5 tập cùng kênh)."""
    p = rz.ledger_path('music_used', 'docs/music-used.tsv')
    code, skin = rz.code_of(ep), rz.status(ep).get('skin') or rz.default_skin()
    rows = [l for l in p.read_text(encoding='utf-8').splitlines()[1:] if l and not l.startswith(code + '\t')] if p.exists() else []
    for m in rz.load_json(ep / 'build' / 'audio_plan.json', {}).get('music', []):
        rows.append(f"{code}\t{skin}\t{m['file']}")
    p.write_text('episode\tskin\tfile\n' + '\n'.join(rows) + '\n', encoding='utf-8')


def check_signoff(ep):
    sig = rz.load_json(ep / 'qa' / 'signoff.json')
    if not sig:
        sys.exit('chưa có qa/signoff.json: Opus chưa chốt (status.py signoff)')
    now = {'final_sha': rz.file_sha(ep / 'render' / 'final.mp4', 16), 'metadata_sha': rz.file_sha(ep / 'goi-dang' / 'metadata.md', 16),
           'srt_sha': rz.file_sha(rz.srt_path(ep), 16),
           'thumbs': {sigs.thumb_base(p.name): rz.file_sha(p, 16) for p in rz.thumbs(ep)}}  # tên gốc: đổi tên theo điểm vidIQ không phải đổi ảnh
    sig = dict(sig, thumbs={sigs.thumb_base(n): h for n, h in (sig.get('thumbs') or {}).items()})
    if sigs.thumb_choice_active(ep):  # v5.0/v5.4: bản không chọn có thể đã dọn (Sếp có ghi pick); file còn lại phải đúng mã băm lúc chốt
        th = now.pop('thumbs')
        bad = [n for n, h in th.items() if (sig.get('thumbs') or {}).get(n) != h]
        if bad:
            sys.exit(f'thumbnail đã đổi sau khi Opus chốt ({", ".join(bad)}): phải trình Sếp và chốt lại')
    diff = [k for k in now if now[k] != sig.get(k)]
    if diff:
        sys.exit(f'file đã đổi sau khi Opus chốt ({", ".join(diff)}): phải chốt lại')


def thumb_plan(ep, thumbs):
    """[(file, tên trên kho)] cho thumbnail sẽ giao, và lý do giữ lại ('' nếu giao được). Sếp chốt 2026-12-06: tên trên kho mang
    điểm vidIQ và nghĩa tiếng Việt của chữ trên ảnh (<mã>_thumb_<tên gốc>-vidiq<điểm>-vi-<nghĩa không dấu>.jpg; nghĩa lấy từ
    qa/thumb_choice.json, thumb-offer bắt buộc có); thumbnail chưa có điểm vidIQ không vào kho."""
    code, sc, vi = rz.code_of(ep), sigs.vidiq_scores(ep), sigs.thumb_vi(ep)
    miss = [p.name for p in thumbs if sc.get(p.name) is None]
    if miss:
        return [], f"thumbnail chưa có điểm vidIQ ({', '.join(miss)})"
    offer = (sigs.thumb_choice(ep).get('offer') or {}) if sigs.thumb_choice_active(ep) else {}
    num = {sigs.thumb_base(o.get('file', '')): k for k, o in offer.items()}  # số phương án theo thứ tự đã trình (1 = bản khuyên)
    return [(p, sigs.kho_thumb_name(code, sigs.pa_name(p.name, num[sigs.thumb_base(p.name)]) if sigs.thumb_base(p.name) in num else p.name,
                                    sc[p.name], vi.get(sigs.thumb_base(p.name), ''))) for p in thumbs], ''


def chosen_thumbs(ep):
    """Luật v5.4: danh sách file thumbnail được giao: cả 2 phương án đã thumb-offer (không chờ Sếp chọn), hoặc bản Sếp chọn nếu
    Sếp có ghi pick; None khi chưa trình đúng 2 phương án. Tập trước mốc: mọi thumbnail."""
    if not sigs.thumb_choice_active(ep):
        return rz.thumbs(ep)
    tc = sigs.thumb_choice(ep)
    offer = tc.get('offer') or {}
    if len(offer) != 2:
        return None
    pick = tc.get('pick') or [offer[k]['file'] for k in sorted(offer)]
    sig = rz.load_json(ep / 'qa' / 'signoff.json') or {}
    locked = {sigs.thumb_base(k): h for k, h in (sig.get('thumbs') or {}).items()}
    cur = {sigs.thumb_base(p.name): p for p in rz.thumbs(ep)}
    out = []
    for n in pick:
        p = cur.get(sigs.thumb_base(n))
        if not p:
            sys.exit(f"thiếu goi-dang/thumb/{n} ({'bản Sếp chọn' if tc.get('pick') else 'phương án đã trình'})")
        if locked.get(sigs.thumb_base(n)) != rz.file_sha(p, 16):
            sys.exit(f'{n} khác bản đã trình Sếp và chốt: trình lại')
        out.append(p)
    return out


def kho_note(ep, video, video_url, sig_pending):
    st = rz.status(ep)
    note = f'Video: {video}' + (f' ({video_url})' if video_url else '')
    if sigs.thumb_choice_active(ep):
        tc = sigs.thumb_choice(ep)
        if not st.get('thumb_delivered'):
            if not st.get('thumb_hold_vidiq'):
                note += '; THUMBNAIL CHƯA GIAO: chưa trình đủ 2 phương án (status.py thumb-offer, rồi deliver.py thumb)'
        elif tc.get('pick'):
            num = {sigs.thumb_base(o.get('file', '')): k for k, o in (tc.get('offer') or {}).items()}
            shown = [sigs.pa_name(n, num[sigs.thumb_base(n)]) if sigs.thumb_base(n) in num else n for n in tc['pick']]
            note += f"; Thumbnail: Sếp chọn {'+'.join(tc.get('pick_keys') or [])} ({', '.join(shown)})"  # tên PA theo kho (Fable vòng 3)
        else:
            note += '; Thumbnail: 2 phương án (PA1 khuyên), Sếp chọn khi đăng'
    if st.get('thumb_hold_vidiq') and not st.get('thumb_delivered'):
        why_v = sig_pending or st.get('thumb_hold_vidiq_reason') or 'chưa chấm'
        note += f"; THUMBNAIL CHƯA VÀO KHO: chưa có điểm vidIQ ({why_v}); chấm rồi deliver.py thumb"
    return note


def record_footage(ep):
    p = rz.ledger_path('footage_used', 'docs/footage-used.tsv')
    new = not p.exists()
    foot = rz.load_yaml(ep / 'footage.yaml')
    cuts = rz.load_json(ep / 'build' / 'cuts.json', [])
    code = rz.code_of(ep)
    old = [r for r in csv.DictReader(p.open(encoding='utf-8'), delimiter='\t')] if not new else []
    old = [r for r in old if r['episode'] != code]
    rows = old + [{'episode': code, 'source': foot[c['src']].get('url') or Path(foot[c['src']]['file']).name,
                   'in': f"{c['in']:.2f}", 'out': f"{rz.src_span(c)[1]:.2f}", 'scene': c['id']} for c in cuts]
    with p.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['episode', 'source', 'in', 'out', 'scene'], delimiter='\t')
        w.writeheader()
        w.writerows(rows)


def deliver(a):
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    check_signoff(ep)
    bad_vi = ban_dich.problems(ep)
    if bad_vi:
        sys.exit('chưa đủ kho, bản dịch tiếng Việt: ' + '; '.join(bad_vi))
    bad_sd = sau_dang_problems(ep)
    if bad_sd:
        sys.exit('chưa đủ kho, gói sau đăng: ' + '; '.join(bad_sd))
    if rz.v4(ep) and not (rz.status(ep).get('metrics') or {}).get('steps'):  # A6 tổng kết E001-E005: số đo tập là đầu vào tổng kết
        sys.exit('chưa đủ kho: thiếu số đo tập (status.yaml metrics). Chạy status.py metrics <mã> --save rồi giao lại')
    sig_pending = (rz.load_json(ep / 'qa' / 'signoff.json') or {}).get('vidiq_pending')
    code, title = rz.code_of(ep), title_of(ep)
    drv = D  # tôn trọng deliver.D khi test ghi đè sang :local
    if os.environ.get('RZ_TEST_NO_REAL_DRIVE') == '1' and drv.get('remote') != ':local':
        sys.exit(f"CHẶN AN TOÀN TEST: cấm chạm Drive thật ({drv.get('remote')}) khi RZ_TEST_NO_REAL_DRIVE=1")
    p58 = rz.CFG.get('pack_v58') or {}
    ch_suf = (rz.CFG.get('meta') or {}).get('chapter_file_suffix', 'kapitel.txt')
    dest = f"{drv['remote']}:{drv['kho']}/{code} - {title}"
    video = f'{title}.mp4'
    plan = [(ep / 'render' / 'final.mp4', video), (ep / 'goi-dang' / 'metadata.md', f'{code}_metadata.md'),
            (rz.srt_path(ep), f'{code}_{rz.srt_name()}'), (ep / 'goi-dang' / 'chapters.txt', f'{code}_{ch_suf}'),
            (ep / ban_dich.REL, title + ban_dich.SUFFIX)]
    if rz.ep_num(ep) >= int(p58.get('kho_from', 8)):
        plan.append((ep / SAU_DANG, f'{code}_sau-dang.md'))
    thumbs = chosen_thumbs(ep)
    if thumbs is None:
        print('chưa trình đúng 2 phương án thumbnail (status.py thumb-offer): giao video và gói chữ, CHƯA giao thumbnail')
    tplan, why_hold = thumb_plan(ep, thumbs or [])
    hold = bool(thumbs) and bool(why_hold)
    if hold:
        print(f'{why_hold}: giao video và gói chữ, CHƯA giao thumbnail; thumbnail giữ ở máy')
        thumbs = None
    plan += tplan if thumbs else []
    plan += [(ep / 'footage.yaml', f'{code}_quellen.yaml'), (ep / 'goi-dang' / 'preview.png', f'{code}_chot-mat.png')]
    miss = [str(s) for s, _ in plan if not s.exists()]
    if miss:
        sys.exit('thiếu file: ' + ', '.join(miss))
    for s, t in plan:
        print(f'{"(thử) " if a.dry_run else ""}{s.relative_to(ep)} → {dest}/{t}')
    if a.dry_run:
        return
    for s, t in plan:
        _guard_rclone(dest)
        r = subprocess.run(['rclone', 'copyto', str(s), f'{dest}/{t}'], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f'rclone lỗi {t}: {r.stderr[-300:]}')
    # nguyên liệu khó tạo lại (giọng đã duyệt, ảnh AI, ảnh tham chiếu): giữ trên Drive để sửa tập sau khi máy đã dọn
    for sub in ('voice', 'media/img', 'media/ref'):
        if (ep / sub).exists() and any((ep / sub).iterdir()):
            r = subprocess.run(['rclone', 'copy', str(ep / sub), f'{dest}/nguyen-lieu/{sub}'], capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(f'rclone lỗi nguyên liệu {sub}: {r.stderr[-300:]}')
    sizes = lsjson(dest)
    bad = [t for s, t in plan if not sizes or sizes.get(t) != s.stat().st_size]
    if bad:
        sys.exit(f'dung lượng trên Drive không khớp: {bad}')
    bad_md5 = md5_verify(ep, dest, video)
    if bad_md5.startswith('md5'):
        sys.exit(f'{bad_md5}: tải lên hỏng, giao lại')
    url = drive_url(dest)
    vids = file_ids(dest)
    video_url = f"https://drive.google.com/file/d/{vids[video]}/view" if vids.get(video) else ''
    record_music(ep)
    purge = (dt.datetime.now() + dt.timedelta(hours=D['purge_hours'])).isoformat(timespec='minutes')
    st = rz.set_status(ep, drive_link=dest, drive_url=url, drive_video=video, drive_video_url=video_url, purge_at=purge,
                       drive_md5_ok='' if bad_md5 else rz.now(),
                       step='trong-kho', thumb_delivered=rz.now() if thumbs else '', thumb_hold_vidiq=hold,
                       **({'thumb_hold_vidiq_reason': ''} if thumbs else {}))
    dur = st.get('duration_s') or 0
    kho_update(code, **{'Nhóm độ dài': st.get('length_group') or '', 'Thời lượng': f'{int(dur) // 60}:{int(dur) % 60:02d}',
                        'Ngày xong': rz.now()[:10], 'Trạng thái': 'trong kho', 'Link Drive': url or dest,
                        'Ghi chú': kho_note(ep, video, video_url, sig_pending)})
    record_footage(ep)
    live = rz.active_reviews(ep)  # sổ lỗi 77: lượt chấm đang chạy thì giữ qa/runs (bản sao người chấm đang xem/nghe)
    if live:
        print(f"CẢNH BÁO: {len(live)} lượt chấm đang chạy ({', '.join(x.get('who', '?') for x in live)}): giữ qa/runs, dọn sau")
    for d in ('qa/chapters', 'qa/review', 'build/chunks') + (() if live else ('qa/runs',)):
        shutil.rmtree(ep / d, ignore_errors=True)
    rz.log(ep, f'giao kho {dest}; xóa media trên máy sau {purge}'
           + ('' if thumbs else f"; thumbnail CHƯA giao ({why_hold if hold else 'chưa thumb-offer'}), giữ ở máy"))
    print(f'đã giao {len(plan)} file → {url or dest}; video: {video} {video_url}; hẹn xóa media {purge}')


def deliver_thumb(a):
    """Giao phần thumbnail còn treo cho tập đã vào kho (thiếu điểm vidIQ, hoặc chưa thumb-offer lúc giao): cả 2 phương án đã
    trình, hoặc bản Sếp chọn nếu Sếp có ghi pick (luật v5.4)."""
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    dest = st.get('drive_link')
    if not dest:
        sys.exit('tập chưa giao kho: chạy deliver.py <mã> (thumbnail Sếp chọn đi cùng)')
    if st.get('thumb_delivered'):
        sys.exit(f"thumbnail đã giao ({st['thumb_delivered']})")
    if not rz.load_json(ep / 'qa' / 'signoff.json'):  # video có thể đã bị purge 12 giờ xóa: chỉ kiểm mã băm thumbnail (chosen_thumbs)
        sys.exit('chưa có qa/signoff.json')
    thumbs = chosen_thumbs(ep)
    if thumbs is None:
        sys.exit('chưa trình đúng 2 phương án thumbnail: status.py thumb-offer <mã> ...')
    code = rz.code_of(ep)
    plan, why_hold = thumb_plan(ep, thumbs)
    if why_hold:
        sys.exit(f'{why_hold}: chấm vidIQ (status.py vidiq <mã> --score N --thumb <file>) rồi chạy lại')
    for s, t in plan:
        print(f'{"(thử) " if a.dry_run else ""}{s.relative_to(ep)} → {dest}/{t}')
    if a.dry_run:
        return
    for s, t in plan:
        _guard_rclone(dest)
        r = subprocess.run(['rclone', 'copyto', str(s), f'{dest}/{t}'], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f'rclone lỗi {t}: {r.stderr[-300:]}')
    sizes = lsjson(dest)
    bad = [t for s, t in plan if not sizes or sizes.get(t) != s.stat().st_size]
    if bad:
        sys.exit(f'dung lượng trên Drive không khớp: {bad}')
    rz.set_status(ep, thumb_delivered=rz.now(), thumb_hold_vidiq=False, thumb_hold_vidiq_reason='')
    sig_pending = (rz.load_json(ep / 'qa' / 'signoff.json') or {}).get('vidiq_pending')
    kho_update(code, **{'Ghi chú': kho_note(ep, st.get('drive_video', ''), st.get('drive_video_url', ''), sig_pending)})
    rz.log(ep, f"giao thumbnail ({', '.join(t for _, t in plan)}) → {dest}")
    print(f'đã giao thumbnail: {", ".join(t for _, t in plan)}')


def deliver_dich(a):
    """Đưa riêng bản dịch tiếng Việt vào thư mục của tập đã vào kho; không động file khác."""
    ep = rz.episode_dir(a.episode)
    dest = rz.status(ep).get('drive_link')
    if not dest:
        sys.exit('tập chưa giao kho: bản dịch đi cùng deliver.py <mã>')
    bad_vi = ban_dich.problems(ep)
    if bad_vi:
        sys.exit('bản dịch tiếng Việt: ' + '; '.join(bad_vi))
    src, name = ep / ban_dich.REL, title_of(ep) + ban_dich.SUFFIX
    print(f'{"(thử) " if a.dry_run else ""}{ban_dich.REL} → {dest}/{name}')
    if a.dry_run:
        return
    _guard_rclone(dest)
    r = subprocess.run(['rclone', 'copyto', str(src), f'{dest}/{name}'], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'rclone lỗi: {r.stderr[-300:]}')
    if (lsjson(dest) or {}).get(name) != src.stat().st_size:
        sys.exit(f'dung lượng trên Drive không khớp: {name}')
    rz.log(ep, f'giao bản dịch tiếng Việt → {dest}/{name}')


def early_ok(ep, st, free_gb: float, low_gb: float) -> str:
    """B7 (Sếp duyệt 2026-12-08): xóa media sớm hơn mốc 12 giờ khi video đã lên Drive, đối chiếu md5 xong và ổ trống dưới
    low_gb (30). Trả lời ghi log nếu được, '' nếu không."""
    if free_gb >= low_gb or not st.get('drive_link') or not st.get('drive_video'):
        return ''
    if not st.get('drive_md5_ok') and md5_verify(ep, st['drive_link'], st['drive_video']):
        return ''
    return f'xóa sớm hơn mốc 12 giờ (B7, Sếp duyệt 2026-12-08): ổ trống {free_gb} GB < {low_gb} GB, video trên Drive đã đối chiếu md5'


def purge(a):
    low = ((rz.CFG.get('v4') or {}).get('heavy') or {}).get('disk_low_gb', 30)
    free = rz.machine_state()['disk_free_gb']
    for sp in sorted(rz.EPISODES.glob('E*/status.yaml')):
        ep = sp.parent
        st = rz.status(ep)
        due = st.get('purge_at')
        if not due or st.get('purged'):
            continue
        early = ''
        if dt.datetime.fromisoformat(due) > dt.datetime.now():
            early = early_ok(ep, st, free, low)
            if not early:
                continue
            print(f'{ep.name}: {early}')
        sizes = lsjson(st['drive_link'])
        vid = next((k for k in (sizes or {}) if k.endswith('.mp4')), None)
        if not vid:
            print(f'{ep.name}: bỏ qua, Drive chưa thấy video ({st["drive_link"]})')
            continue
        files = [p for p in ep.rglob('*') if p.is_file() and p.suffix.lower() in MEDIA]
        if rz.active_reviews(ep):  # sổ lỗi 77: không xóa bản sao trong qa/runs khi lượt chấm còn chạy
            runs = ep / 'qa' / 'runs'
            files = [p for p in files if runs not in p.parents]
            print(f'{ep.name}: CẢNH BÁO có lượt chấm đang chạy: giữ qa/runs, dọn lần sau')
        if (sigs.thumb_choice_active(ep) or st.get('thumb_hold_vidiq')) and not st.get('thumb_delivered'):  # thumbnail chưa giao
            keep = ep / 'goi-dang' / 'thumb'
            files = [p for p in files if keep not in p.parents and p.name != 'thumb-chon.jpg']
            print(f'{ep.name}: giữ goi-dang/thumb/ (thumbnail chưa giao kho)')
        mb = sum(p.stat().st_size for p in files) / 2 ** 20
        print(f'{ep.name}: {"sẽ xóa" if a.dry_run else "xóa"} {len(files)} file media ({mb:,.0f} MiB)')
        if a.dry_run:
            continue
        for p in files:
            p.unlink()
        for d in ('build', 'media'):
            shutil.rmtree(ep / d, ignore_errors=True)
        rz.set_status(ep, purged=rz.now())
        rz.log(ep, f'xóa media trên máy ({mb:.0f} MiB), bản gốc ở Drive' + (f'; {early}' if early else ''))


def restore(a):
    """Lấy lại nguyên liệu của tập từ Drive (giọng, ảnh AI, ảnh tham chiếu) để sửa sau khi máy đã dọn; tư liệu thì
    footage.py refetch. Sau đó: timeline → plan_lint → mix_audio → prep_assets → render.py --restore-chunks (cache cảnh không đổi
    tách lại từ bản cuối) → render các chương cần sửa (skill dang-tai, "Sửa sau giao kho")."""
    ep = rz.episode_dir(a.episode)
    dest = rz.status(ep).get('drive_link')
    if not dest:
        sys.exit('tập chưa giao kho')
    _guard_rclone(dest)
    for sub in ('voice', 'media/img', 'media/ref'):
        subprocess.run(['rclone', 'copy', f'{dest}/nguyen-lieu/{sub}', str(ep / sub)], check=False)
    subprocess.run([sys.executable, str(Path(__file__).parent / 'footage.py'), 'refetch', str(ep)], check=True)
    rz.set_status(ep, purged='', purge_at='')
    rz.log(ep, 'lấy lại nguyên liệu từ Drive để sửa tập')
    print('đã lấy lại nguyên liệu; chạy lại timeline.py, mix_audio.py, prep_assets.py rồi render chương cần sửa')


def published(a):
    ep = rz.episode_dir(a.episode)
    st = rz.status(ep)
    ao_p = rz.ROOT / 'docs' / 'bo-ao.md'
    if ao_p.exists():
        ao = ao_p.read_text(encoding='utf-8')
        m = re.search(rf'^\|\s*`{re.escape(st.get("skin", ""))}`\s*\|\s*([^|]+?)\s*\|', ao, re.M)
        if m and m.group(1).strip() != a.channel:
            sys.exit(f'video mang bộ áo {st.get("skin")} của kênh {m.group(1).strip()}, không đăng lên {a.channel} (docs/bo-ao.md)')
    else:
        prof = rz.profile()
        exp_ch = prof.get('channel_name') or ''
        exp_sk = prof.get('default_skin') or ''
        if exp_ch and exp_sk and st.get('skin') == exp_sk and a.channel and a.channel != exp_ch:
            sys.exit(f'video mang bộ áo {st.get("skin")} của kênh {exp_ch}, không đăng lên {a.channel} (studio-profile.yaml)')
    if st.get('thumb_hold_vidiq') and not st.get('thumb_delivered'):
        sys.exit('thumbnail chưa giao kho (chưa có điểm vidIQ): status.py vidiq rồi deliver.py thumb trước khi đăng')
    if sigs.thumb_choice_active(ep) and not st.get('thumb_delivered'):
        sys.exit('thumbnail chưa giao kho (luật v5.4): status.py thumb-offer rồi deliver.py thumb trước khi đăng')
    src = st.get('drive_link')
    dest = f"{D['remote']}:{D['published']}/{a.channel}/{Path(src.split(':', 1)[1]).name}"
    if not a.dry_run:
        _guard_rclone(src)
        _guard_rclone(dest)
        r = subprocess.run(['rclone', 'moveto', src, dest], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f'rclone lỗi: {r.stderr[-300:]}')
    rz.set_status(ep, channel=a.channel, published=a.date, video_id=a.video_id, drive_link=dest, step='da-dang')
    kho_update(rz.code_of(ep), **{'Trạng thái': f'đã đăng: {a.channel}, {a.date}, videoId {a.video_id}', 'Link Drive': dest})
    rz.log(ep, f'Sếp đăng trên {a.channel} ngày {a.date} (videoId {a.video_id}); Drive chuyển sang {dest}')
    print('đã ghi đăng:', dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('args', nargs='*')
    ap.add_argument('--purge-due', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--channel', default='')
    ap.add_argument('--date', default='')
    ap.add_argument('--video-id', default='', help='published: mã video YouTube 11 ký tự (dang-tai đọc số liệu ngày 7/28 theo mã này)')
    a = ap.parse_args()
    if a.purge_due:
        return purge(a)
    if a.args[:1] == ['restore'] and len(a.args) == 2:
        a.episode = a.args[1]
        return restore(a)
    if a.args[:1] == ['thumb'] and len(a.args) == 2:
        a.episode = a.args[1]
        return deliver_thumb(a)
    if a.args[:1] == ['dich'] and len(a.args) == 2:
        a.episode = a.args[1]
        return deliver_dich(a)
    if a.args[:1] == ['published']:
        if not (len(a.args) == 2 and a.channel and a.date and re.fullmatch(r'[A-Za-z0-9_-]{11}', a.video_id)):
            sys.exit('published <mã> --channel <kênh> --date <YYYY-MM-DD> --video-id <mã YouTube 11 ký tự>')
        a.episode = a.args[1]
        return published(a)
    if len(a.args) != 1:
        sys.exit('deliver.py <mã> | thumb <mã> | dich <mã> | --purge-due | published <mã> --channel ... --date ...')
    a.episode = a.args[0]
    deliver(a)


if __name__ == '__main__':
    main()
