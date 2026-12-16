"""Nghiệm thu đợt 0A luồng v3 (research/pipeline-v3-proposal.md mục 4 "Nghiệm thu đợt 0"). Chạy lại mỗi lần sửa core/.

  RZ_E002=<thư mục tập E002 có media> RZ_E001=<thư mục tập E001> .venv/bin/python core/tests/test_v3_0a.py [--tmp <thư mục thử>]

Không ghi gì vào episodes/: mọi ca chạy trên bản chép (đặt mã E9xx để theo luật v3) trong thư mục thử; media chỉ nối tắt từng file
(đọc), cache dHash ghi vào bản chép. Ca nào cần nguồn/GPT mà không có thì ghi BỎ QUA, không tính ĐẠT.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import rz  # noqa: E402

RESULTS = []


def case(name, ok, detail=''):
    RESULTS.append((name, 'ĐẠT' if ok is True else ('BỎ QUA' if ok is None else 'KHÔNG ĐẠT'), detail))
    print(f"[{RESULTS[-1][1]}] {name}{': ' + detail if detail else ''}")


def fixture(src: Path, dst: Path, with_media=True):
    """Chép tập (file chữ + build/*.json), nối tắt từng file media/raw (đọc), không chép render/clip."""
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    for f in src.iterdir():
        if f.is_file():
            shutil.copy2(f, dst / f.name)
    for d in ('qa',):
        (dst / d).mkdir()
    shutil.copy2(src / 'qa' / 'gates.jsonl', dst / 'qa' / 'gates.jsonl') if (src / 'qa' / 'gates.jsonl').exists() else None
    (dst / 'build').mkdir()
    for f in (src / 'build').glob('*.json'):
        shutil.copy2(f, dst / 'build' / f.name)
    if with_media and (src / 'media' / 'raw').is_dir():
        (dst / 'media' / 'raw').mkdir(parents=True)
        for f in (src / 'media' / 'raw').iterdir():
            (dst / 'media' / 'raw' / f.name).symlink_to(f)
    st = rz.load_yaml(dst / 'status.yaml') or {}
    st.pop('core_ver', None)
    st['can_sep'] = False
    rz.save_yaml(dst / 'status.yaml', st)
    return dst


def run(cmd, **kw):
    return subprocess.run([sys.executable, *cmd], capture_output=True, text=True, **kw)


def t_credit():
    import plan_lint
    bad = ['Simulation: NASA SVS, 2013', 'Foto: AS08-16-2593, Dezember 1968', 'NASA', 'Quelle: NARA', '© ESA', 'CC BY 2.0',
           'Rekonstruktion: NASA SVS, 2013', 'Foto: 1970']
    good = ['NASA-Pressekonferenz, 1968', 'Startkommentator, NASA Public Affairs', 'Kennedy, Pressekonferenz 23. Juli 1962',
            'Andover, Juli 1962', 'Johnston Island', 'Telstar, Juli 1962']
    miss = [x for x in bad if not plan_lint.credit_problem(x)]
    false = [x for x in good if plan_lint.credit_problem(x)]
    case('chữ nguồn trên hình: bắt mẫu credit, không báo nhầm chú thích', not miss and not false,
         f'sót {miss}, báo nhầm {false}' if miss or false else f'{len(bad)} mẫu bắt, {len(good)} chú thích qua')


def t_copies():
    import checks
    cuts = [{'id': 'a', 'src': 'F01', 'in': 10.0, 'dur': 3}, {'id': 'b', 'src': 'F01', 'in': 400.0, 'dur': 3},
            {'id': 'c', 'src': 'F01', 'in': 11.0, 'dur': 3}]
    h = [0x0F0F_F0F0_1234_5678, 0x1111_2222_3333_4444, 0x5555_6666_7777_8888, 0x9999_AAAA_BBBB_CCCC, 0xDDDD_EEEE_FFFF_0000,
         0x0123_4567_89AB_CDEF]
    hashes = {'a': h, 'b': h, 'c': h}
    old = {(x, y) for x, y, _ in checks.copies(cuts, hashes)}
    new = {(x, y) for x, y, _ in checks.copies(cuts, hashes, same_src=True)}
    case('lặp đoạn cùng nguồn khác mốc (E002 vòng khói F01)', not old and ('a', 'b') in new and ('a', 'c') not in new,
         f'luật cũ {sorted(old)}, luật v3 {sorted(new)} (a/c chồng mốc: luật chồng đoạn riêng)')


def t_coverage(e002: Path, tmp: Path):
    import coverage
    ep = fixture(e002, tmp / 'E902_coverage', with_media=False)
    facts = (ep / 'facts.md').read_text(encoding='utf-8')
    facts += '\n\n## Thực thể\n- Honolulu | nơi\n- Neuseeland | nơi\n- Christchurch | nơi\n- Kasachstan | nơi\n- Telstar | tàu\n- Kwajalein | nơi\n'
    (ep / 'facts.md').write_text(facts, encoding='utf-8')
    ss = coverage.segs(ep)
    stand = {'ch03_4', 'ch04_1', 'ch06_5', 'ch00_3'}
    rows = ['| Đoạn | Lời | Tư liệu | Loại | Ghi chú |', '|---|---|---|---|---|']
    for i, t in ss:
        if i == 'ch00_2':
            rows.append(f'| {i} | x | a: sa bàn Johnston, Hawaii, quỹ đạo Thor | minh họa | sa bàn chiều sâu, F02 |')
        else:
            rows.append(f"| {i} | x | F01 1:00-1:10 | {'đứng thay' if i in stand else 'đúng'} |  |")
    (ep / 'coverage.md').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    _, _, E, W = coverage.check(ep)
    flagged = {e.split(':')[0] for e in E if 'câu "' in e}
    want = {'ch03_4', 'ch04_1', 'ch06_5'}
    case('bảng phủ theo câu: bắt Honolulu, Neuseeland, Kasachstan; không báo câu Telstar đúng hình', want <= flagged and 'ch05_1' not in flagged,
         f'bắt {sorted(flagged)}')
    import names
    c = names.candidates(ep)
    case('thử tên: tên trong khối thực thể (Kwajalein, ca G2 E002) tự vào danh sách phải thử', 'Kwajalein' in c and 'Kasachstan' in c,
         f'{len(c)} tên')
    rows2 = [r.replace('a: sa bàn Johnston, Hawaii, quỹ đạo Thor | minh họa | sa bàn chiều sâu, F02 |', 'a: bản đồ Johnston, Hawaii | minh họa | bản đồ phẳng, F02 |') for r in rows]
    (ep / 'coverage.md').write_text('\n'.join(rows2) + '\n', encoding='utf-8')
    _, _, E2, _ = coverage.check(ep)
    case('bảng phủ: thiếu sa bàn/chiều sâu trước 2:00 là lỗi', any('chưa gán sa bàn' in e for e in E2))


def t_plan_lint(e002: Path, tmp: Path):
    ep = fixture(e002, tmp / 'E902_starfish', with_media=True)
    r = run([str(HERE.parent / 'scripts' / 'plan_lint.py'), str(ep)], cwd=HERE.parent.parent)
    out = (ep / 'qa' / 'plan_lint.md').read_text(encoding='utf-8') if (ep / 'qa' / 'plan_lint.md').exists() else r.stdout + r.stderr
    (tmp / 'E902_plan_lint.md').write_text(out, encoding='utf-8')
    case('plan_lint trên bản chép E002: chưa có sa bàn trước 2:00 là lỗi', 'chưa có cảnh sa bàn' in out)
    case('plan_lint trên bản chép E002: chưa có danh mục cảnh là lỗi', 'chưa có danh mục cảnh' in out)
    case('plan_lint trên bản chép E002: đứng thay vượt trần 20% (E002 38% theo số cảnh)', 'hình đứng thay' in out and 'trần 20%' in out)
    case('plan_lint trên bản chép E002: 0 SFX bị cảnh báo', 'SFX 0.0 điểm/phút' in out)
    case('plan_lint trên bản chép E002: còn màn hình QUELLEN là lỗi (episode.json cũ)', 'màn hình nguồn QUELLEN' in out)
    rep = [l for l in out.splitlines() if 'hình gần như trùng' in l]
    case('plan_lint trên bản chép E002: bắt lặp đoạn tư liệu trong cùng nguồn', bool(rep) or None,
         f'{len(rep)} cặp (vd {rep[0][:120]})' if rep else 'không có cặp nào (kiểm thủ công: nguồn có trên máy?)')
    case('plan_lint trên bản chép E002: 12 reuse_ok vượt trần 3 và chưa có GPT xác nhận', 'cảnh reuse_ok' in out and 'chưa có GPT 6.2 sol xác nhận' in out)
    n1 = sum(1 for l in out.splitlines() if 'dưới 1 s (cấm trên toàn tập' in l)
    case('nhịp cảnh (Sếp chốt 2026-12-06): cảnh dưới 1 s bị chặn, cảnh 1-3 s không còn bị chặn riêng', 'dưới 3 s' not in out, f'{n1} cảnh dưới 1 s')
    case('nhịp cảnh: cảnh đầu bản chép E002 (7,4 s) nằm trong giây 5-8, không báo', 'lần chuyển cảnh đầu ở' not in out)
    case('nhịp mở đầu: s001 và s002 nối tiếp cùng cú máy F02', 'nối tiếp cùng một cú máy' in out)
    case('nhịp mở đầu: thiếu qa/hook_rank.json là lỗi', 'chưa có qa/hook_rank.json' in out)
    return out


def t_hook_gpt(ep: Path):
    """Gọi GPT 6.2 sol thật (RZ_GPT=1): xếp hạng 8 ứng viên hình mở của E002."""
    import gpt_review
    rz.save_yaml(ep / 'hook.yaml', {'candidates': [
        {'id': 'h1', 'src': 'F05', 'in': 250.6, 'dur': 4, 'note': 'Thor rời bệ ban đêm (Starfish Prime)'},
        {'id': 'h2', 'src': 'F01', 'in': 418.0, 'dur': 4, 'note': 'quả cầu sáng Starfish trên trời'},
        {'id': 'h3', 'src': 'F05', 'in': 630.0, 'dur': 4, 'note': 'cực quang nhân tạo nhìn từ Hawaii'},
        {'id': 'h4', 'src': 'F04', 'in': 460.0, 'dur': 4, 'note': 'Thor bị phá hủy trên trời'},
        {'id': 'h5', 'src': 'F09', 'in': 30.0, 'dur': 4, 'note': 'vệ tinh Telstar'},
        {'id': 'h6', 'src': 'F01', 'in': 60.0, 'dur': 4, 'note': 'bản đồ Thái Bình Dương'},
        {'id': 'h7', 'src': 'F04', 'in': 90.0, 'dur': 4, 'note': 'không ảnh đảo Johnston'},
        {'id': 'h8', 'src': 'F02', 'in': 1007.0, 'dur': 4, 'note': 'cảnh mở gốc của E002'}]})
    try:
        gpt_review.do_hook(argparse.Namespace(), ep)
    except Exception as e:  # noqa: BLE001
        return case('gpt_review.py hook xếp hạng ứng viên (GPT thật)', False, str(e)[:200])
    r = rz.load_json(ep / 'qa' / 'hook_rank.json', {})
    ok = len(r.get('rank', [])) >= 6 and 'trống' not in r.get('note', '')
    case('gpt_review.py hook xếp hạng ứng viên (GPT thật, đủ ảnh)', ok, f"hạng {r.get('rank')}; {r.get('note', '')[:160]}")


def t_status(tmp: Path):
    import status
    ep = tmp / 'E904_status'
    if ep.exists():
        shutil.rmtree(ep)
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': 'E904', 'can_sep': True, 'can_sep_reason': 'cổng Neon High lỗi kỹ thuật 2 lần'})
    (ep / 'log.md').write_text('# log\n' + ''.join(f'- 2026-12-06T10:0{k}:00 gỡ cờ dừng (thêm 1 lượt cho sheet): x\n' for k in range(6)),
                               encoding='utf-8')
    (ep / 'qa' / 'gates.jsonl').write_text('', encoding='utf-8')
    A = argparse.Namespace(episode=str(ep), gate='', policy='', by='mrbeast', reason='Opus sửa xong, chạy tiếp lượt mới')
    try:
        status.cmd_resume(A)
        blocked = False
    except SystemExit as e:
        blocked = 'trần cả tập' in str(e)
    A.reason = 'MrBeast quyết 2026-12-06: cho chạy tiếp, ghi sổ lỗi'
    try:  # A15 (tổng kết E001-E005, tập số ≥ 6): chưa rà nguyên nhân cả tập thì MrBeast cũng chưa gỡ được
        status.cmd_resume(A)
        need_review = False
    except SystemExit as e:
        need_review = 'rà nguyên nhân' in str(e) or 'ra-nguyen-nhan' in str(e)
    status.cmd_ra_nguyen_nhan(argparse.Namespace(episode=str(ep), text='thử: lỗi lặp lại ở sheet, nguyên nhân gốc là brief thiếu luật, '
                                                                     'chặn bằng luật soi hình mục 13 cho phần còn lại của tập'))
    try:
        status.cmd_resume(A)
        passed = True
    except SystemExit:
        passed = False
    case('trần gỡ cờ cả tập: lần thứ 7 bị chặn, chỉ MrBeast gỡ, sau khi rà nguyên nhân cả tập (A15)', blocked and need_review and passed)


def t_core_ver(tmp: Path):
    ep = tmp / 'E905_core'
    if ep.exists():
        shutil.rmtree(ep)
    ep.mkdir()
    rz.save_yaml(ep / 'status.yaml', {'episode': 'E905', 'core_ver': 'deadbeef0000', 'can_sep': False})
    try:
        rz.guard(ep)
        stopped = False
    except SystemExit as e:
        stopped = 'core/ đã đổi' in str(e)
    rz.save_yaml(ep / 'status.yaml', {'episode': 'E905', 'core_ver': rz.core_ver(), 'can_sep': False})
    try:
        rz.guard(ep)
        ok = True
    except SystemExit:
        ok = False
    old = Path(tmp / 'E002_legacy')
    old.mkdir(exist_ok=True)
    rz.save_yaml(old / 'status.yaml', {'episode': 'E002', 'core_ver': 'deadbeef0000', 'can_sep': False})
    try:
        rz.guard(old)
        legacy_ok = True
    except SystemExit:
        legacy_ok = False
    case('core_ver: dừng khi core/ khác bản mở tập; đúng bản thì chạy; E001-E002 không áp', stopped and ok and legacy_ok)


def t_confirm(tmp: Path):
    ep = tmp / 'E906_confirm'
    if ep.exists():
        shutil.rmtree(ep)
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': 'E906', 'can_sep': False})
    rep = ep / 'qa' / 'qc-chapter_ch01_v2.md'
    rep.write_text('KẾT LUẬN: ĐẠT; ĐIỂM: 84; LỖI NẶNG: 0\n', encoding='utf-8')
    m = rz.CFG['models']['gemini_high']
    with (ep / 'qa' / 'gemini_runs.jsonl').open('w', encoding='utf-8') as f:
        f.write(json.dumps({'out': str(rep), 'model': m}) + '\n')
    rz.gate_log(ep, 'chapter:ch01', 'ĐẠT', m, rep, score=84, note='lỗi nặng 0; có phạm vi (3 cảnh đổi), sàn 80', in_sha='abc')
    scoped_ok, why = rz.gate_state(ep, 'chapter:ch01', 'abc')
    rep2 = ep / 'qa' / 'qc-chapter_ch01_v3.md'
    rep2.write_text('KẾT LUẬN: ĐẠT; ĐIỂM: 88; LỖI NẶNG: 0\n', encoding='utf-8')
    with (ep / 'qa' / 'gemini_runs.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'out': str(rep2), 'model': m}) + '\n')
    rz.gate_log(ep, 'chapter:ch01', 'ĐẠT', m, rep2, score=88, note='lỗi nặng 0; xác nhận toàn chương (không tính trần)', in_sha='abc')
    full_ok, _ = rz.gate_state(ep, 'chapter:ch01', 'abc')
    case('chương qua lượt có phạm vi chưa ĐẠT tới khi có lượt xác nhận toàn chương >= 85', (not scoped_ok) and full_ok, why)


def t_crop(ep: Path):
    import prep_assets
    R = ep / 'media' / 'raw'
    got = {n: prep_assets.cropdetect(next(R.glob(n + '-*')), t) for n, t in (('F11', 30), ('F14', 20), ('F05', 255), ('F04', 460))}
    ok = got['F11'] == got['F14'] == 'iw:ih:0:0' and got['F05'] != 'iw:ih:0:0' and got['F04'] != 'iw:ih:0:0'
    case('dò viền (sổ lỗi 33, 35): không cắt nguồn 16:9 nền đen, vẫn cắt viền phim 4:3', ok, str(got))


def t_shots_gpt(ep: Path):
    """(RZ_GPT=1) Danh mục cảnh trên F01 của E002 ở đúng ca sổ lỗi 50: đoạn 568,4 s +19 s có thẻ ATTENUATION."""
    (ep / 'qa' / 'shots.json').unlink(missing_ok=True)
    r1 = run([str(HERE.parent / 'scripts' / 'shots.py'), str(ep), '--src', 'F01', '--range', '9:20-9:50'], cwd=HERE.parent.parent)
    r2 = run([str(HERE.parent / 'scripts' / 'shots.py'), str(ep), '--describe'], cwd=HERE.parent.parent)
    db = rz.load_json(ep / 'qa' / 'shots.json', {})
    att = [k for k, v in db.items() if 'ATTENUATION' in (v.get('chu') or '')]
    longest = max((v['end'] - v['start'] for v in db.values()), default=99)
    case('danh mục cảnh: tách đoạn dài sổ lỗi 50 (cảnh ≤ 8 s) và ghi thẻ ATTENUATION là chữ trên hình',
         bool(att) and longest <= 8.01 and all('vat' in v for v in db.values()),
         f'{len(db)} cảnh, dài nhất {longest:.1f} s, có ATTENUATION ở {att}' + ('' if r1.returncode == r2.returncode == 0 else ' (lỗi chạy)'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tmp', default='')
    a = ap.parse_args()
    tmp = Path(a.tmp or tempfile.mkdtemp(prefix='rz_v3_'))
    tmp.mkdir(parents=True, exist_ok=True)
    e002 = Path(os.environ['RZ_E002']) if os.environ.get('RZ_E002') else None
    t_credit()
    t_copies()
    t_status(tmp)
    t_core_ver(tmp)
    t_confirm(tmp)
    if e002 and e002.is_dir():
        t_coverage(e002, tmp)
        t_plan_lint(e002, tmp)
        t_crop(tmp / 'E902_starfish')
        if os.environ.get('RZ_GPT') == '1':
            t_hook_gpt(tmp / 'E902_starfish')
            t_shots_gpt(tmp / 'E902_starfish')
        else:
            case('gpt_review.py hook (GPT thật)', None, 'đặt RZ_GPT=1 để chạy')
    else:
        case('các ca trên bản chép E002', None, 'chưa đặt RZ_E002')
    bad = [r for r in RESULTS if r[1] == 'KHÔNG ĐẠT']
    print(f"\n{sum(r[1] == 'ĐẠT' for r in RESULTS)} ĐẠT, {len(bad)} KHÔNG ĐẠT, {sum(r[1] == 'BỎ QUA' for r in RESULTS)} BỎ QUA; thư mục thử {tmp}")
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
