"""Mở tập mới sau khi Sếp chọn đề (và kênh đích, tức bộ áo): cấp mã E###, chép khung file, ghi dòng "đang làm" vào docs/kho.md.

  .venv/bin/python core/scripts/new_episode.py --slug apollo13-filter --topic "Apollo 13: der eckige Filter" --skin raumzeugen [--angle "..."]
In ra thư mục tập. Mã tập lấy số lớn nhất trong episodes/ và docs/kho.md cộng 1.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

import rz


def used_codes() -> set[int]:
    """Mã đã dùng ở mọi nơi: episodes/ của repo này và của MỌI worktree (tập đang làm nằm ở nhánh tập, chưa lên main), sổ kho, và tên
    nhánh ep/E###-… (cục bộ + origin). Thiếu nguồn nào cũng không sao: lấy hợp các nguồn còn lại (2026-12-07: trên main chỉ thấy
    E001-E003, mở tập mới bị cấp E004 trùng tập đang làm)."""
    import subprocess  # noqa: PLC0415
    roots = [rz.ROOT]
    try:
        wt = subprocess.run(['git', '-C', str(rz.ROOT), 'worktree', 'list', '--porcelain'], capture_output=True, text=True, timeout=10).stdout
        roots += [Path(l[9:]) for l in wt.splitlines() if l.startswith('worktree ')]
        br = subprocess.run(['git', '-C', str(rz.ROOT), 'branch', '-a', '--format=%(refname:short)'], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        br = ''
    nums = set()
    for r in roots:
        nums |= {int(m.group(1)) for p in (r / 'episodes').glob('E*') if (m := re.match(r'E(\d{3})_', p.name)) and int(m.group(1)) < 900}
    kho_p = rz.ledger_path('kho', 'docs/kho.md')
    kho = kho_p.read_text(encoding='utf-8') if kho_p.exists() else ''
    nums |= {int(n) for n in re.findall(r'^\|\s*E(\d{3})\s*\|', kho, re.M)}
    nums |= {int(n) for n in re.findall(r'(?:^|/)ep[/-][Ee](\d{3})\b', br, re.M)}
    return nums


def next_code() -> str:
    nums = used_codes()
    return f'E{(max(nums) if nums else 0) + 1:03d}'


def kho_add(code: str, topic: str, angle: str, skin: str, length_group: str = '') -> None:
    p = rz.ledger_path('kho', 'docs/kho.md')
    txt = p.read_text(encoding='utf-8')
    row = f'| {code} | {topic} | {angle} | {skin} | {length_group} |  |  | đang làm |  |  |'  # sổ lỗi 30: ghi nhóm độ dài
    lines = txt.splitlines()
    idx = max(i for i, l in enumerate(lines) if l.startswith('|'))
    lines.insert(idx + 1, row)
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def check_origin_main_uptodate(root: Path | None = None) -> str:
    """V8 (v5.4): kiểm tra HEAD phải chứa commit mới nhất của origin/main; trả lý do chặn nếu tụt sau, '' nếu đạt hoặc không có origin/main."""
    import subprocess  # noqa: PLC0415
    repo = str(root or rz.ROOT)
    chk = subprocess.run(['git', '-C', repo, 'rev-parse', '--verify', 'origin/main'],
                         capture_output=True, text=True, timeout=10)
    if chk.returncode != 0:
        return ''
    anc = subprocess.run(['git', '-C', repo, 'merge-base', '--is-ancestor', 'origin/main', 'HEAD'],
                         capture_output=True, text=True, timeout=10)
    if anc.returncode != 0:
        behind = subprocess.run(['git', '-C', repo, 'rev-list', '--count', 'HEAD..origin/main'],
                                capture_output=True, text=True, timeout=10).stdout.strip() or '?'
        return (f'nhánh hiện tại đang tụt sau origin/main {behind} commit (V8 v5.4): '
                'chạy `git fetch origin && git rebase origin/main` trước khi mở tập (hoặc truyền --allow-behind nếu cố ý)')
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug', required=True, help='chữ thường, gạch nối, không dấu')
    ap.add_argument('--topic', required=True)
    ap.add_argument('--angle', default='')
    lg_choices = [''] + list(rz.length_groups().keys())
    ap.add_argument('--length-group', default='', choices=lg_choices, help='nhóm độ dài từ phiếu đề xuất (hiến pháp Điều 7)')
    ap.add_argument('--title-approved', default='', help='tiêu đề Sếp đã duyệt cùng đề ở phiếu lô (bộ máy bản 5)')
    ap.add_argument('--title-by', default='', help='ai duyệt, ngày, nguồn phiếu (vd "Sếp, 2026-12-08, research/phieu-de-2026-12-08.md")')
    ap.add_argument('--skin', default=rz.default_skin(), help='bộ áo = kênh đích; Sếp chỉ định khi chọn đề')
    ap.add_argument('--code', default='', help='mã tập MrBeast cấp (vd E006); bỏ trống thì máy lấy số lớn nhất đã dùng + 1')
    ap.add_argument('--allow-dirty-core', action='store_true', help='chỉ cho tập giả E9xx khi thử core/')
    ap.add_argument('--allow-behind', action='store_true', help='V8 v5.4: bỏ qua chặn tụt sau origin/main (chỉ khi thử/ngoại lệ)')
    ap.add_argument('--skip-preflight', action='store_true', help='V7 v5.4: bỏ qua pre-flight tài nguyên/credit (khi chạy test offline)')
    ap.add_argument('--mode', choices=['adapt', 'standalone'], default='standalone', help='chế độ tập EN để tính đệm quỹ tuần Claude ($35/$60)')
    ap.add_argument('--phieu', default='', help='phiếu đề Sếp đã duyệt (research/phieu-de-<ngày>.md); kèm --de')
    ap.add_argument('--de', default='', help='số đề trong phiếu (vd 3): ước tư liệu thật < 75%% thì ghi sàn đề nghị Sếp đã duyệt '
                                         'vào status.yaml floor_override; phiếu thiếu sàn thì không mở tập (Sếp duyệt 2026-12-08)')
    a = ap.parse_args()
    if bool(a.phieu) != bool(a.de):
        sys.exit('--phieu và --de đi cùng nhau')
    if not a.allow_behind:
        behind_err = check_origin_main_uptodate(rz.ROOT)
        if behind_err:
            sys.exit(behind_err)
    if not a.skip_preflight:
        import doctor  # noqa: PLC0415
        pf = doctor.preflight(mode=a.mode)
        print(doctor.format_preflight(pf))
        if not pf['ok']:
            if pf.get('en_quota') and not pf['en_quota']['ok']:
                import runner  # noqa: PLC0415
                eq = pf['en_quota']
                hf = runner.write_weekly_limit_checkpoint(
                    None,
                    {'matched': eq['detail'], 'reset_hint': f"chờ quỹ 7 ngày dưới ${eq['cap_usd'] - eq['de_reserve_usd'] - eq['en_buffer_usd']:,.0f}"},
                    session=f'new_episode ({a.slug})',
                )
                print(f'CHẶN QUỸ TUẦN EN (mã thoát 75): dừng sạch, không mở tập khi vượt trần bảo vệ kênh Đức (checkpoint: {hf}).', file=sys.stderr)
                sys.exit(75)
            sys.exit('Pre-flight chưa đạt (có mục ĐỎ): xử lý trước khi mở tập hoặc truyền --skip-preflight khi chạy test offline.')
    fov = None
    if a.phieu:
        import phieu_de  # noqa: PLC0415
        fov = phieu_de.floor_override(Path(a.phieu), a.de, a.title_by or rz.now()[:10])
    if not re.fullmatch(r'[a-z0-9-]+', a.slug):
        sys.exit('slug chỉ gồm a-z, 0-9, gạch nối')
    import subprocess  # noqa: PLC0415  luồng v3 (luật cứng 16): không mở tập khi core/ có thay đổi chưa commit
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'core'], cwd=rz.ROOT, capture_output=True, text=True).stdout.strip()
    dirty = [l for l in dirty.splitlines() if not any(x in l for x in rz.DATA_SHARED)]
    if dirty and not a.allow_dirty_core:
        sys.exit('core/ có thay đổi chưa commit (luật cứng 16: một tập chạy trên một bản core/ đã commit):\n' + '\n'.join(dirty[:10]))
    code = a.code.upper() if a.code else next_code()
    if a.code:
        if not re.fullmatch(r'E\d{3}', code):
            sys.exit('--code dạng E006')
        if int(code[1:]) in used_codes():
            sys.exit(f'{code} đã dùng (worktree, nhánh ep/ hoặc docs/kho.md)')
    if list(rz.EPISODES.glob(f'{code}_*')):
        sys.exit(f'{code} đã có trong episodes/')
    ep = rz.EPISODES / f'{code}_{a.slug}'
    shutil.copytree(rz.CORE / 'templates' / 'episode', ep)
    if rz.script_name() != 'script.de.md' and (ep / 'script.de.md').exists():
        (ep / 'script.de.md').rename(ep / rz.script_name())
    # Phủ bộ template riêng của kênh (vd profile/templates/episode cho EN: metadata.md tiếng Anh, script.en.md)
    tpl_rel = rz.profile().get('episode_templates')
    if tpl_rel:
        tpl_dir = Path(tpl_rel) if Path(tpl_rel).is_absolute() else (rz.ROOT / tpl_rel)
        if tpl_dir.is_dir():
            for src_f in sorted(tpl_dir.rglob('*')):
                if src_f.is_file():
                    dst_f = ep / src_f.relative_to(tpl_dir)
                    dst_f.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_f, dst_f)
    for d in ('voice', 'media/raw', 'media/img', 'media/ref', 'media/oton', 'qa', 'render', 'goi-dang/thumb'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    for f in ep.rglob('*'):
        if f.is_file() and f.suffix in ('.md', '.yaml', '.json'):
            t = f.read_text(encoding='utf-8')
            t = t.replace('{CODE}', code).replace('{SLUG}', a.slug).replace('{TOPIC}', a.topic).replace('{DATE}', rz.now()[:10])
            f.write_text(t, encoding='utf-8')
    rz.set_status(ep, angle=a.angle, skin=a.skin, length_group=a.length_group, step='2-tu-lieu', core_ver=rz.core_ver(),
                  **({'title_approved': a.title_approved, 'title_approved_by': a.title_by} if a.title_approved else {}))
    if fov:
        rz.set_status(ep, floor_override=dict(fov, set=rz.now()))
        rz.log(ep, f"sàn tư liệu thật riêng từ phiếu đề: cả tập {fov.get('video_min_total'):.0%}, 6 phút đầu {fov.get('video_min_first6'):.0%}, "
                   f"mỗi đoạn 6 phút sau {fov.get('video_min_window'):.0%}; {fov['by']}")
    kho_add(code, a.topic, a.angle, a.skin, a.length_group)
    rz.log(ep, f'mở tập {code} ({a.topic}); Sếp chọn đề')
    import roles  # noqa: PLC0415
    if roles.applies(ep):  # luồng v5 (Sếp chốt 2026-12-07): ghi phân vai vào tập để điều phối/đo theo bước
        o = roles.orchestrator()
        rz.set_status(ep, phan_vai='v5', dieu_phoi=o['model'])
        rz.log(ep, f"phân vai v5: điều phối {o['model']} ({o['effort']}), dự phòng {roles.orchestrator(vidiq=True)['model']}; "
                   'gói phiên Opus bằng pack.py, người chạy máy theo runner.py (core/runner_perms.yaml)')
    print(ep)


if __name__ == '__main__':
    main()
