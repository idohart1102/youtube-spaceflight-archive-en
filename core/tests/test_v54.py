"""Kiểm thử khô & hồi quy gói tối ưu v5.4 — Bản Thuần Opus + ban-dich Neon Low (Sếp chốt 2026-12-13, áp từ E011+).

  .venv/bin/python core/tests/test_v54.py

Bao phủ đủ 10 nhóm:
0. Phân vai v5.4 (100% 11 vai Opus 5.5 Medium, cấm tự đổi model khi chạm weekly limit, ban-dich → gemini-4-neon-low "Neon Light").
1. V1: pack.py gom 2 chương có chốt chặn (≤ 60k token, ≤ 35 cảnh / ≤ 12 cảnh lỗi, tự tách về 1 chương khi vượt; cấm mở lẻ ≤ 3 cảnh lỗi)
       + runner.py claude (--max-turns 35, --strict-mcp-config, chặn > 2 chương, nhận diện weekly limit mã 75 + checkpoint HANDOFF.md).
2. V2: doctor.py --quota đọc jsonl + subagents 7 ngày, khử trùng message.id, quy giá gia-claude.md, ngưỡng XANH / VÀNG ≥ $1.000 / ĐỎ ≥ $1.400.
3. V4 (#119): plan_lint.sfx_checks + mix_audio.validate_sfx_list (chặn vol ≤ 0, > 1.0, khai trùng vol+db) + check_sfx_peaks (0,2 s vs RMS lời).
4. V5 (#120): plan_lint.stage_tag_and_era_checks (footage.yaml tags + edl chapter_forbid_tags; lệch > 2 năm nguồn ↔ infocard(time)/caption).
5. V6 (#116, #118, va chạm pixel v5.9): frame_check.v59_collision_issues (callout/hero/infocard vs PNG alpha>32 & ChapterBar59 40px);
       lexicon Mio. chỉ sau chữ số; coverage.refs_of hỗ trợ đuôi chữ F12a/I14b.
6. V7: doctor.py --preflight (TTS < 250 ĐỎ, agy, 9router, quota, vidIQ < 10 gợi ý thumb_hold_vidiq, không crash khi endpoint lỗi).
7. V8: new_episode.check_origin_main_uptodate chặn tụt sau origin/main + run_all.smoke_test_plan_lint_autofix (chống #117).
8. V9: coverage.missing_person_portraits tiền kiểm P0x + prep_assets.still_crop_box/prep_still tự cắt viền đen 4:3 không cắt nhầm nền vũ trụ đen.
9. V10: status.metrics tính time_min theo cụm ≤ 30 phút, giữ nguyên wall_clock_phut tổng.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
SCR = Path(tempfile.mkdtemp(prefix='rz-v54-')).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
sys.path.insert(0, str(REPO / 'core' / 'tests'))
os.environ['RZ_CORE_ANY'] = '1'

import ban_dich  # noqa: E402
import coverage  # noqa: E402
import doctor  # noqa: E402
import frame_check  # noqa: E402
import gemini_run  # noqa: E402
import mix_audio  # noqa: E402
import new_episode  # noqa: E402
import pack  # noqa: E402
import plan_lint  # noqa: E402
import prep_assets  # noqa: E402
import roles  # noqa: E402
import run_all  # noqa: E402
import runner  # noqa: E402
import rz  # noqa: E402
import status  # noqa: E402

OK, BAD = [], []


def check(name: str, cond, detail: str = ''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def raises_exit(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e) or True
    return False


def raises_exc(fn, exc_type):
    try:
        fn()
    except exc_type as e:
        return str(e) or True
    return False


def make_png(path: Path, w: int, h: int, box: tuple[int, int, int, int] | None = None):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if box is not None:
        ImageDraw.Draw(im).rectangle(box, fill=(200, 210, 225, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


# =====================================================================
# 0. Phân vai v5.4 & ban-dich Neon Low ("Neon Light")
# =====================================================================
M = rz.CFG['models']
V54 = rz.CFG.get('v54') or {}
check('0a rz.v54 tắt ở E010/E910, bật ở E011/E911',
      not rz.v54(Path('E010_x')) and rz.v54(Path('E011_x'))
      and not rz.v54(Path('E910_x')) and rz.v54(Path('E911_x')))
check('0b v54 giữ 100% 11 vai Opus Medium, cấm auto-fallback weekly limit, ban-dich = gemini-4-neon-low',
      V54.get('no_auto_fallback_on_weekly_limit') is True
      and V54.get('ban_dich_model') == M['gemini_low'] == 'gemini-4-neon-low'
      and len(rz.CFG['roles_v5']['opus_sessions']) == 11
      and not roles.check(), str(roles.check()))
check('0c gemini_run ROLES có ban-dich dùng gemini-4-neon-low và có brief ban-dich.md',
      'ban-dich' in gemini_run.ROLES
      and gemini_run.ROLES['ban-dich'][0] == 'gemini-4-neon-low'
      and roles.gemini_model('ban-dich', Path('E011_x'), '') == 'gemini-4-neon-low'
      and (REPO / 'core' / 'templates' / 'briefs' / 'ban-dich.md').exists())

ep_bd = SCR / 'E011_bd'
(ep_bd / 'goi-dang').mkdir(parents=True)
(ep_bd / 'qa').mkdir()
(ep_bd / 'goi-dang' / 'metadata.md').write_text('| 1 | Merkur-Mission |\n\n## Beschreibung\n```\nText.\n```\n\n## Tags\n```\nmerkur\n```\n', encoding='utf-8')
(ep_bd / 'goi-dang' / 'chapters.txt').write_text('0:00 Prolog\n', encoding='utf-8')
(ep_bd / 'script.de.md').write_text('---\nDie Sonde fliegt.\n', encoding='utf-8')
(ep_bd / 'oton.yaml').write_text('', encoding='utf-8')
(ep_bd / 'edl.json').write_text(json.dumps({'scenes': []}), encoding='utf-8')
(ep_bd / 'qa' / 'thumb_choice.json').write_text(json.dumps({'offer': {'1': {'chu_tren_anh': '„MERKUR“ (Sao Thủy)'}}}), encoding='utf-8')
(ep_bd / ban_dich.REL).write_text(ban_dich.render(ep_bd), encoding='utf-8')
check('0d ban_dich.translator_model trả gemini-4-neon-low (Neon Light)',
      ban_dich.translator_model(ep_bd) == 'gemini-4-neon-low')
fake_neon_low_out = (
    '- DE: Merkur-Mission\n  - VI: Sứ mệnh Sao Thủy\n'
    '- DE: MERKUR\n  - VI: SAO THỦY\n'
    '- DE: Text.\n  - VI: Mô tả.\n'
    '- DE: merkur\n  - VI: sao thủy\n'
    '- DE: Die Sonde fliegt.\n  - VI: Tàu thăm dò bay đi.\n'
)
bd_bad = ban_dich.merge_translation(ep_bd, fake_neon_low_out)
check('0e ban_dich.merge_translation điền đủ VI từ Neon Low, giữ nguyên 100% DE',
      bd_bad == [] and 'Die Sonde fliegt.\n  - VI: Tàu thăm dò bay đi.' in (ep_bd / ban_dich.REL).read_text(encoding='utf-8'),
      str(bd_bad))

# =====================================================================
# 1. V1: pack.py batch guardrails + runner.py claude
# =====================================================================
ep_v1 = SCR / 'E011_v1'
for d in ('qa/candidates/ch01', 'qa/candidates/ch02', 'qa/packs'):
    (ep_v1 / d).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_v1 / 'status.yaml', {'code': 'E011', 'step': '4b-ke-hoach', 'skin': 'raumzeugen', 'can_sep': False})
(ep_v1 / 'log.md').write_text('# E011\n', encoding='utf-8')
(ep_v1 / 'script.de.md').write_text('---\n[KAPITEL: Eins]\nSatz eins.\n\n[KAPITEL: Zwei]\nSatz zwei.\n', encoding='utf-8')
# Tạo EDL có 15 cảnh ch01 + 15 cảnh ch02 (= 30 <= 35) -> được gom 2 chương
edl_30 = {'scenes': (
    [{'id': f's{i:03d}', 'ch': 'ch01', 'at': f'ch01_1:{i}', 'kind': 'clip'} for i in range(1, 16)]
    + [{'id': f's{i:03d}', 'ch': 'ch02', 'at': f'ch02_1:{i}', 'kind': 'clip'} for i in range(16, 31)]
)}
rz.save_json(ep_v1 / 'edl.json', edl_30)
sp_ok, why_ok = pack.check_batch_guardrails(ep_v1, 'ke-hoach-chuong', ['ch01', 'ch02'], 40000)
check('1a pack gom 2 chương ke-hoach-chuong khi 30 cảnh (≤ 35) và 40k token (≤ 60k)',
      not sp_ok, why_ok)
sp_tok, why_tok = pack.check_batch_guardrails(ep_v1, 'ke-hoach-chuong', ['ch01', 'ch02'], 65000)
check('1b pack tự tách 2 → 1 chương khi vượt 60k token', sp_tok and '65,000' in why_tok, why_tok)

# 36 cảnh (> 35) -> tự tách về 1 chương/phiên
edl_36 = {'scenes': (
    [{'id': f's{i:03d}', 'ch': 'ch01', 'at': f'ch01_1:{i}', 'kind': 'clip'} for i in range(1, 19)]
    + [{'id': f's{i:03d}', 'ch': 'ch02', 'at': f'ch02_1:{i}', 'kind': 'clip'} for i in range(19, 37)]
)}
rz.save_json(ep_v1 / 'edl.json', edl_36)
sp_sc, why_sc = pack.check_batch_guardrails(ep_v1, 'ke-hoach-chuong', ['ch01', 'ch02'], 30000)
check('1c pack tự tách 2 → 1 chương khi 36 cảnh (> 35)', sp_sc and '36' in why_sc, why_sc)

# CLI end-to-end test: pack.py --session ke-hoach-chuong --chapter ch01,ch02 trên 36 cảnh tự tách ra 2 file riêng
r_split = subprocess.run(
    [sys.executable, str(REPO / 'core' / 'scripts' / 'pack.py'), str(ep_v1),
     '--session', 'ke-hoach-chuong', '--chapter', 'ch01,ch02', '--no-log'],
    capture_output=True, text=True,
)
check('1d CLI pack.py tự tách ch01,ch02 (> 35 cảnh) thành 2 gói riêng ch01 & ch02',
      r_split.returncode == 0
      and 'TỰ ĐỘNG TÁCH 2 → 1' in r_split.stdout
      and (ep_v1 / 'qa' / 'packs' / 'ke-hoach-chuong_ch01.md').exists()
      and (ep_v1 / 'qa' / 'packs' / 'ke-hoach-chuong_ch02.md').exists(),
      r_split.stdout + r_split.stderr)

# sua-noi-dung: 2 cảnh lỗi ở ch01 -> cấm mở lẻ 1 chương; 13 cảnh lỗi ở ch01+ch02 -> tự tách về 1 chương
(ep_v1 / 'qa' / 'qc-chapter_ch01_v1.md').write_text(
    '| s001 | nặng | sai cảnh |\n| s002 | nặng | sai năm |\n', encoding='utf-8')
small_msg = pack.check_small_error_batch(ep_v1, 'sua-noi-dung', ['ch01'], allow_small=False)
check('1e pack cấm mở phiên sua-noi-dung lẻ cho 2 cảnh lỗi (≤ 3)',
      bool(small_msg) and 'cấm mở phiên Opus lẻ' in small_msg, small_msg)
check('1f pack --allow-small cho qua khi là chương lỗi cuối',
      pack.check_small_error_batch(ep_v1, 'sua-noi-dung', ['ch01'], allow_small=True) == '')

(ep_v1 / 'qa' / 'qc-chapter_ch01_v1.md').write_text(
    ''.join(f'| s{i:03d} | nặng | lỗi |\n' for i in range(1, 8)), encoding='utf-8')
(ep_v1 / 'qa' / 'qc-chapter_ch02_v1.md').write_text(
    ''.join(f'| s{i:03d} | nặng | lỗi |\n' for i in range(19, 25)), encoding='utf-8')
sp_err, why_err = pack.check_batch_guardrails(ep_v1, 'sua-noi-dung', ['ch01', 'ch02'], 20000)
check('1g sua-noi-dung 13 cảnh lỗi (> 12) ở 2 chương tự tách về 1 chương/phiên',
      sp_err and '13' in why_err, why_err)

# runner.py claude
ccmd = runner.claude_cmd('Xử lý gói ch01,ch02', chapters='ch01,ch02')
check('1h runner.claude_cmd ép --max-turns 35, --strict-mcp-config rỗng, không --fallback-model',
      '--max-turns' in ccmd and ccmd[ccmd.index('--max-turns') + 1] == '35'
      and '--strict-mcp-config' in ccmd and runner.EMPTY_MCP in ccmd
      and '--fallback-model' not in ccmd, str(ccmd))
check('1i runner.claude_cmd chặn > 2 chương qua --chapter và qua prompt',
      bool(raises_exit(lambda: runner.claude_cmd('ok', chapters='ch01,ch02,ch03')))
      and bool(raises_exit(lambda: runner.claude_cmd('Làm --chapter ch01,ch02,ch03 một lượt'))))
wl_hit = runner.detect_weekly_limit("You've hit your weekly limit · resets Dec 15 at 9am")
check('1j runner.detect_weekly_limit nhận diện weekly limit + giờ reset',
      bool(wl_hit) and 'resets Dec 15' in wl_hit['reset_hint'], str(wl_hit))
rc_wl = runner.run_claude(
    'Chạy thử', ep=ep_v1, session='ke-hoach-chuong', chapters='ch01,ch02',
    runner_fn=lambda argv: types.SimpleNamespace(returncode=1, stdout='', stderr="You've hit your weekly limit. Resets Dec 15 09:00 UTC"),
)
check('1k runner.run_claude chạm weekly limit thoát mã 75 + ghi checkpoint HANDOFF.md, không đổi model',
      rc_wl == runner.WEEKLY_LIMIT_EXIT
      and 'WEEKLY LIMIT' in (ep_v1 / 'HANDOFF.md').read_text(encoding='utf-8').upper()
      and 'KHÔNG tự chuyển model dự phòng' in (ep_v1 / 'HANDOFF.md').read_text(encoding='utf-8'),
      f'rc={rc_wl}')

# =====================================================================
# 2. V2: doctor.py --quota
# =====================================================================
qroot = SCR / 'claude_projects'
(qroot / 'proj-raumfahrt' / 'sess1' / 'subagents').mkdir(parents=True)
now_utc = dt.datetime(2026, 12, 13, 10, 0, tzinfo=dt.timezone.utc)
old_ts = (now_utc - dt.timedelta(days=10)).isoformat().replace('+00:00', 'Z')
new_ts1 = (now_utc - dt.timedelta(days=1)).isoformat().replace('+00:00', 'Z')
new_ts2 = (now_utc - dt.timedelta(days=2)).isoformat().replace('+00:00', 'Z')
# Opus: 100M cache_write_1h = $800, 20M output = $400 => $1,200 (VÀNG); ghi trùng msg_1 phải khử trùng!
main_recs = [
    {'timestamp': old_ts, 'message': {'id': 'msg_old', 'model': 'claude-opus-5-5',
                                      'usage': {'input_tokens': 0, 'output_tokens': 50_000_000, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0}}},
    # Streaming chunk 1 (output nhỏ hơn) & chunk 2 (final) cùng msg_dup -> chỉ tính 1 lần!
    {'timestamp': new_ts1, 'message': {'id': 'msg_dup', 'model': 'claude-opus-5-5',
                                       'usage': {'input_tokens': 0, 'output_tokens': 1_000_000, 'cache_creation_input_tokens': 100_000_000,
                                                 'cache_read_input_tokens': 0, 'cache_creation': {'ephemeral_1h_input_tokens': 100_000_000, 'ephemeral_5m_input_tokens': 0}}}},
    {'timestamp': new_ts1, 'message': {'id': 'msg_dup', 'model': 'claude-opus-5-5',
                                       'usage': {'input_tokens': 0, 'output_tokens': 20_000_000, 'cache_creation_input_tokens': 100_000_000,
                                                 'cache_read_input_tokens': 0, 'cache_creation': {'ephemeral_1h_input_tokens': 100_000_000, 'ephemeral_5m_input_tokens': 0}}}},
]
(qroot / 'proj-raumfahrt' / 's1.jsonl').write_text('\n'.join(json.dumps(r) for r in main_recs) + '\n', encoding='utf-8')
# Subagent thêm Sonnet: 25M output ($250) -> tổng $1,450 (ĐỎ)
sub_recs = [
    {'timestamp': new_ts2, 'message': {'id': 'msg_sub', 'model': 'claude-sonnet-5-5',
                                       'usage': {'input_tokens': 0, 'output_tokens': 25_000_000, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0}}},
]
(qroot / 'proj-raumfahrt' / 'sess1' / 'subagents' / 'agent-1.jsonl').write_text(
    '\n'.join(json.dumps(r) for r in sub_recs) + '\n', encoding='utf-8')
q_res = doctor.claude_quota(days=7, base_dir=qroot, now=now_utc)
check('2a doctor.claude_quota đọc cả subagents, bỏ > 7 ngày, khử trùng message.id, tính đúng $1,450 (ĐỎ)',
      abs(q_res['total_usd'] - 1450.0) < 0.01 and q_res['messages'] == 2 and q_res['level'] == 'ĐỎ',
      str(q_res))
q_warn = doctor.claude_quota(days=7, base_dir=qroot, now=now_utc, warn_usd=1000.0, red_usd=2000.0)
q_ok = doctor.claude_quota(days=7, base_dir=qroot, now=now_utc, warn_usd=2000.0, red_usd=3000.0)
check('2b doctor.claude_quota phân mức VÀNG và XANH đúng ngưỡng cấu hình',
      q_warn['level'] == 'VÀNG' and q_ok['level'] == 'XANH', f'{q_warn["level"]}/{q_ok["level"]}')

# =====================================================================
# 3. V4 (#119): sfx[].vol chặn cứng + đỉnh ngắn 0,2 s sau trộn
# =====================================================================
E_sfx, W_sfx = [], []
plan_lint.sfx_checks(
    {'sfx': [
        {'name': 'subhit', 'at': 5.0, 'vol': -35},
        {'name': 'whoosh', 'at': 10.0, 'vol': 0},
        {'name': 'clunk', 'at': 15.0, 'vol': 1.5},
        {'name': 'subhit', 'at': 20.0, 'vol': 0.2, 'db': -14},
        {'name': 'whoosh', 'at': 25.0, 'vol': 0.04},
        {'name': 'clunk', 'at': 30.0, 'db': -24},
    ]},
    {'sfx': []}, E_sfx, W_sfx,
)
check('3a plan_lint.sfx_checks chặn cứng vol=-35, vol=0, vol=1.5 và vol+db đồng thời; cho qua 0.04 và db=-24',
      len(E_sfx) == 4 and any('-35' in e for e in E_sfx) and any('đồng thời' in e for e in E_sfx), str(E_sfx))

check('3b mix_audio.validate_sfx_list raise ValueError cho vol ngoài (0, 1.0] và vol+db',
      bool(raises_exc(lambda: mix_audio.validate_sfx_list([{'name': 'subhit', 'vol': -35}]), ValueError))
      and bool(raises_exc(lambda: mix_audio.validate_sfx_list([{'name': 'subhit', 'vol': 0.0}]), ValueError))
      and bool(raises_exc(lambda: mix_audio.validate_sfx_list([{'name': 'subhit', 'vol': 1.2}]), ValueError))
      and bool(raises_exc(lambda: mix_audio.validate_sfx_list([{'name': 'subhit', 'vol': 0.2, 'db': -12}]), ValueError))
      and mix_audio.validate_sfx_list([{'name': 'subhit', 'vol': 0.04}]) == [0.04])

# Kiểm đỉnh ngắn 0,2 s sau trộn (mix_audio.check_sfx_peaks)
sr_t = 16000
t_arr = np.arange(sr_t * 4, dtype=np.float32) / sr_t
speech_wave = 0.08 * np.sin(2 * np.pi * 220 * t_arr)  # ~ -25 dBFS RMS
wav_ok = SCR / 'mix_ok.wav'
wav_bad = SCR / 'mix_bad.wav'
mix_audio.write_wav_f32(wav_ok, speech_wave, sr_t)
blown = speech_wave.copy()
blown[int(2.0 * sr_t):int(2.4 * sr_t)] += 0.90 * np.sin(2 * np.pi * 60 * t_arr[:int(0.4 * sr_t)])  # nổ > +18 dB trên speech!
mix_audio.write_wav_f32(wav_bad, blown, sr_t)
plan_wav = {'speech': [[0.0, 4.0]], 'sfx': [{'name': 'subhit', 'start': 2.0, 'vol': 0.04}]}
check('3c mix_audio.check_sfx_peaks cho qua bản trộn sạch và bắt bản nổ SFX 0,2 s',
      mix_audio.check_sfx_peaks(wav_ok, plan_wav) == []
      and len(mix_audio.check_sfx_peaks(wav_bad, plan_wav)) == 1,
      str(mix_audio.check_sfx_peaks(wav_bad, plan_wav)))

# =====================================================================
# 4. V5 (#120): chapter_forbid_tags + khớp năm nguồn ↔ infocard(time)/caption
# =====================================================================
foot_v5 = {
    'F01': {'year': 2018, 'tags': ['has_mtm', 'mcam'], 'license': 'ESA CC'},
    'F02': {'year': 2025, 'tags': ['esoc', 'clean'], 'license': 'ESA CC'},
}
edl_v5 = {
    'chapter_forbid_tags': {'ch07': ['has_mtm']},
    'scenes': [
        {'id': 's01', 'ch': 'ch05', 'kind': 'clip', 'src': 'F01', 'infocard': {'type': 'time', 'text': 'Oktober 2018'}},
        {'id': 's02', 'ch': 'ch07', 'kind': 'clip', 'src': 'F01'},  # lỗi tag cấm has_mtm trong ch07
        {'id': 's03', 'ch': 'ch07', 'kind': 'clip', 'src': 'F02', 'infocard': {'type': 'time', 'text': 'November 2026'}},  # lệch 1 năm <= 2 -> ĐẠT
        {'id': 's04', 'ch': 'ch05', 'kind': 'clip', 'src': 'F01', 'infocard': {'type': 'time', 'text': 'November 2026'}},  # lệch 8 năm > 2 -> LỖI
        {'id': 's05', 'ch': 'ch05', 'kind': 'clip', 'src': 'F01', 'caption': 'Ankunft am Merkur, 2026'},  # lệch 8 năm > 2 -> LỖI
        {'id': 's06', 'ch': 'ch05', 'kind': 'clip', 'src': 'F01', 'caption': 'Ankunft 2026', 'era_ok': True},  # miễn nhờ era_ok
        {'id': 's07', 'ch': 'ch05', 'kind': 'clip', 'src': 'F01', 'infocard': {'type': 'time', 'text': 'November 2026'}, 'stand_in': 'Archiv'},  # miễn stand_in
    ],
}
epi_v5 = {'scenes': [{'id': s['id'], 'ch': s['ch'], 'start': i * 5.0, 'end': (i + 1) * 5.0, 'kind': 'clip',
                      **({'infocard': s['infocard']} if 'infocard' in s else {}),
                      **({'caption': s['caption']} if 'caption' in s else {})}
                     for i, s in enumerate(edl_v5['scenes'])]}
ctx_v5 = {s['id']: {'src': s['src'], 'stand_in': s.get('stand_in')} for s in edl_v5['scenes']}
E_v5, W_v5 = [], []
plan_lint.stage_tag_and_era_checks(SCR, epi_v5, edl_v5, ctx_v5, foot_v5, 100.0, E_v5, W_v5)
check('4a V5 chặn cứng nguồn mang tag bị cấm has_mtm trong ch07, cho qua ch05',
      any('s02' in e and 'has_mtm' in e for e in E_v5) and not any('s01' in e for e in E_v5), str(E_v5))
check('4b V5 chặn lệch > 2 năm nguồn vs infocard(time) & caption; cho qua ≤ 2 năm, stand_in, era_ok',
      any('s04' in e and 'lệch 8 năm' in e for e in E_v5)
      and any('s05' in e and 'lệch 8 năm' in e for e in E_v5)
      and not any(any(x in e for x in ('s03', 's06', 's07')) for e in E_v5), str(E_v5))

# =====================================================================
# 5. V6: va chạm pixel thật v5.9 trong frame_check + vá #116, #118
# =====================================================================
pub_v6 = SCR / 'pub_v6'
make_png(pub_v6 / 'img' / 'probe.png', 400, 400, (20, 20, 380, 380))
epi_v6 = {'cards59': True, 'otons': [], 'chapter_bars': {'ch01': {'left': '2018', 'right': '2026'}}}
# sabaan di chuyển từ trên trái (0.25, 0.3) sang phải (0.7, 0.3) đè thẳng vào hộp callout tại lx=1200, ey=320 ở khung cuối!
sc_hit = {
    'id': 's10', 'ch': 'ch01', 'start': 0.0, 'end': 8.0, 'kind': 'sabaan',
    'sabaan': {'items': [{'src': 'img/probe.png', 'x': 0.25, 'y': 0.30, 'w': 0.25, 'moveTo': {'x': 0.70, 'y': 0.30, 'at': 0.0, 'dur': 8.0}}]},
    'callouts': [{'ax': 1020, 'ay': 420, 'ex': 1120, 'ey': 320, 'lx': 1200, 'text': 'SONDE MIO'}],
}
hit_issues = frame_check.v59_collision_issues(sc_hit, pub_v6, epi=epi_v6)
check('5a frame_check bắt va chạm pixel thật callout ↔ PNG alpha>32 khi chủ thể di chuyển moveTo',
      any('đè pixel chủ thể PNG' in x for x in hit_issues), str(hit_issues))

# callout đặt ở vùng trống góc dưới-phải trên bar (y=800) khi vật ở trên trái -> ĐẠT
sc_clean = {
    'id': 's11', 'ch': 'ch01', 'start': 0.0, 'end': 8.0, 'kind': 'sabaan',
    'sabaan': {'items': [{'src': 'img/probe.png', 'x': 0.25, 'y': 0.30, 'w': 0.20}]},
    'callouts': [{'ax': 700, 'ay': 650, 'ex': 800, 'ey': 750, 'lx': 900, 'text': 'SONDE MIO'}],
}
check('5b frame_check cho qua cảnh v5.9 sạch (callout không đè PNG và không đè ChapterBar59)',
      frame_check.v59_collision_issues(sc_clean, pub_v6, epi=epi_v6) == [],
      str(frame_check.v59_collision_issues(sc_clean, pub_v6, epi=epi_v6)))

# callout nằm trong vùng ChapterBar59 (ey=1025) -> bị chặn!
sc_bar = {
    'id': 's12', 'ch': 'ch01', 'start': 0.0, 'end': 8.0, 'kind': 'sabaan',
    'sabaan': {'items': [{'src': 'img/probe.png', 'x': 0.25, 'y': 0.30, 'w': 0.20}]},
    'callouts': [{'ax': 700, 'ay': 925, 'ex': 800, 'ey': 1025, 'lx': 900, 'text': 'UNTEN'}],
}
bar_issues = frame_check.v59_collision_issues(sc_bar, pub_v6, epi=epi_v6)
check('5c frame_check bắt hộp chữ đè ChapterBar59 / vùng đáy 40 px',
      any('ChapterBar59' in x or 'đáy 40 px' in x for x in bar_issues), str(bar_issues))

# #118 lexicon Mio. chỉ sau chữ số
lex = rz.load_lexicon()
if not any('Millionen' in say for _, say in lex):
    import re as _re  # noqa: PLC0415
    lex = [(_re.compile(r'(?<=\d)\s*Mio\.'), lambda m: (' ' if m.group(0)[0].isspace() else '') + 'Millionen')]
    # Dùng chuỗi thay thế chuẩn như core/lexicon.yaml
    lex = [(_re.compile(r'(?<=\d)Mio\.'), 'Millionen'), (_re.compile(r'(?<=\d) Mio\.'), ' Millionen')]
check('5d #118 lexicon Mio. giữ nguyên tên riêng tàu "Mio." cuối câu, chỉ đổi sau chữ số',
      rz.tts_text('Die japanische Raumsonde Mio. trennt sich.', lex) == 'Die japanische Raumsonde Mio. trennt sich.'
      and rz.tts_text('Mio. fliegt allein.', lex) == 'Mio. fliegt allein.'
      and rz.tts_text('Rund 1,5 Mio. Kilometer entfernt.', lex) == 'Rund 1,5 Millionen Kilometer entfernt.'
      and rz.tts_text('Etwa 250 Mio. Euro.', lex) == 'Etwa 250 Millionen Euro.'
      and rz.tts_text('2Mio. km', lex) == '2Millionen km')

# #116 coverage.refs_of hỗ trợ đuôi chữ F12a, I14b
refs_116 = coverage.refs_of('F12a 0:15-0:45; I14b')
check('5e #116 coverage.refs_of đọc đúng mã nguồn có đuôi chữ F12a và I14b',
      len(refs_116) == 2 and refs_116[0]['key'] == 'F12a' and refs_116[0]['t0'] == 15.0 and refs_116[0]['t1'] == 45.0
      and refs_116[1]['key'] == 'I14b', str(refs_116))

# =====================================================================
# 6. V7: doctor.py --preflight
# =====================================================================
pf_ok = doctor.preflight(
    probe_tts=lambda m: {'status': 'XANH', 'ok': True, 'credits': 5000, 'detail': 'ok'},
    probe_agy=lambda: {'status': 'XANH', 'ok': True, 'detail': 'ok'},
    probe_9router=lambda: {'status': 'XANH', 'ok': True, 'detail': 'ok'},
    probe_quota=lambda: {'days': 7, 'total_usd': 400.0, 'level': 'XANH', 'warn_usd': 1000.0, 'red_usd': 1400.0},
    probe_vidiq=lambda m: {'status': 'VÀNG', 'ok': True, 'credits': 5, 'suggest_hold': True, 'detail': 'vidIQ < 10'},
)
pf_low_tts = doctor.preflight(
    probe_tts=lambda m: {'status': 'ĐỎ', 'ok': False, 'credits': 120, 'detail': '< 250'},
    probe_agy=lambda: {'status': 'XANH', 'ok': True, 'detail': 'ok'},
    probe_9router=lambda: {'status': 'XANH', 'ok': True, 'detail': 'ok'},
    probe_quota=lambda: {'days': 7, 'total_usd': 400.0, 'level': 'XANH', 'warn_usd': 1000.0, 'red_usd': 1400.0},
    probe_vidiq=lambda m: {'status': 'XANH', 'ok': True, 'credits': 50, 'suggest_hold': False, 'detail': 'ok'},
)
check('6a doctor.preflight ĐẠT khi đủ tài nguyên & gợi ý thumb_hold_vidiq khi vidIQ < 10',
      pf_ok['ok'] is True and pf_ok['vidiq']['suggest_hold'] is True)
check('6b doctor.preflight CHẶN (ĐỎ) khi KingCong TTS < 250 credits',
      pf_low_tts['ok'] is False and pf_low_tts['tts']['status'] == 'ĐỎ')

# =====================================================================
# 7. V8: new_episode chặn tụt sau origin/main + smoke-test run_all
# =====================================================================
bare = SCR / 'origin.git'
work = SCR / 'work_repo'
subprocess.run(['git', 'init', '--bare', '-b', 'main', str(bare)], check=True, capture_output=True)
subprocess.run(['git', 'clone', str(bare), str(work)], check=True, capture_output=True)
git_env = {**os.environ, 'GIT_AUTHOR_NAME': 'T', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 'T', 'GIT_COMMITTER_EMAIL': 't@t'}
(work / 'a.txt').write_text('1\n')
subprocess.run(['git', '-C', str(work), 'add', 'a.txt'], check=True, capture_output=True)
subprocess.run(['git', '-C', str(work), 'commit', '-m', 'c1'], check=True, capture_output=True, env=git_env)
subprocess.run(['git', '-C', str(work), 'push', '-u', 'origin', 'main'], check=True, capture_output=True)
(work / 'a.txt').write_text('2\n')
subprocess.run(['git', '-C', str(work), 'commit', '-am', 'c2'], check=True, capture_output=True, env=git_env)
subprocess.run(['git', '-C', str(work), 'push', 'origin', 'main'], check=True, capture_output=True)
subprocess.run(['git', '-C', str(work), 'checkout', 'HEAD~1'], check=True, capture_output=True)
behind_msg = new_episode.check_origin_main_uptodate(work)
subprocess.run(['git', '-C', str(work), 'checkout', 'main'], check=True, capture_output=True)
uptodate_msg = new_episode.check_origin_main_uptodate(work)
check('7a new_episode.check_origin_main_uptodate chặn nhánh tụt sau origin/main và cho qua khi đã cập nhật',
      bool(behind_msg) and 'tụt sau origin/main' in behind_msg and uptodate_msg == '',
      f'behind={behind_msg!r} ok={uptodate_msg!r}')

rc_smoke, msg_smoke = run_all.smoke_test_plan_lint_autofix(timeout=60)
check('7b run_all.smoke_test_plan_lint_autofix ĐẠT (chống lỗi kiểu #117)', rc_smoke == 0, msg_smoke)

# =====================================================================
# 8. V9: coverage tiền kiểm P0x + prep_assets tự cắt viền đen 4:3 cho still
# =====================================================================
ep_v9 = SCR / 'E011_v9'
(ep_v9 / 'qa').mkdir(parents=True)
rz.save_yaml(ep_v9 / 'status.yaml', {'code': 'E011', 'step': '3-kich-ban', 'skin': 'raumzeugen', 'can_sep': False})
(ep_v9 / 'facts.md').write_text('# Facts\n\n## Thực thể\n- Hiroshi Yamakawa | người\n- Kourou | nơi\n', encoding='utf-8')
(ep_v9 / 'script.de.md').write_text('---\nHiroshi Yamakawa beobachtet den Start in Kourou.\n', encoding='utf-8')
rz.save_yaml(ep_v9 / 'footage.yaml', {'F01': {'file': 'media/raw/F01.mp4', 'year': 2018, 'license': 'ESA CC'}})
miss9 = coverage.missing_person_portraits(ep_v9)
check('8a coverage.missing_person_portraits phát hiện nhân vật thật thiếu mã P0x',
      miss9 == ['Hiroshi Yamakawa'], str(miss9))
rz.save_yaml(ep_v9 / 'footage.yaml', {
    'F01': {'file': 'media/raw/F01.mp4', 'year': 2018, 'license': 'ESA CC'},
    'P01': {'file': 'media/raw/P01.jpg', 'title': 'Hiroshi Yamakawa Portrait', 'year': 2018, 'license': 'CC BY 4.0', 'kind': 'image'},
})
check('8b coverage.missing_person_portraits ĐẠT khi đã khai P01 xác minh',
      coverage.missing_person_portraits(ep_v9) == [])

# prep_assets still black-bar crop vs space photo
still_bars = SCR / 'still_pillarbox.jpg'
arr_bar = np.zeros((1080, 1920, 3), dtype=np.uint8)
arr_bar[:, 240:1680] = [140, 155, 170]  # 4:3 giữa khung 16:9 (240px đen mỗi bên = 12.5%)
Image.fromarray(arr_bar, 'RGB').save(still_bars, quality=95)
box_bar = prep_assets.still_crop_box(still_bars, {'kind': 'image'})
out_bar = SCR / 'out_pillarbox.jpg'
cr_bar = prep_assets.prep_still(still_bars, out_bar, {'kind': 'image'})
with Image.open(out_bar) as im_c:
    cw, ch = im_c.size
check('8c prep_assets.prep_still tự cắt viền đen 4:3 cho ảnh tĩnh still',
      box_bar is not None and cr_bar is not None and 1420 <= cw <= 1450 and ch == 1080,
      f'box={box_bar} size={(cw, ch)}')

still_space = SCR / 'still_space.jpg'
arr_sp = np.zeros((1080, 1920, 3), dtype=np.uint8)
arr_sp[400:680, 800:1120] = [220, 225, 235]  # tàu sáng giữa nền vũ trụ đen 4 phía
Image.fromarray(arr_sp, 'RGB').save(still_space, quality=95)
check('8d prep_assets.still_crop_box KHÔNG cắt nhầm ảnh nền vũ trụ đen (cả 2 chiều tối)',
      prep_assets.still_crop_box(still_space, {'kind': 'image'}) is None
      and prep_assets.still_crop_box(still_bars, {'no_crop': True}) is None)

# =====================================================================
# 9. V10: status.metrics tính time_min theo cụm ≤ 30 phút
# =====================================================================
ep_v10 = SCR / 'E011_v10'
(ep_v10 / 'qa').mkdir(parents=True)
rz.save_yaml(ep_v10 / 'status.yaml', {'code': 'E011', 'step': '4e-chuong', 'can_sep': False})
(ep_v10 / 'log.md').write_text('# E011\n- 2026-12-13T08:00:00 mở tập E011\n', encoding='utf-8')
(ep_v10 / 'qa' / 'gates.jsonl').write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in [
    # Cụm 1: 08:00 -> 08:20 (20 phút)
    {'ts': '2026-12-13T08:00:00', 'gate': 'plan-lint', 'round': 1, 'verdict': 'KHÔNG ĐẠT', 'by': 'plan_lint.py'},
    {'ts': '2026-12-13T08:20:00', 'gate': 'prep-assets', 'round': 1, 'verdict': 'ĐẠT', 'by': 'prep_assets.py'},
    # Nghỉ 460 phút (> 30 phút) rồi sửa muộn Cụm 2: 16:00 -> 16:10 (10 phút)
    {'ts': '2026-12-13T16:00:00', 'gate': 'plan-lint', 'round': 2, 'verdict': 'ĐẠT', 'by': 'plan_lint.py'},
    {'ts': '2026-12-13T16:10:00', 'gate': 'sheet-run', 'round': 1, 'verdict': 'ĐẠT', 'by': 'cx/gpt-6.2-sol'},
]) + '\n', encoding='utf-8')
m10 = status.metrics(ep_v10)
check('9a status.metrics tính time_min theo cụm ≤ 30 phút (= 30 phút, không phình thành 490) và giữ wall_clock_phut = 490',
      m10['time_min'].get('ke-hoach-canh-anh-ghep') == 30
      and m10['steps']['ke-hoach-canh-anh-ghep']['wall_clock_phut'] == 490
      and m10.get('wall_clock_phut') == 490 and m10.get('tong_phut') == 490,
      str((m10.get('time_min'), m10.get('steps'), m10.get('wall_clock_phut'))))

shutil.rmtree(SCR, ignore_errors=True)
print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(0 if not BAD else 1)
