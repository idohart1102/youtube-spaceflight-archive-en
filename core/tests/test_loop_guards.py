"""Kiểm thử Space Studio Core v1.2.0 — chốt chặn vòng lặp cứng ≤ 3, tiền kiểm sàn tư liệu tại coverage trước EDL, và quỹ lượt Opus.
Không gọi model thật, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_loop_guards.py [<thư mục thử>]
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
if HERE.parent.name == 'core':
    REPO = HERE.parents[1]
    SCRIPTS = REPO / 'core' / 'scripts'
else:
    REPO = HERE.parent
    SCRIPTS = REPO / 'scripts'
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-loopguards-'))).resolve()
sys.path.insert(0, str(SCRIPTS))
os.environ['RZ_CORE_ANY'] = '1'

import coverage  # noqa: E402
import pack  # noqa: E402
import plan_lint  # noqa: E402
import roles  # noqa: E402
import runner  # noqa: E402
import rz  # noqa: E402
import status  # noqa: E402

OK, BAD = [], []


def check(name: str, cond: bool, detail: str = ''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def quiet(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            r = fn(*a, **kw)
        except SystemExit as e:
            r = e
    return r, out.getvalue(), err.getvalue()


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'


def mk(code: str, **st) -> Path:
    ep = rz.EPISODES / f'{code}_test'
    if ep.exists():
        shutil.rmtree(ep)
    (ep / 'qa').mkdir(parents=True)
    rz.save_yaml(ep / 'status.yaml', {'episode': code, 'step': '3-kich-ban', 'can_sep': False, **st})
    (ep / 'log.md').write_text('# log\n', encoding='utf-8')
    (ep / 'qa' / 'gates.jsonl').write_text('', encoding='utf-8')
    return ep


# === 1. Khóa trần cứng <= 3 cho MỌI cổng lặp + chặn trước khi chạy ===
ep1 = mk('E920')
for g in ('script', 'voice', 'lexicon', 'promise', 'facts', 'coverage', 'chapter:ch01',
          'final', 'package', 'thumbnail', 'thumbnail-gpt', 'plan-lint', 'sheet-run',
          'coverage-machine', 'frame-check:ch01', 'meta', 'asset'):
    c = rz.gate_cap(ep1, g)
    check(f'1a cổng {g} có trần cứng <= 3', c is not None and 1 <= c <= 3, f'cap={c}')

# chạy 3 lượt KHÔNG ĐẠT cho chapter:ch01 -> can_sep=True và lượt 4 bị assert_gate_allowed chặn cứng
for r_no in (1, 2, 3):
    quiet(rz.gate_log, ep1, 'chapter:ch01', 'KHÔNG ĐẠT', rz.CFG['models']['gemini_high'], score=78, note='lỗi nặng 1')
check('1b chapter:ch01 trượt 3 lượt tự bật can_sep', bool(rz.status(ep1).get('can_sep')), str(rz.status(ep1)))
res4, _, _ = quiet(rz.assert_gate_allowed, ep1, 'chapter:ch01')
check('1c chapter:ch01 lượt 4 bị chặn cứng trước khi chạy', isinstance(res4, SystemExit) and 'trần' in str(res4), str(res4))

# cổng theo đợt (sheet-run): trượt 2 -> ĐẠT reset chuỗi -> trượt 3 mới bị chặn
ep1b = mk('E921')
quiet(rz.gate_log, ep1b, 'sheet-run', 'KHÔNG ĐẠT', 'cx/gpt-6.2-sol', note='2 sửa')
quiet(rz.gate_log, ep1b, 'sheet-run', 'KHÔNG ĐẠT', 'cx/gpt-6.2-sol', note='1 sửa')
quiet(rz.gate_log, ep1b, 'sheet-run', 'ĐẠT', 'cx/gpt-6.2-sol', note='0 sửa')
check('1d sheet-run ĐẠT reset chuỗi về 0', rz.gate_used_rounds(ep1b, 'sheet-run') == 0)
for _ in range(3):
    quiet(rz.gate_log, ep1b, 'sheet-run', 'KHÔNG ĐẠT', 'cx/gpt-6.2-sol', note='1 sửa')
r_sh, _, _ = quiet(rz.assert_gate_allowed, ep1b, 'sheet-run')
check('1e sheet-run trượt 3 lượt liên tiếp bị chặn cứng', isinstance(r_sh, SystemExit) and rz.status(ep1b).get('can_sep'), str(r_sh))

# thumbnail-vidiq khóa cứng <= 3 lượt mỗi phương án (PA1); lượt 4 bị chặn dù có --vong3 nếu thiếu --by sep
ep1c = mk('E919')
(ep1c / 'goi-dang' / 'thumb').mkdir(parents=True)
(ep1c / 'goi-dang' / 'thumb' / 'PA1-demo.jpg').write_bytes(b'\xff\xd8\xff\xe0dummy1')
(ep1c / 'goi-dang' / 'thumb' / 'PA2-demo.jpg').write_bytes(b'\xff\xd8\xff\xe0dummy2')
(ep1c / 'qa' / 'vidiq_thumb.md').write_text(
    '| PA1-demo.jpg@1111111111 | 60 | 2026-12-16T01:00:00 |\n'
    '| PA1-demo.jpg@2222222222 | 62 | 2026-12-16T01:05:00 |\n'
    '| PA1-demo.jpg@3333333333 | 64 | 2026-12-16T01:10:00 |\n',
    encoding='utf-8',
)
r_vq4, _, _ = quiet(status.cmd_vidiq, argparse.Namespace(
    episode=str(ep1c), score=66.0, thumb='PA1-demo.jpg', pending=False, error='', balance=None,
    need=10, approval='', reason='', vong3='MrBeast duyệt lượt 4', hook_approved=False, opt_round=0,
    sep_hook_change='', by='vidIQ (Sonnet)'))
check('1f thumbnail-vidiq PA1 lượt 4 bị chặn cứng dù có --vong3 (chỉ Sếp --by sep mở được)',
      isinstance(r_vq4, SystemExit) and 'DỪNG CỨNG' in str(r_vq4), str(r_vq4))

# === 2. Cấm bơm cap_bonus vượt tổng 3 vòng (cả thủ công, MrBeast, lẫn policy.yaml); chỉ --by sep ===
ep2 = mk('E922', can_sep=True, can_sep_reason='chapter:ch05 quá trần 3 lượt chấm', cap_bonus={'chapter:ch05': 5})
check('2a cap_bonus:5 cũ trong status.yaml bị kẹp cứng ở 3 (không lách được trần)',
      rz.gate_cap(ep2, 'chapter:ch05') == 3, f"cap={rz.gate_cap(ep2, 'chapter:ch05')}")
for _ in range(3):
    quiet(rz.gate_log, ep2, 'chapter:ch05', 'KHÔNG ĐẠT', rz.CFG['models']['gemini_high'], score=82, note='lỗi nặng 0')

# MrBeast cố gọi status.py resume -> BỊ CHẶN
r_mb, _, _ = quiet(status.cmd_resume, argparse.Namespace(
    episode=str(ep2), gate='chapter:ch05', policy='', by='mrbeast',
    reason='MrBeast quyết 2026-12-16: bơm thêm lượt 4 cho ch05'))
check('2b MrBeast không được bơm cap_bonus vượt 3 vòng', isinstance(r_mb, SystemExit) and 'CHẶN CỨNG' in str(r_mb), str(r_mb))

# Áp bảng policy.yaml (chuong-loi-nhe) -> BỊ CHẶN vì đã ở trần 3
why_pol = status.policy_check(ep2, 'chuong-loi-nhe', 'chapter:ch05')
check('2c policy.yaml không được bơm quá tổng 3 vòng', 'trần cứng' in why_pol, why_pol)

# --by sep nhưng thiếu "Sếp quyết" -> BỊ CHẶN
r_sep_bad, _, _ = quiet(status.cmd_resume, argparse.Namespace(
    episode=str(ep2), gate='chapter:ch05', policy='', by='sep',
    reason='Cho chạy thêm 1 lượt nữa xem sao'))
check('2d --by sep thiếu "Sếp quyết" bị chặn', isinstance(r_sep_bad, SystemExit), str(r_sep_bad))

# --by sep đúng chuẩn "Sếp quyết" -> ĐƯỢC PHÉP mở lượt 4, nhưng lượt 5 vẫn chặn
r_sep_ok, _, _ = quiet(status.cmd_resume, argparse.Namespace(
    episode=str(ep2), gate='chapter:ch05', policy='', by='sep',
    reason='Sếp quyết 2026-12-16: ngoại lệ đặc biệt mở lượt 4 cho ch05'))
check('2e --by sep kèm "Sếp quyết" mở được đúng 1 lượt (3 → 4)',
      not isinstance(r_sep_ok, SystemExit) and rz.gate_cap(ep2, 'chapter:ch05') == 4 and not rz.status(ep2).get('can_sep'),
      f'{r_sep_ok} cap={rz.gate_cap(ep2, "chapter:ch05")}')
r_allow4, _, _ = quiet(rz.assert_gate_allowed, ep2, 'chapter:ch05')
check('2f lượt 4 được phép chạy sau ngoại lệ Sếp', not isinstance(r_allow4, SystemExit), str(r_allow4))
quiet(rz.gate_log, ep2, 'chapter:ch05', 'KHÔNG ĐẠT', rz.CFG['models']['gemini_high'], score=83, note='lỗi nặng 1')
r_blk5, _, _ = quiet(rz.assert_gate_allowed, ep2, 'chapter:ch05')
check('2g trượt lượt 4 → lượt 5 lại bị chặn cứng', isinstance(r_blk5, SystemExit), str(r_blk5))

# Lỗ hổng A15 unflag_max: 1 lần ra-nguyen-nhan ở lần 6 không được mở khóa vô hạn lần 7..24
ep2b = mk('E923', can_sep=True, can_sep_reason='cổng Neon High lỗi kỹ thuật 2 lần')
(ep2b / 'log.md').write_text(
    '# log\n'
    + ''.join(f'- 2026-12-16T10:0{k}:00 gỡ cờ dừng (thêm 1 lượt cho sheet): x\n' for k in range(6))
    + '- 2026-12-16T10:07:00 rà nguyên nhân cả tập: nguyên nhân gốc đã ghi ở mốc 6 nhưng nay đã qua mốc 7\n'
    + '- 2026-12-16T10:08:00 gỡ cờ dừng (thêm 1 lượt cho sheet): lần 7\n',
    encoding='utf-8',
)
check('2h lỗ hổng A15 đã vá: lần gỡ thứ 8 vẫn đòi rà nguyên nhân mới sau lần 7',
      not status.cause_review_after_cap(ep2b, 6))

# === 3. plan-lint: lỗi lặp chữ ký ngắt ngay vòng 2 + trần 3 vòng lỗi liên tiếp ===
ep3 = mk('E924')
errs_a = ['s002: cảnh 0.5 s dưới 1 s', 's005: chữ đè vật chính']
errs_a_reordered = ['s005:  chữ đè vật chính ', 's002: cảnh 0.5 s dưới 1 s']
ab1, st1, sig1, _ = plan_lint.update_plan_lint_loop_state(ep3, errs_a, 'sha1')
check('3a plan-lint vòng 1 ghi chữ ký lỗi, chưa ngắt', not ab1 and st1 == 1 and bool(sig1), f'{ab1} {st1} {sig1}')
ab2, st2, sig2, why2 = plan_lint.update_plan_lint_loop_state(ep3, errs_a_reordered, 'sha2')
check('3b plan-lint chữ ký lỗi lặp giống vòng trước → NGẮT NGAY ở vòng 2',
      ab2 and st2 == 2 and sig2 == sig1 and 'lặp lại' in why2, f'{ab2} {st2} {sig2} {why2}')

# Sếp mở lại plan-lint và đạt 0 lỗi → reset trạng thái
ep3b = mk('E925')
plan_lint.update_plan_lint_loop_state(ep3b, ['lỗi 1'], 's1')
plan_lint.update_plan_lint_loop_state(ep3b, ['lỗi 2'], 's2')
ab3, st3, _, _ = plan_lint.update_plan_lint_loop_state(ep3b, ['lỗi 3'], 's3')
check('3c 3 lỗi khác nhau không ngắt sớm ở vòng 2, streak đạt 3', not ab3 and st3 == 3, f'{ab3} {st3}')
for k in (1, 2, 3):
    quiet(rz.gate_log, ep3b, 'plan-lint', 'KHÔNG ĐẠT', 'plan_lint.py', note=f'1 lỗi [vòng {k}/3]')
r_pl4, _, _ = quiet(rz.assert_gate_allowed, ep3b, 'plan-lint')
check('3d plan-lint trượt 3 lượt liên tiếp bị chặn cứng trước lượt 4', isinstance(r_pl4, SystemExit), str(r_pl4))
ab_ok, st_ok, sig_ok, _ = plan_lint.update_plan_lint_loop_state(ep3b, [], 's4')
check('3e plan-lint ĐẠT (0 lỗi) reset streak về 0', not ab_ok and st_ok == 0 and sig_ok == '')

# === 4. Tiền kiểm sàn tư liệu thật tại coverage trước EDL ===
ep4 = mk('E926')
# tạo kịch bản 2 chương dài ~12 phút: ch01 (0-6 phút, 100% video thật) + ch04 (6-12 phút, chỉ 33% thật, 67% minh họa)
w_120s = ' '.join(['Wort'] * 260)  # 260 từ @ 130 wpm = 120 s mỗi đoạn
script_txt = (
    '# Script E926\n---\n'
    '[KAPITEL: Auftakt]\n'
    f'{w_120s}\n\n{w_120s}\n\n{w_120s}\n\n'
    '[KAPITEL: Krise]\n'
    f'{w_120s}\n\n{w_120s}\n\n{w_120s}\n'
)
(ep4 / 'script.de.md').write_text(script_txt, encoding='utf-8')
rz.save_yaml(ep4 / 'footage.yaml', {
    'F01': {'kind': 'video', 'year': 1977, 'license': 'NASA PD', 'file': 'media/f01.mp4'},
    'I01': {'kind': 'image', 'year': 1977, 'license': 'NASA PD', 'file': 'media/i01.jpg'},
})
(ep4 / 'facts.md').write_text('# Facts\n\n## Thực thể\n- Voyager 1 | tàu\n', encoding='utf-8')
rz.save_json(ep4 / 'qa' / 'hook_rank.json', {'rank': ['h1'], 'candidates': [{'id': 'h1', 'src': 'F01'}]})
ss4 = coverage.segs(ep4)
rows4 = {
    ss4[0][0]: {'kind': 'đúng', 'refs': 'F01 0:00-1:00', 'note': ''},
    ss4[1][0]: {'kind': 'đúng', 'refs': 'F01 1:00-2:00', 'note': ''},
    ss4[2][0]: {'kind': 'đúng', 'refs': 'F01 2:00-3:00', 'note': ''},
    ss4[3][0]: {'kind': 'đúng', 'refs': 'I01', 'note': ''},
    ss4[4][0]: {'kind': 'minh họa', 'refs': 'c: sa bàn 3D tàu', 'note': 'sa bàn'},
    ss4[5][0]: {'kind': 'minh họa', 'refs': 'c: sa bàn 3D chip', 'note': 'sa bàn'},
}
audit4 = coverage.real_footage_audit(ep4, ss4, rows4)
check('4a tiền kiểm coverage phát hiện thiếu sàn ở đoạn 6-12 phút & ch02 (67% cả tập, 100% 6p đầu, 33% đoạn sau)',
      (not audit4['ok'])
      and audit4['first6_ratio'] >= 0.99
      and audit4['min_window_ratio'] < 0.40
      and any(c['ch'] == 'ch02' and c['short'] for c in audit4['short_chapters'])
      and audit4['achievable']['window'] <= 0.35,
      f"ok={audit4['ok']} tot={audit4['total_ratio']} f6={audit4['first6_ratio']} mw={audit4['min_window_ratio']} short={audit4['short_chapters']}")

fmt4 = coverage.format_floor_audit(audit4)
check('4b báo cáo tiền kiểm in rõ sàn khả thi, chương thiếu và lệnh status.py floor',
      'THIẾU SÀN — DỪNG TRƯỚC EDL' in fmt4 and 'ch02' in fmt4 and 'status.py floor E926' in fmt4, fmt4[:300])

# GPT --review hạ dòng I01 từ `đúng` xuống `ĐỨNG THAY` → tụt tiếp xuống 0% ở đoạn 6-12 phút
rev_rows = [
    {'seg': ss4[0][0], 'ref': 'F01 0:00-1:00', 'verdict': 'ĐÚNG'},
    {'seg': ss4[1][0], 'ref': 'F01 1:00-2:00', 'verdict': 'ĐÚNG'},
    {'seg': ss4[2][0], 'ref': 'F01 2:00-3:00', 'verdict': 'ĐÚNG'},
    {'seg': ss4[3][0], 'ref': 'I01', 'verdict': 'ĐỨNG THAY'},
]
audit4_rev = coverage.real_footage_audit(ep4, ss4, rows4, review_results=rev_rows)
check('4c sau GPT soi hạ ảnh sang ĐỨNG THAY, tiền kiểm tính lại chính xác (đoạn sau tụt từ 33% → 0%)',
      not audit4_rev['ok'] and audit4_rev['min_window_ratio'] == 0.0, str(audit4_rev['min_window_ratio']))

# pack.py chặn mở phiên EDL (ke-hoach-chuong) khi coverage_floor.json thiếu sàn
rz.save_json(ep4 / 'qa' / 'coverage_floor.json', audit4)
edl_err = pack.check_coverage_floor_before_edl(ep4, 'ke-hoach-chuong')
check('4d pack.py chặn mở phiên EDL ke-hoach-chuong khi coverage thiếu sàn',
      'CHẶN TRƯỚC EDL' in edl_err and 'ch02' in edl_err, edl_err)

# Khi đủ sàn (ví dụ nâng đoạn 6-12 phút lên 67% và Sếp duyệt sàn 0.65 / 0.75 / 0.60) → mở EDL thông suốt
rows4_ok = {**rows4, ss4[4][0]: {'kind': 'đúng', 'refs': 'F01 3:00-4:00', 'note': ''}}
audit4_fix = coverage.real_footage_audit(ep4, ss4, rows4_ok)
rz.save_json(ep4 / 'qa' / 'coverage_floor.json', audit4_fix)
quiet(status.cmd_floor, argparse.Namespace(
    episode=str(ep4), total=0.65, first6=0.75, window=0.60, clear=False,
    reason='Sếp quyết 2026-12-16: ngoại lệ 1 lần trước EDL'))
check('4e sau khi Sếp duyệt floor_override đủ khớp thực tế → pack.py cho mở EDL',
      pack.check_coverage_floor_before_edl(ep4, 'ke-hoach-chuong') == '')

# === 5. Quỹ lượt gọi Opus mỗi tập (cảnh báo >= 400, dừng cứng >= 600 mã 76) ===
ep5 = mk('E927')
ob_ok = status.opus_turn_budget(ep5, turns_override=350)
ob_warn = status.opus_turn_budget(ep5, turns_override=420)
ob_stop = status.opus_turn_budget(ep5, turns_override=600)
check('5a ngưỡng quỹ Opus: 350=OK, 420=WARN, 600=STOP',
      ob_ok['level'] == 'OK' and ob_warn['level'] == 'WARN' and ob_stop['level'] == 'STOP' and not ob_stop['ok'],
      f'{ob_ok["level"]}/{ob_warn["level"]}/{ob_stop["level"]}')

# runner.run_claude ở 420 lượt: cảnh báo nhưng vẫn chạy
called = []

class FakeRes:
    returncode = 0
    stdout = 'ok'
    stderr = ''

rc_w, _, err_w = quiet(
    runner.run_claude, 'viết ch01', ep=ep5, session='ke-hoach-chuong', chapters='ch01',
    runner_fn=lambda argv: (called.append(argv), FakeRes())[1],
    budget_fn=lambda ep: status.opus_turn_budget(ep, turns_override=420),
)
check('5b runner.run_claude ở 420 lượt: in cảnh báo sớm & vẫn cho chạy',
      rc_w == 0 and len(called) == 1 and 'CẢNH BÁO QUỸ LƯỢT OPUS' in err_w and rz.status(ep5).get('opus_turns_warned'),
      f'rc={rc_w} called={len(called)}')

# runner.run_claude ở 600 lượt: DỪNG CỨNG mã 76, KHÔNG gọi claude, bật can_sep + ghi HANDOFF.md
called.clear()
rc_s, _, err_s = quiet(
    runner.run_claude, 'viết ch02', ep=ep5, session='ke-hoach-chuong', chapters='ch02',
    runner_fn=lambda argv: (called.append(argv), FakeRes())[1],
    budget_fn=lambda ep: status.opus_turn_budget(ep, turns_override=600),
)
check('5c runner.run_claude ở 600 lượt: DỪNG CỨNG mã 76, không gọi claude, bật can_sep & HANDOFF.md',
      rc_s == runner.OPUS_BUDGET_EXIT == 76 and len(called) == 0 and rz.status(ep5).get('can_sep')
      and (ep5 / 'HANDOFF.md').exists() and 'DỪNG CỨNG QUỸ LƯỢT OPUS' in (ep5 / 'HANDOFF.md').read_text(encoding='utf-8'),
      f'rc={rc_s} called={len(called)} can_sep={rz.status(ep5).get("can_sep")}')

# MrBeast không mở được opus-budget; Sếp dùng --by sep mở thêm +200 (600 -> 800)
r_ob_mb, _, _ = quiet(status.cmd_resume, argparse.Namespace(
    episode=str(ep5), gate='opus-budget', policy='', by='mrbeast',
    reason='MrBeast quyết: mở thêm quỹ Opus'))
check('5d MrBeast bị chặn khi cố nới quỹ lượt Opus', isinstance(r_ob_mb, SystemExit), str(r_ob_mb))
r_ob_sep, _, _ = quiet(status.cmd_resume, argparse.Namespace(
    episode=str(ep5), gate='opus-budget', policy='', by='sep',
    reason='Sếp quyết 2026-12-16: tập dài nhiều đồ họa, nới thêm 200 lượt Opus'))
ob_after = status.opus_turn_budget(ep5, turns_override=600)
check('5e Sếp --by sep nới quỹ Opus (+200 → 800) và gỡ can_sep thành công',
      not isinstance(r_ob_sep, SystemExit) and ob_after['hard_stop'] == 800 and ob_after['ok'],
      f'{r_ob_sep} {ob_after}')

# === 6. Bảo toàn 100% luật cứng Sếp đã chốt ===
opus_sess = (rz.CFG.get('roles_v5') or {}).get('opus_sessions') or {}
check('6a giữ 100% 11 vai sáng tạo Opus 5.5 Medium & cấm fallback weekly limit',
      len(opus_sess) == 11 and all(v == 'medium' for v in opus_sess.values())
      and (rz.CFG.get('v54') or {}).get('no_auto_fallback_on_weekly_limit') is True
      and roles.session_spec('sua-noi-dung')['model'] == rz.CFG['models']['claude_opus'])
check('6b giữ nguyên 0% SVG, 3D có màu vật liệu, Thumbnail Standard v2.0, Điều 8 Neon High',
      (rz.CFG.get('sabaan_assets') or {}).get('no_svg_from') in (1, 11)
      and (rz.CFG.get('sabaan_assets') or {}).get('style_3d_color_from') in (1, 11)
      and (rz.CFG.get('thumb_v2') or {}).get('from') in (1, 11)
      and rz.CFG['models']['gemini_high'] == 'gemini-4-neon-high')

print(f'\nTỔNG: {len(OK)}/{len(OK) + len(BAD)} mục ĐẠT (Space Studio Core v1.2.0 Loop Guards)' + (f'; trượt: {BAD}' if BAD else ''))
sys.exit(1 if BAD else 0)
