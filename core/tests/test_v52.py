"""Kiểm thử khô v5.2 Final (F1-F10, Sếp duyệt 2026-12-09; research/pipeline-v52-speed-qc.md): không gọi model, không mạng.

  .venv/bin/python core/tests/test_v52.py [<thư mục thử>]

Ca:
- Config v52 + rz.v52 (E007 False, E008 True) + caps.voice = 3
- F1: status.py upgrade-core --kind sep sau 4b bị chặn trừ khi có cụm "chấp nhận dừng tập" (E008+; E007 không bị chặn)
- F2: roles.fallback_review_chain/model + gpt_review.call_with_fallback tự chuyển gemini-4-neon-high khi cx/gpt-6.2-sol lỗi 2 lần,
      ghi fallback: true vào gates.jsonl (qua _record_valid / gate_ok) và ghi log.md
- F3: coverage.py và plan_lint.py cảnh báo khi stand_in > 15% thời lượng một chương
- F4: plan_lint.py chặn stand_in ở câu có tên riêng / mốc giờ; kiểm phụ đề oton khớp speakers/who và điểm cắt không cắt giữa từ (Whisper)
- F5: doctor.py cảnh báo khi >= 2 tập đang cùng ở bước nặng 4c-4e
- F6: gen_images.py tự check_cutout --soften cho PNG nền trong/sa bàn; chặn khi vượt trần 2 lượt/asset (trừ --force)
- F7: ledger_main.merge_lexicon gộp theo khóa, không ghi đè khóa xung đột và báo cảnh báo; caps.voice = 3 chỉ tự chạy lượt 3 khi lỗi nặng giảm
- F9: status.metrics lấy step & time_min đúng từ cổng thật, tách chet_phut theo lý do; rz.heavy_slot ghi phút chờ vào log.md
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-v52-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'

import checks  # noqa: E402
import coverage  # noqa: E402
import doctor  # noqa: E402
import gen_images  # noqa: E402
import gpt_review  # noqa: E402
import ledger_main  # noqa: E402
import plan_lint  # noqa: E402
import roles  # noqa: E402
import rz  # noqa: E402
import status  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def raises_exit(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e) or True
    return False


def make_ep(code: str, slug: str = 'test') -> Path:
    ep = SCR / f'{code}_{slug}'
    (ep / 'qa').mkdir(parents=True, exist_ok=True)
    (ep / 'media' / 'img').mkdir(parents=True, exist_ok=True)
    (ep / 'log.md').write_text(f'# {code}\n- 2026-12-09T08:00:00 mở tập {code}\n', encoding='utf-8')
    rz.save_yaml(ep / 'status.yaml', {'code': code, 'step': '2-tu-lieu', 'core_ver': 'oldver', 'can_sep': False})
    return ep


# ---------- 0. Config & mốc áp dụng ----------
v52_cfg = rz.CFG.get('v52') or {}
check('0a config v52.from = 8', v52_cfg.get('from') == 8, str(v52_cfg))
check('0b config stand_in_max_ratio_ch = 0.15', v52_cfg.get('stand_in_max_ratio_ch') == 0.15)
check('0c config asset_retry_max = 2', v52_cfg.get('asset_retry_max') == 2)
check('0d config fallback_review có cx/gpt-6.2-sol → gemini-4-neon-medium (v1.6.0)',
      v52_cfg.get('fallback_review') == ['cx/gpt-6.2-sol', 'gemini-4-neon-medium'], str(v52_cfg.get('fallback_review')))
check('0e config caps.voice = 3', rz.CFG['caps'].get('voice') == 3)
check('0f rz.v52: E007 False, E008 True', not rz.v52(Path('E007_a')) and rz.v52(Path('E008_a')))

# ---------- F1: upgrade-core --kind sep sau 4b ----------
ep8_f1 = make_ep('E008', 'f1')
ep7_f1 = make_ep('E007', 'f1')
# E008 trước 4b: cho phép --kind sep khi có Sếp ghi rõ
a_ok_pre = argparse.Namespace(episode=str(ep8_f1), kind='sep', reason='MrBeast quyết 2026-12-09: Sếp ghi rõ áp cho E008 luật X')
check('F1a E008 trước 4b: upgrade-core --kind sep được phép', not raises_exit(lambda: status.cmd_upgrade_core(a_ok_pre)))
# Đưa E008 qua 4b (có edl.json với scenes)
rz.save_json(ep8_f1 / 'edl.json', {'scenes': [{'id': 's001', 'kind': 'clip'}]})
rz.save_json(ep7_f1 / 'edl.json', {'scenes': [{'id': 's001', 'kind': 'clip'}]})
a_blk = argparse.Namespace(episode=str(ep8_f1), kind='sep', reason='MrBeast quyết 2026-12-09: Sếp ghi rõ áp cho E008 luật mới')
msg = raises_exit(lambda: status.cmd_upgrade_core(a_blk))
check('F1b E008 sau 4b: --kind sep không có cụm "chấp nhận dừng tập" bị chặn', bool(msg) and 'chấp nhận dừng tập' in str(msg), str(msg))
a_allow = argparse.Namespace(episode=str(ep8_f1), kind='sep',
                             reason='MrBeast quyết 2026-12-09: Sếp ghi rõ áp cho E008, chấp nhận dừng tập')
check('F1c E008 sau 4b: --kind sep có cụm "chấp nhận dừng tập" được phép', not raises_exit(lambda: status.cmd_upgrade_core(a_allow)))
a_chan = argparse.Namespace(episode=str(ep8_f1), kind='chan', reason='MrBeast quyết 2026-12-09: sửa lỗi chặn API chết')
check('F1d E008 sau 4b: --kind chan luôn được phép', not raises_exit(lambda: status.cmd_upgrade_core(a_chan)))
a_e7 = argparse.Namespace(episode=str(ep7_f1), kind='sep', reason='MrBeast quyết 2026-12-09: Sếp ghi rõ áp cho E007 luật cũ')
check('F1e E007 sau 4b không bị chặn bởi F1 (F1 áp từ E008)', not raises_exit(lambda: status.cmd_upgrade_core(a_e7)))

# ---------- F2: tự động dự phòng cx/gpt-6.2-sol → gemini-4-neon-medium (v1.6.0) ----------
ep8_f2 = make_ep('E008', 'f2')
ep7_f2 = make_ep('E007', 'f2')
check('F2a roles.fallback_review_model: E007 None, E008 gemini-4-neon-medium',
      roles.fallback_review_model(ep7_f2) is None and roles.fallback_review_model(ep8_f2) == 'gemini-4-neon-medium')
orig_codex = gpt_review.codex
orig_fb = gpt_review.call_neon_fallback
try:
    def _fail_codex(*args, **kwargs):
        raise RuntimeError('9router HTTP 503 sau 2 lần')

    def _ok_fb(prompt, images=(), schema=None, model=None):
        return {'scenes': [{'id': 's001', 'verdict': 'ĐẠT', 'severity': 'none', 'issue': '', 'fix': ''}]}

    gpt_review.codex = _fail_codex
    gpt_review.call_neon_fallback = _ok_fb
    res, used_m, used_fb = gpt_review.call_with_fallback('test', [], gpt_review.SCHEMA_SHEET, ep=ep8_f2, mode='sheet')
    check('F2b E008 tự chuyển dự phòng sang gemini-4-neon-medium',
          used_fb is True and used_m == 'gemini-4-neon-medium' and res['scenes'][0]['verdict'] == 'ĐẠT')
    log_txt = (ep8_f2 / 'log.md').read_text(encoding='utf-8')
    check('F2c ghi dòng dự phòng vào log.md', 'F2 dự phòng' in log_txt and 'gemini-4-neon-medium' in log_txt)
    # Kiểm gate_log ghi fallback: true và _record_valid / gate_ok chấp nhận (cả med mới lẫn high lịch sử)
    out_f = ep8_f2 / 'qa' / 'coverage_review.md'
    out_f.write_text('# fallback review\n', encoding='utf-8')
    rec = rz.gate_log(ep8_f2, 'coverage', 'ĐẠT', 'gemini-4-neon-medium', out_f, note='fallback test', in_sha='abc123', fallback=True)
    check('F2d gates.jsonl có fallback: true', rec.get('fallback') is True and rz.gates(ep8_f2)[-1].get('fallback') is True)
    check('F2e _record_valid và gate_ok chấp nhận bản ghi fallback',
          rz._record_valid(ep8_f2, rz.gates(ep8_f2)[-1]) == '' and rz.gate_ok(ep8_f2, 'coverage', 'abc123'),
          rz._record_valid(ep8_f2, rz.gates(ep8_f2)[-1]))
    # E007 không tự fallback
    e7_raised = False
    try:
        gpt_review.call_with_fallback('test', [], gpt_review.SCHEMA_SHEET, ep=ep7_f2, mode='sheet')
    except RuntimeError:
        e7_raised = True
    check('F2f E007 không tự chuyển dự phòng (giữ hành vi cũ)', e7_raised)
finally:
    gpt_review.codex = orig_codex
    gpt_review.call_neon_fallback = orig_fb

# ---------- F3: cảnh báo stand_in > 15% thời lượng chương ----------
ep8_f3 = make_ep('E008', 'f3')
ss_f3 = [
    ('ch01_1', ' '.join(['wort'] * 50)),
    ('ch01_2', ' '.join(['wort'] * 150)),
    ('ch02_1', ' '.join(['wort'] * 10)),
    ('ch02_2', ' '.join(['wort'] * 190)),
]
rows_f3 = {
    'ch01_1': {'kind': 'đứng thay', 'refs': 'F01 0:00-0:20'},
    'ch01_2': {'kind': 'đúng', 'refs': 'F01 0:20-1:20'},
    'ch02_1': {'kind': 'đứng thay', 'refs': 'F01 1:20-1:25'},
    'ch02_2': {'kind': 'đúng', 'refs': 'F01 1:25-2:25'},
}
w_cov = coverage.stand_in_chapter_warnings(ep8_f3, ss_f3, rows_f3)
check('F3a coverage cảnh báo ch01 (25% > 15%) và không cảnh báo ch02 (5%)',
      len(w_cov) == 1 and w_cov[0].startswith('ch01:'), str(w_cov))

# ---------- F4: plan_lint stand_in tên riêng/mốc giờ + oton speakers/cut ----------
ep8_f4 = make_ep('E008', 'f4')
(ep8_f4 / 'facts.md').write_text('# Facts\n\n## Thực thể\n- Parmitano | người\n- Baikonur | nơi\n', encoding='utf-8')
epi_f4 = {
    'scenes': [
        {'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 10.0, 'kind': 'clip'},
        {'id': 's002', 'ch': 'ch01', 'start': 10.0, 'end': 20.0, 'kind': 'clip'},
        {'id': 's003', 'ch': 'ch01', 'start': 20.0, 'end': 60.0, 'kind': 'clip'},
    ]
}
tl_f4 = {
    'segs': {
        'ch01_1': {
            'words': [
                {'w': 'Um', 's': 1.0, 'e': 1.3},
                {'w': '13:09', 's': 1.4, 'e': 2.0},
                {'w': 'UTC', 's': 2.1, 'e': 2.5},
                {'w': 'meldet', 's': 2.6, 'e': 3.0},
                {'w': 'Parmitano', 's': 3.1, 'e': 3.8},
                {'w': 'Wasser', 's': 3.9, 'e': 4.4},
                {'w': 'Die', 's': 11.0, 'e': 11.3},
                {'w': 'Stille', 's': 11.4, 'e': 12.0},
                {'w': 'wächst', 's': 12.1, 'e': 12.6},
            ]
        }
    }
}
ctx_f4 = {
    's001': {'stand_in': 'Soyuz khác năm'},
    's002': {'stand_in': 'cảnh trạm chung'},
    's003': {},
}
E_f4, W_f4 = [], []
plan_lint.v52_stand_in_checks(ep8_f4, epi_f4, tl_f4, ctx_f4, {}, 60.0, E_f4, W_f4)
check('F3b plan_lint cảnh báo ch01 stand_in 33% > 15%', any('ch01:' in w and 'stand_in' in w for w in W_f4), str(W_f4))
check('F4a plan_lint chặn stand_in ở câu có tên riêng "Parmitano"', any('s001' in e and 'Parmitano' in e for e in E_f4), str(E_f4))
check('F4b plan_lint chặn stand_in ở câu có mốc giờ "13:09 UTC"', any('s001' in e and '13:09' in e for e in E_f4), str(E_f4))
check('F4c plan_lint không chặn s002 (câu chung không tên riêng/mốc giờ)', not any('s002' in e for e in E_f4), str(E_f4))

# F4 oton speakers & midword cut
oton_f4 = {
    'o01': {
        'src': 'F01', 'in': 10.0, 'dur': 4.0,
        'speakers': ['Luca Parmitano', 'Chris Cassidy'],
        'sub': 'Parmitano: Wasser im Helm. / Houston: Verstanden.',
        'words_offset': 9.5,
        'words': [
            {'w': 'Terminate', 's': 0.2, 'e': 0.9},   # cắt tại rel_in = 0.5 -> giữa từ Terminate!
            {'w': 'now', 's': 1.0, 'e': 1.4},
            {'w': 'copy', 's': 4.2, 'e': 4.8},        # cắt tại rel_out = 4.5 -> giữa từ copy!
        ],
    },
    'o02': {
        'src': 'F01', 'in': 20.0, 'dur': 3.0,
        'speakers': ['Luca Parmitano', 'Chris Cassidy'],
        'sub': 'Parmitano: Alles klar. / Cassidy: Roger.',
        'words_offset': 19.5,
        'words': [
            {'w': 'All', 's': 0.52, 'e': 0.8},
            {'w': 'clear', 's': 0.9, 'e': 1.3},
            {'w': 'roger', 's': 2.8, 'e': 3.45},
        ],
    },
}
E_ot, W_ot = [], []
plan_lint.oton_v52_checks(ep8_f4, oton_f4, {}, E_ot, W_ot)
check('F4d oton chặn phụ đề ghi người nói "Houston" không khớp speakers',
      any('o01' in e and 'Houston' in e for e in E_ot), str(E_ot))
check('F4e oton chặn điểm cắt đầu cắt giữa từ "Terminate"',
      any('o01' in e and 'Terminate' in e for e in E_ot), str(E_ot))
check('F4f oton chặn điểm cắt cuối cắt giữa từ "copy"',
      any('o01' in e and 'copy' in e for e in E_ot), str(E_ot))
check('F4g o02 khớp speakers và điểm cắt sạch thì không báo lỗi',
      not any('o02' in e for e in E_ot), str(E_ot))

# ---------- F5: doctor.py cảnh báo 2 tập cùng bước nặng 4c-4e ----------
rows_2heavy = [
    {'ma': 'E008', 'buoc': '4c-4d-dung', 'can_sep': False},
    {'ma': 'E009', 'buoc': '4e-chuong', 'can_sep': False},
]
rows_1heavy = [
    {'ma': 'E008', 'buoc': '4e-chuong', 'can_sep': False},
    {'ma': 'E009', 'buoc': '3-kich-ban', 'can_sep': False},
]
rows_paused = [
    {'ma': 'E008', 'buoc': '4c-4d-dung', 'can_sep': False},
    {'ma': 'E009', 'buoc': '4e-chuong', 'can_sep': True},
]
w5 = doctor.heavy_phase_warning(rows_2heavy)
check('F5a doctor cảnh báo khi 2 tập cùng ở 4c-4e', 'E008' in w5 and 'E009' in w5 and 'lệch pha' in w5, w5)
check('F5b doctor không cảnh báo khi chỉ 1 tập ở 4c-4e', doctor.heavy_phase_warning(rows_1heavy) == '')
check('F5c doctor không cảnh báo khi tập kia đang dừng can_sep', doctor.heavy_phase_warning(rows_paused) == '')

# ---------- F6: gen_images auto-soften + trần 2 lượt/asset ----------
ep8_f6 = make_ep('E008', 'f6')
ep7_f6 = make_ep('E007', 'f6')
# Tạo manifest giả: ai01 đã tạo 2 lượt thành công, ai02 đã tạo 1 lượt
mf = ep8_f6 / 'media' / 'img' / 'manifest.jsonl'
mf.write_text('\n'.join(json.dumps(x) for x in [
    {'id': 'ai01', 'outcome': 'success'},
    {'id': 'ai01', 'outcome': 'success'},
    {'id': 'ai02', 'outcome': 'success'},
]) + '\n', encoding='utf-8')
e6_err, e6_warn = gen_images.check_retry_cap(ep8_f6, ['ai01', 'ai02'])
check('F6a E008 chặn ai01 vượt trần 2 lượt', len(e6_err) == 1 and 'ai01' in e6_err[0], str(e6_err))
check('F6b E008 cảnh báo ai02 là lượt cuối (2/2)', len(e6_warn) == 1 and 'ai02' in e6_warn[0], str(e6_warn))
e6_fe, e6_fw = gen_images.check_retry_cap(ep8_f6, ['ai01'], force='MrBeast cho thử lại')
check('F6c E008 --force cho qua kèm cảnh báo', not e6_fe and len(e6_fw) == 1, str((e6_fe, e6_fw)))
shutil.copy2(mf, ep7_f6 / 'media' / 'img' / 'manifest.jsonl')
check('F6d E007 không bị chặn bởi F6', gen_images.check_retry_cap(ep7_f6, ['ai01']) == ([], []))

# Tạo ảnh PNG nền trong có mép cứng (răng cưa + viền sáng halo) để test auto_soften
arr = np.zeros((160, 160, 4), dtype=np.uint8)
arr[30:130, 30:130] = [40, 40, 60, 255]     # thân tối, alpha cứng 255
arr[30:32, 30:130] = [250, 250, 250, 255]   # vành sáng trắng halo
arr[128:130, 30:130] = [250, 250, 250, 255]
arr[30:130, 30:32] = [250, 250, 250, 255]
arr[30:130, 128:130] = [250, 250, 250, 255]
png_p = ep8_f6 / 'media' / 'img' / 's01.png'
Image.fromarray(arr, 'RGBA').save(png_p)
softened = gen_images.auto_soften(ep8_f6, [{'id': 's01'}], {'s01': {'kind': 'sabaan'}})
check('F6e gen_images.auto_soften tự chạy check_cutout --soften cho asset sa bàn',
      softened == ['s01'] and 'auto-soften' in (ep8_f6 / 'log.md').read_text(encoding='utf-8'), str(softened))

# ---------- F7: caps.voice = 3 có điều kiện + ledger_main merge_lexicon ----------
ep8_v_ok = make_ep('E008', 'vok')
rz.gate_log(ep8_v_ok, 'voice', 'KHÔNG ĐẠT', 'gemini-4-neon-high', note='lỗi nặng 5')
rz.gate_log(ep8_v_ok, 'voice', 'KHÔNG ĐẠT', 'gemini-4-neon-high', note='lỗi nặng 2')
check('F7a E008 voice lượt 2 giảm lỗi nặng (5 → 2): tự cho chạy lượt 3 (can_sep False)',
      not rz.status(ep8_v_ok).get('can_sep'))
rz.gate_log(ep8_v_ok, 'voice', 'KHÔNG ĐẠT', 'gemini-4-neon-high', note='lỗi nặng 1')
check('F7b E008 voice lượt 3 trượt: đặt can_sep True', bool(rz.status(ep8_v_ok).get('can_sep')))

ep8_v_bad = make_ep('E008', 'vbad')
rz.gate_log(ep8_v_bad, 'voice', 'KHÔNG ĐẠT', 'gemini-4-neon-high', note='lỗi nặng 4')
rz.gate_log(ep8_v_bad, 'voice', 'KHÔNG ĐẠT', 'gemini-4-neon-high', note='lỗi nặng 4')
check('F7c E008 voice lượt 2 KHÔNG giảm lỗi nặng (4 → 4): dừng can_sep, không tự chạy lượt 3',
      bool(rz.status(ep8_v_bad).get('can_sep')) and 'F7' in (rz.status(ep8_v_bad).get('can_sep_reason') or ''))

dst_lex = "entries:\n  Houston: Hiuston\n  NASA: NASA\n"
src_lex = "entries:\n  Houston: Hjuston\n  NASA: NASA\n  Parmitano: Parmitano  # E007\n"
out_lex, conf_lex = ledger_main.merge_lexicon(src_lex, dst_lex, 'entries')
check('F7d merge_lexicon thêm khóa mới (Parmitano)', 'Parmitano: Parmitano' in out_lex, out_lex)
check('F7e merge_lexicon KHÔNG ghi đè khóa xung đột (Houston giữ Hiuston) và báo cảnh báo',
      'Houston: Hiuston' in out_lex and 'Houston: Hjuston' not in out_lex and len(conf_lex) == 1 and 'Houston' in conf_lex[0],
      str((out_lex, conf_lex)))

dst_h = 'terms:\n  Houston: {say: Hiuston, src: "E001"}\n'
src_h = 'terms:\n  Houston: {say: Hjuston, src: "E008"}\n  Cassidy: {say: Kässidi, src: "E008"}\n'
out_h, conf_h = ledger_main.merge_lexicon(src_h, dst_h, 'terms')
check('F7f merge_lexicon terms (lexicon-heard): thêm Cassidy, giữ nguyên Houston + báo xung đột',
      'Cassidy:' in out_h and 'say: Hiuston' in out_h and len(conf_h) == 1 and 'Houston' in conf_h[0], str((out_h, conf_h)))

# ---------- F9: status.metrics step/time_min/chet_phut + rz.heavy_slot log ----------
ep8_f9 = make_ep('E008', 'f9')
rz.save_yaml(ep8_f9 / 'status.yaml', {'code': 'E008', 'step': '4b-ke-hoach', 'can_sep': False})
(ep8_f9 / 'qa' / 'gates.jsonl').write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in [
    {'ts': '2026-12-09T08:00:00', 'gate': 'script', 'round': 1, 'verdict': 'ĐẠT', 'by': 'gemini-4-neon-high'},
    {'ts': '2026-12-09T08:30:00', 'gate': 'voice', 'round': 1, 'verdict': 'ĐẠT', 'by': 'gemini-4-neon-high'},
    {'ts': '2026-12-09T10:30:00', 'gate': 'plan-lint', 'round': 1, 'verdict': 'ĐẠT', 'by': 'plan_lint.py'},
    {'ts': '2026-12-09T11:30:00', 'gate': 'chapter:ch01', 'round': 1, 'verdict': 'ĐẠT', 'by': 'gemini-4-neon-high'},
]) + '\n', encoding='utf-8')
(ep8_f9 / 'log.md').write_text('\n'.join([
    '# E008',
    '- 2026-12-09T08:00:00 mở tập E008',
    '- 2026-12-09T10:00:00 upgrade-core [sep] a → b: chờ luật mới',
    '- 2026-12-09T10:40:00 heavy_slot (render): chờ hàng đợi nặng 12.5 phút',
    '- 2026-12-09T11:25:00 gỡ cờ dừng: MrBeast quyết',
]) + '\n', encoding='utf-8')
m9 = status.metrics(ep8_f9)
check('F9a metrics lấy step thực tế = 4e-chuong (không bị kẹt 4b-ke-hoach)', m9.get('step') == '4e-chuong', str(m9.get('step')))
check('F9b metrics có time_min cho các bước đã có cổng',
      'kich-ban' in m9.get('time_min', {}) and 'cham-chuong' in m9.get('time_min', {}), str(m9.get('time_min')))
cp = m9.get('chet_phut') or {}
check('F9c metrics tách chet_phut đúng lý do (cho_luat=90, cho_nguoi=45, cho_hang_doi_nang=12)',
      cp.get('cho_luat') == 90 and cp.get('cho_nguoi') == 45 and cp.get('cho_hang_doi_nang') == 12, str(cp))

# Test rz.heavy_slot ghi phút chờ vào log.md
ep9_hs = make_ep('E009', 'hs')
orig_ep_dir = rz.EPISODES
orig_time = rz.time.time
orig_ms = rz.machine_state
orig_ready = rz.heavy_ready
os.environ['RZ_HEAVY_LOCK'] = str(SCR / 'test_heavy.lock')
try:
    rz.EPISODES = SCR
    t_calls = [1000.0, 1180.0]  # giả lập chờ 180s = 3.0 phút
    rz.time.time = lambda: t_calls.pop(0) if len(t_calls) > 1 else t_calls[0]
    rz.machine_state = lambda: {'ram_free_gb': 8.0, 'swap_used_gb': 1.0, 'disk_free_gb': 50.0}
    rz.heavy_ready = lambda st=None: ''
    with rz.heavy_slot('render-test', 'E009'):
        pass
    hs_log = (ep9_hs / 'log.md').read_text(encoding='utf-8')
    check('F9d rz.heavy_slot ghi phút chờ vào log.md (3.0 phút)', 'chờ hàng đợi nặng 3.0 phút' in hs_log, hs_log)
finally:
    rz.EPISODES = orig_ep_dir
    rz.time.time = orig_time
    rz.machine_state = orig_ms
    rz.heavy_ready = orig_ready
    os.environ.pop('RZ_HEAVY_LOCK', None)

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(0 if not BAD else 1)
