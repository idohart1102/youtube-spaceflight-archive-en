"""Nhóm A tổng kết E001-E005 (2026-12-07): A0 carry tự động sau nâng core, A4 upgrade-core --kind, A7 gộp sổ chung, A15 rà nguyên
nhân khi chạm trần gỡ cờ. Chạy trên thư mục tạm, không đụng tập thật.

  .venv/bin/python core/tests/test_retro_a.py
"""
import json, os, sys, tempfile, types
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz, sigs, status, ledger_main  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


tmp = Path(tempfile.mkdtemp(prefix='rz-retro-a-'))
ep = tmp / 'E009_thu'
(ep / 'build').mkdir(parents=True)
(ep / 'qa' / 'chapters').mkdir(parents=True)
(ep / 'log.md').write_text('# log\n', encoding='utf-8')
(ep / 'status.yaml').write_text('code: E009\n', encoding='utf-8')
rz.save_json(ep / 'build' / 'episode.json', {'scenes': [{'ch': 'ch01'}, {'ch': 'ch02'}]})

# ---------- A0: chữ ký giả theo mã bộ mẫu ----------
CODE_NOW, CODE_OLD = 'now', 'old'
content = {'ch01': 'A', 'ch02': 'B'}          # ch02 sẽ đổi nội dung
passed = {'ch01': 'A|old', 'ch02': 'b|old'}   # chữ ký đã ĐẠT (ch02 nội dung cũ 'b')
gates = [{'gate': f'chapter:{c}', 'verdict': 'ĐẠT', 'in_sha': s, 'ts': '2026-12-07T10:00:00'} for c, s in passed.items()]
real = (sigs.chapter_sig, sigs.code_sha_at, sigs._remotion_commits, sigs._frame_diff, rz.gates, rz.gate_state)
sigs.chapter_sig = lambda e, ch, code=None: f"{content[ch]}|{code or CODE_NOW}"
sigs.code_sha_at = lambda c: {'c1': 'mid', 'c2': CODE_OLD}[c]
sigs._remotion_commits = lambda n=40: ['c1', 'c2']
rz.gates = lambda e: gates
rz.gate_state = lambda e, g, s: (any(x['gate'] == g and x['in_sha'] == s for x in gates), '')
(ep / 'qa' / 'chapters' / 'ch01.mp4').write_bytes(b'old')
rz.save_json(ep / 'qa' / 'chapters' / 'ch01.json', {'sig': 'A|old'})
r = sigs.auto_carry_scan(ep, 'MrBeast quyết 2026-12-07: thử')
check('A0 quét: ch01 chỉ đổi mã bộ mẫu → chờ carry (commit c2)', r['ready'] == {'ch01': 'c2'}, r)
check('A0 quét: ch02 đổi nội dung → chấm lại', r['recheck'] == ['ch02'], r)
check('A0 giữ bản render đã chấm', (ep / 'qa' / 'chapters' / 'ch01.truoc-nang-core.mp4').exists())
# render lại ch01 ở mã mới
(ep / 'qa' / 'chapters' / 'ch01.mp4').write_bytes(b'new')
rz.save_json(ep / 'qa' / 'chapters' / 'ch01.json', {'sig': 'A|now'})
sigs._frame_diff = lambda a, b, step=1.0: 9.5
ok, why = sigs.auto_carry_finish(ep, 'ch01')
check('A0 khung khác quá ngưỡng → không carry', not ok and 'khung khác' in why, why)
check('A0 quá ngưỡng: bỏ chờ', 'ch01' not in (rz.load_json(ep / sigs.CARRY_FILE, {}).get('auto_pending') or {}))
sigs.auto_carry_scan(ep, 'MrBeast quyết 2026-12-07: thử lại')  # bản đang ở qa/chapters là bản mới (sig A|now) nên không chép đè bản cũ
check('A0 không chép đè bản đã chấm bằng bản mới', (ep / 'qa' / 'chapters' / 'ch01.truoc-nang-core.mp4').read_bytes() == b'old')
sigs._frame_diff = lambda a, b, step=1.0: 1.2
ok, why = sigs.auto_carry_finish(ep, 'ch01')
d = rz.load_json(ep / sigs.CARRY_FILE, {})
check('A0 khung khác trong ngưỡng → carry', ok, why)
check('A0 carry ghi người quyết + số đo', d.get('carried', {}).get('ch01', {}).get('by') == 'MrBeast quyết'
      and d.get('chapters', {}).get('ch01', {}).get('max_mean_diff_outside_logo') == 1.2, d)
check('A0 carry qua chapter_carry_check', sigs.chapter_carry_check(ep, 'ch01')[0] == 'A|old')
sigs.chapter_sig, sigs.code_sha_at, sigs._remotion_commits, sigs._frame_diff, rz.gates, rz.gate_state = real

# ---------- A4 ----------
rz_core_ver = rz.core_ver
rz.core_ver = lambda: 'v2'
sigs_scan = sigs.auto_carry_scan
sigs.auto_carry_scan = lambda e, r: {'ready': {}, 'recheck': []}
# chạy thử E990: khung tập mới có sẵn edl.json rỗng → chưa qua 4b, cải tiến còn được nâng
(ep / 'edl.json').write_text(json.dumps({'scenes': []}), encoding='utf-8')
check('A4 edl.json rỗng của khung tập mới chưa tính là qua 4b', not rz.past_4b(ep))
(ep / 'edl.json').write_text(json.dumps({'scenes': [{'id': 'ch01_s01'}]}), encoding='utf-8')
try:
    status.cmd_upgrade_core(types.SimpleNamespace(episode=str(ep), kind='cai-tien', reason='MrBeast quyết 2026-12-07: thử'))
    check('A4 cai-tien sau 4b bị từ chối', False)
except SystemExit as e:
    check('A4 cai-tien sau 4b bị từ chối', 'cai-tien' in str(e))
status.cmd_upgrade_core(types.SimpleNamespace(episode=str(ep), kind='chan', reason='MrBeast quyết 2026-12-07: lỗi chặn'))
m = status.metrics(ep)
check('A4 metrics đếm theo loại, sau render', m.get('nang_core') == {'chan': {'truoc_render': 0, 'sau_render': 1}}, m.get('nang_core'))
rz.core_ver, sigs.auto_carry_scan = rz_core_ver, sigs_scan

# ---------- A15 ----------
lines = ''.join(f'- 2026-12-07T1{i}:00:00 gỡ cờ dừng ({i})\n' for i in range(6))
(ep / 'log.md').write_text('# log\n' + lines, encoding='utf-8')
check('A15 chạm trần chưa rà → thiếu', not status.cause_review_after_cap(ep, 6))
(ep / 'log.md').write_text('# log\n' + lines + '- 2026-12-07T09:00:00 rà nguyên nhân cả tập: cũ\n', encoding='utf-8')
check('A15 dòng rà trước lúc chạm trần không tính', not status.cause_review_after_cap(ep, 6))
(ep / 'log.md').write_text('# log\n' + lines + '- 2026-12-07T16:00:00 rà nguyên nhân cả tập: mới\n', encoding='utf-8')
check('A15 dòng rà sau lúc chạm trần → đủ', status.cause_review_after_cap(ep, 6))

# ---------- A7 ----------
main_tsv = 'episode\tsource\r\nE001\ta\r\nE005\tcu\r\n'
br_tsv = 'episode\tsource\r\nE005\tmoi1\r\nE005\tmoi2\r\n'
out = ledger_main.merge_tsv(br_tsv, main_tsv, 'E005')
check('A7 tsv: thay dòng của tập, giữ dòng tập khác, giữ CRLF', out == 'episode\tsource\r\nE001\ta\r\nE005\tmoi1\r\nE005\tmoi2\r\n', repr(out))
main_md = '| Mã | x |\n|---|---|\n| E001 | a |\n| E002 | b |\n\nhết\n'
out = ledger_main.merge_table('| E003 | c |\n', main_md, 'E003')
check('A7 bảng: chèn dòng mới sau dòng tập cuối', out == '| Mã | x |\n|---|---|\n| E001 | a |\n| E002 | b |\n| E003 | c |\n\nhết\n', repr(out))
out = ledger_main.merge_table('| E002 | B2 |\n', main_md, 'E002')
check('A7 bảng: thay dòng cũ đúng chỗ', '| E002 | B2 |' in out and '| E002 | b |' not in out)
out, clash = ledger_main.merge_errlog('| 86 | x |\n| 87 | y |\n| 85 | khác |\n', '| # |\n| 85 | z |\n| 86 | x |\n')
check('A7 sổ lỗi: thêm dòng mới; trùng số khác nội dung thì đánh số lại (audit trước E006), giữ dòng của main', '| 87 | y |' in out and len(clash) == 1 and '| 85 | z |' in out and '| 88 | khác |' in out and out.count('| 87 |') == 1, (out, clash))

print(f'\n{len(OK)} ĐẠT, {len(BAD)} TRƯỢT')
sys.exit(1 if BAD else 0)
