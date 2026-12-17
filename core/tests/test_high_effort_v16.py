"""Kiểm thử Space Studio Core v1.6.0 — Tối ưu mức High (Phương án 1, Sếp chốt 2026-12-17):
  1. roles.py (Điều 8 bước dung): runner dung = gemini-4-neon-medium (không rơi sang claude-sonnet-5-5),
     orchestrator dung = gemini-4-neon-medium, tác giả nội dung Opus tách bạch khỏi grader, roles.check() PASS.
  2. rz.allowed_by() & _record_valid(): đọc động từ roles_v5.gemini_roles; chapter nhận med & high;
     script/voice/final chỉ high; lexicon/vs-reference nhận med + tương thích lịch sử high; F2 fallback nhận med + high lịch sử.
  3. Logic escalation qc-chapter trong gemini_run.py: mặc định med; bật high khi (a) lượt cuối 3/3 sau 2 lượt trượt,
     (b) điểm Medium trong [80, 86] với 0 lỗi nặng (gọi xác nhận High không tính vượt trần vòng), (c) có cờ F2 fallback.
  4. Prompt hệ thống gemini_run.py đọc động tên kênh & ngôn ngữ từ studio-profile.yaml (EN Spaceflight Archive vs DE Raumzeugen).
  5. Template qc-thumbnail.md dòng 1 khớp thực tế code (gemini-4-carbon-medium).
"""
import copy
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
if HERE.parents[1].name == 'core':
    REPO = HERE.parents[2]
    SCRIPTS = REPO / 'core' / 'scripts'
    CORE = REPO / 'core'
else:
    REPO = HERE.parents[1]
    SCRIPTS = REPO / 'scripts'
    CORE = REPO

SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-v16-'))).resolve()
sys.path.insert(0, str(SCRIPTS))
os.environ['RZ_CORE_ANY'] = '1'

import gemini_run  # noqa: E402
import roles  # noqa: E402
import rz  # noqa: E402

OK, BAD = [], []


def check(name: str, cond: bool, detail: str = ''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


M = rz.CFG['models']
MED = M['gemini_med']
HIGH = M['gemini_high']
SONNET = M['claude_sonnet']
OPUS = M['claude_opus']
CARBON = M['carbon']

# ---------- 1. Phân tầng config & roles.py (Điều 8 bước dung) ----------
gr = rz.CFG['roles_v5']['gemini_roles']
check('1a 3 cổng giữ gemini_high: qc-script, qc-voice, qc-final',
      gr['qc-script'] == 'gemini_high' and gr['qc-voice'] == 'gemini_high' and gr['qc-final'] == 'gemini_high', str(gr))
check('1b 3 vai hạ xuống gemini_med: qc-chapter, qc-lexicon, vs-reference',
      gr['qc-chapter'] == 'gemini_med' and gr['qc-lexicon'] == 'gemini_med' and gr['vs-reference'] == 'gemini_med', str(gr))
check('1c v52.fallback_review hạ xuống gemini-4-neon-medium',
      rz.CFG['v52']['fallback_review'] == ['cx/gpt-6.2-sol', MED], str(rz.CFG['v52']['fallback_review']))
check('1d roles.runner("dung") trả về gemini-4-neon-medium (KHÔNG đẩy sang claude-sonnet-5-5)',
      roles.runner('dung')['model'] == MED and roles.chain('dung') == [MED, SONNET], str(roles.runner('dung')))
check('1e roles.orchestrator("dung") giữ gemini-4-neon-medium (Antigravity)',
      roles.orchestrator('dung')['model'] == MED and roles.orchestrator('dung')['agent'] == 'antigravity',
      str(roles.orchestrator('dung')))
check('1f bước dung tách bạch authors=[Opus] khỏi graders=[GPT, Med, High]',
      roles.authors('dung') == [OPUS] and MED in roles.graders('dung') and HIGH in roles.graders('dung')
      and not (set(roles.authors('dung')) & set(roles.graders('dung'))))
check('1g roles.check() PASS 100%', not roles.check(), '; '.join(roles.check()))

# Kiểm tra roles.check() chặn cấu hình vi phạm Điều 8 (mechanical_runner_ok thiếu authors hoặc authors trùng graders)
orig_steps = copy.deepcopy(roles.R['steps'])
try:
    roles.R['steps']['dung'] = {'graders': [MED], 'mechanical_runner_ok': [MED]}
    errs_no_auth = roles.check()
    check('1h roles.check() chặn mechanical_runner_ok khi thiếu authors',
          any('thiếu authors' in e for e in errs_no_auth), str(errs_no_auth))
    roles.R['steps']['dung'] = {'authors': [MED], 'graders': [MED], 'mechanical_runner_ok': [MED]}
    errs_same = roles.check()
    check('1i roles.check() chặn authors trùng graders (Điều 8)',
          any('tác giả nội dung trùng người chấm' in e for e in errs_same), str(errs_same))
finally:
    roles.R['steps'] = orig_steps

# ---------- 2. rz.allowed_by() & _record_valid() ----------
check('2a allowed_by("chapter:ch01") nhận cả gemini_med và gemini_high',
      set(rz.allowed_by('chapter:ch01')) == {MED, HIGH}, str(rz.allowed_by('chapter:ch01')))
check('2b allowed_by("script"|"voice"|"final") chỉ nhận gemini_high',
      rz.allowed_by('script') == [HIGH] and rz.allowed_by('voice') == [HIGH] and rz.allowed_by('final') == [HIGH],
      str((rz.allowed_by('script'), rz.allowed_by('voice'), rz.allowed_by('final'))))
check('2c allowed_by("lexicon"|"vs-reference") nhận gemini_med + tương thích lịch sử gemini_high',
      set(rz.allowed_by('lexicon')) == {MED, HIGH} and set(rz.allowed_by('vs-reference')) == {MED, HIGH},
      str((rz.allowed_by('lexicon'), rz.allowed_by('vs-reference'))))
check('2d allowed_by("thumbnail") chỉ nhận carbon',
      rz.allowed_by('thumbnail') == [CARBON], str(rz.allowed_by('thumbnail')))

# Kiểm _record_valid() cho cả bản ghi cũ (High) lẫn bản ghi mới (Med) và F2 fallback cũ/mới
ep_val = SCR / 'E916_valid'
(ep_val / 'qa').mkdir(parents=True, exist_ok=True)
(ep_val / 'log.md').write_text('# E916\n', encoding='utf-8')
rz.save_yaml(ep_val / 'status.yaml', {'code': 'E916', 'step': '4e', 'can_sep': False})


def _add_run_and_gate(ep: Path, gate: str, by: str, fname: str, verdict: str = 'ĐẠT', score: float = 88.0, fallback: bool = False):
    out_p = ep / 'qa' / fname
    out_p.write_text(f'# {gate}\nKẾT LUẬN: {verdict}; ĐIỂM: {score}; LỖI NẶNG: 0\n', encoding='utf-8')
    if not fallback:
        with (ep / 'qa' / 'gemini_runs.jsonl').open('a', encoding='utf-8') as f:
            f.write(json.dumps({'ts': rz.now(), 'role': 'test', 'model': by, 'out': str(out_p), 'ok': True}) + '\n')
    return rz.gate_log(ep, gate, verdict, by, out_p, score=score, in_sha='sha1', fallback=fallback)


g_ch_med = _add_run_and_gate(ep_val, 'chapter:ch01', MED, 'qc-chapter_ch01_v1.md')
g_ch_high = _add_run_and_gate(ep_val, 'chapter:ch02', HIGH, 'qc-chapter_ch02_v1.md')
g_lex_med = _add_run_and_gate(ep_val, 'lexicon', MED, 'qc-lexicon_v1.md')
g_lex_high = _add_run_and_gate(ep_val, 'lexicon', HIGH, 'qc-lexicon_v2.md')
g_vs_med = _add_run_and_gate(ep_val, 'vs-reference', MED, 'vs-reference_v1.md')
g_vs_high = _add_run_and_gate(ep_val, 'vs-reference', HIGH, 'vs-reference_v2.md')
g_scr_med = _add_run_and_gate(ep_val, 'script', MED, 'qc-script_bad_v1.md')
g_fb_med = _add_run_and_gate(ep_val, 'coverage', MED, 'cov_fb_med.md', fallback=True)
g_fb_high = _add_run_and_gate(ep_val, 'coverage', HIGH, 'cov_fb_high.md', fallback=True)

check('2e _record_valid PASS cho chapter/lexicon/vs-reference cả Med mới lẫn High lịch sử',
      all(rz._record_valid(ep_val, g) == '' for g in (g_ch_med, g_ch_high, g_lex_med, g_lex_high, g_vs_med, g_vs_high)),
      str([rz._record_valid(ep_val, g) for g in (g_ch_med, g_ch_high, g_lex_med, g_lex_high, g_vs_med, g_vs_high)]))
check('2f _record_valid BÁC BỎ script chấm bằng Med (chỉ nhận High)',
      bool(rz._record_valid(ep_val, g_scr_med)), rz._record_valid(ep_val, g_scr_med))
check('2g _record_valid PASS cho F2 fallback cả Med mới lẫn High lịch sử',
      rz._record_valid(ep_val, g_fb_med) == '' and rz._record_valid(ep_val, g_fb_high) == '',
      str((rz._record_valid(ep_val, g_fb_med), rz._record_valid(ep_val, g_fb_high))))

# ---------- 3. Logic escalation qc-chapter trong gemini_run.py ----------
ep_esc = SCR / 'E916_esc'
(ep_esc / 'qa').mkdir(parents=True, exist_ok=True)
(ep_esc / 'build').mkdir(parents=True, exist_ok=True)
(ep_esc / 'log.md').write_text('# E916 esc\n', encoding='utf-8')
rz.save_yaml(ep_esc / 'status.yaml', {'code': 'E916', 'step': '4e', 'can_sep': False})
rz.save_json(ep_esc / 'build' / 'episode.json', {
    'scenes': [
        {'id': 's001', 'ch': 'ch01'},
        {'id': 's002', 'ch': 'ch02'},
        {'id': 's003', 'ch': 'ch03'},
    ]
})

# Mặc định chưa trượt, không F2 → không escalate (chạy Med)
m0, r0 = gemini_run.chapter_pre_escalation(ep_esc, 'ch01')
check('3a mặc định vòng 1/3 không F2 → chạy gemini_med (không escalate)', m0 is None and r0 == '', f'{m0} / {r0}')

# Điều kiện (a): 1 lượt trượt → chưa escalate; 2 lượt trượt (chuẩn bị vào lượt 3/3 --full) → escalate lên High
_add_run_and_gate(ep_esc, 'chapter:ch01', MED, 'qc-chapter_ch01_v1.md', verdict='KHÔNG ĐẠT', score=72.0)
m1, r1 = gemini_run.chapter_pre_escalation(ep_esc, 'ch01')
check('3b sau 1 lượt trượt (chuẩn bị vòng 2/3) → vẫn chạy Med', m1 is None, f'{m1} / {r1}')

_add_run_and_gate(ep_esc, 'chapter:ch01', MED, 'qc-chapter_ch01_v2.md', verdict='KHÔNG ĐẠT', score=77.0)
m2, r2 = gemini_run.chapter_pre_escalation(ep_esc, 'ch01', full=True)
check('3c điều kiện (a): vào lượt cuối 3/3 (--full) sau 2 lượt trượt → tự nâng gemini_high',
      m2 == HIGH and 'escalation(a)' in r2, f'{m2} / {r2}')

# Điều kiện (b): điểm Medium sát ngưỡng [80, 86] và 0 lỗi nặng
b_hit80, rb80 = gemini_run.chapter_needs_borderline_escalation(80.0, 0, MED)
b_hit84, rb84 = gemini_run.chapter_needs_borderline_escalation(84.5, 0, MED)
b_hit86, rb86 = gemini_run.chapter_needs_borderline_escalation(86.0, 0, MED)
b_low, _ = gemini_run.chapter_needs_borderline_escalation(79.9, 0, MED)
b_high, _ = gemini_run.chapter_needs_borderline_escalation(86.1, 0, MED)
b_sev, _ = gemini_run.chapter_needs_borderline_escalation(83.0, 1, MED)
b_already_h, _ = gemini_run.chapter_needs_borderline_escalation(83.0, 0, HIGH)
check('3d điều kiện (b): điểm Medium 80..86 & 0 lỗi nặng → bật xác nhận High',
      b_hit80 and b_hit84 and b_hit86 and 'escalation(b)' in rb84, str((b_hit80, b_hit84, b_hit86, rb84)))
check('3e điều kiện (b): ngoài [80,86] / có lỗi nặng / đã là High → không bật',
      not b_low and not b_high and not b_sev and not b_already_h,
      str((b_low, b_high, b_sev, b_already_h)))

# Điều kiện (c): chương có cờ F2 fallback từ gpt_review.py
rz.save_json(ep_esc / 'qa' / 'sheet_ok.json', {'s002': {'sig': 'x', 'fallback': True}})
m_c2, r_c2 = gemini_run.chapter_pre_escalation(ep_esc, 'ch02')
m_c3, r_c3 = gemini_run.chapter_pre_escalation(ep_esc, 'ch03')
check('3f điều kiện (c): ch02 có cờ F2 fallback → nâng gemini_high; ch03 không có → giữ Med',
      m_c2 == HIGH and 'escalation(c)' in r_c2 and m_c3 is None, f'ch02={m_c2}/{r_c2}, ch03={m_c3}/{r_c3}')

# Kiểm tra thêm F2 qua gpt_review.jsonl cho ch03
with (ep_esc / 'qa' / 'gpt_review.jsonl').open('w', encoding='utf-8') as f:
    f.write(json.dumps({'mode': 'sheet', 'fallback': True, 'scenes': [{'id': 's003', 'verdict': 'ĐẠT'}]}) + '\n')
m_c3b, r_c3b = gemini_run.chapter_pre_escalation(ep_esc, 'ch03')
check('3g điều kiện (c) phát hiện F2 fallback qua qa/gpt_review.jsonl',
      m_c3b == HIGH and 'escalation(c)' in r_c3b, f'{m_c3b}/{r_c3b}')

# Kiểm tra end-to-end gemini_run.main() với điều kiện (b): Medium trả 83 điểm / 0 lỗi nặng → tự xác nhận High, chỉ ghi 1 vòng vào gates.jsonl
ep_e2e = SCR / 'E916_e2e'
(ep_e2e / 'qa' / 'chapters').mkdir(parents=True, exist_ok=True)
(ep_e2e / 'build').mkdir(parents=True, exist_ok=True)
(ep_e2e / 'log.md').write_text('# E916 e2e\n', encoding='utf-8')
(ep_e2e / 'script.de.md').write_text('# E916\n---\nTest.\n', encoding='utf-8')
(ep_e2e / 'oton.yaml').write_text('', encoding='utf-8')
rz.save_yaml(ep_e2e / 'status.yaml', {'code': 'E916', 'step': '4e', 'can_sep': False})
rz.save_json(ep_e2e / 'build' / 'episode.json', {'scenes': [{'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 5.0}]})
rz.save_json(ep_e2e / 'build' / 'timeline.json', {'chapters': [{'id': 'ch01', 'start': 0.0}], 'scenes_ctx': []})

import sigs  # noqa: E402
orig_argv = sys.argv
orig_run_agy = gemini_run.run_agy
orig_stage = gemini_run.stage_media
orig_inline = gemini_run.inline
orig_ch_scenes = gemini_run.chapter_scenes
orig_sigs_state = sigs.state
orig_sigs_cur = sigs.current
calls_seen = []
try:
    def _mock_agy(model, prompt, cwd, timeout):
        calls_seen.append(model)
        if model == MED:
            return 0, 'Báo cáo Med\nKẾT LUẬN: KHÔNG ĐẠT; ĐIỂM: 83; LỖI NẶNG: 0\n', '', 1.2
        return 0, 'Báo cáo High xác nhận\nKẾT LUẬN: ĐẠT; ĐIỂM: 87; LỖI NẶNG: 0\n', '', 2.5

    gemini_run.run_agy = _mock_agy
    gemini_run.stage_media = lambda ep, kind, run, ch: ['video.mp4', 'audio.mp3']
    gemini_run.inline = lambda ep, specs: 'DOCS'
    gemini_run.chapter_scenes = lambda ep, ch: {'s001': ['sig1', 0.0, 5.0]}
    sigs.state = lambda ep, g: (True, 'ĐẠT')
    sigs.current = lambda ep, g: 'sha_e2e_1'
    sys.argv = ['gemini_run.py', '--role', 'qc-chapter', str(ep_e2e), '--chapter', 'ch01']
    gemini_run.main()
    gs_e2e = [g for g in rz.gates(ep_e2e) if g['gate'] == 'chapter:ch01']
    runs_e2e = [json.loads(l) for l in (ep_e2e / 'qa' / 'gemini_runs.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    check('3h e2e điều kiện (b): chạy Med (83đ/0 nặng) → tự gọi High xác nhận, chỉ ghi 1 vòng vào gates.jsonl và _record_valid PASS',
          calls_seen == [MED, HIGH]
          and len(gs_e2e) == 1
          and gs_e2e[0]['by'] == HIGH
          and gs_e2e[0]['verdict'] == 'ĐẠT'
          and gs_e2e[0]['score'] == 87.0
          and 'escalation(b)' in (gs_e2e[0].get('escalation') or '')
          and rz._record_valid(ep_e2e, gs_e2e[0]) == ''
          and len(runs_e2e) == 2
          and runs_e2e[0]['model'] == MED and runs_e2e[1]['model'] == HIGH,
          f'calls={calls_seen}, gates={gs_e2e}, runs={len(runs_e2e)}, valid={rz._record_valid(ep_e2e, gs_e2e[0]) if gs_e2e else "none"}')
finally:
    sys.argv = orig_argv
    gemini_run.run_agy = orig_run_agy
    gemini_run.stage_media = orig_stage
    gemini_run.inline = orig_inline
    gemini_run.chapter_scenes = orig_ch_scenes
    sigs.state = orig_sigs_state
    sigs.current = orig_sigs_cur

# ---------- 4. Prompt hệ thống đọc động tên kênh & ngôn ngữ (DE vs EN) ----------
old_env = os.environ.get('RZ_PROFILE')
try:
    p_de = SCR / 'profile_de.yaml'
    p_de.write_text('channel_name: Raumzeugen\nlanguage: de\n', encoding='utf-8')
    os.environ['RZ_PROFILE'] = str(p_de)
    rz.reload_config()
    h_de = gemini_run.channel_prompt_header('qc-chapter')
    check('4a prompt DE hiển thị đúng Raumzeugen + tiếng Đức',
          '"Raumzeugen"' in h_de and 'tiếng Đức' in h_de, h_de)

    p_en = SCR / 'profile_en.yaml'
    p_en.write_text('channel_name: Spaceflight Archive\nlanguage: en\n', encoding='utf-8')
    os.environ['RZ_PROFILE'] = str(p_en)
    rz.reload_config()
    h_en = gemini_run.channel_prompt_header('qc-chapter')
    check('4b prompt EN hiển thị đúng Spaceflight Archive + tiếng Anh (KHÔNG còn hardcode Raumzeugen)',
          '"Spaceflight Archive"' in h_en and 'tiếng Anh' in h_en and 'Raumzeugen' not in h_en and 'tiếng Đức' not in h_en,
          h_en)
finally:
    if old_env is None:
        os.environ.pop('RZ_PROFILE', None)
    else:
        os.environ['RZ_PROFILE'] = old_env
    rz.reload_config()

# ---------- 5. Template qc-thumbnail.md dòng 1 ----------
thumb_tpl_l1 = (CORE / 'templates' / 'briefs' / 'qc-thumbnail.md').read_text(encoding='utf-8').splitlines()[0]
check('5 qc-thumbnail.md dòng 1 khớp gemini-4-carbon-medium (không còn Neon High)',
      'gemini-4-carbon-medium' in thumb_tpl_l1 and 'Neon High' not in thumb_tpl_l1, thumb_tpl_l1)

if len(sys.argv) <= 1:
    shutil.rmtree(SCR, ignore_errors=True)

print(f'\nTỔNG: {len(OK)} ĐẠT, {len(BAD)} TRƯỢT')
sys.exit(1 if BAD else 0)
